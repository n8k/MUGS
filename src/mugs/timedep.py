"""Time-dependent single-mode interaction (MUGS-4, M8 P2, R25; MODEL.md C4).

The field profile of one TE_{m,p} mode evolves in time; the beam crosses a
frozen field once per field step (transit time ≪ field time, MODEL.md §3.9 E5).

Field. On MUGS-3's grid (``selfconsistent.Setup``) the steady equation is
A'' + κ² A = K S (ζ derivatives; κ² with the wall loss, ``selfconsistent.shoot``).
MUGS's waves go as e^{−iωt} (outgoing A' = +i k A, wall loss +i k²/Q). Writing
the wave as A(ζ, t) e^{−iω_c t} around a carrier ω_c, a slow envelope adds

    A'' + κ²(ω_c) A + i γ_t ∂A/∂t = K S,      γ_t = 2 k_c / (c s²),

so an envelope turning as e^{−iδt} is the steady field at ω_c + δ. It is advanced
by the second-order backward difference (BDF2; the first step backward Euler):
second order in z and t, and L-stable, so stiff components (the steeply
evanescent cut-off sections) are damped. Crank–Nicolson, tried first, keeps
them as an undamped step-to-step flicker of about 1e-4 that biased the
"steady" power by up to 1 percent, depending on the step. A steady state of
BDF2 solves the steady equation exactly, whatever the step. The source S is
predicted from the field extrapolated to the new time and corrected with the
field found. The ends carry the
radiation conditions of ``shoot``, A' = −i k_in A at the gun end and
A' = +i k_out A at the output, evaluated at the carrier. They are exact for a
field at the carrier, so the carrier follows the field's own frequency
(``track``): in a steady state the envelope stops turning, and the boundary
conditions, κ² and the electrons' detuning are those of the actual frequency.

Electrons. Each step integrates the ensemble from the gun end through the
frozen A (RK4 on the even grid nodes, as ``shoot``), with the slow-variable
or the relativistic equations (``Setup.electron_model``) and spreads as in
MUGS-3. Their entry phases are taken relative to the field's at the gun end,
as in MUGS-3. The source at the odd nodes is interpolated.

Power. With c_P = V I (η_el/η⊥)/(K/2) the physical power per unit of
normalised flux (MUGS-3's balance (K/2) η⊥ = flux + ohmic at a steady state):
diffracted = c_P (Re k_out |A_out|² + Re k_in |A_in|²), ohmic =
c_P ∫ Im κ² |A|² dζ, and the beam's power η_el V I from the electrons' η⊥.
Stored energy changes as (γ_t/2) d/dt ∫|A|² dζ = Im ∫ A* K S dζ − flux − ohmic.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.linalg import solve_banded

from . import relativistic
from .constants import C, E_CHARGE, M_E
from .modes import chi_prime
from .selfconsistent import SQRT_PI_8, Setup, _ax, _kz_branch, _rk4_update, _s


TRACK_STEPS = 10   # carrier update interval [steps]
REBUILD_TOL = 1e-4  # relative change of V or I that rebuilds the beam (voltage ramps)


@dataclass
class Ramp:
    """Beam current and field against time (piecewise linear; constant outside)."""

    t: tuple = (0.0,)
    current_a: tuple | None = None   # None: the Setup beam's current throughout
    b_t: tuple | None = None         # None: the run's fixed field
    voltage_v: tuple | None = None   # accelerating voltage; needs a gun model (``run(gun=)``)

    def at(self, t, default_i, default_b):
        i = default_i if self.current_a is None else float(np.interp(t, self.t, self.current_a))
        b = default_b if self.b_t is None else float(np.interp(t, self.t, self.b_t))
        return i, b

    def voltage(self, t, default_v):
        return default_v if self.voltage_v is None else float(np.interp(t, self.t, self.voltage_v))


class DiodeGun:
    """The cavity beam against accelerating voltage and current, for ramps.

    A diode gun with fixed coils: the cathode field scales with the voltage, so
    p⊥ in the cavity does (adiabatic invariant), as in ``validate.diode_alpha``.
    The space-charge depression follows ``beam.space_charge_depression``
    (iterated with α), scaled so that at the preset's voltage and current it is
    the preset's ``depression_v``; the preset's neutralisation is then applied
    (``beam.neutralise``). At the preset's (V, I) this is the chain's beam.
    """

    def __init__(self, p):
        from .beam import split_momentum, space_charge_depression

        self.p = p
        self._vsc = lambda v, i, a: space_charge_depression(
            v, i, a, p.beam_radius_m, p.cavity_radius_m, inner_radius_m=p.insert_radius_m)
        ref = self._vsc(p.voltage_v, p.current_a, p.alpha)
        self.scale = p.depression_v / ref if ref > 0 else 0.0
        self.p_perp = split_momentum(p.voltage_v - p.depression_v, p.alpha)[0]

    def beam(self, voltage_v, current_a):
        from .beam import momentum_from_kinetic, neutralise
        from .interaction import Beam

        p = self.p
        pp = self.p_perp * voltage_v / p.voltage_v
        a = p.alpha
        for _ in range(30):
            dep = self.scale * self._vsc(voltage_v, current_a, a)
            a = float(pp / np.sqrt(momentum_from_kinetic(voltage_v - dep) ** 2 - pp**2))
        dep = self.scale * self._vsc(voltage_v, current_a, a)
        dep_c, a_c = neutralise(voltage_v, dep, a, p.neutralisation)
        return Beam(voltage_v - dep_c, a_c, p.beam_radius_m, current_a)


@dataclass
class TimeSeries:
    """A run's history (one sample every ``record_every`` steps) and its end state."""

    t: np.ndarray
    current_a: np.ndarray
    b_t: np.ndarray
    frequency_hz: np.ndarray
    power_rf_w: np.ndarray          # given by the beam (η_el V I)
    power_diffracted_w: np.ndarray  # leaving through the ends
    power_ohmic_w: np.ndarray
    eta_el: np.ndarray
    field_peak: np.ndarray          # max |A|
    energy_error: np.ndarray        # relative error of the power balance (incl. dW/dt)
    z: np.ndarray = field(repr=False, default=None)
    field_profile: np.ndarray = field(repr=False, default=None)   # final A on z
    steps: int = 0
    dt_s: float = 0.0
    voltage_v: np.ndarray = field(repr=False, default=None)   # with a gun model


