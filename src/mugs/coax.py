"""Coaxial cavities (C1 coax, M7 R19): TE eigenvalues with an insert, cold cavity.

Transverse problem (Franck 2017 Annex B.3–B.4 [@franck2017coaxdemo], after Kern
1996). TE_{m,p} in the annulus R_I < r < R_O; H_z ∝ Z_m(k⊥ r) cos(mφ) with
Z_m = A J_m + B Y_m. The outer wall is smooth (Z'_m(k⊥R_O) = 0). The insert is
smooth or carries longitudinal corrugations, depth D, described by the surface
impedance model (SIM, Eq. B.17–B.18): averaged over one period the boundary
condition at r = R_I is

    Z'_m(x_I) + C_φ tan(k⊥ D) Z_m(x_I) = 0,     x_I = k⊥ R_I,

with C_φ = M D_φ / (2π R_I) the fraction of the circumference that is groove
(0.5 for grooves as wide as the lands). With χ = k⊥ R_O and C = R_O / R_I, and
multiplied by cos(k⊥D) so that it has no poles (Franck's Eq. B.21):

    J'_m(χ) [cos(κ) Y'_m(χ/C) + C_φ sin(κ) Y_m(χ/C)]
      − Y'_m(χ) [cos(κ) J'_m(χ/C) + C_φ sin(κ) J_m(χ/C)] = 0,   κ = χ D / R_O.

A smooth insert is D = 0.

Mode labels. With a smooth insert the p-th root is TE_{m,p}. A corrugated insert
also carries surface waves: fields bound to the insert inside the caustic
(x_I < m), where they satisfy the insert-only condition
cos(κ) Y'_m(x_I) + C_φ sin(κ) Y_m(x_I) = 0. Each adds one root, so p counts the
roots with the surface waves taken out. Checked against Franck's Table 3.1
(SIM column) and Rześnicki's App. A.1 (smooth-insert eigenvalues).

Cold cavity. The MUGS-1 solver (``cavity``) only uses k⊥(z) = χ'_{m,p} / R(z).
A coaxial cavity has k⊥(z) = χ(z) / R_O(z), with χ(z) from the local cross
section, so it is solved as a hollow cavity of equivalent radius
R_eq(z) = R_O(z) χ'_{m,p} / χ(z). Frequency, diffractive Q and axial profile are
those of the coaxial cavity; ``CoaxMode.mode.profile`` is the equivalent one.
"""

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import brentq
from scipy.special import jn, jvp, yn, yvp

from . import cavity as cv
from .constants import C
from .modes import chi_prime

SCAN_STEP = 0.02  # eigenvalue scan step in χ; closest root pair seen is 0.15 apart


def _char(chi, m, ratio, kappa_per_chi, fill):
    """Pole-free characteristic function, scaled by the size of the Y terms at x_I."""
    chi = np.asarray(chi, dtype=float)
    x = chi / ratio
    kap = chi * kappa_per_chi
    cs, sn = np.cos(kap), fill * np.sin(kap)
    yx, ypx = yn(m, x), yvp(m, x)
    a = cs * ypx + sn * yx
    b = cs * jvp(m, x) + sn * jn(m, x)
    scale = np.abs(yx) + np.abs(ypx)
    return (jvp(m, chi) * a - yvp(m, chi) * b) / scale


def _surface(chi, m, ratio, kappa_per_chi, fill):
    """Insert-only condition for a bound surface wave (scaled)."""
    chi = np.asarray(chi, dtype=float)
    x = chi / ratio
    kap = chi * kappa_per_chi
    yx, ypx = yn(m, x), yvp(m, x)
    return (np.cos(kap) * ypx + fill * np.sin(kap) * yx) / (np.abs(yx) + np.abs(ypx))


def _roots(fun, lo, hi, args, exact_above=0.0):
    """Roots of ``fun`` in [lo, hi): bracketed on the scan grid, refined by brentq
    where the bracket lies above ``exact_above`` (below it, the bracket's
    midpoint, within SCAN_STEP / 2: enough to count and label them)."""
    g = np.arange(lo, hi, SCAN_STEP)
    v = fun(g, *args)
    idx = np.nonzero(np.sign(v[:-1]) * np.sign(v[1:]) < 0)[0]
    return [brentq(fun, g[i], g[i + 1], args=args, xtol=1e-12) if g[i + 1] > exact_above
            else 0.5 * (g[i] + g[i + 1]) for i in idx]


@dataclass
class CoaxRoots:
    """Roots of one azimuthal index m for one cross section."""

    m: int
    modes: list  # χ of TE_{m,1}, TE_{m,2}, ... (surface waves removed)
    surface: list = field(default_factory=list)  # χ of the insert's surface waves


