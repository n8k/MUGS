"""Fixed-field beam-wave interaction (MUGS-2, MODEL.md §3.2b, level C2).

Physics
-------
Danly and Temkin's weakly relativistic slow-variable ("generalised pendulum")
equations for cyclotron harmonic n [@danly1986generalized, Eqs. 13-14]:

    du/dζ = 2 F (1 − u)^(n/2) Im(f(ζ) e^{iθ})
    dθ/dζ = Δ − u − n F (1 − u)^(n/2 − 1) Re(f(ζ) e^{iθ})

u      normalised loss of transverse energy (0 at entry)
θ      slow phase of the electron relative to the wave
ζ      normalised axial coordinate (π β⊥0²/β∥0 per wavelength, as μ)
f(ζ)   axial field profile, peak |f| = 1. For a real f this is exactly the
       paper's form (f sin θ, f cos θ); a complex f (cold-cavity profile,
       e^{−iωt} convention) shifts each electron's phase by arg f, so a
       travelling part e^{iκζ} acts as the Doppler shift Δ → Δ − κ.
F      normalised field amplitude;  Δ  normalised detuning 2(1 − nω_c/ω)/β⊥0²
μ      normalised interaction length π (β⊥0²/β∥0)(L/λ)

Transverse efficiency η⊥ = ⟨u(ζ_out)⟩ over the entry phases. It is the share
of *transverse* energy given to the wave; the electronic efficiency is
η_el = η⊥ β⊥0² / (2(1 − 1/γ₀)) (MODEL.md §3.2b, "definition trap").

Method (the paper's recipe, p. 12)
----------------------------------
Fixed-step RK4 (in the equivalent complex-momentum form, see ``_integrate``)
over an ensemble of electrons evenly spaced in entry phase,
vectorised over electrons, F and detunings. Gaussian profile
f = exp(−(2ζ/μ)²) integrated between its e⁻³ points, ζ = ±√3 μ/2.

Ensemble size: the paper used 32 electrons. Near peak efficiency some
electrons give up almost all their transverse energy (u → 1) and their phase
jumps, so each electron's u_out is discontinuous in Δ and the average
converges only as 1/N. With 32 electrons η⊥(Δ) is jagged (pointwise error up
to 0.03 at n = 2); MUGS uses 128 by default: pointwise ≤ 0.006, peak value
to ~1e-5 (tested against 1024). The step (20 per unit ζ) is converged.
A maximum over a jagged curve is biased upward, which may be why the
paper's n = 2 peak (0.72) sits above the converged 0.716.

Start current: in the small-signal limit η⊥ ≈ g(Δ, μ) F², and the energy
balance F² = η⊥ I (Eq. 16) then needs I ≥ 1/g, so the start current is
I_ST = 1/g. ``start_current`` gives the paper's closed form for an untruncated
Gaussian (Eq. 17); ``start_current_numeric`` gets 1/g from the equations
above for any profile. The two agree to ~1e-4 when the Gaussian is
integrated far enough into its tails (tested).

Assumptions (Danly and Temkin, p. 6; MODEL.md §3.2b): fixed axial field
profile, cold beam (no spreads, no space charge), single mode, RF magnetic
field and asynchronous terms neglected, weakly relativistic: n β⊥0²/2 ≪ 1.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import factorial

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from .constants import C, E_CHARGE, M_E, MC2_EV
from .modes import coupling_factor

SQRT3_2 = np.sqrt(3) / 2


# --------------------------------------------------------------------------- #
# Field profiles
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Profile:
    """An axial field profile f(ζ) (peak |f| = 1) over [start, end] in ζ."""

    f: object  # callable ζ -> f, real or complex, vectorised
    start: float
    end: float
    name: str = ""

    @property
    def length(self) -> float:
        return self.end - self.start


def gaussian(mu: float, half_width: float = SQRT3_2) -> Profile:
    """Danly and Temkin's profile f = exp(−(2ζ/μ)²) (Eq. 15) on ζ = ±half_width·μ.

    The default window ends at the e⁻³ points, as in the paper's figures. Their
    closed-form start current (Eq. 17) is for the untruncated profile: use
    half_width ≳ 1.5 to compare with it.
    """
    return Profile(
        f=lambda z: np.exp(-((2 * z / mu) ** 2)),
        start=-half_width * mu,
        end=half_width * mu,
        name=f"gaussian(mu={mu:g})",
    )


def tabulated(zeta, f, name: str = "tabulated") -> Profile:
    """A profile given at points (ζ, f), complex allowed, linearly interpolated.

    f is scaled to peak |f| = 1 here, so F keeps its meaning as the peak field.
    """
    zeta = np.asarray(zeta, dtype=float)
    f = np.asarray(f, dtype=complex)
    f = f / np.abs(f).max()
    re, im = f.real.copy(), f.imag.copy()

    def interp(z):
        return np.interp(z, zeta, re) + 1j * np.interp(z, zeta, im)

    return Profile(f=interp, start=float(zeta[0]), end=float(zeta[-1]), name=name)


# --------------------------------------------------------------------------- #
# Electron ensemble
# --------------------------------------------------------------------------- #
def _integrate(F, delta, n, profile, n_electrons, steps_per_unit, history=False):
    """RK4 through the profile. F and delta broadcast together (shape S); the
    ensemble is the last axis. Returns final (u, θ), or their histories.

    Integrated in the complex transverse momentum a = √(1 − u) e^{iθ/n}, in
    which Eqs. 13-14 become

        da/dζ = i a (Δ − 1 + |a|²)/n − i F f (a*)^(n−1)

    (substitute and separate |a| and arg a to get them back). f enters as
    given, in the e^{−iωt} convention of ``cavity`` (a forward wave is
    f ∝ e^{+iκζ}): such a wave Doppler-shifts the resonance to Δ − κ, as the
    full-orbit push shows (``fullorbit``; tested). Conjugating f would shift it
    the wrong way, to Δ + κ (the M4 code did, until 2026-12-22). The (u, θ) form
    has a (1 − u)^(−1/2) singularity at n = 1 when an electron gives up all its
    transverse energy; this form has none. Entry phases θ evenly spaced over
    2π are arg a evenly spaced over 2π/n.
    """
    if int(n) != n or n < 1:
        raise ValueError("harmonic n must be a positive integer")
    n = int(n)
    F, d = np.broadcast_arrays(np.asarray(F, dtype=float), np.asarray(delta, dtype=float))
    if np.any(F < 0):
        raise ValueError("F must be >= 0")
    F, d = F[..., None], d[..., None]
    theta0 = 2 * np.pi * np.arange(n_electrons) / n_electrons
    a = np.broadcast_to(np.exp(1j * theta0 / n), F.shape[:-1] + (n_electrons,)).astype(complex)
    steps = max(1, int(np.ceil(profile.length * steps_per_unit)))
    zeta = np.linspace(profile.start, profile.end, steps + 1)
    h = zeta[1] - zeta[0]
    fz = np.asarray(profile.f(zeta), dtype=complex)
    fm = np.asarray(profile.f(zeta[:-1] + h / 2), dtype=complex)
    iF = 1j * F
    ik = 1j * (d - 1.0) / n

    def rhs(fc, a):
        drive = iF * fc if n == 1 else iF * fc * np.conj(a) ** (n - 1)
        return a * (ik + (1j / n) * (a.real**2 + a.imag**2)) - drive

    hist = [a] if history else None
    for k in range(steps):
        k1 = rhs(fz[k], a)
        k2 = rhs(fm[k], a + h / 2 * k1)
        k3 = rhs(fm[k], a + h / 2 * k2)
        k4 = rhs(fz[k + 1], a + h * k3)
        a = a + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if history:
            hist.append(a)

    def to_u_theta(a):
        return 1.0 - (a.real**2 + a.imag**2), n * np.angle(a)

    if history:
        u, th = to_u_theta(np.array(hist))
        return zeta, u, th
    return to_u_theta(a)


def track(F, delta, n, profile, n_electrons=128, steps_per_unit=20.0):
    """Ensemble history: (ζ, u, θ), u and θ of shape (len(ζ),) + S + (n_electrons,)."""
    return _integrate(F, delta, n, profile, n_electrons, steps_per_unit, history=True)


def efficiency(F, delta, n, profile, n_electrons=128, steps_per_unit=20.0):
    """Transverse efficiency η⊥ = ⟨u(ζ_out)⟩. F and delta may be arrays
    (broadcast together); a float if both are scalars."""
    u, _ = _integrate(F, delta, n, profile, n_electrons, steps_per_unit)
    eta = u.mean(axis=-1)
    return float(eta) if eta.ndim == 0 else eta


@dataclass(frozen=True)
class Optimum:
    value: float  # the optimised quantity (η⊥ peak, or I_MIN)
    delta: float  # detuning where it occurs


def optimise_detuning(F, n, profile, delta_range=(-1.0, 3.0), n_grid=161, **kw) -> Optimum:
    """η⊥ maximised over Δ: a grid scan, then a bounded refinement around the best point."""
    grid = np.linspace(*delta_range, n_grid)
    eta = efficiency(F, grid, n, profile, **kw)
    i = int(np.argmax(eta))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, n_grid - 1)]
    res = minimize_scalar(
        lambda dl: -efficiency(F, dl, n, profile, **kw),
        bounds=(lo, hi),
        method="bounded",
        options=dict(xatol=1e-6),
    )
    if -res.fun >= eta[i]:
        return Optimum(float(-res.fun), float(res.x))
    return Optimum(float(eta[i]), float(grid[i]))


# --------------------------------------------------------------------------- #
# Start current and the energy-balance closure
# --------------------------------------------------------------------------- #
def start_current(delta, mu, n):
    """Normalised start current, untruncated Gaussian profile (Eq. 17).

    I_ST = (4/(π μ²)) e^{2x²} / (μx − n), x = μΔ/4. The beam can only start
    the mode where μx > n (gain); elsewhere the result is inf.
    """
    x = np.asarray(delta, dtype=float) * mu / 4
    den = mu * x - n
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        ist = 4 / (np.pi * mu**2) * np.exp(2 * x**2) / den
    return np.where(den > 0, ist, np.inf)


def min_start_current(mu, n) -> Optimum:
    """I_MIN and Δ_MIN (Eq. 18): the minimum of Eq. 17 over Δ.

    d/dx ln[e^{2x²}/(μx − n)] = 0 gives 4x(μx − n) = μ, so
    x = (n + √(n² + μ²)) / (2μ), Δ_MIN = 4x/μ (x → 1/2 as n/μ → 0).
    """
    x = (n + np.sqrt(n**2 + mu**2)) / (2 * mu)
    delta = 4 * x / mu
    return Optimum(float(start_current(delta, mu, n)), float(delta))


def universal_start_ratio(r):
    """I_ST/I_MIN against r = Δ/Δ_MIN in the limit n/μ → 0, from Eq. 17.

    With n/μ → 0, I_ST ∝ e^{2x²}/x, minimal at x = 1/2, so
    I_ST/I_MIN = e^{(r² − 1)/2} / r for every harmonic and length (the
    universal curve of Danly and Temkin's Eq. 20 / Fig. 12).
    """
    r = np.asarray(r, dtype=float)
    with np.errstate(divide="ignore"):
        return np.where(r > 0, np.exp((r**2 - 1) / 2) / r, np.inf)


def small_signal_gain(delta, n, profile, F=1e-4, **kw):
    """g = η⊥/F² in the small-signal limit (array over delta)."""
    return np.asarray(efficiency(F, delta, n, profile, **kw)) / F**2


def start_current_numeric(delta, n, profile, **kw):
    """Normalised start current 1/g for any profile (inf where there is no gain)."""
    g = small_signal_gain(delta, n, profile, **kw)
    with np.errstate(divide="ignore"):
        return np.where(g > 0, 1 / g, np.inf)


def operating_amplitude(current, delta, n, profile, n_scan=120, **kw):
    """Steady-state field amplitude F for a normalised current I (F² = η⊥(F) I, Eq. 16).

    Since η⊥ ≤ 1 the balance is negative for F > √I, so the scan starts there,
    goes down in F and returns the first root where the balance
    η⊥ I − F² turns from negative to positive: the high-field, stable branch.
    0.0 if there is none (the beam cannot sustain the mode at this Δ). Under
    hard excitation (I below the start current at this Δ) the root exists but
    is only reached if the oscillation is started another way.
    """
    if current <= 0:
        return 0.0
    F_max = 1.01 * np.sqrt(current)
    Fs = np.linspace(F_max, F_max / n_scan, n_scan)
    bal = efficiency(Fs, delta, n, profile, **kw) * current - Fs**2
    for k in range(n_scan - 1):
        if bal[k] < 0 < bal[k + 1]:
            return float(
                brentq(
                    lambda F: efficiency(F, delta, n, profile, **kw) * current - F**2,
                    Fs[k + 1],
                    Fs[k],
                    xtol=1e-10,
                )
            )
    return 0.0


def closure_roots(current, deltas, n, profile, n_F=16, n_refine=30, screen_electrons=None,
                  **kw):
    """Steady-state F for each detuning at once (0 where there is none).

    The vectorised form of ``operating_amplitude``: a coarse scan in F from √I
    down brackets the largest root of F² = η⊥(F, Δ) I (the high-field branch),
    then Illinois (modified regula falsi) steps, run for all Δ together, refine
    it. The bracket always shrinks, so a jagged η⊥(F) cannot throw it off; for
    a smooth one it converges superlinearly (5 steps give ~1e-6 in F).
    ``current`` may be a scalar or broadcast with ``deltas``.

    ``screen_electrons``: first run the scan with this many electrons and keep
    only detunings where η⊥ I/F² comes within 30 % of 1 somewhere (and their
    neighbours); the full scan then runs on those. Over a wide B range most
    detunings have no steady state, so this saves most of the scan, which is
    the bulk of the cost. Same roots as without it (tested).
    """
    deltas = np.atleast_1d(np.asarray(deltas, dtype=float))
    current = np.broadcast_to(np.asarray(current, dtype=float), deltas.shape)
    out = np.zeros(deltas.shape)
    pos_i = current > 0
    if not pos_i.any():
        return out
    cur, dl = current[pos_i], deltas[pos_i]
    idx = np.nonzero(pos_i)[0]
    if screen_electrons:
        f_max = 1.01 * np.sqrt(cur)
        Fs = np.linspace(f_max, f_max / n_F, n_F)
        kw_s = {**kw, "n_electrons": screen_electrons}
        ratio = efficiency(Fs, dl[None, :], n, profile, **kw_s) * cur / Fs**2
        keep = (ratio > 0.7).any(axis=0)
        keep = keep | np.r_[keep[1:], False] | np.r_[False, keep[:-1]]
        if not keep.any():
            return out
        cur, dl, idx = cur[keep], dl[keep], idx[keep]
    f_max = 1.01 * np.sqrt(cur)
    Fs = np.linspace(f_max, f_max / n_F, n_F)                  # (n_F, k)
    bal = efficiency(Fs, dl[None, :], n, profile, **kw) * cur - Fs**2
    cross = (bal[:-1] < 0) & (bal[1:] > 0)
    ok = cross.any(axis=0)
    if not ok.any():
        return out
    k = np.argmax(cross, axis=0)[ok]                           # first crossing from the top
    cols = np.nonzero(ok)[0]
    hi, g_hi = Fs[k, cols], bal[k, cols]                       # balance < 0
    lo, g_lo = Fs[k + 1, cols], bal[k + 1, cols]               # balance > 0
    d_, c_ = dl[ok], cur[ok]
    side = np.zeros(lo.shape)                                  # last side kept (Illinois)
    for _ in range(n_refine):
        x = lo - g_lo * (hi - lo) / (g_hi - g_lo)
        x = np.where(np.isfinite(x) & (x > lo) & (x < hi), x, (lo + hi) / 2)
        g = efficiency(x, d_, n, profile, **kw) * c_ - x**2
        pos = g > 0
        lo, g_lo = np.where(pos, x, lo), np.where(pos, g, g_lo)
        hi, g_hi = np.where(pos, hi, x), np.where(pos, g_hi, g)
        # Illinois: halve the stale end's value when the same end moves twice
        g_hi = np.where(pos & (side > 0), g_hi / 2, g_hi)
        g_lo = np.where(~pos & (side < 0), g_lo / 2, g_lo)
        side = np.where(pos, 1.0, -1.0)
    x = lo - g_lo * (hi - lo) / (g_hi - g_lo)
    out[idx[ok]] = np.where((x >= lo) & (x <= hi), x, (lo + hi) / 2)
    return out


@dataclass(frozen=True)
class ClosureOptimum:
    eta: float  # η⊥ at the best detuning, with F from the energy balance
    delta: float
    F: float


def optimise_closure(current, n, profile, delta_range=(-0.5, 1.5), n_delta=41, n_F=16, **kw):
    """Best η⊥ over Δ for a normalised current I, F from F² = η⊥(F, Δ) I.

    One point of Danly and Temkin's I–μ maps (efficiency with Δ optimised at
    given current, Figs. 6-11). At a steady state η⊥ = F²/I, so each Δ needs
    only its root: a coarse scan in F from √I down brackets the largest root
    (the high-field branch, as in ``operating_amplitude``), a bisection that
    runs all Δ at once refines it, and the best Δ is then refined alone.
    Returns ClosureOptimum(0, nan, 0) if no Δ in range sustains a field.
    """
    deltas = np.linspace(*delta_range, n_delta)
    roots = closure_roots(current, deltas, n, profile, n_F=n_F, **kw)
    ok = roots > 0
    if not ok.any():
        return ClosureOptimum(0.0, float("nan"), 0.0)
    roots, d = roots[ok], deltas[ok]
    j = int(np.argmax(roots))
    step = deltas[1] - deltas[0]

    def neg_eta(dl):
        return -(operating_amplitude(current, dl, n, profile, n_scan=n_F, **kw) ** 2) / current

    res = minimize_scalar(
        neg_eta, bounds=(d[j] - step, d[j] + step), method="bounded", options=dict(xatol=1e-5)
    )
    if -res.fun > roots[j] ** 2 / current:
        F = operating_amplitude(current, res.x, n, profile, n_scan=n_F, **kw)
        return ClosureOptimum(F**2 / current, float(res.x), F)
    return ClosureOptimum(float(roots[j] ** 2 / current), float(d[j]), float(roots[j]))


# --------------------------------------------------------------------------- #
# Physical units: a beam in a cold-cavity mode
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Beam:
    """The electron beam inside the cavity.

    voltage_v is the electrons' kinetic energy there [eV], i.e. the
    accelerating voltage minus the space-charge depression (MODEL.md §2.2c).
    """

    voltage_v: float
    alpha: float  # pitch factor v⊥/v∥ in the cavity
    radius_m: float  # guiding-centre radius
    current_a: float

    @property
    def gamma(self) -> float:
        return 1.0 + self.voltage_v / MC2_EV

    @property
    def beta(self) -> float:
        return float(np.sqrt(1.0 - 1.0 / self.gamma**2))

    @property
    def beta_perp(self) -> float:
        return self.beta * self.alpha / float(np.sqrt(1 + self.alpha**2))

    @property
    def beta_par(self) -> float:
        return self.beta / float(np.sqrt(1 + self.alpha**2))

    def electronic_efficiency(self, eta_perp):
        """η_el = η⊥ β⊥0² / (2(1 − 1/γ₀)) (Danly and Temkin p. 9; MODEL.md §3.2b)."""
        return np.asarray(eta_perp) * self.beta_perp**2 / (2 * (1 - 1 / self.gamma))


def normalised_current(current_a, q_total, gamma, beta_perp, wavelength, length, n, coupling):
    """Danly and Temkin's normalised current I (Eq. 16), Gaussian profile of length L.

    I = 0.238e-3 (Q I_b/γ₀) β⊥0^(2(n−3)) (λ/L) (nⁿ/(2ⁿ n!))² C, with C the
    coupling factor J²_{m∓n}(k⊥Rₑ)/((χ'² − m²) J²_m(χ')) (``modes.coupling_factor``).
    For another profile pass L = ``effective_length`` (same ∫|f|²dz).

    Q: the energy balance needs the total Q (beam power = diffractive + ohmic
    loss). Note: the paper's worked example (p. 18) gives I = 6.35e-3, which
    this reproduces with the diffractive Q_D = 4800, not Q_T = 3680 (tested).
    """
    return (
        0.238e-3
        * q_total
        * current_a
        / gamma
        * beta_perp ** (2 * (n - 3))
        * (wavelength / length)
        * (n**n / (2**n * factorial(n))) ** 2
        * coupling
    )


def effective_length(z, f):
    """Length L of the Gaussian exp(−(2z/L)²) with the same ∫|f|²dz (peak |f| = 1).

    The stored energy, and so the normalised current, depends on the profile
    only through ∫|f|²dz; for the Gaussian it is L √(π/8).
    """
    f = np.abs(np.asarray(f))
    f = f / f.max()
    return float(np.trapezoid(f**2, z) / np.sqrt(np.pi / 8))


@dataclass(frozen=True)
class Coupled:
    """A cold-cavity mode seen by a beam, in Danly and Temkin's units."""

    m: int
    p: int
    n: int  # cyclotron harmonic
    rotation: str  # "co" or "counter"
    beam: Beam
    frequency_hz: float
    q_diffractive: float
    q_ohmic: float
    radius_m: float  # wall radius at the field peak
    coupling: float  # modes.coupling_factor at the beam radius
    length_eff_m: float
    profile: Profile  # f(ζ), ζ = π (β⊥0²/β∥0) z/λ from the start of the field

    @property
    def q_total(self) -> float:
        return 1.0 / (1.0 / self.q_diffractive + 1.0 / self.q_ohmic)

    @property
    def wavelength_m(self) -> float:
        return C / self.frequency_hz

    @property
    def mu_eff(self) -> float:
        """μ of the Gaussian with the same ∫|f|²dz."""
        b = self.beam
        return float(np.pi * b.beta_perp**2 / b.beta_par * self.length_eff_m / self.wavelength_m)

    @property
    def current_per_amp(self) -> float:
        b = self.beam
        return normalised_current(
            1.0,
            self.q_total,
            b.gamma,
            b.beta_perp,
            self.wavelength_m,
            self.length_eff_m,
            self.n,
            self.coupling,
        )

    @property
    def current(self) -> float:
        """Normalised current of this beam."""
        return self.current_per_amp * self.beam.current_a

    def delta(self, b_t):
        """Detuning Δ = 2(1 − n ω_c/ω)/β⊥0² for a uniform cavity field B [T]."""
        b = self.beam
        ratio = self.n * E_CHARGE * np.asarray(b_t, dtype=float) / (b.gamma * M_E)
        return 2 * (1 - ratio / (2 * np.pi * self.frequency_hz)) / b.beta_perp**2

    def b_field(self, delta):
        """Inverse of ``delta``: the field [T] for a detuning."""
        b = self.beam
        ratio = 1 - np.asarray(delta, dtype=float) * b.beta_perp**2 / 2
        return ratio * 2 * np.pi * self.frequency_hz * b.gamma * M_E / (self.n * E_CHARGE)


