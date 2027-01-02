"""Chain runner, plots and the generic cavity builder (M3)."""

from dataclasses import replace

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


def test_w7x_interaction_stage(w7x_result):
    # M4 in the chain: the same numbers as research/NOTES_KERN_1996.md and the
    # physical-mapping tests (cold-cavity fixed field, 40 A, 75.3 kV in the cavity).
    s = w7x_result.scalars
    assert s["beam_energy_cavity_ev"] == pytest.approx(75.3e3)
    assert s["mu_eff"] == pytest.approx(18.0, abs=0.1)
    # Values after the Doppler-sign fix of 2026-12-22 (research/NOTES_FULLORBIT.md).
    assert s["best_eta_el"] == pytest.approx(0.288, abs=0.01)
    assert s["best_eta_el_b_t"] == pytest.approx(5.53, abs=0.02)
    assert s["best_power_w"] / 1e6 == pytest.approx(0.87, abs=0.04)
    # the nominal 5.56 T is self-excited in the fixed cold field: I_ST 20 A < 40 A
    assert s["self_excited"] == 1
    assert s["eta_el"] == pytest.approx(0.258, abs=0.01)
    assert s["rf_power_w"] / 1e6 == pytest.approx(0.78, abs=0.04)
    assert s["start_current_a"] == pytest.approx(20.2, rel=0.05)
    # competitors: self-consistent linear start current (chain 0.9.0; 84.7 A in
    # the fixed field before)
    assert s["comp_TE27,8_start_current_a"] == pytest.approx(29.1, rel=0.02)
    assert s["min_start_current_a"] < 40


def test_w7x_selfconsistent_stage(w7x_result):
    # MUGS-3 in the chain: same state as tests/test_mugs3.py (3 RK4 steps per
    # unit ζ here, 10 there: η_el within 3e-4, Q within 5).
    s, a = w7x_result.scalars, w7x_result.arrays
    assert s["sc_converged"] == 1
    assert s["sc_frequency_hz"] / 1e9 == pytest.approx(140.245, abs=0.005)
    assert s["sc_eta_el"] == pytest.approx(0.317, abs=0.01)
    assert s["sc_power_rf_w"] / 1e6 == pytest.approx(0.955, abs=0.04)
    assert s["sc_q_diffractive"] == pytest.approx(1238, abs=40)
    assert s["sc_energy_error"] < 1e-3   # 1.5e-4 at 3 steps per unit ζ, 4e-6 at 5
    # the branch: ends below ~5.54 T (best η_el there), followed up until η_el < 0.02
    assert s["sc_branch_ends_below"] == 1
    assert 5.53 <= s["sc_branch_b_min"] <= 5.56
    assert s["sc_best_eta_el"] == pytest.approx(0.35, abs=0.01)
    assert np.all(np.diff(a["sc_b"]) > 0) and np.all(np.diff(a["sc_frequency_hz"]) > 0)
    assert a["sc_eta_el"][-2] >= 0.02 and len(a["sc_b"]) >= 10
    assert "sc_field_abs" in a


def test_branch_maximum_does_not_depend_on_the_entered_field(w7x_result):
    # The efficiency peaks just above the branch's lower end (a fold); the end is
    # followed to the fold itself (selfconsistent.trace), so the branch maximum,
    # the field an operator tunes to, is the same from any entered B.
    s = w7x_result.scalars
    assert s["out_best_b_t"] == pytest.approx(5.537, abs=0.003)
    assert s["out_best_power_w"] / 1e6 == pytest.approx(1.006, abs=0.01)
    assert s["out_best_eta_out"] == pytest.approx(0.310, abs=0.004)
    assert s["out_best_eta_total"] == pytest.approx(0.460, abs=0.005)
    for b in (5.52, 5.60):
        o = run_chain(GyrotronParams(b_cavity_t=b),
                      stages=("cavity", "interaction", "selfconsistent", "output")).scalars
        assert o["sc_best_eta_el"] == pytest.approx(s["sc_best_eta_el"], abs=0.002)
        assert o["out_best_power_w"] == pytest.approx(s["out_best_power_w"], rel=0.005)


