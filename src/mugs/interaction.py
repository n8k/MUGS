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
       paper's form (f sin θ, f cos θ); a complex f (cold-cavity profile)
       shifts each electron's phase by arg f.
F      normalised field amplitude;  Δ  normalised detuning 2(1 − nω_c/ω)/β⊥0²
μ      normalised interaction length π (β⊥0²/β∥0)(L/λ)

Transverse efficiency η⊥ = ⟨u(ζ_out)⟩ over the entry phases. It is the share
of *transverse* energy given to the wave; the electronic efficiency is
η_el = η⊥ β⊥0² / (2(1 − 1/γ₀)) (MODEL.md §3.2b, "definition trap").

Method (the paper's recipe, p. 12)
----------------------------------
Fixed-step RK4 over an ensemble of electrons evenly spaced in entry phase,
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

import numpy as np
from scipy.optimize import brentq, minimize_scalar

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
    ensemble is the last axis. Returns final (u, θ), or their histories."""
    if int(n) != n or n < 1:
        raise ValueError("harmonic n must be a positive integer")
    F, d = np.broadcast_arrays(np.asarray(F, dtype=float), np.asarray(delta, dtype=float))
    if np.any(F < 0):
        raise ValueError("F must be >= 0")
    F, d = F[..., None], d[..., None]
    theta = np.broadcast_to(
        2 * np.pi * np.arange(n_electrons) / n_electrons, F.shape[:-1] + (n_electrons,)
    ).copy()
    u = np.zeros_like(theta)
    steps = max(1, int(np.ceil(profile.length * steps_per_unit)))
    zeta = np.linspace(profile.start, profile.end, steps + 1)
    h = zeta[1] - zeta[0]
    fz = np.asarray(profile.f(zeta), dtype=complex)
    fm = np.asarray(profile.f(zeta[:-1] + h / 2), dtype=complex)
    p = n / 2 - 1

    def rhs(f, u, th):
        w = np.maximum(1.0 - u, 0.0)  # 1 − u >= 0 physically; guard round-off
        fe = f * np.exp(1j * th)
        wp = w**p if p else 1.0
        return 2 * F * w * wp * fe.imag, d - u - n * F * wp * fe.real

    us, ths = ([u], [theta]) if history else (None, None)
    for k in range(steps):
        a1, b1 = rhs(fz[k], u, theta)
        a2, b2 = rhs(fm[k], u + h / 2 * a1, theta + h / 2 * b1)
        a3, b3 = rhs(fm[k], u + h / 2 * a2, theta + h / 2 * b2)
        a4, b4 = rhs(fz[k + 1], u + h * a3, theta + h * b3)
        u = u + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        theta = theta + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        if history:
            us.append(u)
            ths.append(theta)
    if history:
        return zeta, np.array(us), np.array(ths)
    return u, theta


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