def eigenvalues(m, ratio, depth=0.0, fill=0.5, chi_max=None, r_outer=1.0, exact_above=0.0):
    """TE_{m,p} eigenvalues χ = k⊥ R_O of a coaxial cross section.

    ``ratio`` = R_O / R_I; ``depth`` the corrugation depth in the units of
    ``r_outer`` (0 for a smooth insert); ``fill`` = C_φ. Returns every root up to
    ``chi_max`` (default: past p = 3 m + 20), labelled. Roots below
    ``exact_above`` are left at their scan bracket's midpoint (labels only).
    """
    if ratio <= 1:
        raise ValueError("R_O / R_I must exceed 1")
    chi_max = chi_max or (2.5 * m + 60.0 + 3.2 * 20)
    kpc = depth / r_outer
    lo = max(0.02, 0.3 * m)
    args = (m, ratio, kpc, fill)
    allr = _roots(_char, lo, chi_max, args, exact_above)
    surf = []
    if depth > 0:
        x_hi = min(chi_max, m * ratio)  # bound only inside the caustic, x_I < m
        surf = [s for s in _roots(_surface, lo, x_hi, args) if s / ratio < m] if x_hi > lo else []
    modes = list(allr)
    for s in surf:  # the coupled root nearest a surface wave is that wave
        if modes:
            modes.pop(int(np.argmin(np.abs(np.array(modes) - s))))
    return CoaxRoots(m, modes, surf)


def eigenvalue(m, p, ratio, depth=0.0, fill=0.5, r_outer=1.0):
    """χ of TE_{m,p} in a coaxial cross section (see ``eigenvalues``)."""
    chi_max = chi_prime(m, p) * 1.25 + 10.0
    roots = eigenvalues(m, ratio, depth, fill, chi_max=chi_max, r_outer=r_outer)
    if len(roots.modes) < p:
        raise RuntimeError(f"TE{m},{p}: only {len(roots.modes)} roots below χ = {chi_max:.1f}")
    return roots.modes[p - 1]


def cutoff_frequency(chi, r_outer):
    """f_c = c χ / (2π R_O) [Hz]."""
    return C * chi / (2 * np.pi * r_outer)


def radial_function(m, chi, ratio, depth=0.0, fill=0.5, r_outer=1.0, order=None,
                    derivative=False):
    """Z(x) of TE_{m,p}, x = k⊥ r, built from the insert boundary condition:

        Z = b J_n(x) − a Y_n(x),  a = cos κ J'_m(x_I) + C_φ sin κ J_m(x_I),
                                  b = cos κ Y'_m(x_I) + C_φ sin κ Y_m(x_I),

    scaled by max(|a|, |b|); n = ``order`` (default m), Z' with ``derivative``.
    The outer-wall condition Z'(χ) = 0 holds to the eigenvalue's precision.
    Built from the outer wall instead, a thin insert would multiply the root's
    rounding error in J'_m(χ) by Y_m(x_I) ~ 1e200; from the insert,
    Z(x_I) = cos κ · 2/(π x_I) / scale exactly (Wronskian).
    """
    n = m if order is None else order
    xi = chi / ratio
    kap = chi * depth / r_outer
    cs, sn = np.cos(kap), fill * np.sin(kap)
    a = cs * jvp(m, xi) + sn * jn(m, xi)
    b = cs * yvp(m, xi) + sn * yn(m, xi)
    sc = max(abs(a), abs(b))
    a, b = a / sc, b / sc
    if derivative:
        return lambda x: b * jvp(n, x) - a * yvp(n, x)
    return lambda x: b * jn(n, x) - a * yn(n, x)


def corrugation_term(chi, ratio, depth, fill, r_outer=1.0, groove_fields=True):
    """ϖ of Franck Eq. B.19 (``groove_fields`` False: the simplified ϖ′).

    With a = C_φ χ_I (= M_I k⊥ D_φ / 2π) and t = tan(k⊥D):
    ϖ = a (a t² − t − k⊥D (1 + t²)),  ϖ′ = a t (a t − 2).
    ϖ − ϖ′ = −a (k⊥D (1 + t²) − t) is minus the electric energy stored in the
    grooves (in the units of Eq. B.29), so B.19 is ϖ′ plus the groove fields.
    """
    if depth == 0:
        return 0.0
    kd = chi * depth / r_outer
    t = np.tan(kd)
    a = fill * chi / ratio
    if groove_fields:
        return a * (a * t**2 - t - kd * (1 + t**2))
    return a * t * (a * t - 2)