class _Grid:
    """Coefficients at one carrier frequency (recomputed when the carrier moves)."""

    def __init__(self, st: Setup, omega):
        self.omega = float(omega)
        beam = st.beam
        self.s = float(_s(beam, self.omega))
        k0 = self.omega / C
        self.k0 = k0
        chi = chi_prime(st.m, st.p)
        kz2 = k0**2 - (chi / st.radius) ** 2
        self.kap2 = (kz2 + 1j * k0**2 / st.q_ohmic) / self.s**2
        self.h = float(st.z[1] - st.z[0]) * self.s          # node spacing in ζ
        self.k_in = complex(_kz_branch(self.kap2[0]))
        self.k_out = complex(_kz_branch(self.kap2[-1]))
        self.gamma_t = 2 * k0 / (C * self.s**2)
        self.k_per_amp = 2 * k0**2 * SQRT_PI_8 * st.k_const * (2 * np.pi / k0) / self.s

    def delta(self, st, b_t):
        n, beam = st.n, st.beam
        return 2 * (1 - n * E_CHARGE * b_t / (beam.gamma * M_E) / self.omega) / beam.beta_perp**2


def _operator(g: _Grid):
    """Bands of L = d²/dζ² + κ² with the radiation ends (ghost nodes)."""
    n = g.kap2.size
    h2 = g.h**2
    diag = (-2.0 / h2 + g.kap2).astype(complex)
    lo = np.full(n - 1, 1.0 / h2, dtype=complex)
    up = np.full(n - 1, 1.0 / h2, dtype=complex)
    # A_{-1} = A_1 + 2 i h k_in A_0,  A_{N+1} = A_{N-1} + 2 i h k_out A_N
    diag[0] += 2j * g.k_in / g.h
    up[0] = 2.0 / h2
    diag[-1] += 2j * g.k_out / g.h
    lo[-1] = 2.0 / h2
    return diag, up, lo


