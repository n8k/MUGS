"""Validation against measured W7-X operating points (src/mugs/validate.py, research/NOTES_VALIDATION.md)."""

import pytest

from mugs import validate as va
from mugs.reference import W7X_MEASURED


def test_params_for_scales_the_space_charge_depression():
    lo, hi = va.params_for(80e3, 30.0), va.params_for(80e3, 49.0)
    assert lo.depression_v < 5.7e3 < hi.depression_v
    assert va.params_for(81e3, 40.0, 25e3).collector_depression_v == 25e3


def test_budget_ratio():
    ratio, err = va.budget_ratio()
    assert ratio == pytest.approx(0.948, abs=0.001) and err == pytest.approx(0.0066, abs=5e-4)


def test_row_deviation_and_sigma():
    r = va.Row("p", "output power", 1.0, 1.15, 0.0575, "MW", 5.56)
    assert r.deviation == pytest.approx(-0.1304, abs=1e-4) and r.sigma == pytest.approx(-2.609, abs=1e-3)
    assert "maquette" not in va.format_rows([r])


def test_maquette_record_at_the_branch_maximum():
    # Chain 0.4.2-0.4.3: 1.03 MW, 43.6 % against the measured 1.15 MW, 49 % (-2.1σ).
    # alpha = 1.4 instead of 1.3 reproduces 1.15 MW: the comparison is limited by
    # the unpublished alpha (research/NOTES_VALIDATION.md).
    m = W7X_MEASURED[0]
    s, err = va._run(va.params_for(m["voltage_v"], m["current_a"], m["collector_depression_v"]))
    assert not err
    assert s["out_best_power_w"] / 1e6 == pytest.approx(1.030, abs=0.01)
    assert s["out_best_eta_total"] == pytest.approx(0.436, abs=0.005)


def test_code_benchmark_kalaria_236ghz():
    # KIT's 236 GHz design, every input stated [@kalaria2017phd]; MUGS-3 at the
    # stated field, nothing tuned (research/NOTES_VALIDATION.md).
    rows = {(r.point, r.quantity): r for r in va.benchmark_kalaria()}
    p, e = rows["Kalaria table-2.8", "output power"], rows["Kalaria table-2.8", "interaction eff."]
    assert abs(p.deviation) < 0.01            # 960.3 kW against 960 kW
    assert abs(e.mugs - e.reference) <= 0.005  # 0.377 against "38 %" (rounded)
    # The time-dependent multi-mode run's final state: 1.9 % low in power,
    # 0.8 points in efficiency; open (about 4-5 mT of field).
    p2 = rows["Kalaria fig-2.6", "output power"]
    assert p2.deviation == pytest.approx(-0.019, abs=0.004)


def test_w7x_reconstructed_cavity_against_four_codes():
    # KIT's W7-X test case (App. A.5 of [@kalaria2017phd]): same beam, field and
    # conductivity, the real cavity in the codes and MUGS's reconstruction here.
    # MUGS 1027 kW; the codes 1005-1020 kW (their own spread is 1.5 %).
    rows = {r.point: r for r in va.benchmark_w7x_codes()}
    assert abs(rows["W7-X vs EURIDICE"].deviation) < 0.01
    assert all(abs(r.deviation) < 0.025 for r in rows.values())


def test_diode_alpha_scales_p_perp_with_voltage():
    from mugs.beam import split_momentum

    a, vs = va.diode_alpha(*va.DIODE_REFERENCE[:2])
    assert a == pytest.approx(va.DIODE_REFERENCE[2], abs=1e-6)
    a84, vs84 = va.diode_alpha(84e3, 40.0)
    assert a84 == pytest.approx(1.359, abs=0.002)
    pp81, _ = split_momentum(81e3 - vs, a)
    pp84, _ = split_momentum(84e3 - vs84, a84)
    assert pp84 / pp81 == pytest.approx(84 / 81, rel=1e-6)


def test_neutralisation_keeps_p_perp_and_lowers_alpha():
    from mugs.beam import split_momentum

    p = va.params_for(81e3, 40.0)
    q = va.neutralised(p, 0.6)
    assert q.depression_v == pytest.approx(0.4 * p.depression_v)
    assert q.alpha < p.alpha
    pp, _ = split_momentum(p.voltage_v - p.depression_v, p.alpha)
    pq, _ = split_momentum(q.voltage_v - q.depression_v, q.alpha)
    assert pq == pytest.approx(pp, rel=1e-9)


def test_diode_alpha_brings_both_measured_points_within_one_sigma():
    # No fitting: α 1.3 at the design point, p⊥ ∝ V. Fixed α gives -10.5 % and
    # +6.6 %; the diode scaling -2.9 % and +4.6 % (NOTES_VALIDATION.md).
    rows = [r for r in va.validate_w7x(alpha_model="diode") if r.quantity == "output power"]
    assert len(rows) == 2
    assert all(abs(r.sigma) < 1 for r in rows)


def test_format_sensitivity():
    names = [n for n, _, _ in va.SENSITIVITY_STEPS]
    s = va.Sensitivity("x", 1e6, 1e6, {n: (0.9e6, 1.1e6) for n in names},
                       {f: 0.8e6 for f in va.NEUTRALISATION})
    assert s.slope("alpha") == pytest.approx(0.1)
    out = va.format_sensitivity([s])
    assert "+10.0%" in out and "-20.0%" in out


def test_kit_curve_followed_with_80_kev_in_the_cavity():
    # KIT's calculated P(I) (Fig. 4 of [@dammertz_w7x_kit], digitised) with the
    # beam as KIT's codes take it: 80 keV in the cavity, no depression. With
    # V_sc from the current MUGS was -7.7 % at 49 A; now within 2.5 % everywhere.
    rows = [r for r in va.validate_w7x() if r.point.startswith("KIT")]
    assert len(rows) == 4
    assert all(abs(r.deviation) < 0.03 for r in rows)
    assert all(va.kit_curve_params(i).depression_v == 0 for i in (30, 49))
