"""MUGS-3: self-consistent single-mode steady state (src/mugs/selfconsistent.py).

Numbers measured 2026-12-22; see research/NOTES_MUGS3.md.
"""

import numpy as np
import pytest

from mugs import cavity as cv
from mugs import interaction as it
from mugs import selfconsistent as sc
from mugs.chain import w7x_params


@pytest.fixture(scope="module")
def w7x():
    p = w7x_params()
    mode = cv.solve_mode(cv.w7x_cavity(), p.mode_m, p.mode_p)
    beam = it.Beam(p.voltage_v - p.depression_v, p.alpha, p.beam_radius_m, p.current_a)
    return beam, mode, sc.solve(beam, mode, p.b_cavity_t)


def test_w7x_operating_point(w7x):
    # The benchmark (MODEL.md §3.6): self-consistent Q ≈ 1100 (cold 855),
    # P_rf slightly above 1 MW, η_el in the low-to-mid 30 %s, f 140.3 GHz short pulse.
    _, mode, s = w7x
    assert s.converged and s.residual < 1e-10
    assert s.frequency_hz / 1e9 == pytest.approx(140.245, abs=0.005)
    assert s.eta_el == pytest.approx(0.317, abs=0.01)
    assert s.power_rf_w / 1e6 == pytest.approx(0.955, abs=0.04)
    assert s.q_diffractive == pytest.approx(1238, abs=40)
    assert s.q_diffractive > mode.q_diffractive  # the beam raises Q, as published (855 → 1100)
    # ohmic share = Q_T/Q_ohm-like small fraction; diffracted + ohmic = P_rf
    assert s.power_diffracted_w + s.power_ohmic_w == pytest.approx(s.power_rf_w, rel=1e-12)
    assert 0 < s.power_ohmic_w / s.power_rf_w < 0.03


def test_energy_balance_closes(w7x):
    # (K/2) η⊥ = diffracted + ohmic is not imposed; it holds by the form of the
    # source, so its numerical error measures the integration (MODEL.md §0.7, R5b).
    assert w7x[2].energy_error < 1e-6


def test_power_leaves_through_the_output(w7x):
    s = w7x[2]
    A = s.field_profile
    assert abs(A[-1]) > 100 * abs(A[0])  # evanescent at the gun end, travelling at the output
    assert np.argmax(abs(A)) not in (0, A.size - 1)


def test_solve_many_matches_solve(w7x):
    beam, mode, s = w7x
    st, cp = sc.setup(beam, mode)
    b = [5.56, 5.60]
    many = sc.solve_many(st, b, sc.fixed_field_guesses(st, cp, b))
    assert many[0].frequency_hz == pytest.approx(s.frequency_hz, rel=1e-9)
    assert many[0].eta_el == pytest.approx(s.eta_el, rel=1e-6)
    assert many[1].converged and many[1].eta_el < s.eta_el  # η falls above the nominal B


def test_no_steady_state_below_the_start_current(w7x):
    beam, mode, _ = w7x
    weak = it.Beam(beam.voltage_v, beam.alpha, beam.radius_m, 5.0)  # I_ST ≈ 20-30 A here
    assert not sc.solve(weak, mode, 5.56).converged


def test_continuation_follows_one_branch(w7x):
    beam, mode, s = w7x
    st, _ = sc.setup(beam, mode)
    branch = sc.follow(st, s, [5.565, 5.57, 5.575])
    assert all(b.converged for b in branch)
    f = [s.frequency_hz] + [b.frequency_hz for b in branch]
    assert np.all(np.diff(f) > 0)  # frequency rises with B along the branch
    assert abs(f[-1] - f[0]) < 30e6


def test_start_current_curve_follows_one_root(w7x):
    # Continuation keeps the root of the operating mode: the frequency rises
    # smoothly with B (the beam pulls it), with no jump to the other roots a
    # solve from the cold frequency lands on (e.g. -215 MHz near 5.35 T). The
    # entered B, solved with the fill, equals a direct solve.
    beam, mode, _ = w7x
    st, cp = sc.setup(beam, mode, n_electrons=8, steps_per_unit=3.0)
    b = np.linspace(5.50, 5.66, 81)
    guess = it.start_current_amps(cp, b)
    bw = mode.frequency / mode.q_diffractive
    cur, freq, cx, fx = sc.start_current_curve(st, b, guess, bw, every=4, b_extra=[5.56, 6.0])
    ok = np.isfinite(cur)
    assert ok.all()
    assert np.all(np.diff(freq) > 0) and np.max(np.diff(freq)) < 0.1 * bw   # jumps: > 50 MHz
    assert np.isnan(cx[1])                                    # outside the followed range
    c1, f1, conv = sc.start_current(st, [5.56], [(fx[0], 1.1 * cx[0])])
    assert conv[0] and cx[0] == pytest.approx(c1[0], rel=1e-6)
    # 8 electrons suffice in the linear limit (phase average)
    st32, _ = sc.setup(beam, mode, n_electrons=32, steps_per_unit=3.0)
    c32, _, _ = sc.start_current(st32, [5.56], [(fx[0], cx[0])])
    assert c32[0] == pytest.approx(cx[0], rel=1e-6)