def _left(g: _Grid, dt, c):
    """Banded (i γ_t c/Δt + L): c = 1 backward Euler, 3/2 BDF2."""
    diag, up, lo = _operator(g)
    m = np.zeros((3, diag.size), dtype=complex)
    m[0, 1:] = up
    m[1] = 1j * g.gamma_t * c / dt + diag
    m[2, :-1] = lo
    return m


def electrons(st: Setup, g: _Grid, A, b_t, current_a):
    """Push the ensemble through the frozen field A (all grid nodes).

    Returns (S on all nodes, η⊥, η⊥ per electron at the output), S without K.
    """
    n, beam = st.n, st.beam
    h = 2 * g.h
    steps = (A.size - 1) // 2
    dA = np.gradient(A, g.h, edge_order=2)
    delta = g.delta(st, b_t)
    u0 = np.ones(st.n_electrons) if st.u0 is None else st.u0
    w = np.ones(st.n_electrons) if st.w is None else st.w
    n_phase = st.n_electrons // np.unique(u0).size
    th0 = 2 * np.pi * (np.arange(st.n_electrons) % n_phase) / n_phase
    # phases relative to the field's at the gun end, as in MUGS-3 (whose A is real
    # there): an evenly spaced ensemble is not exactly symmetric under a rotation
    # of the field (1 percent in η for 128 electrons within one phase spacing)
    phi = float(np.angle(A[0]))
    a = (u0 * np.exp(1j * (th0 + phi) / n)).astype(complex)
    rel = st.electron_model == "relativistic"
    cold = st.u0 is None or st.velocity_spread == 0
    if rel:
        rk = relativistic.Constants(n, beam.beta_perp, beam.beta_par)
        a = (a, (1.0 / w).astype(float))
    ik = 1j * (delta - u0**2) / n

    def rhs(j, e):
        if rel:
            da, dq, c = relativistic.rhs(rk, delta, A[j], dA[j], e[0], e[1])
            return (da, dq), c.mean()
        drive = A[j] if n == 1 else A[j] * np.conj(e) ** (n - 1)
        da = e * (ik + (1j / n) * (e.real**2 + e.imag**2)) - 1j * drive
        if cold:
            return da, (e**n).mean()
        return w * da, (w * e**n).mean()

    src = np.zeros(A.size, dtype=complex)
    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(steps):
            c1, s1 = rhs(2 * k, a)
            src[2 * k] = s1
            c2, _ = rhs(2 * k + 1, _ax(a, h / 2, c1))
            c3, _ = rhs(2 * k + 1, _ax(a, h / 2, c2))
            c4, _ = rhs(2 * k + 2, _ax(a, h, c3))
            a = _rk4_update(a, h, c1, c2, c3, c4)
        _, src[-1] = rhs(2 * steps, a)
        src[1::2] = 0.5 * (src[0:-1:2] + src[2::2])
        if rel:
            u_each = relativistic.u_of(rk, a[0], a[1])
        else:
            u_each = u0**2 - (a.real**2 + a.imag**2)
    return src, float(np.mean(u_each)), u_each


def seed_profile(st: Setup, cp, eps=1e-4):
    """A small field shaped like the cold mode (peak ``eps``) on the Setup grid."""
    zeta = (st.z - st.z[0]) * float(_s(st.beam, st.omega_cold))
    f = np.asarray(cp.profile.f(zeta), dtype=complex)
    return eps * f / np.abs(f).max()


