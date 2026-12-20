"""Full-orbit check of the slow-variable equations (MUGS-2, test harness).

Why this exists
---------------
`interaction` integrates Danly and Temkin's slow-variable equations: two
numbers per electron (u, θ), averaged over the fast gyration, weakly
relativistic, RF magnetic field neglected. This module pushes the same
electrons with the relativistic Boris scheme in Cartesian coordinates, through
a prescribed RF field, resolving every gyration and every RF period, and
measures the same transverse efficiency η⊥. Agreement says the slow-variable
equations (and their F, Δ, μ normalisation) are right; the size of the
disagreement says how good the weakly relativistic approximation is.

The idea and the setup (a probe beam of 63 electrons around one guiding
centre, in a fixed field) come from ROCK's unit tests [@wu2025rock, Fig. 1].

Field
-----
Uniform static field B₀ ẑ, guiding centre on the z axis. The RF field is a TE
field whose membrane function is centred on the guiding centre,

    ψ = J_n(k⊥ρ) e^{inφ},   E = Re[ A g(z) ẑ × ∇⊥ψ e^{−iωt} ],

with k⊥ = ω/c (cutoff, as in the slow-variable model). This is the one term
of Graf's addition theorem that is synchronous with harmonic n: a cavity
mode TE_mp seen from a guiding centre at R_e is this field times
J_{m∓n}(k⊥R_e), plus non-synchronous terms the slow-variable model drops.
The RF magnetic field follows from Faraday's law, B = ∇×E/(iω) (optional:
the slow-variable model neglects it). g(z) is the model's f(ζ) mapped through
ζ = π (β⊥0²/β∥0) z/λ and cut off outside the profile window, as there.

Normalisation: A is set so that the initial energy exchange matches the
model's du/dζ = 2F Im(f e^{iθ}) exactly, with
u = 2(γ₀ − γ)/(γ₀ β⊥0²) and dζ/dt = β⊥0² ω/2:

    F = 2 e |A| k⊥ J_n'(k⊥ r_L) / (γ₀ m c ω β⊥0³)

For small k⊥ r_L this is Danly and Temkin's
F = (E₀/cB₀) β⊥0^(n−4) n^(n−1)/(2^(n−1) n!) with E₀ = |A| k⊥.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.special import jv, jvp

from .constants import C, E_CHARGE, M_E
from .orbit import QM


@dataclass(frozen=True)
class ProbeSetup:
    """Physical parameters of one full-orbit run."""

    n: int
    beta_perp: float
    beta_par: float
    omega: float        # RF angular frequency [rad/s]
    b0: float           # static field [T]
    amplitude: float    # |A| [V]  (E = A ẑ×∇ψ, so E ~ A k⊥)
    gamma0: float
    r_larmor: float     # [m]
    z_start: float      # profile window in z [m]
    z_end: float
    zeta_per_m: float   # dζ/dz

    @property
    def k_perp(self) -> float:
        return self.omega / C


def setup(F, delta, n, profile, beta_perp, beta_par, frequency_hz=140e9) -> ProbeSetup:
    """Physical field and beam for the normalised (F, Δ, n, profile)."""
    if beta_perp <= 0 or beta_par <= 0 or beta_perp**2 + beta_par**2 >= 1:
        raise ValueError("need beta_perp, beta_par > 0 and beta < 1")
    n = int(n)
    omega = 2 * np.pi * frequency_hz
    gamma0 = 1.0 / np.sqrt(1.0 - beta_perp**2 - beta_par**2)
    # Δ = 2(1 − nω_c/ω)/β⊥0², ω_c = eB₀/(γ₀m)
    omega_c = omega * (1.0 - delta * beta_perp**2 / 2) / n
    b0 = gamma0 * M_E * omega_c / E_CHARGE
    r_l = beta_perp * C / omega_c
    k = omega / C
    amp = F * gamma0 * M_E * C * omega * beta_perp**3 / (2 * E_CHARGE * k * jvp(n, k * r_l))
    lam = 2 * np.pi * C / omega
    zeta_per_m = np.pi * beta_perp**2 / (beta_par * lam)
    return ProbeSetup(n, beta_perp, beta_par, omega, b0, abs(amp), gamma0, r_l,
                      profile.start / zeta_per_m, profile.end / zeta_per_m, zeta_per_m)


def rf_field(s: ProbeSetup, profile, x, y, z, t, rf_magnetic=True):
    """RF (E, B) at points (x, y, z) and time t; arrays of shape (3, N)."""
    n, k = s.n, s.k_perp
    rho = np.hypot(x, y)
    w = (x + 1j * y) / rho                          # e^{iφ}
    jm, jp = jv(n - 1, k * rho), jv(n + 1, k * rho)
    em, ep = jm * w ** (n - 1), jp * w ** (n + 1)
    dpsi_x = (k / 2) * (em - ep)
    dpsi_y = (1j * k / 2) * (em + ep)
    inside = (z >= s.z_start) & (z <= s.z_end)
    zeta = z * s.zeta_per_m
    g = np.where(inside, profile.f(zeta), 0.0)
    phase = s.amplitude * np.exp(-1j * s.omega * t)
    ex = (-dpsi_y * g * phase).real
    ey = (dpsi_x * g * phase).real
    e = np.array([ex, ey, np.zeros_like(ex)])
    if not rf_magnetic:
        return e, np.zeros_like(e)
    h = 1e-6 * max(profile.length, 1.0)
    dg = np.where(inside, (profile.f(zeta + h) - profile.f(zeta - h)) / (2 * h), 0.0) * s.zeta_per_m
    psi = jv(n, k * rho) * w**n
    pre = 1j * phase / s.omega                      # B = ∇×E/(iω)
    b = np.array([
        (pre * dg * dpsi_x).real,
        (pre * dg * dpsi_y).real,
        (pre * k * k * g * psi).real,
    ])
    return e, b


def boris_em(x, u, e, b, dt):
    """Relativistic Boris step with electric and magnetic fields, vectorised
    over particles: x, u = γv, e, b of shape (3, N). Returns (x, u)."""
    c2 = C * C
    half = QM * dt / 2
    um = u + half * e
    gm = np.sqrt(1.0 + (um * um).sum(axis=0) / c2)
    t = (half / gm) * b
    # exact gyration angle: plain Boris rotates by 2 atan(|t|), a frequency
    # error of (ω_c dt)²/12, which in Δ = 2(1 − nω_c/ω)/β⊥² is large
    tm = np.sqrt((t * t).sum(axis=0))
    t = t * np.where(tm > 0, np.tan(tm) / np.where(tm > 0, tm, 1.0), 1.0)
    s = 2 * t / (1.0 + (t * t).sum(axis=0))
    up = um + np.cross(um + np.cross(um, t, axis=0), s, axis=0)
    u = up + half * e
    gamma = np.sqrt(1.0 + (u * u).sum(axis=0) / c2)
    return x + u / gamma * dt, u


@dataclass(frozen=True)
class FullOrbitResult:
    eta_perp: float          # ⟨u_out⟩ over the probe beam
    u_out: np.ndarray        # per electron
    gc_drift: float          # largest guiding-centre excursion / r_L at exit
    steps: int


def efficiency(F, delta, n, profile, beta_perp=0.15, beta_par=0.15, n_electrons=63,
               steps_per_period=40, rf_magnetic=True, frequency_hz=140e9) -> FullOrbitResult:
    """η⊥ from full orbits of a probe beam of n_electrons around one guiding
    centre, entry gyrophases evenly spaced over 2π. Comparable with
    `interaction.efficiency(F, delta, n, profile, n_electrons)`: for an odd
    n_electrons the entry phases θ = nφ cover the same evenly spaced set.
    """
    s = setup(F, delta, n, profile, beta_perp, beta_par, frequency_hz)
    phi = 2 * np.pi * np.arange(n_electrons) / n_electrons
    x = np.array([s.r_larmor * np.cos(phi), s.r_larmor * np.sin(phi),
                  np.full(n_electrons, s.z_start)])
    g0 = s.gamma0
    u = np.array([-g0 * beta_perp * C * np.sin(phi), g0 * beta_perp * C * np.cos(phi),
                  np.full(n_electrons, g0 * beta_par * C)])
    b_static = np.array([0.0, 0.0, s.b0])[:, None]
    dt = 2 * np.pi / s.omega / steps_per_period
    t = 0.0
    transit = (s.z_end - s.z_start) / (beta_par * C)
    max_steps = int(3 * transit / dt) + 10
    done = np.zeros(n_electrons, dtype=bool)
    gamma_out = np.empty(n_electrons)
    x_out = np.empty((3, n_electrons))
    u_out = np.empty((3, n_electrons))
    for step in range(1, max_steps + 1):
        e, b = rf_field(s, profile, x[0], x[1], x[2], t, rf_magnetic)
        x, u = boris_em(x, u, e, b + b_static, dt)
        t += dt
        new = (~done) & (x[2] >= s.z_end)
        if new.any():
            gamma_out[new] = np.sqrt(1.0 + (u[:, new] ** 2).sum(axis=0) / C**2)
            x_out[:, new], u_out[:, new] = x[:, new], u[:, new]
            done |= new
            if done.all():
                break
    if not done.all():
        raise RuntimeError("some electrons did not leave the field window")
    u_norm = 2 * (g0 - gamma_out) / (g0 * beta_perp**2)
    # guiding centre R = x + (u × B)/(QM B²) in the static field
    gc = x_out[:2] + np.array([u_out[1], -u_out[0]]) / (QM * s.b0)
    drift = float(np.hypot(gc[0], gc[1]).max() / s.r_larmor)
    return FullOrbitResult(float(u_norm.mean()), u_norm, drift, step)
