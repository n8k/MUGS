"""Relativistic gyro-averaged electrons (MUGS-4 P1, R24; MODEL.md §3.5 C3r).

Why
---
``interaction`` and ``selfconsistent`` push electrons with Danly and Temkin's
weakly relativistic slow-variable equations: two numbers per electron, γ
expanded to first order in β⊥², no RF magnetic force, constant axial velocity.
The full-orbit check (``fullorbit``, research/NOTES_MUGS4.md) puts their error
at about β⊥² (0.15 percent of peak η⊥ at β⊥ 0.15, 2.8 percent at 0.43).
This module keeps everything the gyro-average allows: perpendicular and axial
momentum and the slow phase, exact γ, the RF magnetic force, and the Bessel
functions of k⊥r_L in full (no expansion in β⊥).

Field and averaging
-------------------
The field is a TE mode seen from the guiding centre: of Graf's addition
theorem only the term synchronous with harmonic n survives the average over
the gyration, the field ``fullorbit`` builds,

    E = Re[ A_phys g(z) ẑ × ∇⊥ψ e^{−iωt} ],   ψ = J_n(k⊥ρ) e^{inφ},  k⊥ = ω/c,
    B = ∇×E/(iω)   (B⊥ ∝ g'(z), B_z ∝ g).

With the guiding centre held fixed (its drift is the one thing dropped) the
electron moves on the circle ρ = r_L = p⊥/(eB₀), and the Lorentz force
on it, written in (p⊥, p∥, ψ = ωt − nφ), contains only that one synchronous
frequency: no further averaging is needed. In MUGS's normalised variables
(ζ = s z, s = π β⊥0²/(β∥0 λ); A = F f(ζ), the field in Danly and Temkin's
units, A' = dA/dζ; momenta in units of mc; x = k⊥ r_L; θ = ψ + π/2):

    dp⊥/dζ = (J_n'(x)/J_n'(x₀)) [ γ₀β⊥0 (β∥0/β∥) Im(A e^{−iθ}) + (γ₀β⊥0³/2) Re(A' e^{−iθ}) ]
    dp∥/dζ = −(β⊥/β∥) (J_n'(x)/J_n'(x₀)) (γ₀β⊥0³/2) Re(A' e^{−iθ})
    dθ/dζ  = (2β∥0/(β⊥0² β∥)) [1 − (γ₀/γ)(1 − Δβ⊥0²/2)]
             + (n J_n(x)/(J_n'(x₀) p⊥)) [ (β⊥ − n/x) γ₀β⊥0 (β∥0/β∥) Re(A e^{−iθ})
                                           + (n/x)(γ₀β⊥0³/2) Im(A' e^{−iθ}) ]

with x = n p⊥ / (γ₀(1 − Δβ⊥0²/2)) and x₀ its entry value. The A' terms are
the RF magnetic force; (β⊥ − n/x) carries the B_z part of it (β⊥) next to
the radial electric force (n/x). As β⊥ → 0 (x ≈ nβ⊥ ≪ 1, γ ≈ γ₀(1 −
β⊥0² u/2)) the A' terms and β⊥ drop out and the equations become
``interaction``'s, term by term.

Integrated, as there, in the complex transverse variable a = (p⊥/p⊥0) e^{iθ/n}
(and q = p∥/p∥0), which stays smooth when an electron gives up all its
transverse energy. Normalisation as ``fullorbit.setup``:
A_phys = A γ₀ m c ω β⊥0³ / (2 e k⊥ J_n'(x₀)).

Energy and the beam's source
----------------------------
Transverse efficiency from energy, u = 2(γ₀ − γ)/(γ₀ β⊥0²) (the slow model's
u = 1 − |a|² is its first-order form). The field's work on one electron gives
exactly du/dζ = 2 Im(A* c) with

    c = (γ₀/γ) (β∥0/β∥) (J_n'(x)/J_n'(x₀)) |a|^{1−n} aⁿ   (→ aⁿ as β⊥ → 0),

the electron's share of the transverse RF current. In MUGS-3 the beam drives
the field with K⟨c⟩ in place of K⟨aⁿ⟩, so the energy balance holds as before;
the factor β∥0/β∥ is the charge-per-length weight that the slow model adds
by hand for a velocity spread (``selfconsistent``'s w).

Assumptions: single synchronous field term (as all of MUGS's cavity models),
fixed guiding centre (drift checked in ``fullorbit``), uniform static field,
no space charge.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.special import jv, jvp

ELECTRON_MODELS = ("slow", "relativistic")
TABLE_STEP = 2e-4   # Bessel table in x; linear interpolation error ≈ step²/8 ≈ 5e-9


@lru_cache(maxsize=8)
def _table(n: int):
    """J_n, J_n' and J_n(x)/x on x ∈ [0, 2n + 4] (x = k⊥ r_L stays below about
    1.5 n β⊥ γ in MUGS's beams): scipy's Bessel calls were 90 percent of the
    push's cost."""
    x = np.arange(0.0, 2 * n + 4 + TABLE_STEP, TABLE_STEP)
    xs = np.where(x > 0, x, 1.0)
    return x, jv(n, x), jvp(n, x), np.where(x > 0, jv(n, x) / xs, 0.5 if n == 1 else 0.0)