def run(st: Setup, b_t, t_end_s, A0, dt_s=None, ramp: Ramp | None = None, track=True,
        record_every=1, beam_on=True, omega0=None, progress_every=None,
        gun=None) -> TimeSeries:
    """Advance one mode from the field ``A0`` to ``t_end_s`` (BDF2).

    ``dt_s``: default a tenth of the cold mode's field time Q/ω (Q from the
    radiation and wall loss of the grid). ``beam_on=False`` lets the field ring
    down (cold-cavity check). ``track``: the carrier follows the field.
    ``progress_every``: print a line to stderr every that many steps (long runs).
    ``gun``: (``DiodeGun``, rebuild) for a voltage ramp; ``rebuild(beam)`` gives the
    Setup for a new cavity beam. The beam then follows the ramped voltage and
    current (energy, α, depression), and on each rebuild the field is rescaled
    so that its physical energy density stays continuous. Without it, a current
    ramp changes only the drive (the beam's energy and α stay the Setup's).
    """
    import sys
    import time

    t_wall = time.perf_counter()
    ramp = ramp or Ramp()
    g = _Grid(st, st.omega_cold if omega0 is None else omega0)
    A = np.asarray(A0, dtype=complex).copy()
    A_old = None                      # the field one step back (BDF2)
    if dt_s is None:
        dt_s = _field_time(st, g, A) / 10
    lefts = {}

    def left_for(c):
        if c not in lefts:
            lefts[c] = _left(g, dt_s, c)
        return lefts[c]

    beam = st.beam
    el_per_perp = float(beam.electronic_efficiency(1.0))
    n_steps = int(np.ceil(t_end_s / dt_s))
    v_acc = gun[0].p.voltage_v if gun else None
    built = (v_acc, beam.current_a)          # (V, I) the Setup was built for
    rec_v = []

    def energy_density(st_, g_):
        """Physical stored energy per |A|² per unit z (up to a constant)."""
        c_p = 2 * st_.beam.voltage_v * float(st_.beam.electronic_efficiency(1.0)) / g_.k_per_amp
        return c_p * g_.gamma_t * g_.s
    rec = {k: [] for k in ("t", "i", "b", "f", "rf", "dif", "ohm", "el", "peak", "err")}
    t = 0.0
    W_prev = None
    since_track, turn = TRACK_STEPS // 2, 0.0   # updates fall between records
    for step in range(n_steps + 1):
        cur, b = ramp.at(t, built[1] if gun else beam.current_a, b_t)
        if gun:
            v_now = ramp.voltage(t, gun[0].p.voltage_v)
            moved = abs(v_now / built[0] - 1) > REBUILD_TOL or abs(cur / built[1] - 1) > REBUILD_TOL
            settled = t >= ramp.t[-1] and (v_now, cur) != built     # the ramp's end values
            if moved or settled:
                st_new = gun[1](gun[0].beam(v_now, cur))
                g_new = _Grid(st_new, g.omega)
                k = np.sqrt(energy_density(st, g) / energy_density(st_new, g_new))
                A = _regrid(st.z, A, st_new.z) * k      # the ζ grid moves with the beam
                A_old = None if A_old is None else _regrid(st.z, A_old, st_new.z) * k
                st, g, beam = st_new, g_new, st_new.beam
                el_per_perp = float(beam.electronic_efficiency(1.0))
                lefts.clear()
                built = (v_now, cur)
                W_prev = None
        K = g.k_per_amp * cur
        if beam_on:
            S, eta, _ = electrons(st, g, A, b, cur)
        else:
            S, eta = np.zeros_like(A), 0.0
        # bookkeeping at time t
        W = float(np.trapezoid(abs(A) ** 2, dx=g.h))
        flux = g.k_out.real * abs(A[-1]) ** 2 + g.k_in.real * abs(A[0]) ** 2
        ohm = float(np.trapezoid(g.kap2.imag * abs(A) ** 2, dx=g.h))
        gain = float(np.trapezoid((np.conj(A) * K * S).imag, dx=g.h))
        if step % record_every == 0 or step == n_steps:
            c_p = beam.voltage_v * cur * el_per_perp / (K / 2) if K else 0.0
            # (the ζ scale moves with the carrier: no balance across an update)
            dWdt = np.nan if W_prev is None or W_prev[2] != g.omega else \
                (W - W_prev[0]) / (t - W_prev[1])
            bal = gain - flux - ohm - g.gamma_t / 2 * dWdt
            rec["t"].append(t), rec["i"].append(cur), rec["b"].append(b)
            rec_v.append(built[0] if gun else np.nan)
            rec["f"].append(g.omega / (2 * np.pi)), rec["el"].append(eta * el_per_perp)
            rec["rf"].append(eta * el_per_perp * beam.voltage_v * cur)
            rec["dif"].append(c_p * flux), rec["ohm"].append(c_p * ohm)
            rec["peak"].append(float(abs(A).max()))
            rec["err"].append(abs(bal) / max(abs(gain), flux + ohm, 1e-300))
        W_prev = (W, t, g.omega)
        if step == n_steps:
            break
        if progress_every and step and step % progress_every == 0:
            el = time.perf_counter() - t_wall
            print(f"timedep: step {step}/{n_steps} ({100 * step / n_steps:.0f} percent), "
                  f"t {t * 1e9:.0f} ns, B {b:.4f} T, P {eta * el_per_perp * beam.voltage_v * cur / 1e6:.3f} MW, "
                  f"{el / 60:.1f} min, about {el / step * (n_steps - step) / 60:.0f} min left",
                  file=sys.stderr, flush=True)
        cur1, b1 = ramp.at(t + dt_s, built[1] if gun else beam.current_a, b_t)
        if gun:
            cur1 = cur      # the beam was built for this step's current
        K1 = g.k_per_amp * cur1
        a = 1j * g.gamma_t / dt_s
        if A_old is None:              # backward Euler
            c, hist, A_ext = 1.0, a * A, A
        else:                          # BDF2
            c, hist, A_ext = 1.5, a * (2.0 * A - 0.5 * A_old), 2.0 * A - A_old
        m = left_for(c)
        if beam_on:
            S_e, _, _ = electrons(st, g, A_ext, b1, cur1)
            A_p = solve_banded((1, 1), m, hist + K1 * S_e)
            S_p, _, _ = electrons(st, g, A_p, b1, cur1)
            A_new = solve_banded((1, 1), m, hist + K1 * S_p)
        else:
            A_new = solve_banded((1, 1), m, hist)
        # carrier: the envelope's mean turning rate, weighted by |A|² over the
        # profile and averaged over TRACK_STEPS steps (e^{−iδt}: δ = −rate)
        if track:
            turn += np.angle(np.vdot(A, A_new))
            since_track += 1
            if since_track >= TRACK_STEPS:
                rate = turn / (since_track * dt_s)
                if abs(rate) * dt_s > 1e-9:
                    g = _Grid(st, g.omega - rate)
                    lefts.clear()
                since_track, turn = 0, 0.0
        A_old, A = A, A_new
        t += dt_s
    return TimeSeries(
        t=np.array(rec["t"]), current_a=np.array(rec["i"]), b_t=np.array(rec["b"]),
        frequency_hz=np.array(rec["f"]), power_rf_w=np.array(rec["rf"]),
        power_diffracted_w=np.array(rec["dif"]), power_ohmic_w=np.array(rec["ohm"]),
        eta_el=np.array(rec["el"]), field_peak=np.array(rec["peak"]),
        energy_error=np.array(rec["err"]), z=st.z.copy(), field_profile=A,
        steps=n_steps, dt_s=float(dt_s), voltage_v=np.array(rec_v))