def test_w7x_selfconsistent_start_current(w7x_result):
    # With the beam shaping the field the curve is shifted up in B, not scaled:
    # 1.39x MUGS-2 at 5.56 T, but a lower minimum (research/NOTES_MUGS3.md).
    s, a = w7x_result.scalars, w7x_result.arrays
    assert s["sc_start_current_a"] == pytest.approx(28.1, rel=0.02)
    assert s["sc_start_current_a"] / s["start_current_a"] == pytest.approx(1.39, abs=0.03)
    assert s["sc_self_excited"] == 1
    assert s["sc_start_frequency_hz"] / 1e9 == pytest.approx(140.155, abs=0.005)
    assert s["sc_min_start_current_a"] == pytest.approx(16.2, rel=0.02)
    assert s["sc_min_start_current_b_t"] == pytest.approx(5.619, abs=0.005)
    assert s["sc_min_start_current_a"] < s["min_start_current_a"]
    assert s["sc_min_start_current_b_t"] < s["min_start_current_b_t"]
    ist = a["sc_ist"]
    ok = np.isfinite(ist)
    assert ok.sum() > 100 and np.all(np.diff(np.nonzero(ok)[0]) == 1)   # one unbroken stretch


@pytest.mark.parametrize("b_t, current_a, eta, q", [
    (5.68, 60.0, 0.057, 2341),   # 0.3.1: a side solution, Q 455, η_el 0.004
    (5.64, 40.0, 0.136, 1734),   # 0.3.1: no state (single start value)
    (5.58, 60.0, 0.244, 1405),   # 0.3.1: no state
])
def test_selfconsistent_finds_the_main_branch(b_t, current_a, eta, q):
    # Several steady states exist; the stage reports the main branch's (W7-X
    # sweep, research/NOTES_MUGS3.md), the same branch at every entered B.
    res = run_chain(GyrotronParams(b_cavity_t=b_t, current_a=current_a),
                    stages=("cavity", "interaction", "selfconsistent"))
    s = res.scalars
    assert s["sc_converged"] == 1
    assert s["sc_eta_el"] == pytest.approx(eta, abs=0.003)
    assert s["sc_q_diffractive"] == pytest.approx(q, rel=0.01)
    assert abs(s["sc_frequency_hz"] - s["cavity_frequency_hz"]) < 3 * 140.2e9 / 854


def test_selfconsistent_no_state_below_start():
    res = run_chain(GyrotronParams(current_a=5.0), stages=("cavity", "interaction",
                                                           "selfconsistent"))
    assert not res.errors
    assert res.scalars["sc_converged"] == 0 and res.scalars["sc_power_rf_w"] == 0
    assert "sc_b" not in res.arrays


def test_operating_point_follows_the_entered_field_and_current():
    res = run_chain(GyrotronParams(b_cavity_t=5.53), stages=("cavity", "interaction"))
    s = res.scalars
    assert not res.errors
    assert s["eta_el"] == pytest.approx(0.287, abs=0.01)
    assert s["rf_power_w"] == pytest.approx(s["eta_el"] * 75.3e3 * 40, rel=1e-9)
    assert s["self_excited"] == 1
    low = run_chain(GyrotronParams(b_cavity_t=5.53, current_a=5.0), stages=("cavity", "interaction"))
    assert low.scalars["self_excited"] == 0  # 5 A is below the start current everywhere


def test_neighbour_mode_matches_full_search():
    from mugs.chain import neighbour_mode

    prof = cv.w7x_cavity()
    op = cv.solve_mode(prof, 28, 8)
    for m in (27, 29):
        fast, full = neighbour_mode(prof, op, m), cv.solve_mode(prof, m, 8)
        assert fast.frequency == pytest.approx(full.frequency, rel=1e-9)
        assert fast.q_diffractive == pytest.approx(full.q_diffractive, rel=1e-6)


def test_comparison_rows_are_labelled(w7x_result):
    rows = w7x_comparison(w7x_result)
    assert len(rows) == 21
    kinds = {r["kind"] for r in rows}
    assert kinds == {"independent check", "self-consistency", "depends on modelled geometry"}


