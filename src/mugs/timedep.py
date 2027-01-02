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

from dataclasses import dataclass, field, replace

import numpy as np
from scipy.linalg import solve_banded
from scipy.special import jv

from . import relativistic
from .constants import C, E_CHARGE, M_E
from .modes import chi_prime
from .selfconsistent import SQRT_PI_8, Setup, _ax, _kz_branch, _rk4_update, _s


TRACK_STEPS = 10   # carrier update interval [steps]
TRACK_FLOOR = 1e-3   # multimode: carriers of modes below this fraction of the strongest stay put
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
    ``perp_exponent`` k generalises this to p⊥ ∝ V^k, for a gun whose optics
    give α(V) differently: KIT's ESRAY values along W7-X SN6's voltage sweep
    follow k = 1.267 to 0.15 percent (schlaich2015timedependent Fig. 3.1).
    The space-charge depression follows ``beam.space_charge_depression``
    (iterated with α), scaled so that at the preset's voltage and current it is
    the preset's ``depression_v``; the preset's neutralisation is then applied
    (``beam.neutralise``). At the preset's (V, I) this is the chain's beam.
    """

    def __init__(self, p, perp_exponent=1.0):
        from .gun import KnownPoint

        self.p = p
        self.known = KnownPoint(p, perp_exponent)
        self.perp_exponent = self.known.perp_exponent

    def beam(self, voltage_v, current_a):
        from .beam import neutralise
        from .interaction import Beam

        dep, a = self.known.at(voltage_v, current_a)
        dep_c, a_c = neutralise(voltage_v, dep, a, self.p.neutralisation)
        return Beam(voltage_v - dep_c, a_c, self.p.beam_radius_m, current_a)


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
                k = np.sqrt(_energy_density(st, g) / _energy_density(st_new, g_new))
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


def _cold_loss(st):
    """Power the cold mode loses (ends and wall) per ∫|A|²dζ, in the units of ``flux``,
    times s² (then the same for every beam of a voltage ramp): Im λ of the slowest mode
    of the empty cavity, L A = λ A (inverse iteration)."""
    from scipy.sparse.linalg import splu
    from scipy.sparse import diags

    g = _Grid(st, st.omega_cold)
    diag, up, lo = _operator(g)
    lu = splu(diags([lo, diag, up], [-1, 0, 1], format="csc"))
    v, lam = np.sin(np.pi * (np.arange(diag.size) + 1) / (diag.size + 1)).astype(complex), 0.0
    for _ in range(50):
        w = lu.solve(v)
        last, lam = lam, np.vdot(w, v) / np.vdot(w, w)
        v = w / np.linalg.norm(w)
        if abs(lam - last) < 1e-10 * abs(lam):
            break
    return float(lam.imag) * g.s**2


def _energy_density(st, g):
    """Physical stored energy per |A|² per unit z (up to a constant), to keep the
    field's energy continuous when a voltage ramp rebuilds the beam."""
    c_p = 2 * st.beam.voltage_v * float(st.beam.electronic_efficiency(1.0)) / g.k_per_amp
    return c_p * g.gamma_t * g.s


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


def _no_coarser(kw, ref_beam, beam, mode):
    """Setup keywords for ``beam`` whose z grid is no coarser than ``ref_beam``'s.

    MUGS-3's grid is set in ζ (``steps_per_unit``), and dζ/dz ∝ β⊥²: in a
    voltage ramp from far below the operating point (W7-X from 25 kV, α 0.4)
    the grid would fall to 17 nodes over the cavity, coarser than a wavelength,
    and the field equation diverges. The step per unit ζ is raised so that the
    grid in z stays the preset beam's (or finer)."""
    from .selfconsistent import _s

    w = float(mode.omega.real)
    f = max(1.0, _s(ref_beam, w) / _s(beam, w))
    return {**kw, "steps_per_unit": kw["steps_per_unit"] * f}


def gun_for(p, n_electrons=128, steps_per_unit=3.0, spread_classes=None, spread_phases=None,
            perp_exponent=1.0):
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
    return DiodeGun(p, perp_exponent), (
        lambda beam: selfconsistent.setup(beam, mode, **_no_coarser(kw, ctx["beam"], beam, mode))[0])


# --------------------------------------------------------------------------- #
# Several modes at once (M8 P3, R26)
# --------------------------------------------------------------------------- #
def azimuthal_index(st: Setup) -> int:
    """ℓ: the field of the mode, seen from an electron whose guiding centre sits
    at azimuth ψ, carries e^{iℓψ} (Graf's addition theorem for the synchronous
    term: ℓ = m − n co-rotating, −(m + n) counter-rotating)."""
    return st.m - st.n if st.rotation == "co" else -(st.m + st.n)