def _regrid(z_old, A, z_new):
    """Complex field from one grid to another (cubic in z)."""
    from scipy.interpolate import CubicSpline

    if z_old.size == z_new.size and np.allclose(z_old, z_new):
        return A
    return CubicSpline(z_old, A.real)(z_new) + 1j * CubicSpline(z_old, A.imag)(z_new)


def _field_time(st, g, A):
    """Q/ω of the cold field shape A: stored over radiated plus wall power."""
    W = float(np.trapezoid(abs(A) ** 2, dx=g.h))
    lost = g.k_out.real * abs(A[-1]) ** 2 + float(np.trapezoid(g.kap2.imag * abs(A) ** 2, dx=g.h))
    q = (g.k0 / g.s) ** 2 * W / max(lost, 1e-300)
    return q / g.omega


def setup_for(p, n_electrons=128, steps_per_unit=3.0, spread_classes=None, spread_phases=None):
    """(Setup, Coupled) for a chain parameter set, as MUGS-3 builds them
    (cold mode from the chain's cavity stage, the cavity beam after the
    depression and any neutralisation, the wall loss, the electron model and
    the spread)."""
    from . import chain, selfconsistent

    res = chain.run_chain(p, ("cavity",))
    if res.errors:
        raise RuntimeError(f"cavity stage failed: {res.errors}")
    ctx = res.context
    kw = dict(n_electrons=n_electrons, steps_per_unit=steps_per_unit,
              conductivity=ctx["conductivity"], electron_model=p.electron_model)
    if p.velocity_spread > 0:
        kw.update(velocity_spread=p.velocity_spread,
                  n_spread=spread_classes or chain.SC_SPREAD_CLASSES,
                  distribution=p.spread_distribution,
                  n_electrons=spread_phases or chain.SC_SPREAD_PHASES)
    return selfconsistent.setup(ctx["beam"], ctx["mode"], **kw)


