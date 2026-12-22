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

Assumptions: single mode, steady state, cold beam (no spreads), the
weakly relativistic slow-variable equations of MUGS-2 (no RF magnetic force,
no Doppler term beyond the field's own phase), uniform static B over the
cavity, ideal-copper ohmic loss with one Q_ohm (at the field peak), the
space-charge depression applied to the beam beforehand.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .constants import C, E_CHARGE, M_E
from .interaction import Beam, couple, normalised_current, operating_curve
from .modes import chi_prime

SQRT_PI_8 = float(np.sqrt(np.pi / 8))
JAC_STEP = 1e-6  # finite-difference step in x = (1e3 δω/ω₀, ln ε)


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


def setup(beam: Beam, mode, n=1, rotation="co", n_electrons=128, steps_per_unit=10.0,
          conductivity=None):
    """A Setup and MUGS-2's ``Coupled`` for a cold mode (``cavity.CavityMode``).

    Defaults (converged, W7-X at 5.56 T, against 512 electrons and 40 steps per
    unit ζ): 128 electrons, η_el within 0.002 and Q within 6; the step barely
    matters. As in MUGS-2 the error falls as 1/N (electrons near u → 1).
    """
    cp = couple(beam, mode, n=n, rotation=rotation, conductivity=conductivity)
    zp = mode.profile.z
    steps = max(1, int(np.ceil((zp[-1] - zp[0]) * _s(beam, mode.omega.real) * steps_per_unit)))
    z = np.linspace(zp[0], zp[-1], 2 * steps + 1)
    k_const = normalised_current(1.0, 1.0, beam.gamma, beam.beta_perp, 1.0, 1.0, n, cp.coupling)
    f_in = float(abs(np.asarray(cp.profile.f(cp.profile.start))))
    st = Setup(n, mode.m, mode.p, beam, z, mode.profile.radius(z), cp.q_ohmic, k_const,
               int(n_electrons), float(mode.omega.real), f_in)
    return st, cp


def _s(beam, omega):
    """dζ/dz = π β⊥²/(β∥ λ) = β⊥² ω/(2 β∥ c)."""
    return beam.beta_perp**2 * omega / (2 * beam.beta_par * C)


def _kz_branch(k2):
    """Vectorised ``cavity.kz_branch``: Re > 0 if propagating, Im > 0 if evanescent."""
    k = np.sqrt(k2 + 0j)
    k = np.where(k.real < 0, -k, k)
    return np.where(k2.real >= 0, k, 1j * np.sqrt(-k2 + 0j))


def shoot(st: Setup, omega, eps, b_t, current_a=None, history=False):
    """Integrate field and electrons from the gun end; all inputs broadcast (shape S).

    Returns a dict: ``r`` the reflection coefficient at the output (0 for a
    steady state), ``eta_perp``, ``flux`` (diffracted, both ends) and ``ohmic``
    (normalised powers), ``K``, ``s``, ``delta``; with history also ``A`` (the
    field on the grid nodes, leading axis) and ``zeta``.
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
    h = (st.z[2] - st.z[0]) * s
    he = h[..., None]
    steps = (st.z.size - 1) // 2

    kin = _kz_branch(kap2[0])
    A = eps.astype(complex)
    P = -1j * kin * A
    th0 = 2 * np.pi * np.arange(st.n_electrons) / st.n_electrons
    a = np.broadcast_to(np.exp(1j * th0 / n), omega.shape + (st.n_electrons,)).astype(complex)
    ik = (1j * (delta - 1.0) / n)[..., None]
    ohmic = np.zeros(omega.shape)
    hist = [A] if history else None

    def rhs(A, P, a, k2):
        src = K * (a**n).mean(axis=-1)
        drive = A[..., None] if n == 1 else A[..., None] * np.conj(a) ** (n - 1)
        return P, src - k2 * A, a * (ik + (1j / n) * (a.real**2 + a.imag**2)) - 1j * drive

    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(steps):
            k2a, k2m, k2b = kap2[2 * k], kap2[2 * k + 1], kap2[2 * k + 2]
            p1, q1, c1 = rhs(A, P, a, k2a)
            p2, q2, c2 = rhs(A + h / 2 * p1, P + h / 2 * q1, a + he / 2 * c1, k2m)
            p3, q3, c3 = rhs(A + h / 2 * p2, P + h / 2 * q2, a + he / 2 * c2, k2m)
            p4, q4, c4 = rhs(A + h * p3, P + h * q3, a + he * c3, k2b)
            A_new = A + h / 6 * (p1 + 2 * p2 + 2 * p3 + p4)
            Am = A + h / 2 * p1 + h**2 / 8 * q1               # midpoint, for Simpson
            ohmic = ohmic + h / 6 * (k2a.imag * abs(A) ** 2 + 4 * k2m.imag * abs(Am) ** 2
                                     + k2b.imag * abs(A_new) ** 2)
            P = P + h / 6 * (q1 + 2 * q2 + 2 * q3 + q4)
            a = a + he / 6 * (c1 + 2 * c2 + 2 * c3 + c4)
            A = A_new
            if history:
                hist.append(A)
        kout = _kz_branch(kap2[-1])
        r = (P - 1j * kout * A) / (P + 1j * kout * A)
    r = np.where(np.isfinite(r), r, 10.0)
    out = dict(
        r=r,
        eta_perp=1.0 - (a.real**2 + a.imag**2).mean(axis=-1),
        flux=(np.conj(A) * P).imag - (eps * (-1j * kin * eps)).imag,  # Im(A*A'), out − in
        ohmic=ohmic, K=K, s=s, delta=delta,
    )
    if history:
        out["A"] = np.array(hist)
        out["zeta"] = (st.z[::2] - st.z[0]).reshape(grid) * s
    if scalar:
        out = {k: v[..., 0] for k, v in out.items()}
    return out


def _newton(fun, x, aux, max_iter=40, tol=1e-10, clip=(2.0, 1.0)):
    """Damped Newton for many independent 2-D problems at once.

    fun(x, aux) with x of shape (N, 2) and aux (N,) (passive per-problem data,
    here B) returns complex residuals (N,). The two Jacobian columns are finite
    differences, shot together with x itself. Returns x, |residual| and the
    iteration count per problem.
    """
    x = np.array(x, dtype=float)
    aux = np.asarray(aux)
    N = x.shape[0]
    res = np.full(N, np.inf)
    iters = np.zeros(N, dtype=int)
    active = np.ones(N, dtype=bool)
    lim = np.asarray(clip)
    for it_ in range(1, max_iter + 1):
        idx = np.nonzero(active)[0]
        if idx.size == 0:
            break
        xa, ba = x[idx], aux[idx]
        xs = np.concatenate([xa, xa + [JAC_STEP, 0.0], xa + [0.0, JAC_STEP]])
        rr = fun(xs, np.concatenate([ba, ba, ba])).reshape(3, idx.size)
        r0 = rr[0]
        res[idx] = abs(r0)
        iters[idx] = it_
        done = res[idx] < tol
        active[idx[done]] = False
        go = ~done
        if not go.any():
            break
        idx, xa, ba, r0 = idx[go], xa[go], ba[go], r0[go]
        d1, d2 = (rr[1][go] - r0) / JAC_STEP, (rr[2][go] - r0) / JAC_STEP
        J = np.stack([np.stack([d1.real, d2.real], -1), np.stack([d1.imag, d2.imag], -1)], -2)
        rhs = -np.stack([r0.real, r0.imag], -1)
        ok = np.abs(np.linalg.det(J)) > 1e-300
        dx = np.zeros_like(xa)
        dx[ok] = np.linalg.solve(J[ok], rhs[ok][..., None])[..., 0]
        dx = np.clip(dx, -lim, lim)
        lam = np.ones(idx.size)
        accepted = np.zeros(idx.size, dtype=bool)
        for _ in range(10):                      # backtracking, all problems at once
            sel = np.nonzero(~accepted)[0]
            if sel.size == 0:
                break
            trial = xa[sel] + lam[sel, None] * dx[sel]
            better = abs(fun(trial, ba[sel])) < abs(r0[sel])
            accepted[sel[better]] = True
            xa[sel[better]] = trial[better]
            lam[sel[~better]] /= 2
        x[idx] = xa
        active[idx[~accepted]] = False           # no descent: give up on these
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


def _state(st, b_t, omega, eps, res, iters, tol):
    d = shoot(st, omega, eps, b_t, history=True)
    beam = st.beam
    eta = float(d["eta_perp"])
    el = float(beam.electronic_efficiency(eta))
    p_rf = el * beam.voltage_v * beam.current_a
    flux, ohm = float(d["flux"]), float(d["ohmic"])
    lost = flux + ohm
    A = d["A"]
    stored = float(np.trapezoid(abs(A) ** 2, d["zeta"]))   # ∫|A|²dζ
    k0s = (omega / C / float(d["s"])) ** 2                  # Q = (ω/(c s))² ∫|A|²dζ / P
    bal = float(d["K"]) / 2 * eta
    ok = bool(res < tol and eps > 0 and eta > 0 and lost > 0)
    return SteadyState(
        m=st.m, p=st.p, n=st.n, b_t=float(b_t), converged=ok,
        frequency_hz=float(omega) / (2 * np.pi), eps=float(eps), delta=float(d["delta"]),
        eta_perp=eta, eta_el=el if ok else 0.0, power_rf_w=p_rf if ok else 0.0,
        power_diffracted_w=p_rf * flux / lost if ok else 0.0,
        power_ohmic_w=p_rf * ohm / lost if ok else 0.0,
        q_diffractive=float(k0s * stored / flux) if ok and flux > 0 else np.inf,
        q_total=float(k0s * stored / lost) if ok else np.inf,
        field_peak=float(abs(A).max()),
        energy_error=float(abs(bal - lost) / max(abs(bal), 1e-300)),
        residual=float(res), iterations=int(iters),
        z=st.z[::2].copy(), field_profile=np.asarray(A).copy(),
    )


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
        return shoot(st, *unpack(x), b)["r"]

    x0 = np.stack([(2 * np.pi * g[:, 0] / w0 - 1) * 1e3, np.log(g[:, 1])], -1)
    x, res, iters = _newton(fun, x0, b_t, max_iter, tol)
    w, e = unpack(x)
    return [_state(st, b_t[i], w[i], e[i], res[i], iters[i], tol) for i in range(b_t.size)]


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
    skw = {k: kw.pop(k) for k in ("n_electrons", "steps_per_unit", "conductivity") if k in kw}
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
    out, prev = [], [(start.b_t, start.frequency_hz, np.log(start.eps))]
    for b in b_values:
        if len(prev) >= 2:
            (b1, f1, l1), (b2, f2, l2) = prev[-2], prev[-1]
            w = (b - b2) / (b2 - b1)
            g = (f2 + w * (f2 - f1), np.exp(l2 + w * (l2 - l1)))
        else:
            g = (prev[-1][1], np.exp(prev[-1][2]))
        s = solve_many(st, [b], [g], **kw)[0]
        if not s.converged and len(prev) >= 2:           # extrapolation overshot: plain retry
            s = solve_many(st, [b], [(prev[-1][1], np.exp(prev[-1][2]))], **kw)[0]
        out.append(s)
        if not s.converged or (stop is not None and stop(s)):
            break
        prev.append((s.b_t, s.frequency_hz, np.log(s.eps)))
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
        return shoot(st, w0 * (1 + x[:, 0] * 1e-3), eps, b, current_a=np.exp(x[:, 1]))["r"]

    x0 = np.stack([(2 * np.pi * g[:, 0] / w0 - 1) * 1e3, np.log(g[:, 1])], -1)
    x, res, _ = _newton(fun, x0, b_t, max_iter, tol, clip=(2.0, 0.5))
    return np.exp(x[:, 1]), w0 * (1 + x[:, 0] * 1e-3) / (2 * np.pi), res < tol