def default_angles(sts) -> int:
    """Guiding-centre angles for a mode list: 1 for one mode, else the smallest
    prime from 7 that divides no difference of the modes' ℓ. Over N evenly
    spaced angles Σ e^{i d ψ} vanishes unless N divides d, so the modes' cross
    terms cancel exactly up to order N − 1 in the fields, as in a beam uniform
    in ψ; cross-saturation (|A_j|² on mode i) has no ψ dependence and is kept.
    The first term left is of order N: with 5 angles an established field of
    0.07 held a suppressed mode at 1e-5 (W7-X, TE25,9 over TE28,8), with 7 at
    about 1e-8. Modes with the same ℓ (TE28,8 and TE28,7 co) see a beamlet with
    the same e^{iℓψ}: their cross terms do not depend on ψ, so they couple
    through the beam as they do in any beam, and every angle gives the same
    result for them."""
    ells = sorted(set(azimuthal_index(st) for st in sts))
    if len(ells) == 1:
        return 1
    diffs = {abs(a - b) for a in ells for b in ells if a != b}
    n = 7
    while any(d % n == 0 for d in diffs) or any(n % q == 0 for q in range(2, int(n**0.5) + 1)):
        n += 1
    return n


def shifted_factor(st: Setup, psi, shift_m):
    """The mode's field at the guiding centres of a beam displaced parallel to the axis.

    A guiding centre at the beam's own azimuth ψ sits at ρ e^{iφ} = d + R_b e^{iψ} from
    the cavity axis, where the synchronous field is J_ℓ(k⊥ρ) e^{iℓφ}. Returned relative to
    the concentric beam's J_ℓ(k⊥R_b), which the normalised current holds: e^{iℓψ} for
    d = 0. Equal to the Graf sum over q of [@dumbrajs2013misalignment], without cutting
    it. k⊥ is taken where ``couple`` takes it; a tilt is not modelled."""
    ell = azimuthal_index(st)
    k = chi_prime(st.m, st.p) / st.coupling_radius
    x = shift_m + st.beam.radius_m * np.exp(1j * np.asarray(psi, dtype=float))
    j0 = float(jv(abs(ell), k * st.beam.radius_m))
    return jv(abs(ell), k * np.abs(x)) / j0 * np.exp(1j * ell * np.angle(x))