def test_normalisation_matches_mugs2_for_the_same_profile():
    # MUGS-3's source constant K is derived from MUGS-2's normalised current
    # (Danly and Temkin Eq. 16). Check: the linear self-consistent start current
    # equals MUGS-2's closure 1/(g I_per_amp) evaluated on the self-consistent
    # profile and with its own Q. (Against the *cold* profile the two differ:
    # the beam changes the profile and Q even at threshold; NOTES_MUGS3.md.)
    beam = it.Beam(75.3e3, 1.3, 10.1e-3, 40.0)
    prof = cv.CavityProfile.from_angles(20.48e-3, 10e-3, 2.5, 30e-3, 12e-3, 4.0)
    mode = cv.solve_mode(prof, 28, 8)
    st, cp = sc.setup(beam, mode, n_electrons=8, steps_per_unit=20.0)
    b = 5.672
    i_fixed = float(it.start_current_amps(cp, b))
    cur, freq, ok = sc.start_current(st, [b], [(cp.frequency_hz, 1.35 * i_fixed)])
    assert ok[0]
    d = sc.shoot(st, 2 * np.pi * freq[0], 1e-10, b, current_a=cur[0], history=True)
    A, zeta, s = d["A"], d["zeta"], float(d["s"])
    k0 = 2 * np.pi * freq[0] / 2.99792458e8
    q_t = (k0 / s) ** 2 * np.trapezoid(abs(A) ** 2, zeta) / float(d["flux"] + d["ohmic"])
    g = float(it.small_signal_gain(float(d["delta"]), 1, it.tabulated(zeta, A), n_electrons=8))
    l_eff = it.effective_length(st.z[::2], A)
    per_amp = it.normalised_current(1.0, q_t, beam.gamma, beam.beta_perp, 2 * np.pi / k0,
                                    l_eff, 1, cp.coupling)
    assert cur[0] == pytest.approx(1 / (g * per_amp), rel=0.01)  # measured 7e-4


def test_branch_fill_matches_continuation(w7x):
    # branch(): continuation on every 2nd point, the rest in one batch, gives
    # the same states as continuation on every point.
    beam, mode, s = w7x
    st, _ = sc.setup(beam, mode)
    step = 0.01
    full = sc.follow(st, s, s.b_t + step * np.arange(1, 7), tol=1e-9)
    states, ends_below = sc.branch(st, s, step, s.b_t - 0.005, s.b_t + 6 * step + 1e-9,
                                   every=2, tol=1e-9)
    assert not ends_below and len(states) == 7
    for a, b in zip(full, states[1:]):
        assert b.b_t == pytest.approx(a.b_t)
        assert b.frequency_hz == pytest.approx(a.frequency_hz, rel=1e-9)
        assert b.eta_el == pytest.approx(a.eta_el, abs=1e-6)


def test_velocity_spread_limits_and_balance(w7x):
    """Perpendicular velocity spread (equal-probability classes, module docstring):
    a vanishing spread reproduces the cold beam, a 5 percent spread lowers the
    efficiency a little, and the energy balance still closes."""
    beam, mode, cold = w7x
    tiny = sc.solve(beam, mode, cold.b_t, velocity_spread=1e-6, n_electrons=32)
    assert tiny.eta_el == pytest.approx(sc.solve(beam, mode, cold.b_t, n_electrons=32).eta_el,
                                        abs=1e-6)
    warm = sc.solve(beam, mode, cold.b_t, velocity_spread=0.05, n_electrons=32)
    assert warm.converged and warm.energy_error < 1e-6
    assert 0.9 * cold.eta_el < warm.eta_el < cold.eta_el


def test_velocity_spread_refuses_reflected_electrons(w7x):
    beam, mode, _ = w7x
    with pytest.raises(ValueError, match="reflected"):
        sc.setup(beam, mode, velocity_spread=0.4, distribution="perp")
    with pytest.raises(ValueError, match="alpha <= 0"):     # Gaussian in alpha: the low tail
        sc.setup(beam, mode, velocity_spread=0.4)
    with pytest.raises(ValueError, match="not one of"):
        sc.setup(beam, mode, velocity_spread=0.05, distribution="energy")


def test_trace_follows_the_branch_to_its_fold(w7x):
    # Pseudo-arclength continuation: every state solves the equations, B falls all
    # the way to the fold, and below the fold no steady state is left nearby.
    beam, mode, _ = w7x
    st = sc.setup(beam, mode, n_electrons=256, steps_per_unit=3.0)[0]
    x = sc.solve(beam, mode, 5.56, n_electrons=256, steps_per_unit=3.0)
    way, ended = sc.trace(st, x, -1)
    b = np.array([y.b_t for y in way])
    assert ended and np.all(np.diff(np.r_[x.b_t, b]) < 0)
    assert all(y.converged and y.residual < 1e-8 and y.energy_error < 1e-3 for y in way)
    assert max(y.eta_el for y in way) > x.eta_el
    again = sc.solve_many(st, [b[-1], b[-1] - 0.002], [(way[-1].frequency_hz, way[-1].eps)] * 2)
    assert not (again[1].converged and abs(again[1].eta_el / way[-1].eta_el - 1) < 0.1)
    # stopping at a given field, and going up again
    up, ended = sc.trace(st, way[-2], +1, b_stop=x.b_t)
    assert not ended and up[-1].b_t <= x.b_t
    assert up[-1].eta_el == pytest.approx(np.interp(up[-1].b_t, b[::-1], [y.eta_el for y in way[::-1]]), abs=0.003)
