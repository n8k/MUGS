"""Cold cavity: axial field profile, frequency and diffractive Q (MUGS-1).

Physics
-------
"Cold" means no electron beam: the cavity is treated as an open (leaky)
resonator. A gyrotron cavity is a circular waveguide whose radius R(z) changes
slowly along the axis: a down-taper on the gun side (below cutoff, so the wave
cannot leak back towards the gun), a straight midsection, and an up-taper
towards the output, through which the wave leaks out.

For one TE_{m,p} mode in a slowly varying guide, the transverse field keeps the
Bessel shape of the local uniform guide and the axial profile f(z) obeys the
non-uniform waveguide equation (Vlasov et al., Radiophys. Quantum Electron. 12,
972 (1969)):

    f'' + k_z^2(z) f = 0,      k_z^2(z) = omega^2 / c^2 - (chi'_{m,p} / R(z))^2

With a time dependence exp(-i omega t), the boundary conditions say that only
outgoing waves exist beyond the ends:

    output end (z_out):   f' = +i k_z f     (wave travels towards +z)
    input end (z_in):     f' = -i k_z f     (wave travels/decays towards -z)

Because energy leaves the cavity, a solution exists only for a complex
frequency omega = omega' + i omega'' with omega'' < 0 (the field rings down).
Then

    frequency      f = omega' / (2 pi)
    diffractive Q  Q = omega' / (2 |omega''|)     (energy stored / lost per radian)

Method
------
Shooting: start at z_in with f = 1 and the input condition, carry (f, f') to
z_out, and measure the mismatch with the output condition. A complex secant
iteration on omega drives that mismatch to zero. The secant carries (f, f')
with ``transfer_matrix`` (4th-order Magnus steps that never cross a section
breakpoint, all evaluated at once). The field profile of the converged mode
comes from ``shoot`` (adaptive DOP853, one call per straight or tapered section
so the integrator never steps across a kink). The two methods agree to ~1e-10
(tested), so each checks the other.

Branch of k_z: for a propagating wave (Re k_z^2 > 0) the root with Re k_z > 0;
for an evanescent wave (Re k_z^2 < 0) the root with Im k_z > 0, so the field
decays away from the cavity.

Energy check: multiplying the ODE by conj(f) and integrating gives

    Re(k_out) |f_out|^2 + Re(k_in) |f_in|^2 = (2 omega' |omega''| / c^2) * int |f|^2 dz

(outgoing power at the ends = ring-down of the stored energy), i.e. a second,
independent route to Q (``q_energy`` below). It must agree with the eigenvalue Q.

Limits of the model: one mode only (no mode conversion in the tapers), smooth
walls with ohmic loss ignored (it adds a separate, much larger Q_ohm), and the
taper angles must be small.

Learning links: Pozar "Microwave Engineering" ch. 6 (resonators, Q);
Kartikeyan, Borie & Thumm "Gyrotrons" ch. 4 (cavity, cold-cavity Q);
Nusinovich "Introduction to the Physics of Gyrotrons" ch. 3.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.integrate import solve_ivp, trapezoid

from .constants import C, MU_0
from .modes import chi_prime

# ---------------------------------------------------------------------------
# Wall profile
# ---------------------------------------------------------------------------


@dataclass
class CavityProfile:
    """Piecewise-linear wall radius R(z).

    ``z`` and ``r`` are the breakpoints [m]; R is linear between them. Each
    linear piece (taper or straight section) is integrated separately.
    """

    z: np.ndarray
    r: np.ndarray
    name: str = ""

    def __post_init__(self):
        self.z = np.asarray(self.z, dtype=float)
        self.r = np.asarray(self.r, dtype=float)
        if self.z.shape != self.r.shape or self.z.size < 2:
            raise ValueError("z and r need the same length, at least 2 points")
        if np.any(np.diff(self.z) <= 0):
            raise ValueError("z breakpoints must increase strictly")
        if np.any(self.r <= 0):
            raise ValueError("radii must be positive")

    @classmethod
    def from_sections(cls, r_start, sections, name=""):
        """Build from a start radius and (length, end_radius) pieces."""
        z, r = [0.0], [float(r_start)]
        for length, r_end in sections:
            z.append(z[-1] + float(length))
            r.append(float(r_end))
        return cls(np.array(z), np.array(r), name)

    @classmethod
    def from_angles(cls, r_mid, l_in, angle_in_deg, l_mid, l_out, angle_out_deg, name=""):
        """Classic three-section cavity: input down-taper, midsection, output up-taper.

        Angles are the half-angles of the wall to the axis, in degrees.
        """
        r_in = r_mid - l_in * np.tan(np.radians(angle_in_deg))
        r_out = r_mid + l_out * np.tan(np.radians(angle_out_deg))
        return cls.from_sections(r_in, [(l_in, r_mid), (l_mid, r_mid), (l_out, r_out)], name)

    @classmethod
    def uniform(cls, radius, length, name="uniform"):
        return cls(np.array([0.0, float(length)]), np.array([float(radius)] * 2), name)

    def radius(self, z):
        return np.interp(z, self.z, self.r)

    @property
    def length(self):
        return float(self.z[-1] - self.z[0])


# ---------------------------------------------------------------------------
# Wave number and boundary conditions
# ---------------------------------------------------------------------------


def kz_squared(omega, radius, chi):
    """k_z^2 = omega^2/c^2 - (chi/R)^2 (complex omega allowed)."""
    return (omega / C) ** 2 - (chi / radius) ** 2


def kz_branch(kz2):
    """Physical root of k_z^2: Re k_z > 0 if propagating, Im k_z > 0 if evanescent."""
    kz2 = complex(kz2)
    if kz2.real >= 0:
        return np.sqrt(kz2)
    return 1j * np.sqrt(-kz2)


BOUNDARY_TYPES = ("outgoing", "closed")


def _start_state(omega, profile, chi, bc_in):
    if bc_in == "closed":  # perfectly reflecting wall: f = 0
        return np.array([0.0 + 0j, 1.0 + 0j])
    k = kz_branch(kz_squared(omega, profile.r[0], chi))
    return np.array([1.0 + 0j, -1j * k])


def _end_mismatch(omega, profile, chi, f, df, bc_out):
    if bc_out == "closed":
        return f / (abs(df) + 1e-300)
    k = kz_branch(kz_squared(omega, profile.r[-1], chi))
    return (df - 1j * k * f) / (abs(k) * abs(f) + abs(df) + 1e-300)


def shoot(omega, profile, chi, bc_in="outgoing", n_points=0, rtol=1e-10):
    """Integrate f'' + k_z^2 f = 0 across the profile for a given omega.

    Returns (z, f, f') at the section breakpoints, or on ``n_points`` evenly
    spaced points per section when n_points > 0.
    """
    y = _start_state(omega, profile, chi, bc_in)
    zs, fs, dfs = [profile.z[0]], [y[0]], [y[1]]
    w2 = (omega / C) ** 2
    for k in range(profile.z.size - 1):
        z0, z1 = profile.z[k], profile.z[k + 1]
        r0, r1 = profile.r[k], profile.r[k + 1]
        slope = (r1 - r0) / (z1 - z0)

        def rhs(z, y, z0=z0, r0=r0, slope=slope):
            rad = r0 + slope * (z - z0)
            return [y[1], -(w2 - (chi / rad) ** 2) * y[0]]

        t_eval = np.linspace(z0, z1, n_points)[1:] if n_points > 1 else [z1]
        sol = solve_ivp(
            rhs, (z0, z1), y, method="DOP853", t_eval=t_eval, rtol=rtol, atol=1e-14 * abs(y).max()
        )
        if not sol.success:
            raise RuntimeError(f"ODE integration failed: {sol.message}")
        zs.extend(sol.t)
        fs.extend(sol.y[0])
        dfs.extend(sol.y[1])
        y = sol.y[:, -1]
    return np.array(zs), np.array(fs), np.array(dfs)


def _magnus_grid(profile, dz):
    """Step edges for ``transfer_matrix``: each section split into equal steps <= dz."""
    edges = [profile.z[:1]]
    for k in range(profile.z.size - 1):
        z0, z1 = profile.z[k], profile.z[k + 1]
        n = max(1, int(np.ceil((z1 - z0) / dz)))
        edges.append(np.linspace(z0, z1, n + 1)[1:])
    return np.concatenate(edges)


def transfer_matrix(omega, profile, chi, dz=1e-5, grid=None):
    """2x2 matrix taking (f, f') from the input to the output end of the profile.

    The equation f'' + k_z^2(z) f = 0 is linear, so each step is a 4th-order
    Magnus step: exp(Omega) with Omega = h/2 (A1 + A2) + sqrt(3)/12 h^2 [A2, A1],
    A = [[0, 1], [-k_z^2, 0]] at the two Gauss points. The exponential of the
    traceless 2x2 Omega is cosh(s) I + sinh(s)/s Omega with s^2 = -det(Omega).
    All steps are built at once and multiplied by pairwise reduction, so one
    pass costs a few NumPy calls instead of one adaptive ODE solve per section.
    Steps never cross a section breakpoint (where the wall slope jumps), and a
    uniform section is integrated exactly. Global error is O(dz^4): about 3e-12
    relative at dz = 10 um for the W7-X profile, below ``shoot``'s rtol = 1e-10.
    """
    zg = _magnus_grid(profile, dz) if grid is None else grid
    h = np.diff(zg)
    mid = zg[:-1] + h / 2
    g = h / (2 * np.sqrt(3))
    w2 = (omega / C) ** 2
    k1 = w2 - (chi / profile.radius(mid - g)) ** 2
    k2 = w2 - (chi / profile.radius(mid + g)) ** 2
    # [A2, A1] = A2 A1 - A1 A2 = diag(k2 - k1, k1 - k2)
    o11 = np.sqrt(3) / 12 * h**2 * (k2 - k1)
    o12 = h.astype(complex)
    o21 = -h / 2 * (k1 + k2)
    s = np.sqrt(o11 * o11 + o12 * o21 + 0j)
    small = np.abs(s) < 1e-8
    sinhc = np.where(small, 1 + s * s / 6, np.sinh(s) / np.where(small, 1, s))
    ch = np.cosh(s)
    m = np.empty((h.size, 2, 2), dtype=complex)
    m[:, 0, 0] = ch + sinhc * o11
    m[:, 0, 1] = sinhc * o12
    m[:, 1, 0] = sinhc * o21
    m[:, 1, 1] = ch - sinhc * o11
    while m.shape[0] > 1:  # ordered product M_n ... M_2 M_1
        if m.shape[0] % 2:
            m = np.concatenate([m, np.eye(2, dtype=complex)[None]])
        m = m[1::2] @ m[0::2]
    return m[0]


def mismatch_many(omegas, profile, chi, bc_in="outgoing", bc_out="outgoing", dz=2e-5):
    """Output mismatch for many omegas at once (fixed-step RK4, vectorised).

    Used to map the complex-frequency plane before refining roots with the
    adaptive ``shoot``. dz [m] is the step; 20 um resolves k_z ~ 3e3 /m easily.
    """
    w = np.asarray(omegas, dtype=complex)
    kin = np.array([kz_branch(k) for k in kz_squared(w, profile.r[0], chi).ravel()]).reshape(
        w.shape
    )
    if bc_in == "closed":
        f, df = np.zeros_like(w), np.ones_like(w)
    else:
        f, df = np.ones_like(w), -1j * kin
    w2 = (w / C) ** 2
    for k in range(profile.z.size - 1):
        z0, z1 = profile.z[k], profile.z[k + 1]
        n = max(1, int(np.ceil((z1 - z0) / dz)))
        h = (z1 - z0) / n
        for i in range(n):
            za = z0 + i * h
            ra, rm, rb = profile.radius([za, za + h / 2, za + h])
            ka, km, kb = w2 - (chi / ra) ** 2, w2 - (chi / rm) ** 2, w2 - (chi / rb) ** 2
            k1f, k1d = df, -ka * f
            k2f, k2d = df + h / 2 * k1d, -km * (f + h / 2 * k1f)
            k3f, k3d = df + h / 2 * k2d, -km * (f + h / 2 * k2f)
            k4f, k4d = df + h * k3d, -kb * (f + h * k3f)
            f = f + h / 6 * (k1f + 2 * k2f + 2 * k3f + k4f)
            df = df + h / 6 * (k1d + 2 * k2d + 2 * k3d + k4d)
    if bc_out == "closed":
        return f / (np.abs(df) + 1e-300)
    kout = np.array([kz_branch(k) for k in kz_squared(w, profile.r[-1], chi).ravel()]).reshape(
        w.shape
    )
    return (df - 1j * kout * f) / (np.abs(kout) * np.abs(f) + np.abs(df) + 1e-300)


# ---------------------------------------------------------------------------
# Eigenmode
# ---------------------------------------------------------------------------


@dataclass
class CavityMode:
    """A cold-cavity eigenmode."""

    m: int
    p: int
    omega: complex  # complex angular frequency [rad/s], Im < 0 for a leaky mode
    profile: CavityProfile
    z: np.ndarray = field(repr=False)
    f: np.ndarray = field(repr=False)  # axial profile, normalised to max |f| = 1
    df: np.ndarray = field(repr=False)
    bc_in: str = "outgoing"
    bc_out: str = "outgoing"
    iterations: int = 0
    # Set by ``coax.solve_mode``: the ``coax.CoaxCavity`` this mode belongs to.
    # ``profile`` is then the equivalent hollow profile; ``interaction.couple``
    # takes the coupling factor and ohmic Q from the coaxial cross section.
    coax: object = field(default=None, repr=False)

    @property
    def frequency(self):
        """Real frequency [Hz]."""
        return self.omega.real / (2 * np.pi)

    @property
    def q_diffractive(self):
        """Diffractive Q = omega' / (2 |omega''|); inf for a closed resonator."""
        if self.omega.imag == 0:
            return np.inf
        return self.omega.real / (2 * abs(self.omega.imag))

    def q_energy(self):
        """Q from the energy balance (outgoing flux vs. stored energy); see module doc."""
        w = self.omega
        chi = chi_prime(self.m, self.p)
        stored = trapezoid(np.abs(self.f) ** 2, self.z)
        flux = 0.0
        if self.bc_out == "outgoing":
            k = kz_branch(kz_squared(w, self.profile.r[-1], chi))
            flux += k.real * abs(self.f[-1]) ** 2
        if self.bc_in == "outgoing":
            k = kz_branch(kz_squared(w, self.profile.r[0], chi))
            flux += k.real * abs(self.f[0]) ** 2
        if flux <= 0:
            return np.inf
        return (w.real / C) ** 2 * stored / flux


COPPER_CONDUCTIVITY = 5.8e7  # [S/m], ideal copper at room temperature


def ohmic_q(m, p, radius, frequency, conductivity=COPPER_CONDUCTIVITY):
    """Ohmic Q of TE_{m,p} near cutoff in a cylindrical wall of the given radius [std].

    Q_ohm = (R/δ)(1 − m²/χ'²), skin depth δ = √(2/(ω μ₀ σ)). End effects and
    surface roughness are ignored; real copper at operating temperature
    loses more (KIT use a factor 1.8 on the ideal losses for the TH1507U).
    """
    chi = chi_prime(m, p)
    skin = np.sqrt(2 / (2 * np.pi * frequency * MU_0 * conductivity))
    return radius / skin * (1 - m**2 / chi**2)


NEARLY_STRAIGHT_DEG = 0.5       # wall angle up to which a section can be the midsection


def _runs(ok, same=None):
    """(first, last) piece of each run of consecutive true ``ok``; ``same[k]`` false: a new
    run starts at piece k."""
    out = []
    for k in np.flatnonzero(ok):
        if out and out[-1][1] == k - 1 and (same is None or same[k]):
            out[-1][1] = k
        else:
            out.append([k, k])
    return out


def midsection(profile):
    """(narrowest radius, widest radius, length) of the cavity's midsection [m].

    The longest run of consecutive constant-radius pieces. A constant radius up to the
    profile's output end is the output guide, not the cavity, if a narrower and nearly
    straight section (``NEARLY_STRAIGHT_DEG``) comes before it that the wall widens into:
    then the longest such section is taken (muggli1991phd: a midsection opening by 0.2
    degrees). With no constant-radius run at all, the same search, against the radius at
    the output end (borie1986eigenmodes: a midsection opening by 0.1 degrees, then a
    linear uptaper); failing that, the whole profile at its widest radius.
    """
    z, r = profile.z, profile.r
    dz = np.diff(z)
    flat = np.isclose(r[:-1], r[1:], rtol=0, atol=1e-9)
    best = None                                 # the first of the longest, as summed piece by piece
    for i, j in _runs(flat):
        length = 0.0
        for k in range(i, j + 1):
            length += dz[k]
        if best is None or length > best[1]:
            best = r[j], length, j
    if best is None or best[2] == dz.size - 1:
        nearly = _nearly_straight(z, r, r[-1] if best is None else best[0])
        if nearly is not None:
            return nearly
    if best is None:
        return profile.r.max(), profile.r.max(), profile.length
    return best[0], best[0], best[1]


def _nearly_straight(z, r, r_out):
    """(narrowest, widest, length) of the longest nearly straight run that the wall widens
    into from a narrower part before it and that stays under 0.98 ``r_out``; None if none."""
    dz = np.diff(z)
    nearly = np.abs(np.diff(r)) <= np.tan(np.radians(NEARLY_STRAIGHT_DEG)) * dz
    found = [(z[j + 1] - z[i], i, j) for i, j in _runs(nearly)
             if i > 0 and r[:i].min() < r[i] and r[i:j + 2].max() < 0.98 * r_out]
    if not found:
        return None
    length, i, j = max(found)
    part = r[i:j + 2]
    return float(part.min()), float(part.max()), float(length)


def estimate_frequency(profile, m, p, q=1, length=None):
    """First guess: f = sqrt(f_c^2 + (q c / 2L)^2), f_c and L from the ``midsection``
    (its mean radius). Good to a few hundred MHz for a gyrotron cavity.
    """
    narrow, wide, l_mid = midsection(profile)
    r_mid = narrow if narrow == wide else (narrow + wide) / 2
    return _axial_frequency(r_mid, length or l_mid, m, p, q)


def _axial_frequency(r_mid, l_eff, m, p, q):
    f_c = chi_prime(m, p) * C / (2 * np.pi * r_mid)
    return float(np.sqrt(f_c**2 + (q * C / (2 * l_eff)) ** 2))


def _residual_fn(profile, chi, bc_in, bc_out):
    # The secant only needs the end state, so it uses the Magnus transfer matrix
    # (~15x faster than ``shoot``, and more accurate); ``shoot`` still gives the
    # mode's field profile once the root is found.
    grid = _magnus_grid(profile, 1e-5)

    def residual(omega):
        f, df = transfer_matrix(omega, profile, chi, grid=grid) @ _start_state(
            omega, profile, chi, bc_in
        )
        return _end_mismatch(omega, profile, chi, f, df, bc_out)

    return residual


def refine_mode(
    profile,
    m,
    p,
    f_guess,
    q_guess=1000.0,
    bc_in="outgoing",
    bc_out="outgoing",
    tol=1e-12,
    max_iter=60,
    n_points=400,
):
    """Refine one eigenmode from a starting frequency [Hz] and Q by complex secant.

    Converges to the root nearest the guess, which need not be the wanted axial
    mode; ``solve_mode`` and ``find_modes`` give the secant a good start.
    """
    if bc_in not in BOUNDARY_TYPES or bc_out not in BOUNDARY_TYPES:
        raise ValueError(f"boundary conditions must be one of {BOUNDARY_TYPES}")
    chi = chi_prime(m, p)
    w_scale = 2 * np.pi * f_guess
    res = _residual_fn(profile, chi, bc_in, bc_out)

    # Secant on x = omega / w_scale (dimensionless, ~1). A closed resonator has a
    # real eigenfrequency, so it stays on the real axis.
    open_ = "outgoing" in (bc_in, bc_out)
    x0 = complex(1.0, -1.0 / (2 * q_guess) if open_ else 0.0)
    x1 = x0 * (1 + 1e-6)
    g0, g1 = res(x0 * w_scale), res(x1 * w_scale)
    iterations = 0
    for it in range(1, max_iter + 1):
        if g1 == g0:
            break
        x2 = x1 - g1 * (x1 - x0) / (g1 - g0)
        if not open_:
            x2 = complex(x2.real, 0.0)
        x0, g0 = x1, g1
        x1, g1 = x2, res(x2 * w_scale)
        if not np.isfinite(g1):
            raise RuntimeError("secant left the physical range (non-finite residual)")
        iterations = it
        if abs(x1 - x0) < tol:
            break
    else:
        raise RuntimeError(f"secant did not converge in {max_iter} iterations")

    omega = x1 * w_scale
    z, f, df = shoot(omega, profile, chi, bc_in, n_points=n_points)
    scale = f[np.argmax(np.abs(f))]
    return CavityMode(m, p, omega, profile, z, f / scale, df / scale, bc_in, bc_out, iterations)


def find_modes(
    profile,
    m,
    p,
    f_min,
    f_max,
    q_min=30.0,
    q_max=1e5,
    df=25e6,
    n_q=25,
    bc_in="outgoing",
    bc_out="outgoing",
):
    """All eigenmodes with f_min < f < f_max [Hz] and q_min < Q < q_max, sorted by frequency.

    Maps |mismatch| on a grid of (frequency, log Q), refines every local minimum
    with ``refine_mode`` and drops duplicates and roots outside the window. The
    frequency step df [Hz] must stay below a mode's width f/Q (~160 MHz at
    Q = 855, 140 GHz), or the grid can step over it. Robust: it does not depend
    on a good first guess.
    """
    from scipy.ndimage import minimum_filter

    chi = chi_prime(m, p)
    fs = np.linspace(f_min, f_max, max(3, int(np.ceil((f_max - f_min) / df)) + 1))
    qs = np.geomspace(q_min, q_max, n_q)
    grid = 2 * np.pi * fs[None, :] * (1 - 0.5j / qs[:, None])
    g = np.abs(mismatch_many(grid, profile, chi, bc_in, bc_out))
    minima = (g == minimum_filter(g, size=3, mode="nearest")) & (g < 0.5)
    modes = []
    for i, j in zip(*np.nonzero(minima), strict=True):
        try:
            mode = refine_mode(profile, m, p, fs[j], qs[i], bc_in, bc_out)
        except RuntimeError:
            continue
        inside = f_min <= mode.frequency <= f_max and q_min <= mode.q_diffractive <= q_max
        dup = any(abs(mode.omega - o.omega) < 1e-9 * abs(o.omega) for o in modes)
        if inside and not dup:
            modes.append(mode)
    return sorted(modes, key=lambda md: md.frequency)


def solve_mode(profile, m, p, bc_in="outgoing", bc_out="outgoing", **scan):
    """The operating (fundamental, q = 1) eigenmode of TE_{m,p}.

    Searches from just below the midsection cutoff (at its widest) up to past the
    estimated q = 2 mode (at its narrowest) and returns the highest-Q mode found. Higher axial modes and
    resonances of a truncated output taper leak much faster (lower Q).
    Use ``find_modes`` to see the whole spectrum.
    """
    narrow, wide, length = midsection(profile)
    f_c = _axial_frequency(wide, length, m, p, 0)
    f_hi = _axial_frequency(narrow, length, m, p, 2)
    modes = find_modes(profile, m, p, 0.998 * f_c, 1.002 * f_hi, bc_in=bc_in, bc_out=bc_out, **scan)
    if not modes:
        raise RuntimeError("no eigenmode found near cutoff")
    return max(modes, key=lambda md: md.q_diffractive)


# ---------------------------------------------------------------------------
# W7-X TH1507 cavity
# ---------------------------------------------------------------------------


def _round_corner(z, r, z_corner, length, slope_left, slope_right):
    """Replace a corner by a parabola tangent to both sides over ``length``, centred on it.

    The radius stays continuous and its slope changes linearly from slope_left
    to slope_right across the rounding.
    """
    if length <= 0:
        return r
    a, b = z_corner - length / 2, z_corner + length / 2
    inside = (z > a) & (z < b)
    r_a = np.interp(a, z, r)
    s = z[inside] - a
    r = r.copy()
    r[inside] = r_a + slope_left * s + (slope_right - slope_left) * s**2 / (2 * length)
    return r


def tapered_cavity(
    radius,
    length,
    downtaper_deg,
    downtaper_length,
    uptaper_deg,
    uptaper_length,
    rounding_in=0.0,
    rounding_out=0.0,
    uptaper_end_deg=None,
    n_round=41,
    name="tapered cavity",
):
    """A three-section cavity: linear downtaper, cylinder, uptaper; corners rounded.

    All lengths in metres, angles in degrees. The cylinder has ``radius`` and
    ``length``; the downtaper narrows at ``downtaper_deg`` over
    ``downtaper_length`` before it; the uptaper widens after it, starting at
    ``uptaper_deg``. With ``uptaper_end_deg`` the uptaper angle changes linearly
    along its length to that end angle; otherwise it is linear. Each corner is
    rounded by a parabola over ``rounding_in`` / ``rounding_out`` centred on it
    (see ``_round_corner``); 0 leaves it sharp.
    """
    r0 = radius
    l_in, l_mid, l_out = downtaper_length, length, uptaper_length
    t_in = np.tan(np.radians(downtaper_deg))
    t_out = np.tan(np.radians(uptaper_deg))
    rnd_in, rnd_out = rounding_in, rounding_out
    z1, z2 = l_in, l_in + l_mid
    z3 = z2 + l_out

    pts = [0.0, z1, z2, z3]
    pts += list(np.linspace(z1 - rnd_in / 2, z1 + rnd_in / 2, n_round)) if rnd_in > 0 else []
    pts += list(np.linspace(z2 - rnd_out / 2, z2 + rnd_out / 2, n_round)) if rnd_out > 0 else []
    if uptaper_end_deg is not None:
        pts += list(np.linspace(z2, z3, 61))
    z = np.unique(np.round(np.array(pts), 12))

    r = np.where(z < z1, r0 - (z1 - z) * t_in, r0)
    s = z - z2
    if uptaper_end_deg is None:
        r = np.where(z > z2, r0 + t_out * s, r)
    else:
        t_end = np.tan(np.radians(uptaper_end_deg))
        r = np.where(z > z2, r0 + t_out * s + (t_end - t_out) * s**2 / (2 * l_out), r)
    r = _round_corner(z, r, z1, rnd_in, t_in, 0.0)
    r = _round_corner(z, r, z2, rnd_out, 0.0, t_out)
    return CavityProfile(z, r, name=name)


def w7x_cavity(uptaper_end_deg=None, rounding_in=None, rounding_out=None, n_round=41):
    """The W7-X TH1507 TE28,8 cavity from published values (reference.W7X_140GHZ).

    Published: linear 2.5 deg downtaper over 16.5 mm, 14.5 mm cylindrical part
    of radius 20.48 mm, non-linear uptaper over 15.0 mm with an INITIAL angle
    of 3 deg, transitions rounded over 4 mm (input) and 6 mm (output).

    Not published, so modelled:
      - the uptaper shape: linear at 3 deg by default; with ``uptaper_end_deg``
        the angle changes linearly along the uptaper to that end angle;
      - the rounding: read as a parabola centred on each corner over the stated
        length (see ``_round_corner``). Q depends on this reading: about
        -100 per extra mm of rounding (tests/test_mugs1.py, docs/EARLY_CHECKS.md).
    """
    from .reference import W7X_140GHZ as W

    shape = "linear 3 deg" if uptaper_end_deg is None else f"3 -> {uptaper_end_deg} deg"
    return tapered_cavity(
        radius=W["cavity_radius_m"],
        length=W["cavity_length_m"],
        downtaper_deg=W["cavity_downtaper_deg"],
        downtaper_length=W["cavity_downtaper_length_m"],
        uptaper_deg=W["cavity_uptaper_deg"],
        uptaper_length=W["cavity_uptaper_length_m"],
        rounding_in=W["cavity_rounding_in_m"] if rounding_in is None else rounding_in,
        rounding_out=W["cavity_rounding_out_m"] if rounding_out is None else rounding_out,
        uptaper_end_deg=uptaper_end_deg,
        n_round=n_round,
        name=f"W7-X TH1507 (published; uptaper {shape})",
    )