def test_arrays_are_thinned(w7x_result):
    assert all(len(v) <= 1501 for v in w7x_result.arrays.values())


def test_svgs(w7x_result):
    svgs = chain_svgs(w7x_result)
    assert set(svgs) == {"schematic", "magnet", "beam", "alpha", "coupling", "cavity_profile", "cavity_field",
                         "efficiency", "start_currents", "selfconsistent_q",
                         "power_flow", "spent_beam", "window"}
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


def test_branch_seed_survives_a_lower_end_start_and_skips_side_roots():
    # Two cases where the chain's branch search used to fail (2026-12-23):
    # 80 keV in the cavity, 45 A, α 1.25: the most efficient start state sat
    # at the branch's lower end and did not refine with 128 electrons, so no
    # branch was followed; and 49 A with 2 mm more output rounding, where a
    # near-zero side root 420 MHz off was followed instead of the main branch
    # (2.3 kW). Direct MUGS-3 solves find the main branch in both.
    from mugs import validate as va

    p45 = replace(va.kit_curve_params(45), alpha=1.25)
    p49 = va.kit_curve_params(49)
    p49 = replace(p49, rounding_out_m=p49.rounding_out_m + 2e-3)
    for p, low in ((p45, 1.1e6), (p49, 1.2e6)):
        s = run_chain(p, ("cavity", "interaction", "selfconsistent", "output")).scalars
        assert s["out_best_power_w"] > low


def _anderson(alpha, spread=0.0):
    """MIT 1.5 MW 110 GHz (anderson2004psfc): digitised Fig. 2 cavity, R scaled to
    19.80 mm (the read-off 19.806 mm puts every mode 0.03 percent low),
    96 kV, 40 A, beam radius 10.24 mm (tax2013phd, same gun)."""
    from mugs.beam import space_charge_depression
    from mugs.reference import ANDERSON_2004_FIG2
    prof = tuple((z / 100, r / 100 * 19.80 / 19.806) for z, r in ANDERSON_2004_FIG2)
    dep = float(space_charge_depression(96e3, 40.0, alpha, 10.24e-3, 19.8e-3))
    p = GyrotronParams(name="MIT 110 GHz (Anderson 2004)", voltage_v=96e3, current_a=40.0,
                       depression_v=dep, alpha=alpha, velocity_spread=spread,
                       beam_radius_m=10.24e-3, b_cavity_t=4.4, mode_m=22, mode_p=6,
                       cavity_profile_m=prof)
    return run_chain(p, stages=("cavity", "interaction", "selfconsistent")).scalars


def _choi(voltage, current, alpha, spread=0.0, profile="v2005"):
    """MIT 110 GHz with Choi 2006's V-2005 cavity (Fig. 2, R scaled to 19.80 mm)
    or Anderson's V-2003 cavity, beam radius 10.0 mm (choi2006v2005)."""
    from mugs.beam import space_charge_depression
    from mugs.reference import ANDERSON_2004_FIG2, CHOI_2006_FIG2
    pts, r_read = ((CHOI_2006_FIG2, 19.794) if profile == "v2005" else (ANDERSON_2004_FIG2, 19.806))
    prof = tuple((z / 100, r / 100 * 19.80 / r_read) for z, r in pts)
    dep = float(space_charge_depression(voltage, current, alpha, 10.0e-3, 19.8e-3))
    p = GyrotronParams(name=f"MIT 110 GHz ({profile})", voltage_v=voltage, current_a=current,
                       depression_v=dep, alpha=alpha, velocity_spread=spread,
                       beam_radius_m=10.0e-3, b_cavity_t=4.4, mode_m=22, mode_p=6,
                       cavity_profile_m=prof)
    return run_chain(p, stages=("cavity", "interaction", "selfconsistent")).scalars


