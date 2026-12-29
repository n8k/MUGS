"""MUGS-3's branch over the field has no holes and no false upper end."""

from dataclasses import replace

import numpy as np
import pytest

from mugs import catalogue, chain, selfconsistent

STAGES = ("cavity", "interaction", "selfconsistent")


@pytest.fixture(scope="module")
def tube():
    return replace(catalogue.preset("mit-110-te22-6-v2005").params, alpha=1.4,
                   depression_v=5.15e3, velocity_spread=0.0)


# Before: "no steady state" at 4.457 T, with 1.26 MW at 4.450 T and states up to 4.51 T
@pytest.mark.parametrize("b_t, eta", [(4.457, 0.315), (4.468, 0.206), (4.492, 0.090)])
def test_steady_state_where_the_solver_stalled(tube, b_t, eta):
    s = chain.run_chain(replace(tube, b_cavity_t=b_t), stages=STAGES).scalars
    assert s["sc_converged"] == 1
    assert s["sc_eta_el"] == pytest.approx(eta, abs=0.01)


def test_branch_is_whole(tube):
    a = chain.run_chain(replace(tube, b_cavity_t=4.45), stages=STAGES).arrays
    b, eta = a["sc_b"], a["sc_eta_el"]
    step = a["int_b"][1] - a["int_b"][0] if "int_b" in a else 0.0143
    assert np.diff(b).max() < 1.5 * step                      # no hole
    assert eta[-1] < chain.SC_MIN_ETA                         # ends by its power, not by a stall
    above = eta[b > 4.42]
    assert (np.diff(above) < 0).all()                         # and falls smoothly


def test_weak_end_does_not_rise_again():
    # TED coaxial tube at 6 percent more voltage: the tail rose from 2 to 4 percent
    p = catalogue.preset("ted-coax-170-2mw").params
    a = chain.run_chain(replace(p, voltage_v=1.06 * p.voltage_v, b_cavity_t=6.864947),
                        stages=STAGES).arrays
    eta = a["sc_eta_el"]
    tail = eta[int(np.argmax(eta)):]
    assert eta[-1] < 0.05
    assert (np.diff(tail)[tail[:-1] < 0.1] < 0.003).all()


# 0.9.3 found 0.30 at the first of these fields and nothing at the others: its start values
# reached a side sheet or no state, depending on the last digits of the field
@pytest.mark.parametrize("b_t, eta", [(4.3742, 0.476), (4.383, 0.318), (4.4179, 0.178)])
def test_main_sheet_away_from_the_presets_settings(b_t, eta):
    p = catalogue.preset("mit-110-te22-6-v2005").params
    r = chain.run_chain(replace(p, voltage_v=0.94 * p.voltage_v, current_a=1.4 * p.current_a,
                                alpha=1.1 * p.alpha, b_cavity_t=b_t), stages=STAGES)
    assert r.scalars["sc_eta_el"] == pytest.approx(eta, abs=0.012)
    assert r.scalars["sc_best_eta_el"] == pytest.approx(0.547, abs=0.005)


# 0.9.4 passed the test above on one machine and gave 0.297 on another, whose arithmetic rounds
# differently. Start values changed at random by 1e-5 imitate that; these three went wrong.
# V-2003 failed in a third way: a curve stitched from two solutions.
@pytest.mark.parametrize("tube, b_t, eta, best, noise", [
    ("mit-110-te22-6-v2005", 4.3742, 0.476, 0.547, 2), ("mit-110-te22-6-v2005", 4.3742, 0.476, 0.547, 5),
    ("mit-110-te22-6-v2005", 4.383, 0.318, 0.547, 1), ("mit-110-te22-6-v2005", 4.383, 0.318, 0.547, 9),
    ("mit-110-te22-6", 4.37376, 0.440, 0.542, 2)])
def test_state_does_not_hang_on_rounding(tube, b_t, eta, best, noise, monkeypatch):
    solve, rng = selfconsistent.solve_many, np.random.default_rng(noise)

    def noisy(st, b, guesses, *args, **kw):
        g = np.array(guesses, dtype=float).reshape(-1, 2)
        g *= 1 + np.stack([1e-8 * rng.standard_normal(len(g)), 1e-5 * rng.standard_normal(len(g))], -1)
        return solve(st, b, g, *args, **kw)

    monkeypatch.setattr(selfconsistent, "solve_many", noisy)
    p = catalogue.preset(tube).params
    s = chain.run_chain(replace(p, voltage_v=0.94 * p.voltage_v, current_a=1.4 * p.current_a,
                                alpha=1.1 * p.alpha, b_cavity_t=b_t), stages=STAGES).scalars
    assert s["sc_eta_el"] == pytest.approx(eta, abs=0.012)
    assert s["sc_best_eta_el"] == pytest.approx(best, abs=0.005)