def shifted_angles(sts, shift_m) -> int:
    """Guiding-centre angles for a displaced beam. ``shifted_factor`` spreads e^{iℓψ} over
    ℓ ± q with weights J_q(k⊥d), negligible beyond q ≈ k⊥d + 3, so a product of two modes'
    factors has harmonics (ℓ_i − ℓ_j) ± w, w = 2(k⊥d + 3). N angles alias harmonic jN to
    zero: take the smallest N above w that puts no multiple inside any of these bands
    (besides zero itself)."""
    k = max(chi_prime(s.m, s.p) / s.coupling_radius for s in sts)
    w = int(np.ceil(2 * (k * abs(shift_m) + 3)))
    ells = [azimuthal_index(s) for s in sts]
    diffs = {abs(a - b) for a in ells for b in ells}
    n = max(w + 1, default_angles(sts))
    while any(j * n <= d + w for d in diffs for j in range(1, (d + w) // n + 1) if j * n >= d - w):
        n += 1
    return n


def electrons_multi(sts, gs, As, b_t, theta, n_angles, shift_m=0.0):
    """Push the ensemble through several frozen fields (``electrons`` for one).

    The ensemble is ``sts[0]``'s (phases, spread, electron model) at each of
    ``n_angles`` guiding-centre angles ψ. The electrons' phase is taken against
    the first mode's carrier; mode k's field reaches an electron with
    e^{i(ℓ_k ψ − Θ_k − (Δ_k − Δ_0) ζ)}: Θ_k = ∫(ω_k − ω_0) dt between the carriers,
    and the detuning difference carries the beat accumulated in transit, ζ from
    the gun end. In ζ of the first mode the drive is weighted by s_k / s_0.
    Relativistic electrons: the RF magnetic term takes each mode's dA/dζ_k with
    the same factors (the beat's own z derivative left out, and the Bessel
    factors are the first mode's: both small against the drive).

    ``shift_m``: the beam's axis is displaced by this much from the cavity's. Each beamlet
    then sees mode k with ``shifted_factor`` in place of e^{iℓ_k ψ}, in the drive and,
    conjugated, in the source, so energy is conserved.

    Returns ([S_k] on all nodes, η⊥, η⊥ per electron), each S_k without K_k.
    """
    st, g0 = sts[0], gs[0]
    n, beam = st.n, st.beam
    h = 2 * g0.h
    steps = (As[0].size - 1) // 2
    ne = st.n_electrons
    u0 = np.ones(ne) if st.u0 is None else st.u0
    w = np.ones(ne) if st.w is None else st.w
    n_phase = ne // np.unique(u0).size
    th0 = 2 * np.pi * (np.arange(ne) % n_phase) / n_phase
    u0, w, th0 = (np.tile(x, n_angles) for x in (u0, w, th0))
    psi = np.repeat(2 * np.pi * np.arange(n_angles) / n_angles, ne)
    # entry phases relative to the strongest mode's field as each beamlet sees it
    # (phase at the gun end plus ℓ ψ), as in ``electrons``: every beamlet is then
    # an exact rotated copy for that mode, and its current cancels exactly in the
    # others' sources. With a common phase set the discrete ensemble is not
    # rotation symmetric and leaks (an established TE25,9 held TE28,8 at 3e-4
    # with 64 phases when the phases followed the weaker mode)
    d = int(np.argmax([abs(A).max() for A in As]))
    if shift_m:
        ang = [shifted_factor(s, psi, shift_m) for s in sts]
        turn = np.angle(ang[d])
    else:
        ang = [np.exp(1j * azimuthal_index(s) * psi) for s in sts]
        turn = azimuthal_index(sts[d]) * psi
    phi = float(np.angle(As[d][0])) - theta[d] + turn
    a = (u0 * np.exp(1j * (th0 + phi) / n)).astype(complex)
    rel = st.electron_model == "relativistic"
    cold = st.u0 is None or st.velocity_spread == 0
    delta = g0.delta(st, b_t)
    zeta = np.arange(As[0].size) * g0.h
    # per mode: angle factor ``ang`` (per electron, above) and node factor (per node)
    beat = [np.exp(-1j * (th + (g.delta(s, b_t) - delta) * zeta))
            for s, g, th in zip(sts, gs, theta)]
    node = [(g.s / g0.s) * f for g, f in zip(gs, beat)]
    fields = [A * f for A, f in zip(As, node)]
    if rel:
        rk = relativistic.Constants(n, beam.beta_perp, beam.beta_par)
        dfields = [np.gradient(A, g.h, edge_order=2) * f for A, g, f in zip(As, gs, node)]
        a = (a, (1.0 / w).astype(float))
    ik = 1j * (delta - u0**2) / n

    def eff(fs, j):
        out = fs[0][j] * ang[0]
        for f, an in zip(fs[1:], ang[1:]):
            out = out + f[j] * an
        return out

    def rhs(j, e):
        A_e = eff(fields, j)
        if rel:
            da, dq, c = relativistic.rhs(rk, delta, A_e, eff(dfields, j), e[0], e[1])
            return (da, dq), c
        drive = A_e if n == 1 else A_e * np.conj(e) ** (n - 1)
        da = e * (ik + (1j / n) * (e.real**2 + e.imag**2)) - 1j * drive
        if cold:
            return da, e**n
        return w * da, w * e**n

    m = len(sts)
    src = np.zeros((m, As[0].size), dtype=complex)
    conj_ang = [np.conj(an) for an in ang]

    def deposit(j, c):
        for k in range(m):
            src[k, j] = (c * conj_ang[k]).mean() * np.conj(beat[k][j])

    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(steps):
            c1, s1 = rhs(2 * k, a)
            deposit(2 * k, s1)
            c2, _ = rhs(2 * k + 1, _ax(a, h / 2, c1))
            c3, _ = rhs(2 * k + 1, _ax(a, h / 2, c2))
            c4, _ = rhs(2 * k + 2, _ax(a, h, c3))
            a = _rk4_update(a, h, c1, c2, c3, c4)
        _, s_end = rhs(2 * steps, a)
        deposit(2 * steps, s_end)
        src[:, 1::2] = 0.5 * (src[:, 0:-1:2] + src[:, 2::2])
        u_each = relativistic.u_of(rk, a[0], a[1]) if rel else u0**2 - (a.real**2 + a.imag**2)
    return list(src), float(np.mean(u_each)), u_each


@dataclass
class MultiSeries:
    """A multimode run's history; per-mode arrays are (records, modes)."""

    labels: list
    t: np.ndarray
    current_a: np.ndarray
    b_t: np.ndarray
    frequency_hz: np.ndarray        # each mode's carrier
    power_w: np.ndarray             # given by the beam to each mode
    power_diffracted_w: np.ndarray
    power_ohmic_w: np.ndarray
    field_peak: np.ndarray          # max |A_k|
    power_rf_w: np.ndarray          # given by the beam in all (η_el V I)
    eta_el: np.ndarray
    energy_error: np.ndarray        # relative error of the summed power balance
    z: np.ndarray = field(repr=False, default=None)
    field_profiles: list = field(repr=False, default=None)
    steps: int = 0
    dt_s: float = 0.0
    n_angles: int = 1
    voltage_v: np.ndarray = field(repr=False, default=None)   # with a gun model


def run_modes(sts, b_t, t_end_s, A0s, dt_s=None, ramp: Ramp | None = None, track=True,
              record_every=1, beam_on=True, omega0s=None, n_angles=None,
              progress_every=None, gun=None, rebuild_tol=REBUILD_TOL,
              floor_w=0.0, shift_m=0.0) -> MultiSeries:
    """Advance several modes of one cavity together (BDF2, as ``run``).

    ``sts``: one Setup per mode on a common z grid (``setups_for``); the first
    gives the electrons and the reference carrier. Each mode keeps its own
    carrier (``track``), radiation ends, wall loss and normalised current K_k;
    the beam couples them (``electrons_multi``). With one mode and one angle this
    is ``run`` step for step. ``n_angles``: guiding-centre angles
    (``default_angles``). ``dt_s``: default a tenth of the shortest cold field
    time among the modes. ``gun``: (``DiodeGun``, rebuild) from ``modes_gun_for``
    for a voltage ramp, as in ``run``: every mode's Setup is rebuilt for the new
    beam and each field keeps its physical energy. ``rebuild_tol``: relative
    change of V or I that rebuilds the beam (default ``REBUILD_TOL``; a long
    ramp with many modes may take 1e-3, where a rebuild moves Δ by about 1e-3).

    ``floor_w``: a noise floor [W], in the power a mode's stored energy would lose
    as the cold mode (``_cold_loss``). Not its outgoing power: under a strong mode that
    can pass through zero while the mode has a field, and lifting it to the floor
    then multiplied the field by up to 67 in one step (before chain 0.9.7;
    research/NOTES_MUGS4.md). A mode below the floor
    is rescaled to it (its field and the previous step's together, so the time
    stepping sees no jump). Without it a mode that decays for a microsecond
    early in a ramp (e^{−ωt/2Q}, about e^{−500} at 140 GHz) leaves round-off
    and can never start; real tubes and EURIDICE keep every mode at shot-noise
    level (10–100 W in schlaich2015timedependent Fig. 3.6). A sequence gives each
    mode its own floor (a noise draw, ``tools/mit_seed_batch.py``).

    ``shift_m``: parallel displacement of the beam's axis [m] (``electrons_multi``);
    ``n_angles`` is then ``shifted_angles`` unless given.
    """
    import sys
    import time

    t_wall = time.perf_counter()
    ramp = ramp or Ramp()
    m = len(sts)
    floors = np.broadcast_to(np.asarray(floor_w, dtype=float), (m,))
    if (floors < 0).any():
        raise ValueError("floor_w must be >= 0")
    if any(s.z.size != sts[0].z.size or not np.allclose(s.z, sts[0].z) for s in sts):
        raise ValueError("the modes need a common z grid (setups_for)")
    if shift_m and any(s.coupling_radius is None for s in sts):
        raise ValueError("shift_m needs Setups with a coupling radius (selfconsistent.setup)")
    if n_angles is None:
        n_angles = shifted_angles(sts, shift_m) if shift_m else default_angles(sts)
    n_angles = int(n_angles)
    gs = [_Grid(s, s.omega_cold if omega0s is None else w0)
          for s, w0 in zip(sts, omega0s or [None] * m)]
    As = [np.asarray(A, dtype=complex).copy() for A in A0s]
    As_old = None
    if dt_s is None:
        dt_s = min(_field_time(s, g, A if np.any(A) else seed_profile_like(s))
                   for s, g, A in zip(sts, gs, As)) / 10
    lefts = [{} for _ in range(m)]

    def left_for(k, c):
        if c not in lefts[k]:
            lefts[k][c] = _left(gs[k], dt_s, c)
        return lefts[k][c]

    beam = sts[0].beam
    el_per_perp = float(beam.electronic_efficiency(1.0))
    n_steps = int(np.ceil(t_end_s / dt_s))
    theta = np.zeros(m)
    keys = ("t", "i", "b", "f", "pk", "dif", "ohm", "peak", "rf", "el", "err")
    rec = {k: [] for k in keys}
    t = 0.0
    W_prev = None
    cold_loss = [_cold_loss(s) for s in sts] if floors.any() else None
    since_track, turn = TRACK_STEPS // 2, np.zeros(m)
    built = (gun[0].p.voltage_v if gun else None, beam.current_a)
    rec_v = []

    def push(fields, b, cur):
        if beam_on:
            return electrons_multi(sts, gs, fields, b, theta, n_angles, shift_m)
        return [np.zeros_like(A) for A in fields], 0.0, None

    for step in range(n_steps + 1):
        cur, b = ramp.at(t, built[1] if gun else beam.current_a, b_t)
        if gun:
            v_now = ramp.voltage(t, gun[0].p.voltage_v)
            moved = abs(v_now / built[0] - 1) > rebuild_tol or abs(cur / built[1] - 1) > rebuild_tol
            settled = t >= ramp.t[-1] and (v_now, cur) != built
            if moved or settled:
                sts_new = gun[1](gun[0].beam(v_now, cur))
                gs_new = [_Grid(sn, g.omega) for sn, g in zip(sts_new, gs)]
                for k in range(m):
                    f = np.sqrt(_energy_density(sts[k], gs[k]) / _energy_density(sts_new[k], gs_new[k]))
                    As[k] = _regrid(sts[k].z, As[k], sts_new[k].z) * f
                    if As_old is not None:
                        As_old[k] = _regrid(sts[k].z, As_old[k], sts_new[k].z) * f
                sts, gs, beam = sts_new, gs_new, sts_new[0].beam
                el_per_perp = float(beam.electronic_efficiency(1.0))
                for lf in lefts:
                    lf.clear()
                built = (v_now, cur)
                W_prev = None
        Ks = [g.k_per_amp * cur for g in gs]
        Ss, eta, _ = push(As, b, cur)
        W = np.array([float(np.trapezoid(abs(A) ** 2, dx=g.h)) for A, g in zip(As, gs)])
        flux = np.array([g.k_out.real * abs(A[-1]) ** 2 + g.k_in.real * abs(A[0]) ** 2
                         for A, g in zip(As, gs)])
        ohm = np.array([float(np.trapezoid(g.kap2.imag * abs(A) ** 2, dx=g.h))
                        for A, g in zip(As, gs)])
        gain = np.array([float(np.trapezoid((np.conj(A) * K * S).imag, dx=g.h))
                         for A, K, S, g in zip(As, Ks, Ss, gs)])
        if step % record_every == 0 or step == n_steps:
            c_p = np.array([beam.voltage_v * cur * el_per_perp / (K / 2) if K else 0.0 for K in Ks])
            omegas = np.array([g.omega for g in gs])
            dWdt = np.full(m, np.nan) if W_prev is None or np.any(W_prev[2] != omegas) else \
                (W - W_prev[0]) / (t - W_prev[1])
            gam = np.array([g.gamma_t for g in gs])
            bal = c_p * (gain - flux - ohm - gam / 2 * dWdt)
            rec["t"].append(t), rec["i"].append(cur), rec["b"].append(b)
            rec_v.append(built[0] if gun else np.nan)
            rec["f"].append(omegas / (2 * np.pi)), rec["pk"].append(c_p * gain)
            rec["dif"].append(c_p * flux), rec["ohm"].append(c_p * ohm)
            rec["peak"].append([float(abs(A).max()) for A in As])
            rec["rf"].append(eta * el_per_perp * beam.voltage_v * cur)
            rec["el"].append(eta * el_per_perp)
            scale = max(float(np.sum(np.abs(c_p * gain))), float(np.sum(c_p * (flux + ohm))), 1e-300)
            rec["err"].append(abs(float(np.sum(bal))) / scale)
        W_prev = (W, t, np.array([g.omega for g in gs]))
        if step == n_steps:
            break
        if progress_every and step and step % progress_every == 0:
            el = time.perf_counter() - t_wall
            pw = ", ".join(f"{x / 1e6:.3f}" for x in rec["pk"][-1]) if rec["pk"] else ""
            print(f"timedep: step {step}/{n_steps}, t {t * 1e9:.0f} ns, B {b:.4f} T, "
                  f"P [{pw}] MW, {el / 60:.1f} min, about {el / step * (n_steps - step) / 60:.0f} min left",
                  file=sys.stderr, flush=True)
        cur1, b1 = ramp.at(t + dt_s, built[1] if gun else beam.current_a, b_t)
        if gun:
            cur1 = cur      # the beam was built for this step's current
        K1 = [g.k_per_amp * cur1 for g in gs]
        if As_old is None:
            c, hist, ext = 1.0, [1j * g.gamma_t / dt_s * A for g, A in zip(gs, As)], As
        else:
            c = 1.5
            hist = [1j * g.gamma_t / dt_s * (2.0 * A - 0.5 * Ao) for g, A, Ao in zip(gs, As, As_old)]
            ext = [2.0 * A - Ao for A, Ao in zip(As, As_old)]
        # the beat phases at the new time (carriers held over the step)
        theta += np.array([g.omega - gs[0].omega for g in gs]) * dt_s
        mats = [left_for(k, c) for k in range(m)]
        if beam_on:
            S_e, _, _ = push(ext, b1, cur1)
            A_p = [solve_banded((1, 1), mt, hs + K * S) for mt, hs, K, S in zip(mats, hist, K1, S_e)]
            S_p, _, _ = push(A_p, b1, cur1)
            A_new = [solve_banded((1, 1), mt, hs + K * S) for mt, hs, K, S in zip(mats, hist, K1, S_p)]
        else:
            A_new = [solve_banded((1, 1), mt, hs) for mt, hs in zip(mats, hist)]
        if track:
            turn += np.array([np.angle(np.vdot(A, An)) for A, An in zip(As, A_new)])
            since_track += 1
            if since_track >= TRACK_STEPS:
                peaks = np.array([abs(A).max() for A in A_new])
                for k in range(m):
                    if peaks[k] < TRACK_FLOOR * peaks.max():
                        continue       # suppressed: its phase follows the forced response
                    rate = turn[k] / (since_track * dt_s)
                    if abs(rate) * dt_s > 1e-9:
                        gs[k] = _Grid(sts[k], gs[k].omega - rate)
                        lefts[k].clear()
                since_track, turn = 0, np.zeros(m)
        if floors.any() and beam_on:
            for k, g in enumerate(gs):
                K = g.k_per_amp * cur1
                c_p = beam.voltage_v * cur1 * el_per_perp / (K / 2) if K else 0.0
                p_mode = c_p * cold_loss[k] / g.s**2 * float(np.trapezoid(abs(A_new[k]) ** 2, dx=g.h))
                if 0 < p_mode < floors[k]:
                    f = np.sqrt(floors[k] / p_mode)
                    A_new[k] = A_new[k] * f
                    As[k] = As[k] * f
                    W_prev[0][k] *= f * f      # the stored energy at t, as rescaled
        As_old, As = As, A_new
        t += dt_s
    arr = {k: np.array(v) for k, v in rec.items()}
    return MultiSeries(
        labels=[mode_label(s) for s in sts], t=arr["t"], current_a=arr["i"], b_t=arr["b"],
        frequency_hz=arr["f"], power_w=arr["pk"], power_diffracted_w=arr["dif"],
        power_ohmic_w=arr["ohm"], field_peak=arr["peak"], power_rf_w=arr["rf"],
        eta_el=arr["el"], energy_error=arr["err"], z=sts[0].z.copy(), field_profiles=As,
        steps=n_steps, dt_s=float(dt_s), n_angles=n_angles, voltage_v=np.array(rec_v))


def mode_label(st: Setup) -> str:
    """TE28,8 co-rotating, TE-25,9 counter-rotating (``chain.competitor_key``)."""
    return f"TE{'-' if st.rotation == 'counter' else ''}{st.m},{st.p}"


def seed_profile_like(st: Setup):
    """A unit field over the grid, for the field time of a mode started at zero."""
    return np.ones(st.z.size, dtype=complex)


def _modes_builder(p, modes, n_electrons=128, steps_per_unit=3.0, spread_classes=None,
                   spread_phases=None):
    """build(beam) -> [(Setup, Coupled)] for the operating mode and ``modes`` on the
    operating mode's z grid (``setups_for``, ``modes_gun_for``)."""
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
    op = ctx["mode"]
    mds = [(op if (m, pp) == (op.m, op.p) else chain.cavity_mode(ctx["profile"], op, m, pp), rot)
           for m, pp, rot in modes]

    def build(beam):
        kb = _no_coarser(kw, ctx["beam"], beam, op)
        st0, cp0 = selfconsistent.setup(beam, op, **kb)
        out = [(st0, cp0)]
        for md, rot in mds:
            st, cp = selfconsistent.setup(beam, md, rotation=rot, **kb)
            out.append((replace(st, z=st0.z.copy(), radius=md.profile.radius(st0.z)), cp))
        return out

    return build, ctx["beam"]


def setups_for(p, modes, n_electrons=128, steps_per_unit=3.0, spread_classes=None,
               spread_phases=None):
    """[(Setup, Coupled)] for the chain's operating mode followed by ``modes``
    ((m, p, rotation) each, e.g. from ``chain.competitor_candidates``), all on
    the operating mode's z grid. Each other mode is solved in the same cavity
    (``chain.cavity_mode``) and coupled to the same beam with its rotation."""
    build, beam = _modes_builder(p, modes, n_electrons, steps_per_unit, spread_classes,
                                 spread_phases)
    return build(beam)


def modes_gun_for(p, modes, n_electrons=128, steps_per_unit=3.0, spread_classes=None,
                  spread_phases=None, perp_exponent=1.0):
    """(DiodeGun, rebuild) for a voltage ramp with several modes (``run_modes(gun=)``):
    ``rebuild(beam)`` gives the Setups of ``setups_for`` for another cavity beam."""
    build, _ = _modes_builder(p, modes, n_electrons, steps_per_unit, spread_classes,
                              spread_phases)
    return DiodeGun(p, perp_exponent), (lambda beam: [st for st, _ in build(beam)])


# --------------------------------------------------------------------------- #
# Run files and result records (R27)
# --------------------------------------------------------------------------- #
RUN_KEYS = {"name", "tube", "params", "b_t", "t_end_ns", "dt_fraction", "seed",
            "record_every", "ramp", "spread_phases", "modes", "competitors", "n_angles",
            "n_electrons", "perp_exponent", "rebuild_tol", "floor_w"}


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
    modes: tuple = ()              # other modes (m, p, rotation) run with the operating one (P3)
    n_angles: int | None = None    # guiding-centre angles (default ``default_angles``)
    n_electrons: int | None = None     # phases per beamlet without spread (default 128)
    perp_exponent: float = 1.0     # the gun's p⊥ ∝ V^k (DiodeGun), with a voltage ramp
    rebuild_tol: float | None = None   # several modes: beam rebuild tolerance (REBUILD_TOL)
    floor_w: float = 0.0           # several modes: noise floor per mode [W] (run_modes)

    def settings(self) -> dict:
        return dict(b_t=self.b_t, t_end_s=self.t_end_s, ramp_t_s=list(self.ramp_t_s),
                    ramp_current_a=None if self.ramp_current_a is None else list(self.ramp_current_a),
                    ramp_b_t=None if self.ramp_b_t is None else list(self.ramp_b_t),
                    **({"ramp_voltage_v": list(self.ramp_voltage_v)} if self.ramp_voltage_v else {}),
                    dt_fraction=self.dt_fraction, seed=self.seed,
                    **({"spread_phases": self.spread_phases} if self.spread_phases else {}),
                    **({"modes": [list(x) for x in self.modes]} if self.modes else {}),
                    **({"n_angles": self.n_angles} if self.n_angles else {}),
                    **({"n_electrons": self.n_electrons} if self.n_electrons else {}),
                    **({"perp_exponent": self.perp_exponent} if self.perp_exponent != 1.0 else {}),
                    **({"rebuild_tol": self.rebuild_tol} if self.rebuild_tol else {}),
                    **({"floor_w": self.floor_w} if self.floor_w else {}))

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
    spread_phases, n_electrons, and [ramp] with t_ns and current_a, b_t and/or
    voltage_kv lists (piecewise linear; a voltage ramp moves the beam through
    ``DiodeGun``). Several modes (M8 P3): ``modes`` = [[m, p, "co"|"counter"], ...]
    and/or ``competitors`` = N (the first N of ``chain.competitor_candidates``),
    run with the operating mode; ``n_angles`` guiding-centre angles. With a
    voltage ramp, ``perp_exponent`` sets the gun's p⊥ ∝ V^k (``DiodeGun``); with
    several modes, ``rebuild_tol`` and ``floor_w`` go to ``run_modes``."""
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
    modes = []
    for x in data.get("modes", []):
        if len(x) != 3 or x[2] not in ("co", "counter"):
            raise ValueError(f"mode {x!r}: use [m, p, \"co\" or \"counter\"]")
        modes.append((int(x[0]), int(x[1]), str(x[2])))
    if data.get("competitors"):
        modes += [tuple(c[:3]) for c in _competitors(p)[:int(data["competitors"])]
                  if tuple(c[:3]) not in modes]
    spec = RunSpec(
        name=str(data["name"]), params=p, b_t=float(data.get("b_t", p.b_cavity_t)),
        t_end_s=1e-9 * float(data["t_end_ns"]), ramp_t_s=t,
        ramp_current_a=tuple(map(float, ramp["current_a"])) if "current_a" in ramp else None,
        ramp_b_t=tuple(map(float, ramp["b_t"])) if "b_t" in ramp else None,
        ramp_voltage_v=tuple(1e3 * float(x) for x in ramp["voltage_kv"]) if "voltage_kv" in ramp
        else None,
        dt_fraction=float(data.get("dt_fraction", 0.1)), seed=float(data.get("seed", 1e-3)),
        record_every=int(data.get("record_every", 20)),
        spread_phases=int(data["spread_phases"]) if "spread_phases" in data else None,
        modes=tuple(modes), n_angles=int(data["n_angles"]) if "n_angles" in data else None,
        n_electrons=int(data["n_electrons"]) if "n_electrons" in data else None,
        perp_exponent=float(data.get("perp_exponent", 1.0)),
        rebuild_tol=float(data["rebuild_tol"]) if "rebuild_tol" in data else None,
        floor_w=float(data.get("floor_w", 0.0)))
    if not spec.modes and (spec.rebuild_tol or spec.floor_w):
        raise ValueError("rebuild_tol and floor_w need several modes (modes or competitors)")
    return spec


def _competitors(p):
    """``chain.competitor_candidates`` for a parameter set's operating mode."""
    from . import chain

    res = chain.run_chain(p, ("cavity",))
    if res.errors:
        raise RuntimeError(f"cavity stage failed: {res.errors}")
    return chain.competitor_candidates(res.context["mode"], p.beam_radius_m)


def run_spec(spec: RunSpec):
    """Run a spec; returns a ``chain.ChainResult`` (stage "timedep") for ``results``."""
    import os
    import time

    from .chain import ChainResult

    t0 = time.perf_counter()
    if spec.modes:
        return _run_spec_modes(spec, t0)
    st, cp = setup_for(spec.params, spread_phases=spec.spread_phases,
                       **({"n_electrons": spec.n_electrons} if spec.n_electrons else {}))
    A0 = seed_profile(st, cp, spec.seed)
    dt = _field_time(st, _Grid(st, st.omega_cold), A0) * spec.dt_fraction
    ramp = Ramp(spec.ramp_t_s, spec.ramp_current_a, spec.ramp_b_t, spec.ramp_voltage_v)
    gun = None
    if spec.ramp_voltage_v:
        gun = gun_for(spec.params, spread_phases=spec.spread_phases,
                      perp_exponent=spec.perp_exponent)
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


def _run_spec_modes(spec: RunSpec, t0):
    """``run_spec`` for several modes (``run_modes``)."""
    import os
    import time

    from .chain import ChainResult

    kw = dict(spread_phases=spec.spread_phases,
              **({"n_electrons": spec.n_electrons} if spec.n_electrons else {}))
    pairs = setups_for(spec.params, spec.modes, **kw)
    sts = [st for st, _ in pairs]
    A0s = [seed_profile(st, cp, spec.seed) for st, cp in pairs]
    dt = min(_field_time(st, _Grid(st, st.omega_cold), A) for st, A in zip(sts, A0s)) \
        * spec.dt_fraction
    ramp = Ramp(spec.ramp_t_s, spec.ramp_current_a, spec.ramp_b_t, spec.ramp_voltage_v)
    gun = None
    if spec.ramp_voltage_v:
        gun = modes_gun_for(spec.params, spec.modes, perp_exponent=spec.perp_exponent, **kw)
        i0, _ = ramp.at(0.0, spec.params.current_a, spec.b_t)
        sts_v = gun[1](gun[0].beam(ramp.voltage(0.0, spec.params.voltage_v), i0))
        A0s = [_regrid(a.z, A, b.z) for a, b, A in zip(sts, sts_v, A0s)]
        sts = sts_v
    ms = run_modes(sts, spec.b_t, spec.t_end_s, A0s, dt_s=dt, ramp=ramp, n_angles=spec.n_angles,
                   record_every=spec.record_every, gun=gun, floor_w=spec.floor_w,
                   rebuild_tol=spec.rebuild_tol or REBUILD_TOL,
                   progress_every=int(os.environ.get("MUGS_PROGRESS_EVERY", "1000")))
    res = ChainResult(params=spec.params)
    s, a = res.scalars, res.arrays
    s.update(td_power_rf_w=float(ms.power_rf_w[-1]),
             td_power_diffracted_w=float(ms.power_diffracted_w[-1].sum()),
             td_power_ohmic_w=float(ms.power_ohmic_w[-1].sum()),
             td_frequency_hz=float(ms.frequency_hz[-1, int(np.argmax(ms.power_w[-1]))]),
             td_eta_el=float(ms.eta_el[-1]),
             td_b_t_end=float(ms.b_t[-1]), td_current_a_end=float(ms.current_a[-1]),
             td_t_end_s=float(ms.t[-1]), td_dt_s=ms.dt_s, td_steps=float(ms.steps),
             td_electrons=float(sts[0].n_electrons * ms.n_angles), td_modes=float(len(sts)),
             td_angles=float(ms.n_angles),
             td_energy_error_max=float(np.nanmax(ms.energy_error[1:])) if ms.t.size > 1 else 0.0)
    a.update(td_t=ms.t, td_b=ms.b_t, td_current=ms.current_a, td_power_rf=ms.power_rf_w,
             td_power_diffracted=ms.power_diffracted_w.sum(1), td_power_ohmic=ms.power_ohmic_w.sum(1),
             td_eta_el=ms.eta_el, td_z=ms.z,
             td_frequency=ms.frequency_hz[np.arange(ms.t.size), np.argmax(ms.power_w, 1)],
             td_field_abs=np.abs(ms.field_profiles[int(np.argmax(ms.power_w[-1]))]))
    if gun:
        a["td_voltage"] = ms.voltage_v
        s["td_voltage_v_end"] = float(ms.voltage_v[-1])
    for k, lab in enumerate(ms.labels):
        s[f"td_mode_{lab}_power_w"] = float(ms.power_w[-1, k])
        s[f"td_mode_{lab}_frequency_hz"] = float(ms.frequency_hz[-1, k])
        s[f"td_mode_{lab}_field_peak"] = float(ms.field_peak[-1, k])
        a[f"td_mode_power_{lab}"] = ms.power_w[:, k]
        a[f"td_mode_peak_{lab}"] = ms.field_peak[:, k]
    res.timings["timedep"] = time.perf_counter() - t0
    return res


def svgs(res) -> dict:
    """Plots of a time-dependent record: power and frequency against time, and
    power against B when the field was swept."""
    from .plots import _fig, to_svg

    a = res.arrays
    t = a["td_t"] * 1e9
    out = {}
    labels = [k.removeprefix("td_mode_power_") for k in a if k.startswith("td_mode_power_")]
    fig, ax = _fig("Time-dependent run (MUGS-4 " + ("P3)" if labels else "P2)"), "time [ns]",
                   "power [MW]")
    ax.plot(t, a["td_power_rf"] / 1e6, label="given by the beam")
    ax.plot(t, a["td_power_diffracted"] / 1e6, label="leaving the cavity")
    for lab in labels:
        ax.plot(t, a[f"td_mode_power_{lab}"] / 1e6, lw=1, ls="--",
                label=f"to {lab.replace('TE-', 'TE')}" + (" (counter)" if "TE-" in lab else ""))
    ax.legend(loc="best", fontsize=8)
    out["td_power"] = to_svg(fig)
    if labels:
        fig, ax = _fig("Mode amplitudes (competition)", "time [ns]", "peak |A| (normalised)")
        for lab in labels:
            ax.semilogy(t, np.maximum(a[f"td_mode_peak_{lab}"], 1e-20),
                        label=lab.replace("TE-", "TE") + (" counter" if "TE-" in lab else ""))
        ax.legend(loc="best", fontsize=8)
        out["td_modes"] = to_svg(fig)
    fig, ax = _fig("Frequency (the carrier follows the field" + (", strongest mode)" if labels else ")"),
                   "time [ns]", "frequency [GHz]")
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