def normalisation(m, chi, ratio, depth=0.0, fill=0.5, r_outer=1.0, groove_fields=True):
    """Transverse energy U⊥² of Franck Eq. B.29 in units of π c² / k⊥², for the
    radial function ``radial_function``:
    Z²(χ_O)(χ_O² − m²) − Z²(χ_I)(χ_I² − m² + ϖ). Feeds coupling factors and the
    ohmic Q; diffractive Q and frequency do not depend on it."""
    z = radial_function(m, chi, ratio, depth, fill, r_outer)
    xi = chi / ratio
    w = corrugation_term(chi, ratio, depth, fill, r_outer, groove_fields)
    return z(chi) ** 2 * (chi**2 - m**2) - z(xi) ** 2 * (xi**2 - m**2 + w)


def coupling_factor(m, chi, ratio, beam_radius, depth=0.0, fill=0.5, r_outer=1.0, s=1,
                    rotation="co"):
    """Beam-wave coupling factor of a coaxial TE mode at harmonic s:
    Z²_{m∓s}(k⊥ R_b) / U⊥² with the B.29 normalisation (B.19 included). With a
    thin insert it is ``modes.coupling_factor``. ``beam_radius`` in the units of
    ``r_outer``."""
    order = m - s if rotation == "co" else m + s
    xb = chi * np.asarray(beam_radius, dtype=float) / r_outer
    z = radial_function(m, chi, ratio, depth, fill, r_outer, order)
    return z(xb) ** 2 / normalisation(m, chi, ratio, depth, fill,
                                                                   r_outer)


def ohmic_q(m, chi, ratio, frequency, depth=0.0, fill=0.5, r_outer=1.0,
            conductivity=None, insert_conductivity=None):
    """Ohmic Q of a coaxial TE mode near cutoff, Franck Eq. B.32 [std]:
    Q = (R_O / χ_O) U⊥² / (δ_O χ_O Z²(χ_O) + δ_I χ_I Z²(χ_I)). ``r_outer`` in
    metres here. The insert's loss is that of a smooth surface; losses inside
    the grooves are not modelled (Franck B.7 leaves them to a detailed model)."""
    from .constants import MU_0

    sig_o = conductivity or cv.COPPER_CONDUCTIVITY
    sig_i = insert_conductivity or sig_o

    def skin(sig):
        return np.sqrt(2 / (2 * np.pi * frequency * MU_0 * sig))

    z = radial_function(m, chi, ratio, depth, fill, r_outer)
    xi = chi / ratio
    loss = skin(sig_o) * chi * z(chi) ** 2 + skin(sig_i) * xi * z(xi) ** 2
    return r_outer / chi * normalisation(m, chi, ratio, depth, fill, r_outer) / loss


# ---------------------------------------------------------------------------
# Cold cavity
# ---------------------------------------------------------------------------


@dataclass
class CoaxCavity:
    """Outer wall profile plus an insert profile, optionally corrugated.

    ``insert`` gives R_I(z) (a ``CavityProfile``; see ``insert_profile``),
    ``corrugation_depth`` [m] and ``fill`` (C_φ) describe its grooves (SIM).
    A smooth insert has depth 0.
    """

    outer: cv.CavityProfile
    insert: cv.CavityProfile
    corrugation_depth: float = 0.0
    fill: float = 0.5
    name: str = "coaxial cavity"

    def r_insert(self, z):
        return self.insert.radius(z)

    def chi(self, m, p, z):
        """Local eigenvalue χ(z) of TE_{m,p}, tracked along z from the midsection."""
        z = np.asarray(z, dtype=float)
        ro = self.outer.radius(z)
        ratio = ro / self.r_insert(z)
        kpc = self.corrugation_depth / ro
        i0 = int(np.argmin(np.abs(z - self.midsection()[0])))  # start in the midsection
        out = np.empty_like(z)
        out[i0] = eigenvalue(m, p, ratio[i0], self.corrugation_depth, self.fill, ro[i0])
        for rng in (range(i0 + 1, z.size), range(i0 - 1, -1, -1)):
            prev = out[i0]
            for i in rng:
                args = (m, ratio[i], kpc[i], self.fill)
                h = 0.02
                while h < 1.0:
                    a, b = prev - h, prev + h
                    if _char(a, *args) * _char(b, *args) < 0:
                        break
                    h *= 2
                else:
                    raise RuntimeError(f"lost TE{m},{p} at z = {z[i] * 1e3:.2f} mm")
                prev = out[i] = brentq(_char, a, b, args=args, xtol=1e-12)
        return out

    def section(self, m, p, z):
        """(χ, R_O/R_I, R_O) of TE_{m,p} in the cross section at z [m]."""
        ro = float(self.outer.radius(z))
        ratio = ro / float(self.r_insert(z))
        return eigenvalue(m, p, ratio, self.corrugation_depth, self.fill, ro), ratio, ro

    def midsection(self):
        """(z_mid, length) of the outer wall's cylinder (longest constant-radius run)."""
        return _cylinder(self.outer)