def test_choi_v2005_power_against_measurement_and_magy():
    """Choi 2006: measured 1.67 MW, 42 percent at 97 kV, 41 A, probe alpha 1.35
    (plus or minus 5 percent); MAGY triplet at the design point 1.62 MW. MUGS-3
    (chain 0.6.2): 1.69 MW and 1.68 MW. At alpha 1.40 the branch was lost before
    0.6.2 (0.67 MW: dead-end seed, start values every other grid step)."""
    meas = _choi(97e3, 41.0, 1.35)
    assert meas["sc_best_power_w"] == pytest.approx(1.67e6, rel=0.05)
    design = _choi(96e3, 40.0, 1.4)
    assert design["sc_best_power_w"] == pytest.approx(1.62e6, rel=0.05)


def test_choi_cavities_alike_in_single_mode():
    """MAGY put V-2003 and V-2005 at the same efficiency (Choi Fig. 1); the
    measured 37 to 42 percent step came from TE19,7 competition, which a
    single-mode MUGS-3 cannot show. MUGS-3: within 3 percent of each other."""
    old, new = _choi(96e3, 40.0, 1.4, profile="v2003"), _choi(96e3, 40.0, 1.4)
    assert new["sc_best_power_w"] == pytest.approx(old["sc_best_power_w"], rel=0.03)


def test_cavity_from_points_anderson_power_against_magy():
    """Cold beam, alpha 1.4: MAGY (Fig. 5, read by eye) about 1.73 MW and
    efficiency about 0.45; MUGS-3 1.64 MW, 0.451 (research/NOTES_ANDERSON_2004.md)."""
    s = _anderson(1.4)
    assert s["cavity_frequency_hz"] / 1e9 == pytest.approx(110.08, abs=0.01)
    assert s["sc_best_power_w"] / 1e6 == pytest.approx(1.73, rel=0.1)
    assert s["sc_best_eta_el"] == pytest.approx(0.45, abs=0.02)


def test_velocity_spread_lowers_anderson_power():
    """Measured alpha 1.33 with the gun paper's 5 percent spread (anderson2002gun):
    1.53 MW, below the cold beam's 1.57 MW and still above the measured 1.4 MW."""
    cold, warm = _anderson(1.33), _anderson(1.33, 0.05)
    assert warm["sc_best_power_w"] < cold["sc_best_power_w"]
    assert warm["sc_best_power_w"] / 1e6 == pytest.approx(1.53, abs=0.05)


def test_seed_polish_finds_the_efficient_root_at_a_fold():
    """At alpha 1.455422 the start batch reached only a side root at 4.40 T
    (1.59 MW, no branch through it); the efficient root, 1.72 MW, sits at the same
    B. The full-electron seed polish finds it: power within 1 percent of the
    value at alpha 1.4554."""
    bad, ref = _anderson(1.455422), _anderson(1.4554)
    assert bad["sc_best_power_w"] == pytest.approx(ref["sc_best_power_w"], rel=0.01)
    assert bad["sc_branch_b_min"] < 4.3995


def test_branch_continues_past_a_false_fold():
    """At alpha 1.3075 continuation from the high-field end stopped at 4.456 T
    (1.21 MW); the branch goes on to about 4.41 T, 1.55 MW. Following it along
    itself (selfconsistent.trace) reaches it."""
    s = _anderson(1.3075)
    assert s["sc_branch_b_min"] < 4.42
    assert s["sc_best_power_w"] / 1e6 == pytest.approx(1.55, abs=0.03)


def _mit_cold(**kw):
    """MIT TE22,6 at its best measured point (anderson2004psfc Fig. 3), cold beam."""
    from dataclasses import replace

    from mugs import catalogue, modemap

    base = replace(catalogue.preset("mit-110-te22-6").params, velocity_spread=0.0)
    p = replace(modemap.params_at(base, 4.3638, 0.1852), **kw)
    return run_chain(p, stages=("magnet", "beam", "modes", "cavity", "interaction",
                                "selfconsistent")).scalars


