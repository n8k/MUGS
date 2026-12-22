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
    # Chain 0.4.2: 1.03 MW, 43.6 % against the measured 1.15 MW, 49 % (-2.1σ).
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