def gun_for(p, n_electrons=128, steps_per_unit=3.0, spread_classes=None, spread_phases=None):
    """(DiodeGun, rebuild) for a voltage ramp: ``rebuild(beam)`` is the Setup of
    the chain's cold mode for another cavity beam, built as ``setup_for``."""
    from . import chain, selfconsistent

    res = chain.run_chain(p, ("cavity",))
    if res.errors:
        raise RuntimeError(f"cavity stage failed: {res.errors}")
    ctx = res.context
    kw = dict(n_electrons=n_electrons, steps_per_unit=steps_per_unit,
              conductivity=ctx["conductivity"], electron_model=p.electron_model)
    if p.velocity_spread > 0:
        kw.update(velocity_spread=p.velocity_spread,
                  n_spread=spread_classes or chain.SC_SPREAD_CLASSES,
                  distribution=p.spread_distribution,
                  n_electrons=spread_phases or chain.SC_SPREAD_PHASES)
    mode = ctx["mode"]
    return DiodeGun(p), (lambda beam: selfconsistent.setup(beam, mode, **kw)[0])


# --------------------------------------------------------------------------- #
# Run files and result records (R27)
# --------------------------------------------------------------------------- #
RUN_KEYS = {"name", "tube", "params", "b_t", "t_end_ns", "dt_fraction", "seed",
            "record_every", "ramp", "spread_phases"}


