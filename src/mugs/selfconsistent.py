"""Self-consistent single-mode cavity, steady state (MUGS-3, MODEL.md §3.2b, level C3).

Physics
-------
In MUGS-2 the field profile is fixed (the cold-cavity profile) and only its
amplitude is set by the energy balance. Here the beam also *shapes* the field:
the axial profile A(ζ) obeys the cold-cavity equation of ``cavity`` with the
electrons' RF current as a source,

    A'' + κ²(ζ) A = K ⟨aⁿ⟩,      κ² = (k_z² + i ω²/(c² Q_ohm)) / s²,

and the electrons obey MUGS-2's slow-variable equations in that same field,

    da/dζ = i a (Δ − 1 + |a|²)/n − i A (a*)^(n−1)            (``interaction``)

ζ = s z, s = π β⊥0²/(β∥0 λ);  ' = d/dζ;  k_z² = ω²/c² − (χ'/R(z))².
A is the field in Danly and Temkin's units (A = F f(ζ) in MUGS-2), in the
e^{−iωt} convention of ``cavity`` (a forward wave is A ∝ e^{+iκζ}).

Boundary conditions as in the cold cavity: only outgoing waves beyond either
end. At the gun end the wave is evanescent, A' = −iκ A; at the output
A' = +iκ A. The frequency ω is now **real** (a steady state), and the beam
replaces the ring-down: the beam must supply exactly the power that leaves.

Energy balance (built in). From the electron equation, the transverse energy
the beam loses per unit ζ is dη⊥/dζ = 2 Im(A*⟨aⁿ⟩). Multiplying the field
equation by A* and taking the imaginary part,

    [Im(A* A')]_out − [Im(A* A')]_in + ∫ Im(κ²)|A|² dζ = (K/2) η⊥

diffracted power (both ends) + ohmic loss = power from the beam. Only the
source K⟨aⁿ⟩ (real K > 0, no conjugate) satisfies this for every field,
which fixes the form of the source. ``solve`` reports the numerical error of
this balance (a test of the integration).

The constant K. For the cold profile the balance must reduce to MUGS-2's
closure F² = η⊥ I (Danly and Temkin Eq. 16, normalised current I ∝ Q I_b/L).
With the cold-cavity energy relation (``cavity``: outgoing flux = ω²/(Q c²)
∫|f|²dz) that gives

    K = 2 (ω/c)² √(π/8) (I L / Q) / s

in which Q and the profile length cancel (I L/Q depends only on the beam,
the coupling and the current). So MUGS-3 uses MUGS-2's normalisation exactly:
for the same profile and Q, its linear start current is MUGS-2's 1/(g I)
(tested to 1e-3). Against the *cold* profile they differ, because the beam
changes the profile and its Q even at threshold (research/NOTES_MUGS3.md).

Method
------
Shooting from the gun end, as in the self-consistent codes named in MODEL.md
§3.2b. (Phaedra [@pagonakis2025phaedra] instead finds the frequency as the root
of an energy-conservation function; here that balance holds by construction
and the frequency comes out of the output boundary condition.) Unknowns: the
real frequency ω and the field amplitude ε at the gun end (A = ε, real; the
overall phase is free, because the entry phases cover a full cycle).
Residual: the reflection coefficient at the output,
r = (A' − iκA)/(A' + iκA), zero when only an outgoing wave leaves (|r| ≤ 1
otherwise, better scaled than the raw mismatch). Damped Newton with a
finite-difference Jacobian, vectorised: the Jacobian shots of many problems
(fields B) run in one integration. Electrons and field share one fixed-step
RK4 integration in ζ. The gun-end amplitude is tiny (about 6e-6 against a
peak of 0.09 for W7-X), so it is solved for as ln ε.

Start values: the cold frequency and MUGS-2's fixed-field amplitude at the
same B (``fixed_field_guesses``), or the neighbouring solution (``follow``,
continuation in B). Several steady states can exist at one B (W7-X at
5.54 T has two); the start value picks one, and ``converged`` is False when
none is found from it, e.g. beyond the end of a branch.

Velocity spread (optional, ``velocity_spread`` in ``setup``): the electrons
get a spread of perpendicular velocity at fixed energy, rms δv⊥/v⊥, drawn as
a Gaussian in the pitch factor (default, as EURIDICE and TWANG) or in v⊥
(``spread_classes``), represented by ``n_spread`` equal-probability classes,
each with the full set of phases. Electron j starts with |a| = u_j = β⊥j/β⊥0 and moves
along z at β∥j = (β² − β⊥j²)^½, so its equation is scaled by
w_j = β∥0/β∥j (time spent per unit length) and its relativistic term is
measured from its own start, i(Δ − u_j² + |a|²)/n. The beam's transverse
current weights each electron by w_j as well (charge per unit length
∝ 1/v∥). The transverse efficiency is ⟨u_j²⟩ − ⟨|a|²⟩. With no spread
u = w = 1 and the equations are the cold-beam ones. The energy balance
(``energy_error``) checks the weighting. Spread in energy is not modelled.

Assumptions: single mode, steady state, cold beam unless a perpendicular
velocity spread is given (above), the
weakly relativistic slow-variable equations of MUGS-2 (no RF magnetic force,
no Doppler term beyond the field's own phase), uniform static B over the
cavity, ideal-copper ohmic loss with one Q_ohm (at the field peak), the
space-charge depression applied to the beam beforehand.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.special import ndtri

from .constants import C, E_CHARGE, M_E
from . import relativistic
from .interaction import Beam, couple, normalised_current, operating_curve
from .modes import chi_prime

SQRT_PI_8 = float(np.sqrt(np.pi / 8))
JAC_STEP = 1e-6  # finite-difference step in x = (1e3 δω/ω₀, ln ε)
# Pseudo-arclength continuation (``trace``): relative field step per unit of
# arclength (5 mT at 4.4 T); first, largest and smallest step; corrector steps
ARC_B = 1.1e-3
ARC_STEP = (0.3, 0.6, 0.004)
ARC_ITER = 8
NEAR_DF = (-0.02, 0.0, 0.02)      # start values of ``solve_near``: cold bandwidths ...
NEAR_EPS = (0.97, 1.0, 1.03)      # ... and amplitude factors around the branch's value
SHEET_DF = 0.2                    # a state on a branch: within this share of a cold bandwidth ...
SHEET_BETTER = 0.05               # a known state this much above the branch may show it to be wrong
SHEET_EPS = 1.5                   # ... and this factor in amplitude of its interpolation
NEAR_STEPS = (1.0, 0.5, 0.25, 0.75, 0.125, 0.375)   # shares of a grid step tried upward
NEAR_WEAK = 0.1                   # weak end of a branch: below this efficiency ...
NEAR_RISE = 0.003                 # ... a rise by more than this is another solution
ARC_FOLD = (0.3, 2e-5)   # the fold is reached: tangent's B part, relative field step (0.1 mT)


@dataclass(frozen=True)
class Setup:
    """Geometry on the integration grid and the beam constants of one mode."""

    n: int
    m: int
    p: int
    beam: Beam
    z: np.ndarray        # [m] nodes and midpoints, (2·steps + 1,)
    radius: np.ndarray   # R(z) on that grid
    q_ohmic: float
    k_const: float       # I L/Q per amp and per metre of wavelength (I ∝ λ/L)
    n_electrons: int
    omega_cold: float    # Re ω of the cold mode [rad/s]
    eps_per_F: float     # |f| at the gun end of the cold profile (peak 1)
    u0: np.ndarray = None    # |a| at the gun end per electron: β⊥j/β⊥0 (1 without spread)
    w: np.ndarray = None     # β∥0/β∥j per electron (1 without spread)
    velocity_spread: float = 0.0
    electron_model: str = "slow"   # or "relativistic" (``relativistic``, M8 P1)
    rotation: str = "co"           # of the mode against the electrons' gyration
    coupling_radius: float = None  # wall radius [m] at which k_const's coupling was taken


SPREAD_DISTRIBUTIONS = ("alpha", "perp")


def spread_classes(beam: Beam, velocity_spread, n_spread=25, distribution="alpha"):
    """(u, w) of ``n_spread`` equal-probability classes of a Gaussian spread.

    ``velocity_spread`` is the rms δv⊥/v⊥ in both cases; x_k are the class
    mid-quantiles of the standard normal.

    - ``"alpha"`` (default): Gaussian in the pitch factor, α_k = α0 (1 + (1 +
      α0²) σ x_k), the rms α spread (1 + α0²) σ of Kalaria's Eq. 1.12, as
      EURIDICE and TWANG draw it [@kalaria2017phd, App. A.3, A.5].
    - ``"perp"``: Gaussian in v⊥, u = 1 + σ x_k (MUGS before chain 0.7.0).

    u = β⊥j/β⊥0 and w = β∥0/β∥j at the same total velocity. At the same rms
    the α form has a long tail of slow, high-α electrons and costs about
    twice the efficiency (research/NOTES_SPREAD.md). Raises ValueError when a
    class would have α ≤ 0 or β⊥ ≥ β (reflected before the cavity).
    """
    if velocity_spread <= 0:
        return np.ones(1), np.ones(1)
    if distribution not in SPREAD_DISTRIBUTIONS:
        raise ValueError(f"spread distribution {distribution!r} not one of {SPREAD_DISTRIBUTIONS}")
    x = ndtri((np.arange(n_spread) + 0.5) / n_spread)
    if distribution == "alpha":
        a_k = beam.alpha * (1.0 + (1.0 + beam.alpha**2) * velocity_spread * x)
        if np.any(a_k <= 0):
            raise ValueError(f"velocity spread {velocity_spread} too large for alpha {beam.alpha}: "
                             "some classes would have alpha <= 0")
        u = a_k / np.sqrt(1.0 + a_k**2) * beam.beta / beam.beta_perp
    else:
        u = 1.0 + velocity_spread * x
    bp = beam.beta_perp * u
    if np.any(u <= 0) or np.any(bp >= beam.beta):
        raise ValueError(f"velocity spread {velocity_spread} too large for alpha {beam.alpha}: "
                         "some electrons would be reflected")
    return u, beam.beta_par / np.sqrt(beam.beta**2 - bp**2)


def setup(beam: Beam, mode, n=1, rotation="co", n_electrons=128, steps_per_unit=10.0,
          conductivity=None, velocity_spread=0.0, n_spread=25, distribution="alpha",
          electron_model="slow", max_phase=None):
    """A Setup and MUGS-2's ``Coupled`` for a cold mode (``cavity.CavityMode``).

    ``velocity_spread`` (rms δv⊥/v⊥, default 0) splits the beam into
    ``n_spread`` classes of ``n_electrons`` phases each, drawn as a Gaussian
    in ``distribution`` ("alpha" or "perp", ``spread_classes``).

    ``electron_model``: "slow" (Danly and Temkin's equations, MUGS-3 as built in
    M6) or "relativistic" (gyro-averaged, exact γ, RF magnetic force: module
    ``relativistic``, M8 P1).

    Defaults (converged, W7-X at 5.56 T, against 512 electrons and 40 steps per
    unit ζ): 128 electrons, η_el within 0.002 and Q within 6; the step barely
    matters. As in MUGS-2 the error falls as 1/N (electrons near u → 1).

    ``max_phase`` [rad]: split every step over which the free wave would turn
    (or grow) by more than this, |k_z| h (``_split_steps``). The steps are set
    by the electrons, and a long open taper turns the wave much faster than
    that. Default None: even steps, which ``timedep`` needs.
    """
    cp = couple(beam, mode, n=n, rotation=rotation, conductivity=conductivity)
    zp = mode.profile.z
    steps = max(1, int(np.ceil((zp[-1] - zp[0]) * _s(beam, mode.omega.real) * steps_per_unit)))
    z = np.linspace(zp[0], zp[-1], 2 * steps + 1)
    if max_phase is not None:
        z = _split_steps(z, mode, max_phase)
    k_const = normalised_current(1.0, 1.0, beam.gamma, beam.beta_perp, 1.0, 1.0, n, cp.coupling)
    f_in = float(abs(np.asarray(cp.profile.f(cp.profile.start))))
    u, w = spread_classes(beam, velocity_spread, n_spread, distribution)
    if electron_model not in relativistic.ELECTRON_MODELS:
        raise ValueError(f"electron model {electron_model!r} not one of "
                         f"{relativistic.ELECTRON_MODELS}")
    n_e = int(n_electrons)
    st = Setup(n, mode.m, mode.p, beam, z, mode.profile.radius(z), cp.q_ohmic, k_const,
               n_e * u.size, float(mode.omega.real), f_in,
               u0=np.repeat(u, n_e), w=np.repeat(w, n_e), velocity_spread=float(velocity_spread),
               electron_model=electron_model, rotation=rotation, coupling_radius=cp.radius_m)
    return st, cp


def _split_steps(z, mode, max_phase):
    """The grid ``z`` (nodes and midpoints) with each step cut into equal parts
    of at most ``max_phase`` in |k_z| h at the cold frequency; the same array
    if none needs it. RK4 loses about (|k_z| h)⁶/144 of the wave's amplitude
    per step: 0.2 percent at 0.8, 2 percent at 1.2."""
    k2 = (mode.omega.real / C) ** 2 - (chi_prime(mode.m, mode.p) / mode.profile.radius(z)) ** 2
    k = np.sqrt(abs(k2))
    k = np.maximum(np.maximum(k[:-2:2], k[1:-1:2]), k[2::2])
    nodes = z[::2]
    parts = np.maximum(1, np.ceil(k * np.diff(nodes) / max_phase)).astype(int)
    if parts.max() == 1:
        return z
    nodes = np.concatenate([np.linspace(a, b, m, endpoint=False)
                            for a, b, m in zip(nodes[:-1], nodes[1:], parts)] + [nodes[-1:]])
    out = np.empty(2 * nodes.size - 1)
    out[::2] = nodes
    out[1::2] = (nodes[:-1] + nodes[1:]) / 2
    return out


def _s(beam, omega):
    """dζ/dz = π β⊥²/(β∥ λ) = β⊥² ω/(2 β∥ c)."""
    return beam.beta_perp**2 * omega / (2 * beam.beta_par * C)


def _kz_branch(k2):
    """Vectorised ``cavity.kz_branch``: Re > 0 if propagating, Im > 0 if evanescent."""
    k = np.sqrt(k2 + 0j)
    k = np.where(k.real < 0, -k, k)
    return np.where(k2.real >= 0, k, 1j * np.sqrt(-k2 + 0j))


def shoot(st: Setup, omega, eps, b_t, current_a=None, history=False, ohmic=True):
    """Integrate field and electrons from the gun end; all inputs broadcast (shape S).

    Returns a dict: ``r`` the reflection coefficient at the output (0 for a
    steady state), ``eta_perp``, ``flux`` (diffracted, both ends) and ``ohmic``
    (normalised powers), ``K``, ``s``, ``delta``; with history also ``A`` (the
    field on the grid nodes, leading axis) and ``zeta``. ``ohmic=False`` skips
    the wall-loss integral (about a tenth of the cost; Newton needs only ``r``).
    """
    cur = st.beam.current_a if current_a is None else current_a
    scalar = all(np.ndim(v) == 0 for v in (omega, eps, b_t, cur))
    omega, eps, b_t, cur = np.broadcast_arrays(*(np.atleast_1d(np.asarray(v, dtype=float))
                                                 for v in (omega, eps, b_t, cur)))
    n, beam = st.n, st.beam
    chi = chi_prime(st.m, st.p)
    s = _s(beam, omega)
    k0 = omega / C
    K = 2 * k0**2 * SQRT_PI_8 * st.k_const * (2 * np.pi / k0) * cur / s
    delta = 2 * (1 - n * E_CHARGE * b_t / (beam.gamma * M_E) / omega) / beam.beta_perp**2
    grid = (-1,) + (1,) * omega.ndim
    kz2 = k0**2 - (chi / st.radius.reshape(grid)) ** 2
    kap2 = (kz2 + 1j * k0**2 / st.q_ohmic) / s**2            # (2·steps + 1,) + S
    steps = (st.z.size - 1) // 2
    dz = np.diff(st.z[::2])
    if np.ptp(dz) < 1e-9 * dz[0]:      # even steps: one h, free of rounding
        dz = np.full(steps, st.z[2] - st.z[0])

    kin = _kz_branch(kap2[0])
    A = eps.astype(complex)
    P = -1j * kin * A
    u0 = np.ones(st.n_electrons) if st.u0 is None else st.u0
    w = np.ones(st.n_electrons) if st.w is None else st.w
    n_phase = st.n_electrons // np.unique(u0).size        # phases per spread class
    th0 = 2 * np.pi * (np.arange(st.n_electrons) % n_phase) / n_phase
    a = np.broadcast_to(u0 * np.exp(1j * th0 / n), omega.shape + (st.n_electrons,)).astype(complex)
    ik = 1j * (delta[..., None] - u0**2) / n
    cold = st.u0 is None or st.velocity_spread == 0
    rel = getattr(st, "electron_model", "slow") == "relativistic"
    if rel:
        rk = relativistic.Constants(n, beam.beta_perp, beam.beta_par)
        a = (a, np.broadcast_to(1.0 / w, a.shape).astype(float))     # (a, q = β∥j/β∥0)
    with_ohmic = ohmic
    ohmic = np.zeros(omega.shape)
    hist = [A] if history else None

    def rhs_rel(A, P, e, k2):
        da, dq, c = relativistic.rhs(rk, delta, A, P, e[0], e[1])
        return P, K * c.mean(axis=-1) - k2 * A, (da, dq)

    def rhs(A, P, a, k2):
        if rel:
            return rhs_rel(A, P, a, k2)
        drive = A[..., None] if n == 1 else A[..., None] * np.conj(a) ** (n - 1)
        da = a * (ik + (1j / n) * (a.real**2 + a.imag**2)) - 1j * drive
        if cold:
            return P, K * (a**n).mean(axis=-1) - k2 * A, da
        return P, K * (w * a**n).mean(axis=-1) - k2 * A, w * da

    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(steps):
            h = dz[k] * s
            he = h[..., None]
            k2a, k2m, k2b = kap2[2 * k], kap2[2 * k + 1], kap2[2 * k + 2]
            p1, q1, c1 = rhs(A, P, a, k2a)
            p2, q2, c2 = rhs(A + h / 2 * p1, P + h / 2 * q1, _ax(a, he / 2, c1), k2m)
            p3, q3, c3 = rhs(A + h / 2 * p2, P + h / 2 * q2, _ax(a, he / 2, c2), k2m)
            p4, q4, c4 = rhs(A + h * p3, P + h * q3, _ax(a, he, c3), k2b)
            A_new = A + h / 6 * (p1 + 2 * p2 + 2 * p3 + p4)
            if with_ohmic:
                Am = A + h / 2 * p1 + h**2 / 8 * q1           # midpoint, for Simpson
                ohmic = ohmic + h / 6 * (k2a.imag * abs(A) ** 2 + 4 * k2m.imag * abs(Am) ** 2
                                         + k2b.imag * abs(A_new) ** 2)
            P = P + h / 6 * (q1 + 2 * q2 + 2 * q3 + q4)
            a = _rk4_update(a, he, c1, c2, c3, c4)
            A = A_new
            if history:
                hist.append(A)
        kout = _kz_branch(kap2[-1])
        r = (P - 1j * kout * A) / (P + 1j * kout * A)
        # a diverging trial shot overflows here too; it is rejected by its r
        if rel:
            u_each = relativistic.u_of(rk, a[0], a[1])
            eta_perp = u_each.mean(axis=-1)
        else:
            u_each = u0**2 - (a.real**2 + a.imag**2)
            eta_perp = (u0**2).mean() - (a.real**2 + a.imag**2).mean(axis=-1)
        flux = (np.conj(A) * P).imag - (eps * (-1j * kin * eps)).imag  # Im(A*A'), out − in
    r = np.where(np.isfinite(r), r, 10.0)
    out = dict(r=r, eta_perp=eta_perp, flux=flux, ohmic=ohmic, K=K, s=s, delta=delta)
    if history:
        out["A"] = np.array(hist)
        with np.errstate(over="ignore", invalid="ignore"):
            out["eta_perp_each"] = u_each   # per electron, S + (N_e,)
        out["zeta"] = (st.z[::2] - st.z[0]).reshape(grid) * s
    if scalar:      # batch axis: last for node-wise arrays, first for per-electron ones
        out = {k: (v[0] if k == "eta_perp_each" else v[..., 0]) for k, v in out.items()}
    return out


def _ax(a, h, c):
    """a + h c for the electron state: an array (slow) or a tuple (relativistic)."""
    if isinstance(a, tuple):
        return tuple(ai + h * ci for ai, ci in zip(a, c))
    return a + h * c


def _rk4_update(a, h, c1, c2, c3, c4):
    if isinstance(a, tuple):
        return tuple(_ax(ai, h / 6, k1 + 2 * k2 + 2 * k3 + k4)
                     for ai, k1, k2, k3, k4 in zip(a, c1, c2, c3, c4))
    return a + h / 6 * (c1 + 2 * c2 + 2 * c3 + c4)


def _newton(fun, x, aux, max_iter=40, tol=1e-10, clip=(2.0, 1.0)):
    """Damped Newton for many independent 2-D problems at once.

    fun(x, aux) with x of shape (N, 2) and aux (N,) (passive per-problem data,
    here B) returns complex residuals (N,). The two Jacobian columns are finite
    differences, shot together with the point itself, and every trial point is
    shot with its columns: an accepted step already carries the next Jacobian,
    so a Newton step costs one (batched) shot. What a run costs is the number
    of sequential shots (each is ~170 RK4 steps of small-array NumPy calls), not
    their batch size. Returns x, |residual| and the shot count per problem.
    """
    x = np.array(x, dtype=float)
    aux = np.asarray(aux)
    N = x.shape[0]
    lim = np.asarray(clip)

    def with_jacobian(xa, ba):
        xs = np.concatenate([xa, xa + [JAC_STEP, 0.0], xa + [0.0, JAC_STEP]])
        rr = fun(xs, np.concatenate([ba, ba, ba])).reshape(3, xa.shape[0])
        d1, d2 = (rr[1] - rr[0]) / JAC_STEP, (rr[2] - rr[0]) / JAC_STEP
        J = np.stack([np.stack([d1.real, d2.real], -1), np.stack([d1.imag, d2.imag], -1)], -2)
        return rr[0], J

    r0, J = with_jacobian(x, aux)
    res = abs(r0)
    iters = np.ones(N, dtype=int)
    active = res >= tol
    lam = np.ones(N)
    dx = np.zeros_like(x)
    fresh = np.ones(N, dtype=bool)        # dx is still to be computed from J at x
    while active.any() and iters.max() < max_iter:
        idx = np.nonzero(active)[0]
        new = idx[fresh[idx]]
        if new.size:
            rhs = -np.stack([r0[new].real, r0[new].imag], -1)
            ok = np.abs(np.linalg.det(J[new])) > 1e-300
            step = np.zeros((new.size, 2))
            step[ok] = np.linalg.solve(J[new][ok], rhs[ok][..., None])[..., 0]
            dx[new] = np.clip(step, -lim, lim)
            lam[new] = 1.0
            fresh[new] = False
        trial = x[idx] + lam[idx, None] * dx[idx]
        rt, Jt = with_jacobian(trial, aux[idx])
        iters[idx] += 1
        better = abs(rt) < res[idx]
        acc = idx[better]
        x[acc], r0[acc], J[acc], res[acc] = trial[better], rt[better], Jt[better], abs(rt[better])
        fresh[acc] = True
        active[acc[res[acc] < tol]] = False
        rej = idx[~better]
        lam[rej] /= 2                                # backtracking
        active[rej[lam[rej] < 2.0**-10]] = False     # no descent: give up on these
    return x, res, iters


@dataclass
class SteadyState:
    """A self-consistent steady state (or the failed attempt) of one mode at one B."""

    m: int
    p: int
    n: int
    b_t: float
    converged: bool
    frequency_hz: float
    eps: float                 # |A| at the gun end (Danly and Temkin units)
    delta: float               # Δ at the self-consistent frequency
    eta_perp: float
    eta_el: float
    power_rf_w: float          # given by the beam to the wave
    power_diffracted_w: float  # leaves through the ends (towards the launcher)
    power_ohmic_w: float       # into the cavity wall
    q_diffractive: float       # self-consistent: ω W / P_diffracted
    q_total: float             # ω W / (P_diffracted + P_ohmic)
    field_peak: float          # max |A| (MUGS-2's F for this profile)
    energy_error: float        # relative error of the built-in energy balance
    residual: float            # |r| at the output
    iterations: int
    z: np.ndarray = field(repr=False, default=None)
    field_profile: np.ndarray = field(repr=False, default=None)  # complex A on z
    # η⊥ of each electron of the ensemble at the output (its share of the
    # transverse energy given to the wave): the spent-beam spectrum for K0
    eta_perp_electrons: np.ndarray = field(repr=False, default=None)


def _states(st, b_t, omega, eps, res, iters, tol):
    """SteadyStates for solved (B, ω, ε): one batched shot with history for all."""
    d = shoot(st, omega, eps, b_t, history=True)
    beam = st.beam
    out = []
    for i in range(np.size(b_t)):
        eta = float(d["eta_perp"][i])
        el = float(beam.electronic_efficiency(eta))
        p_rf = el * beam.voltage_v * beam.current_a
        flux, ohm = float(d["flux"][i]), float(d["ohmic"][i])
        lost = flux + ohm
        A = d["A"][:, i]
        stored = float(np.trapezoid(abs(A) ** 2, d["zeta"][:, i]))   # ∫|A|²dζ
        k0s = (omega[i] / C / float(d["s"][i])) ** 2               # Q = (ω/(c s))² ∫|A|²dζ / P
        bal = float(d["K"][i]) / 2 * eta
        ok = bool(res[i] < tol and eps[i] > 0 and eta > 0 and lost > 0)
        out.append(SteadyState(
            m=st.m, p=st.p, n=st.n, b_t=float(b_t[i]), converged=ok,
            frequency_hz=float(omega[i]) / (2 * np.pi), eps=float(eps[i]),
            delta=float(d["delta"][i]),
            eta_perp=eta, eta_el=el if ok else 0.0, power_rf_w=p_rf if ok else 0.0,
            power_diffracted_w=p_rf * flux / lost if ok else 0.0,
            power_ohmic_w=p_rf * ohm / lost if ok else 0.0,
            q_diffractive=float(k0s * stored / flux) if ok and flux > 0 else np.inf,
            q_total=float(k0s * stored / lost) if ok else np.inf,
            field_peak=float(abs(A).max()),
            energy_error=float(abs(bal - lost) / max(abs(bal), 1e-300)),
            residual=float(res[i]), iterations=int(iters[i]),
            z=st.z[::2].copy(), field_profile=np.asarray(A).copy(),
            eta_perp_electrons=np.asarray(d["eta_perp_each"][i]).copy(),
        ))
    return out


def solve_many(st: Setup, b_t, guesses, max_iter=40, tol=1e-10) -> list[SteadyState]:
    """Steady states at several fields at once; guesses: (frequency_hz, eps) per B.

    ``(K/2) η⊥ = P_diffracted + P_ohmic`` is computed as a check, not imposed.
    """
    b_t = np.atleast_1d(np.asarray(b_t, dtype=float))
    g = np.asarray(guesses, dtype=float).reshape(-1, 2)
    w0 = st.omega_cold

    def unpack(x):
        return w0 * (1 + x[:, 0] * 1e-3), np.exp(x[:, 1])

    def fun(x, b):
        return shoot(st, *unpack(x), b, ohmic=False)["r"]

    x0 = np.stack([(2 * np.pi * g[:, 0] / w0 - 1) * 1e3, np.log(g[:, 1])], -1)
    x, res, iters = _newton(fun, x0, b_t, max_iter, tol)
    w, e = unpack(x)
    return _states(st, b_t, w, e, res, iters, tol)


def fixed_field_guesses(st: Setup, cp, b_t):
    """Start values from MUGS-2 at each B: the cold frequency and F f(gun end)."""
    b_t = np.atleast_1d(np.asarray(b_t, dtype=float))
    F = operating_curve(cp, b_t).F
    F = np.where(F > 0, F, 0.05)
    return np.stack([np.full(b_t.size, st.omega_cold / (2 * np.pi)), F * st.eps_per_F], -1)


def solve(beam: Beam, mode, b_t, n=1, rotation="co", guess=None, **kw) -> SteadyState:
    """Self-consistent steady state of a cold mode at field b_t [T] and the beam's current.

    guess: (frequency_hz, eps); default ``fixed_field_guesses``. Several steady
    states can exist at one B (hard excitation); the guess picks one, and
    ``converged`` is False if none is found from it.
    """
    skw = {k: kw.pop(k) for k in ("n_electrons", "steps_per_unit", "conductivity",
                                  "velocity_spread", "n_spread", "distribution", "electron_model")
           if k in kw}
    st, cp = setup(beam, mode, n=n, rotation=rotation, **skw)
    g = fixed_field_guesses(st, cp, b_t) if guess is None else [guess]
    return solve_many(st, [b_t], g, **kw)[0]


def follow(st: Setup, start: SteadyState, b_values, stop=None, **kw) -> list[SteadyState]:
    """Continuation in B from a converged state: each solve starts from a linear
    extrapolation of the last two (frequency, ln ε), or from the last one.

    Stops at the first B without a steady state (the end of the branch), whose
    failed attempt is the last entry, or after a state for which ``stop(state)``
    is true (e.g. η_el too small to matter).
    """
    return follow_many(st, start, [b_values], stop=stop, **kw)[0]


def follow_many(st: Setup, start: SteadyState, sequences, stop=None, **kw):
    """``follow`` along several sequences of B at once (e.g. down and up from
    ``start``), one batched solve per step: as long as the longest, not their sum."""
    seqs = [list(np.atleast_1d(np.asarray(b, dtype=float))) for b in sequences]
    outs = [[] for _ in seqs]
    prevs = [[(start.b_t, start.frequency_hz, np.log(start.eps))] for _ in seqs]
    live = [i for i, b in enumerate(seqs) if b]

    def guess(prev, b, extrapolate):
        if extrapolate and len(prev) >= 2:
            (b1, f1, l1), (b2, f2, l2) = prev[-2], prev[-1]
            w = (b - b2) / (b2 - b1)
            return f2 + w * (f2 - f1), np.exp(l2 + w * (l2 - l1))
        return prev[-1][1], np.exp(prev[-1][2])

    while live:
        bs = [seqs[i][len(outs[i])] for i in live]
        # extrapolated and plain guess in one batch: the plain one rescues an
        # overshoot without a second, serial solve
        two = [i for i in live if len(prevs[i]) >= 2]
        got = solve_many(st, bs + [seqs[i][len(outs[i])] for i in two],
                         [guess(prevs[i], b, True) for i, b in zip(live, bs)]
                         + [guess(prevs[i], seqs[i][len(outs[i])], False) for i in two], **kw)
        alt = dict(zip(two, got[len(live):]))
        still = []
        for i, s in zip(live, got):
            if not s.converged and i in alt:
                s = alt[i]
            outs[i].append(s)
            if not s.converged or (stop is not None and stop(s)):
                continue
            prevs[i].append((s.b_t, s.frequency_hz, np.log(s.eps)))
            if len(outs[i]) < len(seqs[i]):
                still.append(i)
        live = still
    return outs


def _linear(x, xp, fp):
    """np.interp, but extrapolating linearly from the two end points."""
    y = np.interp(x, xp, fp)
    if len(xp) >= 2:
        lo, hi = x < xp[0], x > xp[-1]
        y[lo] = fp[0] + (x[lo] - xp[0]) * (fp[1] - fp[0]) / (xp[1] - xp[0])
        y[hi] = fp[-1] + (x[hi] - xp[-1]) * (fp[-1] - fp[-2]) / (xp[-1] - xp[-2])
    return y


def branch(st: Setup, seed: SteadyState, step, b_lo, b_hi, every=2, stop=None, **kw):
    """The branch through ``seed`` on the grid seed.b_t + k·step within [b_lo, b_hi].

    Continuation (``follow_many``, down and up together) on every ``every``-th
    grid point, then one batched solve for the points in between, from guesses
    interpolated along the coarse branch (extrapolated towards a coarse
    failure, so the last points before the branch ends are found too).
    Continuation is serial, the fill is not: ``every`` = 2 halves the serial
    part. ``stop`` applies to the upward direction. Returns the converged
    states sorted by B and whether the branch ends (no steady state) below.
    """
    k_lo = int(np.ceil((b_lo - seed.b_t) / step - 1e-9))
    k_hi = int(np.floor((b_hi - seed.b_t) / step + 1e-9))
    down_k = np.arange(-every, k_lo - 1, -every)
    up_k = np.arange(every, k_hi + 1, every)
    down, up = follow_many(st, seed, [seed.b_t + step * down_k, seed.b_t + step * up_k],
                           stop=None if stop is None else (lambda s: s.b_t > seed.b_t and stop(s)),
                           **kw)
    known = sorted([seed] + [s for s in down + up if s.converged], key=lambda s: s.b_t)
    ends_below = bool(down) and not down[-1].converged
    states = known
    if every > 1:
        k_first = int(round((down[-1].b_t - seed.b_t) / step)) if down else 0
        k_last = int(round((up[-1].b_t - seed.b_t) / step)) if up else 0
        k = np.arange(k_first, k_last + 1)
        k = k[(k % every != 0)]
        if not (up and up[-1].converged):          # nothing to fill beyond an upper failure
            k = k[k < k_last]
        if k.size:
            bf = seed.b_t + step * k
            kb = np.array([s.b_t for s in known])
            f = _linear(bf, kb, np.array([s.frequency_hz for s in known]))
            le = _linear(bf, kb, np.log([s.eps for s in known]))
            fill = solve_many(st, bf, np.stack([f, np.exp(le)], -1), **kw)
            states = sorted(known + [s for s in fill if s.converged], key=lambda s: s.b_t)
    return states, ends_below


def off_sheet(s, known, bandwidth_hz):
    """How far the state ``s`` is from the branch through ``known``: up to 1, it is on it.

    Judged by frequency (limit ``SHEET_DF`` cold bandwidths) and field amplitude (a
    factor ``SHEET_EPS``) against the branch interpolated in B, not by efficiency: that can
    fall from 0.46 to 0.32 within 5 mT while the other two go on smoothly, and the side
    sheet next to it has a fifth of the amplitude (MIT V-2005, NOTES_MUGS3).
    """
    b = np.array([x.b_t for x in known])
    f, le = (float(_linear(np.array([s.b_t]), b, np.array(v))[0]) for v in (
        [x.frequency_hz for x in known], np.log([x.eps for x in known])))
    return max(abs(s.frequency_hz - f) / (SHEET_DF * bandwidth_hz),
               abs(np.log(s.eps) - le) / np.log(SHEET_EPS))


def solve_near(st: Setup, b_t, known, bandwidth_hz, accept=lambda s: True, max_iter=40, tol=1e-10,
               wide=False):
    """The state of a branch at ``b_t`` from its known states, or None.

    With a finite number of electrons the equations are slightly rough, and one
    start value can stall next to the root. Here a batch of start values lies
    around the value interpolated (or extrapolated) from the branch (``NEAR_DF`` cold
    bandwidths, ``NEAR_EPS`` in amplitude; ``wide``: 5 times as far as well). The
    accepted state closest to the branch is taken, if it is on it (``off_sheet``).
    """
    b = np.array([s.b_t for s in known])
    f, le = (float(_linear(np.array([b_t]), b, np.array(v))[0]) for v in (
        [s.frequency_hz for s in known], np.log([s.eps for s in known])))
    gs = [(f + k * df * bandwidth_hz, np.exp(le) * m ** k) for k in ((1, 5) if wide else (1,))
          for df in NEAR_DF for m in NEAR_EPS]
    got = [(off_sheet(s, known, bandwidth_hz), s)
           for s in solve_many(st, [b_t] * len(gs), gs, max_iter=max_iter, tol=tol)
           if s.converged and accept(s)]
    d, s = min(got, key=lambda x: x[0], default=(np.inf, None))
    return s if d <= 1 else None


def back_to_sheet(states, known, bandwidth_hz):
    """The branch ``states``, put right where a state in ``known`` shows that it hopped
    to a side sheet (MIT V-2003 at 90 kV, 56 A, alpha 1.54).

    Such a state is more efficient than the branch at its field by ``SHEET_BETTER``, is not on it
    (``off_sheet``), and is nearer in amplitude to the branch below it than the branch
    itself is there. Efficiency alone is no proof: a third sheet with a tenth of the amplitude can
    lie above the main one (V-2005 at 4.386 T: 0.39 against 0.31). The branch then keeps
    its states below the known one and goes through that; ``mend`` follows it on.
    """
    out = sorted(states, key=lambda s: s.b_t)
    for x in sorted(known, key=lambda s: s.b_t):
        low = [y for y in out if y.b_t < x.b_t and y.eta_el >= x.eta_el]
        if not low or x.b_t > out[-1].b_t:
            continue
        b = [y.b_t for y in out]
        here = np.interp(x.b_t, b, np.log([y.eps for y in out]))
        below = np.log(low[-1].eps)
        if (x.eta_el > np.interp(x.b_t, b, [y.eta_el for y in out]) + SHEET_BETTER
                and off_sheet(x, out, bandwidth_hz) > 1
                and abs(np.log(x.eps) - below) < abs(here - below)):
            out = low + [x]
    return out


def _falling(states):
    """The states (rising in field) up to where the weak end of the branch, above its best
    point and below ``NEAR_WEAK``, rises again: from there it is another solution."""
    top = max(range(len(states)), key=lambda k: states[k].eta_el, default=0)
    for k in range(top + 1, len(states)):
        if states[k - 1].eta_el < NEAR_WEAK and states[k].eta_el > states[k - 1].eta_el + NEAR_RISE:
            return states[:k]
    return states


def mend(st: Setup, states, step, b_hi, bandwidth_hz, eta_min, accept=lambda s: True, tol=1e-6):
    """Fill the holes of a followed branch and carry a false upper end on.

    ``branch`` gives up at a field where its one or two start values stall. Holes
    wider than a grid step are filled from both sides, and above the last state
    the branch goes on in steps of ``step`` (or the other shares of it in
    ``NEAR_STEPS`` where that fails) until the efficiency falls below ``eta_min`` or no state is left.
    States that were there stay as they are, except beyond a weak end that rises
    again (``_falling``).
    """
    out = _falling(sorted(states, key=lambda s: s.b_t))
    if len(out) < 2:
        return out
    kw = dict(bandwidth_hz=bandwidth_hz, accept=accept, tol=tol)
    for lo, hi in [(a.b_t, b.b_t) for a, b in zip(out[:-1], out[1:])]:
        n = int(round((hi - lo) / step))
        for b in np.linspace(lo, hi, n + 1)[1:-1] if n > 1 else ():
            s = solve_near(st, b, out, **kw)
            if s is not None:
                out = sorted(out + [s], key=lambda s: s.b_t)
    while out[-1].eta_el >= eta_min:
        for part in NEAR_STEPS:
            b = out[-1].b_t + part * step
            s = solve_near(st, b, out, **kw) if b <= b_hi + 1e-9 else None
            # at the weak end the power must go on falling, or this is another solution
            if s is not None and (out[-1].eta_el > NEAR_WEAK
                                  or s.eta_el < (1 - 0.1 * part) * out[-1].eta_el):
                break
            s = None
        if s is None:
            break
        out.append(s)
    return out


def start_current(st: Setup, b_t, guesses, eps=1e-10, max_iter=40, tol=1e-8):
    """Linear self-consistent start current [A] and frequency [Hz] at each B.

    Same shooting with a vanishing field: unknowns ω and the current. The
    roots depend only on the (first-order) source term; η⊥ itself is not
    used, because at ε → 0 it is below the integrator's round-off (which also
    puts a floor of about 1e-9 under |r|, hence the looser tol).
    guesses: (frequency_hz, current_a) per B. Returns (current, frequency,
    converged) arrays.
    """
    b_t = np.atleast_1d(np.asarray(b_t, dtype=float))
    g = np.asarray(guesses, dtype=float).reshape(-1, 2)
    w0 = st.omega_cold

    def fun(x, b):
        return shoot(st, w0 * (1 + x[:, 0] * 1e-3), eps, b, current_a=np.exp(x[:, 1]), ohmic=False)["r"]

    x0 = np.stack([(2 * np.pi * g[:, 0] / w0 - 1) * 1e3, np.log(g[:, 1])], -1)
    x, res, _ = _newton(fun, x0, b_t, max_iter, tol, clip=(2.0, 0.5))
    return np.exp(x[:, 1]), w0 * (1 + x[:, 0] * 1e-3) / (2 * np.pi), res < tol


def start_current_curve(st: Setup, b_t, i_guess, bandwidth_hz, every=8, i_max=np.inf, window=3.0,
                        b_extra=(), **kw):
    """Self-consistent start current along B, following one root of the linear
    problem (``start_current``) by continuation.

    At each B the linear problem has several roots (ω, I): the one belonging to
    the operating mode, and others far from it in frequency, which a solve from
    the cold frequency can land on. So the root is found once, at the lowest
    fixed-profile start current ``i_guess`` (MUGS-2, same grid b_t), and then
    followed up and down in B on every ``every``-th point, extrapolating ω and
    ln I. It stops where the solve fails, the current exceeds ``i_max`` or the
    frequency leaves ``window`` cold bandwidths (``bandwidth_hz`` = f/Q_cold)
    around the cold mode. The
    points in between, and ``b_extra`` (e.g. the entered B) if inside the
    followed range, are then solved in one batch from interpolated guesses.
    Steps of ~0.012 T at W7-X; twice that jumps to another root.

    Returns (current, frequency) on b_t and on b_extra; NaN where not followed.
    """
    b = np.asarray(b_t, dtype=float)
    bx = np.atleast_1d(np.asarray(b_extra, dtype=float))
    n = b.size
    f0 = st.omega_cold / (2 * np.pi)
    bw = bandwidth_hz
    cur, freq = np.full(n, np.nan), np.full(n, np.nan)
    cur_x, freq_x = np.full(bx.size, np.nan), np.full(bx.size, np.nan)
    ig = np.asarray(i_guess, dtype=float)
    if not np.isfinite(ig).any():
        return cur, freq, cur_x, freq_x

    def ok(c, f, conv):
        return conv & (abs(f - f0) < window * bw) & (c < i_max)

    seed = int(np.nanargmin(np.where(np.isfinite(ig), ig, np.nan)))
    df = np.array([-0.5, -0.25, 0.0, 0.25, 0.5]) * bw
    c, f, conv = start_current(st, np.full(df.size, b[seed]),
                               np.stack([f0 + df, np.full(df.size, ig[seed])], -1), **kw)
    good = ok(c, f, conv)
    if not good.any():
        return cur, freq, cur_x, freq_x
    k = np.nonzero(good)[0][np.argmin(c[good])]
    cur[seed], freq[seed] = c[k], f[k]
    tracks = {1: [seed], -1: [seed]}
    alive = {1: True, -1: True}
    while True:
        steps = []
        for d in (1, -1):
            last = tracks[d][-1]
            j = min(max(last + d * every, 0), n - 1)     # a last, shorter step to the end
            if alive[d] and j != last:
                steps.append((d, j))
            else:
                alive[d] = False
        if not steps:
            break
        guess = []
        for d, j in steps:
            t = tracks[d]
            if len(t) < 2:
                guess.append((freq[t[-1]], cur[t[-1]]))
                continue
            w = (j - t[-1]) / (t[-1] - t[-2])
            guess.append((freq[t[-1]] + w * (freq[t[-1]] - freq[t[-2]]),
                          cur[t[-1]] * (cur[t[-1]] / cur[t[-2]]) ** w))
        c, f, conv = start_current(st, b[[j for _, j in steps]], guess, **kw)
        for (d, j), ci, fi, gi in zip(steps, c, f, ok(c, f, conv)):
            if gi:
                cur[j], freq[j] = ci, fi
                tracks[d].append(j)
            else:
                alive[d] = False
    known = np.array(sorted(set(tracks[1]) | set(tracks[-1])))
    lo, hi = b[known[0]], b[known[-1]]
    fill = np.setdiff1d(np.arange(known[0], known[-1] + 1), known)
    inside = np.nonzero((bx >= min(lo, hi)) & (bx <= max(lo, hi)))[0]
    bf = np.r_[b[fill], bx[inside]]
    if bf.size:
        order = np.argsort(b[known])
        kb = b[known][order]
        gf = np.interp(bf, kb, freq[known][order])
        gc = np.exp(np.interp(bf, kb, np.log(cur[known][order])))
        c, f, conv = start_current(st, bf, np.stack([gf, gc], -1), **kw)
        good = ok(c, f, conv) & (abs(f - gf) < 0.1 * bw)   # same root as its neighbours
        c, f = np.where(good, c, np.nan), np.where(good, f, np.nan)
        cur[fill], freq[fill] = c[:fill.size], f[:fill.size]
        cur_x[inside], freq_x[inside] = c[fill.size:], f[fill.size:]
    return cur, freq, cur_x, freq_x


def trace(st: Setup, start: SteadyState, direction=-1, b_stop=None, n_max=80, tol=1e-8,
          accept=None):
    """Follow the branch through ``start`` along itself (pseudo-arclength continuation).

    Continuation in B fails near a fold, where the state changes ever faster with
    B, and can also fail on the way there. Here B is an unknown like the frequency
    and the amplitude: y = (1000 (ω/ω_cold − 1), ln ε, (B/B_start − 1)/ARC_B), and
    each step is taken along the branch's tangent and corrected at right angles to
    it, so the branch is followed to the fold itself. Three step lengths are tried
    in one batch; where all fail the step shrinks.

    direction: −1 towards lower B, +1 towards higher. Ends at the fold (B turns
    back), at ``b_stop``, at a state ``accept`` refuses, or where the step
    vanishes: with few electrons the equations are rough on the scale of the last
    0.1 mT, so 256 phases are needed for a reliable end (research/NOTES_MUGS4.md).
    Returns the states after ``start`` in the order found, and whether the branch
    ended there (False: ``b_stop`` or ``n_max`` reached).
    """
    w0, b0 = st.omega_cold, start.b_t

    def unpack(y):
        return w0 * (1 + y[:, 0] * 1e-3), np.exp(y[:, 1]), b0 * (1 + ARC_B * y[:, 2])

    def with_jacobian(y):
        ys = np.concatenate([y] + [y + JAC_STEP * e for e in np.eye(3)])
        r = shoot(st, *unpack(ys), ohmic=False)["r"].reshape(4, -1)
        d = np.moveaxis((r[1:] - r[0]) / JAC_STEP, 0, -1)
        return r[0], np.stack([d.real, d.imag], 1)

    def tangent(J, along):
        t = np.linalg.svd(J)[2][2]
        return t if t @ along > 0 else -t

    y = np.array([(2 * np.pi * start.frequency_hz / w0 - 1) * 1e3, np.log(start.eps), 0.0])
    _, J = with_jacobian(y[None])
    t = tangent(J[0], np.array([0.0, 0.0, direction]))
    out, ds, ended = [], ARC_STEP[0], False
    while len(out) < n_max:
        length = ds * np.array([1.0, 0.5, 0.25])
        guess = y + length[:, None] * t
        Y = guess.copy()
        for it in range(ARC_ITER):
            r, J = with_jacobian(Y)
            done = abs(r) < tol
            if done[0] or it == ARC_ITER - 1:
                break
            for k in np.nonzero(~done)[0]:
                rhs = -np.array([r[k].real, r[k].imag, t @ (Y[k] - guess[k])])
                Y[k] += np.clip(np.linalg.lstsq(np.vstack([J[k], t]), rhs, rcond=None)[0], -0.5, 0.5)
        # close to the prediction and in nearly the same direction: the same branch
        ok = [k for k in range(3) if done[k]
              and np.linalg.norm(Y[k] - guess[k]) < 0.5 * length[k] + 1e-3
              and tangent(J[k], t) @ t > 0.8]
        if not ok:
            ds /= 8
            if ds < ARC_STEP[2]:
                ended = True
                break
            continue
        k = ok[0]
        turned = (Y[k, 2] - y[2]) * direction <= 0
        w, e, b = unpack(Y[k:k + 1])
        if turned:
            ended = True
            break
        if b_stop is not None and (b[0] - b_stop) * direction > 0:
            break
        x = _states(st, b, w, e, abs(r[k:k + 1]), np.array([it + 1]), tol)[0]
        if accept is not None and not accept(x):
            ended = True
            break
        out.append(x)
        t = tangent(J[k], t)
        moved, y = abs(Y[k, 2] - y[2]), Y[k]
        if abs(t[2]) < ARC_FOLD[0] and moved * ARC_B < ARC_FOLD[1]:
            ended = True          # along the fold's vertical tangent: B hardly moves
            break
        ds = min(ARC_STEP[1], length[k] * (1.6 if k == 0 else 1.0))
    return out, ended