@pytest.mark.parametrize("kw, b_end, p_mw", [
    # The branch end is smooth in alpha and in current (research/NOTES_MUGS4.md, "The
    # branch end in the chain"). Chain 0.9.0 gave 4.4043 T and 1.56 MW (the less
    # efficient sheet), 4.4063 T and 1.81 MW (stopped on the first state),
    (dict(alpha=1.35), 4.4032, 1.597), (dict(alpha=1.70), 4.3850, 1.889),
    # ... and 4.3713 T here, where the efficient branch lies between two folds.
    (dict(current_a=70.0), 4.3706, 3.385),
])
def test_branch_end_is_smooth_in_alpha_and_current(kw, b_end, p_mw):
    s = _mit_cold(**kw)
    assert s["sc_branch_b_min"] == pytest.approx(b_end, abs=0.0008)
    assert s["sc_best_power_w"] / 1e6 == pytest.approx(p_mw, rel=0.01)


def test_m6_tolerance_at_the_w7x_branch_maximum():
    # M6 tolerance agreed 2026-12-23 (PROJECT.md Decisions), item (2): at the
    # branch maximum, self-consistent Q within 5 % of 1100, output power within
    # 5 % of 1 MW, total efficiency 45-50 % at 26.3 kV. Items (1) and (3) are
    # tests/test_validate.py.
    r = run_chain(w7x_params(), ("cavity", "interaction", "selfconsistent", "output"))
    a, s = r.arrays, r.scalars
    k = int(np.argmax(a["sc_eta_el"]))
    assert a["sc_q_diffractive"][k] == pytest.approx(1100, rel=0.05)
    assert s["out_best_power_w"] == pytest.approx(1e6, rel=0.05)
    assert 0.45 <= s["out_best_eta_total"] <= 0.50


def test_spread_benchmark_kalaria_w7x(monkeypatch):
    """kalaria2017phd App. A.5, Fig. A.10: W7-X TE28,8 at a constant 5.59 T,
    80 kV, 40 A, alpha 1.3, r_b 10.1 mm, sigma 1.4e7 S/m. Loss of output power
    against the cold beam at 15 / 20 percent alpha spread: TWANG 4.3 / 7.1,
    TWANG-PIC 4.2 / 7.1, EURIDICE 6.1 / 10.4 percent. MUGS-3 (chain 0.7.0,
    Gaussian in alpha): 1027 kW cold, 4.5 / 7.3 percent; a Gaussian in v_perp
    2.8 / 5.1 (research/NOTES_SPREAD.md)."""
    import mugs.cavity as cv

    monkeypatch.setattr(cv, "COPPER_CONDUCTIVITY", 1.4e7)
    st = ("cavity", "interaction", "selfconsistent")
    p = replace(w7x_params(), voltage_v=80e3, depression_v=0.0, alpha=1.3,
                beam_radius_m=10.1e-3, b_cavity_t=5.59)

    def out(q):
        s = run_chain(q, st).scalars
        return s["sc_power_rf_w"] - s["sc_power_ohmic_w"]

    cold = out(p)
    assert cold == pytest.approx(1.013e6, rel=0.03)         # the four codes: 1006-1020 kW

    def loss(alpha_spread, dist="alpha"):
        return 1 - out(replace(p, velocity_spread=alpha_spread / (1 + 1.3**2),
                               spread_distribution=dist)) / cold

    assert loss(0.15) == pytest.approx(0.043, abs=0.015)
    assert loss(0.20) == pytest.approx(0.071, abs=0.015)
    assert loss(0.20, "perp") < 0.75 * loss(0.20)


def test_ted_coax_170_2mw_through_the_chain():
    """Piosczyk 2006 [@piosczyk2006fec] Table I: the 2 MW industrial prototype,
    same cavity as fzk-coax-170, at 90 kV, 75 A, alpha 1.3, 6.87 T; 2 MW out,
    above 45 percent total with about 35 kV collector voltage. MUGS (chain
    0.6.4): 1.85 MW generated, 1.76 MW out, 42.6 percent total at 6.87 T; the
    branch peaks at 6.795 T (2.86 MW generated)."""
    from mugs.chain import preset_params

    r = run_chain(preset_params("ted-coax-170-2mw"))
    s = r.scalars
    assert r.errors == {}
    assert s["out_power_w"] == pytest.approx(2.0e6, rel=0.15)
    assert 0.40 < s["out_eta_total"] < 0.50
    assert 6.77 < s["sc_best_eta_el_b_t"] < 6.87
    assert s["out_max_depression_v"] > 35e3     # 35 kV reflects no electron