def couple(beam, mode, n=1, rotation="co", conductivity=None) -> Coupled:
    """Put a beam into a solved cold-cavity mode (``cavity.CavityMode``).

    The field profile is the mode's own f(z), complex, from the start of the
    profile; the coupling uses the wall radius where |f| peaks. q_ohmic from
    ``cavity.ohmic_q`` (ideal copper unless a conductivity is given).
    """
    from .cavity import COPPER_CONDUCTIVITY, ohmic_q

    f = np.asarray(mode.f, dtype=complex)
    z = np.asarray(mode.z, dtype=float)
    z_peak = z[np.argmax(np.abs(f))]
    radius = float(np.interp(z_peak, mode.profile.z, mode.profile.r))
    lam = C / mode.frequency
    zeta = np.pi * beam.beta_perp**2 / beam.beta_par * (z - z[0]) / lam
    cond = conductivity or COPPER_CONDUCTIVITY
    cav = getattr(mode, "coax", None)
    if cav is None:
        q_ohm = float(ohmic_q(mode.m, mode.p, radius, mode.frequency, cond))
        coupling = float(coupling_factor(mode.m, mode.p, radius, beam.radius_m, s=n,
                                         rotation=rotation))
    else:   # coaxial: the real cross section where |f| peaks (coax.py)
        from . import coax

        chi, ratio, radius = cav.section(mode.m, mode.p, z_peak)
        d, fl = cav.corrugation_depth, cav.fill
        q_ohm = float(coax.ohmic_q(mode.m, chi, ratio, mode.frequency, d, fl, radius, cond))
        coupling = float(coax.coupling_factor(mode.m, chi, ratio, beam.radius_m, d, fl, radius,
                                              s=n, rotation=rotation))
    return Coupled(
        m=mode.m,
        p=mode.p,
        n=int(n),
        rotation=rotation,
        beam=beam,
        frequency_hz=float(mode.frequency),
        q_diffractive=float(mode.q_diffractive),
        q_ohmic=q_ohm,
        radius_m=radius,
        coupling=coupling,
        length_eff_m=effective_length(z, f),
        profile=tabulated(zeta, f, name=f"TE{mode.m},{mode.p} ({rotation})"),
    )