def _bessel(n, x):
    """(J_n(x), J_n'(x), J_n(x)/x) from the table; scipy beyond it."""
    tx, j, jp, jx = _table(n)
    if np.max(x) < tx[-2]:
        t = x / TABLE_STEP                  # uniform grid: index directly, no search
        i = t.astype(np.intp)
        w = t - i
        return ((1 - w) * j[i] + w * j[i + 1], (1 - w) * jp[i] + w * jp[i + 1],
                (1 - w) * jx[i] + w * jx[i + 1])
    xs = np.where(x > 1e-12, x, 1.0)
    return jv(n, x), jvp(n, x), np.where(x > 1e-12, jv(n, x) / xs, 0.5 if n == 1 else 0.0)


@dataclass(frozen=True)
class Constants:
    """Beam constants of the relativistic push (all at the nominal entry)."""

    n: int
    beta_perp: float
    beta_par: float

    @property
    def gamma(self) -> float:
        return 1.0 / np.sqrt(1.0 - self.beta_perp**2 - self.beta_par**2)


def _x_scale(k: Constants, delta):
    """x / p⊥: x = k⊥ r_L = n p⊥ / (γ₀ (1 − Δβ⊥0²/2))."""
    return k.n / (k.gamma * (1.0 - np.asarray(delta) * k.beta_perp**2 / 2))


def rhs(k: Constants, delta, A, dA, a, q):
    """d(a, q)/dζ for electrons a, q (last axis) in the field A, A' (broadcast
    against a without that axis, or per electron with the same shape as a), at
    detuning ``delta``. Also returns the
    electrons' source c (see module docstring)."""
    n, bp0, bz0, g0 = k.n, k.beta_perp, k.beta_par, k.gamma
    xs = np.asarray(_x_scale(k, delta))[..., None]
    x0 = xs * g0 * bp0
    jp0 = jvp(n, x0)
    # the field gets the electron axis, unless it already varies per electron
    # (several modes seen at different guiding-centre angles, timedep.electrons_multi)
    A, dA = np.asarray(A), np.asarray(dA)
    if A.ndim < np.ndim(a):
        A, dA = A[..., None], dA[..., None]
    mag = np.abs(a)
    unit = a / np.maximum(mag, 1e-300)                 # e^{iθ/n}
    rot = unit**n                                      # e^{iθ}
    pp = g0 * bp0 * mag                                # p⊥ [mc]
    pz = g0 * bz0 * q                                  # p∥ [mc]
    gam = np.sqrt(1.0 + pp**2 + pz**2)
    # an electron stopped axially (a trial shot of Newton with too strong a field)
    # would divide by zero; such shots are rejected by their residual
    bperp, bpar = pp / gam, np.maximum(pz / gam, 1e-6)
    x = xs * pp
    shape = x.shape
    jn, jd, jn_over_x = (b.reshape(shape) for b in _bessel(n, x.ravel()))
    jr = jd / jp0                                      # J_n'(x)/J_n'(x0)
    e_a = A * np.conj(rot)                             # A e^{−iθ}
    e_d = dA * np.conj(rot)                            # A' e^{−iθ}
    m_a = g0 * bp0 * bz0 / bpar                        # γ₀β⊥0 β∥0/β∥
    m_d = g0 * bp0**3 / 2
    dpp = jr * (m_a * e_a.imag + m_d * e_d.real)
    dpz = -(bperp / bpar) * jr * m_d * e_d.real
    dl = np.asarray(delta, dtype=float)[..., None]
    static = (2 * bz0 / (bp0**2 * bpar)) * (1.0 - (g0 / gam) * (1.0 - dl * bp0**2 / 2))
    # p⊥ · dθ_rf/dζ, finite as p⊥ → 0:
    #   n J_n/(J0' p⊥) [(β⊥ − n/x) m_a Re + (n/x) m_d Im] · p⊥
    #   = (n/J0') [β⊥ J_n m_a Re + n (J_n/x)(m_d Im − m_a Re)]
    pp_dth = (n / jp0) * (bperp * jn * m_a * e_a.real
                          + n * jn_over_x * (m_d * e_d.imag - m_a * e_a.real))
    p0 = g0 * bp0
    da = unit * (dpp + 1j * pp_dth / n) / p0 + 1j * a * static / n
    dq = dpz / (g0 * bz0)
    c = (g0 / gam) * (bz0 / bpar) * jr * mag * rot
    return da, dq, c