@dataclass(frozen=True)
class RunSpec:
    """A time-dependent run: a chain parameter set, a field, a duration and a
    ramp (``timedep/*.toml``, ``python -m mugs timedep``)."""

    name: str
    params: object                 # GyrotronParams
    b_t: float
    t_end_s: float
    ramp_t_s: tuple = (0.0,)
    ramp_current_a: tuple | None = None
    ramp_b_t: tuple | None = None
    ramp_voltage_v: tuple | None = None   # with the diode-gun model (DiodeGun)
    dt_fraction: float = 0.1       # time step / the cold field time Q/ω
    seed: float = 1e-3             # peak |A| of the initial cold-mode-shaped field
    record_every: int = 20
    spread_phases: int | None = None   # phases per spread class (default the chain's 64)

    def settings(self) -> dict:
        return dict(b_t=self.b_t, t_end_s=self.t_end_s, ramp_t_s=list(self.ramp_t_s),
                    ramp_current_a=None if self.ramp_current_a is None else list(self.ramp_current_a),
                    ramp_b_t=None if self.ramp_b_t is None else list(self.ramp_b_t),
                    **({"ramp_voltage_v": list(self.ramp_voltage_v)} if self.ramp_voltage_v else {}),
                    dt_fraction=self.dt_fraction, seed=self.seed,
                    **({"spread_phases": self.spread_phases} if self.spread_phases else {}))

    def digest(self) -> str:
        """Record id: the run's name, the parameters' digest (inputs and chain
        version) and the run settings. The name is in it so that two run files
        never share a record (parallel workers would write the same one)."""
        import hashlib
        import json

        blob = json.dumps({"name": self.name, "p": self.params.digest(),
                           "timedep": self.settings()}, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()[:16]


def load_run(path) -> RunSpec:
    """Read a run file. Keys: name, tube (catalogue id or "w7x"), params (overrides),
    b_t (default the preset's), t_end_ns, dt_fraction, seed, record_every,
    spread_phases, and [ramp] with t_ns and current_a, b_t and/or voltage_kv
    lists (piecewise linear; a voltage ramp moves the beam through ``DiodeGun``)."""
    import tomllib
    from pathlib import Path

    from .results import params_from_dict

    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    if extra := set(data) - RUN_KEYS:
        raise ValueError(f"unknown run key(s): {', '.join(sorted(extra))}")
    for k in ("name", "t_end_ns"):
        if k not in data:
            raise ValueError(f"a run file needs {k!r}")
    tube = data.get("tube", "w7x")
    if tube == "w7x":
        from .chain import w7x_params

        p = w7x_params()
    else:
        from .catalogue import preset

        p = preset(tube).params
    if data.get("params"):
        p = params_from_dict(data["params"], p)
    ramp = data.get("ramp", {})
    if extra := set(ramp) - {"t_ns", "current_a", "b_t", "voltage_kv"}:
        raise ValueError(f"unknown ramp key(s): {', '.join(sorted(extra))}")
    t = tuple(1e-9 * float(x) for x in ramp.get("t_ns", [0.0]))
    for k in ("current_a", "b_t", "voltage_kv"):
        if k in ramp and len(ramp[k]) != len(t):
            raise ValueError(f"ramp {k} needs one value per t_ns")
    return RunSpec(
        name=str(data["name"]), params=p, b_t=float(data.get("b_t", p.b_cavity_t)),
        t_end_s=1e-9 * float(data["t_end_ns"]), ramp_t_s=t,
        ramp_current_a=tuple(map(float, ramp["current_a"])) if "current_a" in ramp else None,
        ramp_b_t=tuple(map(float, ramp["b_t"])) if "b_t" in ramp else None,
        ramp_voltage_v=tuple(1e3 * float(x) for x in ramp["voltage_kv"]) if "voltage_kv" in ramp
        else None,
        dt_fraction=float(data.get("dt_fraction", 0.1)), seed=float(data.get("seed", 1e-3)),
        record_every=int(data.get("record_every", 20)),
        spread_phases=int(data["spread_phases"]) if "spread_phases" in data else None)


def run_spec(spec: RunSpec):
    """Run a spec; returns a ``chain.ChainResult`` (stage "timedep") for ``results``."""
    import os
    import time

    from .chain import ChainResult

    t0 = time.perf_counter()
    st, cp = setup_for(spec.params, spread_phases=spec.spread_phases)
    A0 = seed_profile(st, cp, spec.seed)
    dt = _field_time(st, _Grid(st, st.omega_cold), A0) * spec.dt_fraction
    ramp = Ramp(spec.ramp_t_s, spec.ramp_current_a, spec.ramp_b_t, spec.ramp_voltage_v)
    gun = None
    if spec.ramp_voltage_v:
        gun = gun_for(spec.params, spread_phases=spec.spread_phases)
        i0, _ = ramp.at(0.0, spec.params.current_a, spec.b_t)
        z_preset = st.z
        st = gun[1](gun[0].beam(ramp.voltage(0.0, spec.params.voltage_v), i0))
        A0 = _regrid(z_preset, A0, st.z)          # the seed on the ramp start's grid
    ts = run(st, spec.b_t, spec.t_end_s, A0, dt_s=dt, ramp=ramp, gun=gun,
             record_every=spec.record_every,
             progress_every=int(os.environ.get("MUGS_PROGRESS_EVERY", "1000")))
    res = ChainResult(params=spec.params)
    s, a = res.scalars, res.arrays
    s.update(td_power_rf_w=float(ts.power_rf_w[-1]),
             td_power_diffracted_w=float(ts.power_diffracted_w[-1]),
             td_power_ohmic_w=float(ts.power_ohmic_w[-1]),
             td_frequency_hz=float(ts.frequency_hz[-1]), td_eta_el=float(ts.eta_el[-1]),
             td_b_t_end=float(ts.b_t[-1]), td_current_a_end=float(ts.current_a[-1]),
             td_t_end_s=float(ts.t[-1]), td_dt_s=ts.dt_s, td_steps=float(ts.steps),
             td_electrons=float(st.n_electrons),
             td_energy_error_max=float(np.nanmax(ts.energy_error[1:])) if ts.t.size > 1 else 0.0)
    a.update(td_t=ts.t, td_b=ts.b_t, td_current=ts.current_a, td_frequency=ts.frequency_hz,
             td_power_rf=ts.power_rf_w, td_power_diffracted=ts.power_diffracted_w,
             td_power_ohmic=ts.power_ohmic_w, td_eta_el=ts.eta_el,
             td_z=ts.z, td_field_abs=np.abs(ts.field_profile))
    if gun:
        a["td_voltage"] = ts.voltage_v
        s["td_voltage_v_end"] = float(ts.voltage_v[-1])
    res.timings["timedep"] = time.perf_counter() - t0
    return res


def svgs(res) -> dict:
    """Plots of a time-dependent record: power and frequency against time, and
    power against B when the field was swept."""
    from .plots import _fig, to_svg

    a = res.arrays
    t = a["td_t"] * 1e9
    out = {}
    fig, ax = _fig("Time-dependent run (MUGS-4 P2)", "time [ns]", "power [MW]")
    ax.plot(t, a["td_power_rf"] / 1e6, label="given by the beam")
    ax.plot(t, a["td_power_diffracted"] / 1e6, label="leaving the cavity")
    ax.legend(loc="best", fontsize=8)
    out["td_power"] = to_svg(fig)
    fig, ax = _fig("Frequency (the carrier follows the field)", "time [ns]", "frequency [GHz]")
    ax.plot(t, a["td_frequency"] / 1e9)
    out["td_frequency"] = to_svg(fig)
    if "td_voltage" in a:
        fig, ax = _fig("Voltage ramp", "time [ns]", "accelerating voltage [kV]")
        ax.plot(t, a["td_voltage"] / 1e3)
        out["td_voltage"] = to_svg(fig)
    if np.ptp(a["td_b"]) > 0:
        fig, ax = _fig("Field sweep", "B [T]", "power given by the beam [MW]")
        ax.plot(a["td_b"], a["td_power_rf"] / 1e6)
        out["td_sweep"] = to_svg(fig)
    fig, ax = _fig("Final field profile", "z [mm]", "|A| (normalised)")
    ax.plot(a["td_z"] * 1e3, a["td_field_abs"])
    out["td_profile"] = to_svg(fig)
    return out


def prune_runs(specs, out, log=print) -> list[str]:
    """Remove records under ``out`` named like one of ``specs`` but with another id
    (an older chain version or changed settings), as ``sweep.prune_sweep`` does."""
    import json
    import shutil
    from pathlib import Path

    from .results import RECORD_ID

    keep = {sp.digest() for sp in specs}
    names = {sp.name for sp in specs}
    removed = []
    out = Path(out)
    if not out.is_dir():
        return removed
    for entry in sorted(out.iterdir()):
        if not (entry.is_dir() and RECORD_ID.match(entry.name)) or entry.name in keep:
            continue
        try:
            meta = json.loads((entry / "outputs.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if (meta.get("sweep") or {}).get("name") not in names or "timedep" not in meta.get("stages", []):
            continue
        gone = out / f".{entry.name}.pruned"
        entry.rename(gone)
        shutil.rmtree(gone, ignore_errors=True)
        removed.append(entry.name)
        log(f"pruned {entry.name}")
    return removed


def run_file_job(args) -> str:
    """One run file into a results directory: ``(path, out, force)`` → a summary
    line (``python -m mugs timedep``; a module-level function so that spawned
    worker processes can import it)."""
    path, out, force = args
    from .results import record_path, write_record

    spec = load_run(path)
    rid = spec.digest()
    if not force and (record_path(out, rid) / "outputs.json").is_file():
        return f"{rid}  {spec.name}: already recorded"
    res = run_spec(spec)
    write_record(res, out, svgs(res), sweep={"name": spec.name, "axes": []}, rid=rid)
    s = res.scalars
    return (f"{rid}  {spec.name}: {s['td_power_rf_w'] / 1e6:.4f} MW at "
            f"{s['td_frequency_hz'] / 1e9:.5f} GHz ({res.timings['timedep']:.0f} s)")