@dataclass(frozen=True)
class OperatingPoint:
    b_t: float
    delta: float
    F: float  # 0 if the beam cannot sustain the mode here
    eta_perp: float
    eta_el: float
    power_w: float  # RF power generated in the cavity (before ohmic loss)


def operating_point(cp: Coupled, b_t, n_scan=120, **kw) -> OperatingPoint:
    """Steady state of the fixed-field model at field B: F² = η⊥(F) I (Eq. 16)."""
    d = float(cp.delta(b_t))
    F = operating_amplitude(cp.current, d, cp.n, cp.profile, n_scan=n_scan, **kw)
    eta = efficiency(F, d, cp.n, cp.profile, **kw) if F > 0 else 0.0
    el = float(cp.beam.electronic_efficiency(eta))
    return OperatingPoint(float(b_t), d, F, eta, el, el * cp.beam.voltage_v * cp.beam.current_a)


@dataclass(frozen=True)
class OperatingCurve:
    """Steady states of the fixed-field model over a range of B (arrays)."""

    b_t: np.ndarray
    delta: np.ndarray
    F: np.ndarray  # 0 where the beam cannot sustain the mode
    eta_perp: np.ndarray
    eta_el: np.ndarray
    power_w: np.ndarray


def operating_curve(cp: Coupled, b_t, n_F=24, **kw) -> OperatingCurve:
    """``operating_point`` for many fields at once (``closure_roots``)."""
    b_t = np.atleast_1d(np.asarray(b_t, dtype=float))
    d = cp.delta(b_t)
    F = closure_roots(cp.current, d, cp.n, cp.profile, n_F=n_F, **kw)
    eta = F**2 / cp.current  # at a steady state η⊥ = F²/I
    el = cp.beam.electronic_efficiency(eta)
    return OperatingCurve(b_t, d, F, eta, el, el * cp.beam.voltage_v * cp.beam.current_a)


def start_current_amps(cp: Coupled, b_t, n_electrons=8, **kw):
    """Start current [A] against B [T] (inf where the beam gives no gain).

    The small-signal limit is exact once the phase average resolves the
    response's low harmonics, so 8 electrons suffice (tested against 128).
    """
    ist = start_current_numeric(cp.delta(b_t), cp.n, cp.profile, n_electrons=n_electrons, **kw)
    return ist / cp.current_per_amp