def test_fzk_coax_170_through_the_chain():
    # M7 R19 (1): the FZK 170 GHz coaxial pre-prototype. Cold TE34,19 against
    # Rzesnicki App. A.1 (170.024 GHz, Q 1662). At the entered 6.67 T and 80 kV
    # MUGS finds no TE34,19 steady state (start current above 75 A), as in his
    # Fig. 3.15a (6.667 T: TE34,19 lost at 75.5 kV, TE32,19 at 80 kV); the
    # branch peaks just above, near 6.70 T (Fig. 3.15b, 6.716 T: about 2.6 MW).
    from mugs.chain import fzk_coax_170_params

    r = run_chain(fzk_coax_170_params())
    s = r.scalars
    assert r.errors == {}
    assert s["cavity_frequency_hz"] == pytest.approx(170.02438e9, rel=5e-4)
    assert s["cavity_q_diffractive"] == pytest.approx(1662, rel=0.05)
    assert s["start_current_a"] > 75
    assert 6.68 < s["sc_best_eta_el_b_t"] < 6.73
    assert 0.35 < s["sc_best_eta_el"] < 0.5


def test_fzk_coax_140_through_the_chain():
    # Preset added 2026-12-24 (PROJECT.md decisions). Kern 1996 Tab. 7.2: cold
    # 139.96 GHz; single-mode steady state at 5.60 T 1.72 MW, eta_el 0.401;
    # multimode at the entered 5.62 T 1.67 MW, 0.380. MUGS (chain 0.6.1): best
    # 1.78 MW, 0.416 at 5.59 T; 1.52 MW, 0.356 at 5.62 T.
    from mugs.chain import fzk_coax_140_params

    r = run_chain(fzk_coax_140_params())
    s = r.scalars
    assert r.errors == {}
    assert s["cavity_frequency_hz"] == pytest.approx(139.96e9, rel=5e-4)
    assert 5.57 < s["sc_best_eta_el_b_t"] < 5.62
    assert s["sc_best_eta_el"] == pytest.approx(0.401, abs=0.03)
    assert s["sc_power_rf_w"] == pytest.approx(1.67e6, rel=0.15)


def test_fzk_coax_165_through_the_chain():
    # Preset added 2027-01-01 (PROJECT.md decisions): Iatrou et al. 1997, the FZK 165 GHz
    # axial-output coaxial tube at its highest measured point (6.63 T, 86 kV, 51 A,
    # alpha 0.86). Cold TE31,17: 164.976 GHz, Q 3010. Measured 1.17 MW out, 26.7 percent;
    # the source's eta_el is 29.2 percent (7 percent loss, 1.7 kV depression). MUGS
    # (chain 0.9.7): Q 3061, 1.232 MW RF, eta_el 0.286, 1.205 MW out, best at 6.628 T.
    from mugs.catalogue import preset

    r = run_chain(preset("fzk-coax-165").params)
    s = r.scalars
    assert r.errors == {}
    assert s["cavity_frequency_hz"] == pytest.approx(164.976e9, rel=5e-4)
    assert s["cavity_q_diffractive"] == pytest.approx(3010, rel=0.05)
    assert s["sc_eta_el"] == pytest.approx(0.292, abs=0.02)
    assert s["out_power_w"] == pytest.approx(1.17e6, rel=0.10)
    assert 6.61 < s["sc_best_eta_el_b_t"] < 6.65


