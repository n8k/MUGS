"""Competitor selection by frequency and coupling (M8 P3 step 1, chain.competitor_candidates)."""

import dataclasses

import numpy as np
import pytest

from mugs import catalogue, chain, coax
from mugs import cavity as cv

MIT_RADIUS = 19.80e-3   # cavity radius used for rb/a (Choi 2006, research/NOTES_CHOI_2006.md)


@pytest.fixture(scope="module")
def w7x():
    return chain.run_chain(catalogue.preset("th1507").params,
                           stages=("cavity", "interaction", "competitors"))


def _mit(preset, rb_a=None):
    p = catalogue.preset(preset).params
    if rb_a is not None:
        p = dataclasses.replace(p, beam_radius_m=rb_a * MIT_RADIUS)
    return chain.run_chain(p, stages=("cavity", "interaction", "competitors"))


def test_cavity_mode_other_radial_index_matches_full_search():
    prof = cv.w7x_cavity()
    op = cv.solve_mode(prof, 28, 8)
    for m, p in ((25, 9), (22, 10)):
        fast, full = chain.cavity_mode(prof, op, m, p), cv.solve_mode(prof, m, p)
        assert fast.frequency == pytest.approx(full.frequency, rel=1e-9)
        assert fast.q_diffractive == pytest.approx(full.q_diffractive, rel=1e-6)


def test_candidates_obey_the_filter():
    prof = cv.w7x_cavity()
    op = cv.solve_mode(prof, 28, 8)
    beam = catalogue.preset("th1507").params.beam_radius_m
    found = chain.competitor_candidates(op, beam, limit=999)
    assert all(abs(d) <= chain.COMP_BAND and c >= chain.COMP_MIN_COUPLING for *_, d, c in found)
    assert (28, 8, "co") not in [x[:3] for x in found]
    ratios = [c for *_, c in found]
    assert ratios == sorted(ratios, reverse=True)
    top = chain.competitor_candidates(op, beam)
    assert top == found[:chain.COMP_MAX]
    # the old neighbours TE27,8 and TE29,8 are still among them, and the
    # counter-rotating TE25,9 0.4 percent below TE28,8
    names = {chain.competitor_key(*x[:3]) for x in top}
    assert {"TE27,8", "TE29,8", "TE-25,9"} <= names


def _operating_mode(preset, monkeypatch):
    """The chain's solved operating mode and beam radius for a preset."""
    seen = {}
    real = chain.competitor_candidates

    def spy(mode, beam_radius_m, **kw):
        seen["args"] = (mode, beam_radius_m)
        return real(mode, beam_radius_m, **kw)

    monkeypatch.setattr(chain, "competitor_candidates", spy)
    chain.run_chain(catalogue.preset(preset).params, stages=("cavity", "interaction", "competitors"))
    monkeypatch.setattr(chain, "competitor_candidates", real)
    return seen["args"]


@pytest.mark.parametrize("preset", ["th1507", "mit-110-te22-6", "kit-demo-236"])
def test_m_cut_drops_nothing(preset, monkeypatch):
    op, rb = _operating_mode(preset, monkeypatch)
    cut = chain.competitor_candidates(op, rb, limit=999)
    monkeypatch.setattr(chain, "COMP_M_MARGIN", 1e9)
    assert chain.competitor_candidates(op, rb, limit=999) == cut


def test_coax_roots_below_the_window_only_labelled():
    # unrefined roots below exact_above keep the labels; roots above are exact
    for m in (10, 30, 33):
        full = coax.eigenvalues(m, 4.2, 0.0, 0.5, chi_max=110.0)
        fast = coax.eigenvalues(m, 4.2, 0.0, 0.5, chi_max=110.0, exact_above=100.0)
        assert len(full.modes) == len(fast.modes)
        for a, b in zip(full.modes, fast.modes):
            assert b == (a if a > 100.0 + coax.SCAN_STEP else pytest.approx(a, abs=coax.SCAN_STEP))


def test_stage_records_the_competitors(w7x):
    s, a = w7x.scalars, w7x.arrays
    keys = [k.removeprefix("comp_ist_") for k in a if k.startswith("comp_ist_")]
    assert len(keys) == s["comp_count"] == chain.COMP_MAX
    ist = {k: s[f"comp_{k}_start_current_a"] for k in keys}
    assert s["comp_min_start_current_a"] == min(ist.values())
    assert s["comp_above_start"] == sum(v < 40.0 for v in ist.values())
    # Self-consistent linear start currents (chain 0.9.0, linear.py). At 5.56 T
    # five competitors start below the 40 A beam, the lowest TE-24,9 at 20.9 A
    # (no start in the fixed field before), TE-25,9 at 26.4 A (26.9); TE28,8's
    # own is 28.1 A, as MUGS-3's sc_start_current_a (fixed field 20 A).
    assert s["lin_start_current_a"] == pytest.approx(28.1, rel=0.01)
    assert ist["TE-24,9"] == pytest.approx(20.9, rel=0.02)
    assert ist["TE-25,9"] == pytest.approx(26.4, rel=0.02)
    assert ist["TE27,8"] == pytest.approx(29.1, rel=0.02)
    assert s["comp_above_start"] == 5
    assert all(s[f"comp_{k}_coupling_ratio"] >= chain.COMP_MIN_COUPLING for k in keys)


def test_mit_counter_rotating_te19_7_is_selected():
    # the competitor the TE_{m±1,p} stage missed (Choi 2006, research/NOTES_CHOI_2006.md)
    a = _mit("mit-110-te22-6").arrays
    assert "comp_ist_TE-19,7" in a


@pytest.mark.parametrize("preset", ["mit-110-te22-6", "mit-110-te22-6-v2005"])
def test_mit_coupling_crossover(preset):
    # Choi 2006 Fig. 9: the couplings of TE22,6 and the counter-rotating TE19,7
    # cross near rb/a = 0.5; below it TE19,7 starts at the lower current.
    def mins(rb_a):
        a = _mit(preset, rb_a).arrays
        return np.nanmin(a["lin_ist_co"]), np.nanmin(a["comp_ist_TE-19,7"])
    te22, te19 = mins(0.48)
    assert te19 < te22
    te22, te19 = mins(0.52)
    assert te19 > te22