def u_of(k: Constants, a, q):
    """Transverse efficiency per electron, u = 2(γ₀ − γ)/(γ₀ β⊥0²)."""
    pp = k.gamma * k.beta_perp * np.abs(a)
    pz = k.gamma * k.beta_par * q
    gam = np.sqrt(1.0 + pp**2 + pz**2)
    return 2 * (k.gamma - gam) / (k.gamma * k.beta_perp**2)


def _profile_derivative(profile, zeta):
    h = 1e-6 * max(profile.length, 1.0)
    return (np.asarray(profile.f(zeta + h), dtype=complex)
            - np.asarray(profile.f(zeta - h), dtype=complex)) / (2 * h)


def efficiency(F, delta, n, profile, beta_perp, beta_par, n_electrons=63, steps_per_unit=20.0):
    """η⊥ of the relativistic push in a fixed field F f(ζ): the counterpart of
    ``interaction.efficiency`` and ``fullorbit.efficiency``. F and delta broadcast
    (shape S); the result has that shape (a float for scalars)."""
    if int(n) != n or n < 1:
        raise ValueError("harmonic n must be a positive integer")
    k = Constants(int(n), float(beta_perp), float(beta_par))
    F, d = np.broadcast_arrays(np.asarray(F, dtype=float), np.asarray(delta, dtype=float))
    shape = F.shape
    F, d = F.reshape(-1), d.reshape(-1)
    th0 = 2 * np.pi * np.arange(n_electrons) / n_electrons
    a = np.broadcast_to(np.exp(1j * th0 / k.n), (F.size, n_electrons)).astype(complex)
    q = np.ones((F.size, n_electrons))
    steps = max(1, int(np.ceil(profile.length * steps_per_unit)))
    zeta = np.linspace(profile.start, profile.end, steps + 1)
    h = zeta[1] - zeta[0]
    zm = zeta[:-1] + h / 2
    fz, fm = np.asarray(profile.f(zeta), dtype=complex), np.asarray(profile.f(zm), dtype=complex)
    gz, gm = _profile_derivative(profile, zeta), _profile_derivative(profile, zm)
    for i in range(steps):
        A0, Am, A1 = F * fz[i], F * fm[i], F * fz[i + 1]
        D0, Dm, D1 = F * gz[i], F * gm[i], F * gz[i + 1]
        a1, q1, _ = rhs(k, d, A0, D0, a, q)
        a2, q2, _ = rhs(k, d, Am, Dm, a + h / 2 * a1, q + h / 2 * q1)
        a3, q3, _ = rhs(k, d, Am, Dm, a + h / 2 * a2, q + h / 2 * q2)
        a4, q4, _ = rhs(k, d, A1, D1, a + h * a3, q + h * q3)
        a = a + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        q = q + h / 6 * (q1 + 2 * q2 + 2 * q3 + q4)
    eta = u_of(k, a, q).mean(axis=-1).reshape(shape)
    return float(eta) if eta.ndim == 0 else eta