def test_bveri_140_through_the_chain():
    # Preset added 2027-01-02: BVERI's 140 GHz TE22,6 tube at its measured point (68 kV, 28 A,
    # 5.5 T). Published Q 1286 (CST), 140.2 GHz and 430 kW measured. MUGS (chain 0.9.7):
    # 140.169 GHz, Q 1321, 364 kW out.
    from mugs.catalogue import preset

    r = run_chain(preset("bveri-140-te22-6").params)
    s = r.scalars
    assert r.errors == {}
    assert s["cavity_frequency_hz"] == pytest.approx(140.2e9, rel=5e-4)
    assert s["cavity_q_diffractive"] == pytest.approx(1286, rel=0.05)
    assert s["out_power_w"] == pytest.approx(430e3, rel=0.20)


def test_kit_dband_through_the_chain():
    # Preset added 2027-01-02, tapers inferred: KIT's D-band tube at its low-alpha design point
    # [@samartsev2015dband, Table I]: Q 1240, 140.05 GHz hot, 41.2 percent electronic, 1.40 MW.
    # MUGS (chain 0.9.7): Q 1235, 140.048 GHz, 42.2 percent.
    from mugs.catalogue import preset

    r = run_chain(preset("kit-dband-140-te22-8").params)
    s = r.scalars
    assert r.errors == {}
    assert s["cavity_q_diffractive"] == pytest.approx(1240, rel=0.02)
    assert s["sc_frequency_hz"] == pytest.approx(140.05e9, rel=1e-4)
    assert s["sc_eta_el"] == pytest.approx(0.412, rel=0.05)


def test_kit_demo_238_through_the_chain():
    # M7 R19 (1): KIT's 238 GHz coaxial DEMO design. Published (Franck Tab. 2.4,
    # multimode with 6 % spread): 1.9 MW, eta_el 0.33. The 50:1 compression needs
    # the shorter invented magnet (magnet.magnet_for_beam); nothing after the
    # cavity depends on it.
    from mugs.chain import kit_demo_238_params

    r = run_chain(kit_demo_238_params())
    s = r.scalars
    assert r.errors == {}
    assert s["cavity_frequency_hz"] == pytest.approx(237.5e9, rel=2e-3)
    assert s["sc_converged"] == 1
    assert s["sc_eta_el"] == pytest.approx(0.33, abs=0.05)
    assert s["out_power_w"] == pytest.approx(1.9e6, rel=0.15)


def test_coax_params_round_trip_through_a_record():
    from mugs.chain import kit_demo_238_params
    from mugs.results import params_from_toml, params_to_toml

    p = kit_demo_238_params()
    q = params_from_toml(params_to_toml(p))
    assert q.physics() == p.physics() and q.digest() == p.digest()
    assert w7x_params().insert_radius_m is None


@pytest.mark.parametrize("tube, expect, absent", [
    ("th1507", ["TE28,8 (to scale)", "diode MIG", "3 internal mirrors", "26.3 kV"], ["insert"]),
    ("kit-demo-238", ["coaxial", "insert 8.66 mm", "triode MIG", "output coupling not given"],
     ["Not a catalogue preset"]),
    ("mit-110-te22-6", ["axial output", "collector without depression"], ["insert"]),
])
def test_schematic_hollow_coaxial_axial(tube, expect, absent):
    # R22 / M7 (3): drawn from numbers for a hollow and a coaxial tube; facts that
    # are not chain inputs come from the catalogue. Cavity stage only: the
    # drawing copes with the stages that did not run.
    from mugs.chain import preset_params
    from mugs.plots import to_svg
    from mugs.schematic import draw

    import re

    res = run_chain(preset_params(tube), stages=("cavity",))
    svg = " ".join(re.findall(r">([^<>]+)</text>", to_svg(draw(res))))   # wrapped lines joined
    for text in expect + ["not to scale", "10 mm (cavity)"]:
        assert text in svg, text
    for text in absent:
        assert text not in svg, text


def test_schematic_of_custom_parameters_says_what_is_not_given():
    from dataclasses import replace

    from mugs.plots import to_svg
    from mugs.schematic import draw

    import re

    svg = to_svg(draw(run_chain(replace(w7x_params(), alpha=1.2), stages=("cavity",))))
    svg = " ".join(re.findall(r">([^<>]+)</text>", svg))
    assert "Not a catalogue preset" in svg and "gun type not given" in svg
