"""Chain runner, plots and the generic cavity builder (M3)."""

import numpy as np
import pytest

from mugs import cavity as cv
from mugs.chain import GyrotronParams, run_chain, w7x_comparison, w7x_params
from mugs.plots import chain_svgs


@pytest.fixture(scope="module")
def w7x_result():
    return run_chain(w7x_params())


def test_preset_matches_reference_and_defaults():
    # The dataclass defaults and the reference.py preset are the same numbers.
    assert w7x_params() == GyrotronParams()


def test_digest_ignores_name_but_not_physics():
    p = w7x_params()
    assert p.digest() == GyrotronParams(name="other").digest()
    assert p.digest() != GyrotronParams(alpha=1.2).digest()


def test_tapered_cavity_reproduces_w7x_builder():
    from mugs.reference import W7X_140GHZ as W

    a = cv.w7x_cavity()
    b = cv.tapered_cavity(
        W["cavity_radius_m"], W["cavity_length_m"], W["cavity_downtaper_deg"],
        W["cavity_downtaper_length_m"], W["cavity_uptaper_deg"], W["cavity_uptaper_length_m"],
        W["cavity_rounding_in_m"], W["cavity_rounding_out_m"],
    )
    np.testing.assert_array_equal(a.z, b.z)
    np.testing.assert_array_equal(a.r, b.r)


def test_w7x_chain_reproduces_readme_benchmarks(w7x_result):
    s = w7x_result.scalars
    assert not w7x_result.errors
    assert s["cutoff_hz"] / 1e9 == pytest.approx(140.02, abs=0.01)
    assert s["coupling_max_radius_m"] * 1e3 == pytest.approx(10.04, abs=0.01)
    assert s["orbit_alpha"] == pytest.approx(1.293, abs=0.002)
    assert s["orbit_gc_radius_m"] * 1e3 == pytest.approx(10.10, abs=0.01)
    assert s["cavity_frequency_hz"] / 1e9 == pytest.approx(140.201, abs=0.002)
    assert s["cavity_q_diffractive"] == pytest.approx(854, abs=2)


def test_comparison_rows_are_labelled(w7x_result):
    rows = w7x_comparison(w7x_result)
    assert len(rows) == 6
    kinds = {r["kind"] for r in rows}
    assert kinds == {"independent check", "self-consistency", "depends on modelled geometry"}


def test_arrays_are_thinned(w7x_result):
    assert all(len(v) <= 1501 for v in w7x_result.arrays.values())


def test_svgs(w7x_result):
    svgs = chain_svgs(w7x_result)
    assert set(svgs) == {"magnet", "beam", "alpha", "coupling", "cavity_profile", "cavity_field"}
    assert all(s.startswith("<svg") for s in svgs.values())


def test_stage_subset_and_missing_dependency():
    res = run_chain(w7x_params(), stages=("modes", "orbit"))
    assert "cutoff_hz" in res.scalars
    assert res.errors["orbit"].startswith("skipped")
    assert "cavity_frequency_hz" not in res.scalars


def test_failing_stage_is_reported_not_raised():
    # A mode far below cutoff for this radius: the eigenmode search cannot succeed.
    res = run_chain(GyrotronParams(mode_m=0, mode_p=1), stages=("cavity",))
    assert "cavity" in res.errors or "cavity_frequency_hz" in res.scalars