@dataclass
class CoaxMode:
    """A cold coaxial-cavity eigenmode."""

    m: int
    p: int
    mode: cv.CavityMode  # solved on the equivalent hollow profile
    z: np.ndarray = field(repr=False)
    chi: np.ndarray = field(repr=False)  # local eigenvalue along z
    chi_mid: float = 0.0

    @property
    def frequency(self):
        return self.mode.frequency

    @property
    def q_diffractive(self):
        return self.mode.q_diffractive


def insert_profile(z0, z1, radius, z_taper=None, taper_deg=0.0, rounding=0.0, z_ref=None, n=41):
    """Insert from z0 to z1 [m], straight up to ``z_taper`` and then narrowing
    towards the collector at ``taper_deg`` (``z_taper`` None: straight). It has
    ``radius`` at ``z_ref`` (default z0). The corner is rounded by a parabola
    over ``rounding`` [m], as the outer wall's.
    """
    zt = z1 if z_taper is None else z_taper
    t = np.tan(np.radians(taper_deg))
    zr = z0 if z_ref is None else z_ref
    r0 = radius + t * max(0.0, zr - zt)          # radius of the straight part
    pts = [z0, zt, z1] + (list(np.linspace(zt - rounding / 2, zt + rounding / 2, n)) if rounding > 0 else [])
    z = np.unique(np.round(np.clip(pts, z0, z1), 12))
    r = np.where(z > zt, r0 - (z - zt) * t, r0)
    if rounding > 0:
        r = cv._round_corner(z, r, zt, rounding, 0.0, -t)
    return cv.CavityProfile(z, r, name="insert")


def equivalent_profile(cav, m, p, n_points=600):
    """Hollow profile with the coaxial k⊥(z): R_eq = R_O χ'_{m,p} / χ(z)."""
    z = np.unique(np.concatenate([cav.outer.z, np.linspace(cav.outer.z[0], cav.outer.z[-1], n_points)]))
    chi = cav.chi(m, p, z)
    r_eq = cav.outer.radius(z) * chi_prime(m, p) / chi
    return cv.CavityProfile(z, r_eq, name=f"{cav.name} (equivalent, TE{m},{p})"), z, chi


def solve_mode(cav, m, p, z_mid=None, **scan):
    """The fundamental (q = 1) mode of TE_{m,p} in a coaxial cavity.

    The search window runs from just below the local cutoff at the midsection
    ``z_mid`` (default: middle of the outer wall's cylinder) to past the q = 2
    mode estimated from the cylinder's length; the highest-Q mode found is
    returned, as ``cavity.solve_mode`` does.
    """
    prof, z, chi = equivalent_profile(cav, m, p)
    zc, length = cav.midsection()
    zm = zc if z_mid is None else z_mid
    chi_mid = float(np.interp(zm, z, chi))
    f_c = cutoff_frequency(chi_mid, float(cav.outer.radius(zm)))
    f_hi = np.sqrt(f_c**2 + (2 * C / (2 * length)) ** 2)
    modes = cv.find_modes(prof, m, p, 0.998 * f_c, 1.002 * f_hi, **scan)
    if not modes:
        raise RuntimeError(f"TE{m},{p}: no eigenmode found near cutoff")
    best = max(modes, key=lambda md: md.q_diffractive)
    best.coax = cav
    return CoaxMode(m, p, best, z, chi, chi_mid)


def _solve_one(args):
    cav, m, p = args
    return solve_mode(cav, m, p)


def solve_modes(cav, modes, jobs=1):
    """``solve_mode`` for each (m, p) in ``modes``, in that order; ``jobs`` > 1
    uses that many processes (spawn: call from under ``if __name__ ==
    "__main__"`` in a script)."""
    args = [(cav, m, p) for m, p in modes]
    if jobs <= 1:
        return [_solve_one(a) for a in args]
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(jobs, mp_context=mp.get_context("spawn")) as ex:
        return list(ex.map(_solve_one, args))


def _cylinder(profile):
    """Middle and length of the longest run of profile points at constant radius."""
    z, r = profile.z, profile.r
    best, start = (0.0, 0, 0), 0
    for k in range(1, z.size + 1):
        if k == z.size or not np.isclose(r[k], r[start], rtol=0, atol=1e-9):
            if z[k - 1] - z[start] > best[0]:
                best = (z[k - 1] - z[start], start, k - 1)
            start = k
    length, i, j = best
    if length == 0:
        return float(z[np.argmin(r)]), float(profile.length / 3)
    return float((z[i] + z[j]) / 2), float(length)
