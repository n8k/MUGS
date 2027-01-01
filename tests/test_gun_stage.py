"""α from the gun, in front of the chain (M9): ``gun.carry``, the sweep option and the website's form."""

import csv
import json
from dataclasses import replace
from pathlib import Path
from urllib.parse import urlencode

import pytest

from mugs import gun
from mugs.catalogue import preset
from mugs.chain import w7x_params
from mugs.results import write_record
from mugs.sweep import load_sweep

REF = Path(__file__).resolve().parents[1] / "data" / "reference"
W7X = gun.VOLTAGE_RULES["th1507"]


def _rows(name):
    with open(REF / name, encoding="utf-8") as f:
        return list(csv.DictReader(x for x in f if x[0] != "#"))


@pytest.mark.parametrize("tube", gun.VOLTAGE_RULES)
def test_the_known_point_is_the_preset_itself(tube):
    p = preset(tube).params
    q = gun.carry(p, p.voltage_v, p.current_a, gun.VOLTAGE_RULES[tube])
    assert q is p and q.digest() == p.digest()


def test_w7x_at_other_voltages_and_currents():
    p = w7x_params()
    up, down = gun.carry(p, 84e3, 40.0, W7X), gun.carry(p, 80.1e3, 41.0, W7X)
    assert (up.alpha, down.alpha) == pytest.approx((1.401, 1.276), abs=0.001)
    more = gun.carry(p, 81e3, 50.0, W7X)
    assert more.alpha > p.alpha and more.depression_v == pytest.approx(7340, abs=10)
    changed = {k for k, v in up.physics().items() if v != p.physics()[k]}
    assert changed == {"voltage_v", "alpha", "depression_v"}


def test_w7x_follows_the_sn6_simulation():
    """ESRAY's α at three voltages (schlaich2015timedependent Fig. 3.1). The exponent was fitted to that sweep:
    this checks the code, not the physics."""
    p = replace(w7x_params(), voltage_v=82.3e3, current_a=40.93, alpha=1.343, depression_v=5.3e3)
    for kv, amps, want in ((71.7, 38.93, 1.053), (87.69, 41.93, 1.563)):
        assert gun.carry(p, kv * 1e3, amps, W7X).alpha == pytest.approx(want, rel=0.01)


def test_mit_110_follows_the_probe():
    """anderson2004psfc Fig. 8, known point at 95.9 kV."""
    rows = _rows("anderson2004_fig8_voltage.csv")
    known = next(r for r in rows if r["beam_energy_kev"] == "95.90")
    p = replace(preset("mit-110-te22-6").params, voltage_v=95.9e3, alpha=float(known["alpha_measured"]))
    for r in rows:
        q = gun.carry(p, float(r["beam_energy_kev"]) * 1e3, 40.0, gun.VOLTAGE_RULES["mit-110-te22-6"])
        assert q.alpha == pytest.approx(float(r["alpha_measured"]), abs=0.05)


def test_refusals():
    p = w7x_params()
    for v in (71e3, 90e3):
        with pytest.raises(ValueError, match="outside the range"):
            gun.carry(p, v, 40.0, W7X)
    with pytest.raises(ValueError, match="known point's voltage"):
        gun.carry(replace(p, voltage_v=95e3), 81e3, 40.0, W7X)
    with pytest.raises(ValueError, match="reflected"):
        gun.carry(replace(p, alpha=2.8), 87e3, 40.0, W7X)


# ---- sweeps ---------------------------------------------------------------------------
def _sweep(tmp_path, body):
    f = tmp_path / "s.toml"
    f.write_text('name = "gun"\nstages = ["modes"]\n' + body, encoding="utf-8")
    return load_sweep(f)


def test_sweep_with_alpha_from_the_gun(tmp_path):
    s = _sweep(tmp_path, 'alpha_from = "gun"\n[axes]\nvoltage_v = [81e3, 84e3]\nb_cavity_t = [5.56, 5.6]\n')
    pts = s.points()
    assert pts[0].digest() == w7x_params().digest()
    assert [p.alpha for p in pts] == pytest.approx([1.3, 1.3, 1.401, 1.401], abs=0.001)
    assert [p.b_cavity_t for p in pts] == [5.56, 5.6, 5.56, 5.6]
    from mugs.chain import run_chain

    rec = write_record(run_chain(pts[2], ("modes",)), tmp_path / "r", {}, sweep=s.meta)
    got = json.loads((rec / "outputs.json").read_text())["sweep"]["alpha_from_gun"]
    assert (got["known_voltage_v"], got["known_alpha"], got["perp_exponent"]) == (81e3, 1.3, 1.267)


@pytest.mark.parametrize("body, msg", [
    ('alpha_from = "gun"\n[axes]\nb_cavity_t = [5.5]\n', "voltage_v or current_a"),
    ('alpha_from = "gun"\n[axes]\nvoltage_v = [81e3]\nalpha = [1.2]\n', "none of"),
    ('alpha_from = "gun"\n[axes]\nvoltage_v = [81e3, 95e3]\n', "outside the range"),
    ('alpha_from = "guess"\n[axes]\nvoltage_v = [81e3]\n', "leave it out"),
    ('alpha_from = "gun"\npreset = "mit-170-te28-8"\n[axes]\nvoltage_v = [81e3]\n', "no gun model"),
])
def test_sweep_refusals(tmp_path, body, msg):
    with pytest.raises(ValueError, match=msg):
        _sweep(tmp_path, body)


# ---- the website ------------------------------------------------------------------------
def _query(tube="th1507", **change):
    from mugs_web.forms import preset_form

    return {**{k: v for k, v in preset_form(tube).model_dump().items() if v is not None}, **change}


def test_form():
    pytest.importorskip("fastapi")
    from mugs_web.forms import params_for, parse, preset_form

    # the known point left alone plays no part: the preset stays the preset
    form, _ = parse(_query(alpha_from="typed", known_voltage_kv="81", known_current_a="40"))
    assert form == preset_form("th1507")
    form, _ = parse(_query(alpha_from="gun"))
    assert params_for(form).digest() == w7x_params().digest() and params_for(form).name == w7x_params().name
    form, _ = parse(_query(alpha_from="gun", voltage_kv=84))
    p = params_for(form)
    assert p.alpha == pytest.approx(1.401, abs=0.001) and p.name.startswith("custom, from W7-X")
    # the same numbers typed by hand are the same run
    typed, _ = parse(_query(voltage_kv=84, alpha=p.alpha, depression_kv=p.depression_v / 1e3))
    assert params_for(typed).digest() == p.digest()
    # every preset with a gun model takes it, digitised wall included
    for tube in gun.VOLTAGE_RULES:
        form, errors = parse(_query(tube, alpha_from="gun", current_a=35))
        assert not errors and params_for(form).cavity_profile_m == preset(tube).params.cavity_profile_m
    for change, msg in (({"voltage_kv": 95}, "outside the range"), ({"known_voltage_kv": 60}, "known point's voltage"),
                        ({"alpha": 2.9, "voltage_kv": 87}, "reflected")):
        form, errors = parse(_query(alpha_from="gun", **change))
        assert form is None and msg in errors[0][1]
    form, errors = parse(_query("mit-170-te28-8", alpha_from="gun"))
    assert form is None and "no gun model" in errors[0][1]


def test_pages():
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from mugs_web.app import app
    from mugs_web.runner import Runner

    app.state.runner = Runner(timeout=120)
    with TestClient(app) as c:
        page = c.get("/").text
        assert 'name="alpha_from"' in page and "71.7 to" in page and "schlaich2015timedependent" not in page
        assert 'name="alpha_from"' not in c.get("/?tube=mit-170-te28-8").text
        r = c.get("/run?" + urlencode(_query(alpha_from="gun", voltage_kv=95)))
        assert r.status_code == 422 and "outside the range" in r.text
        q = urlencode(_query(alpha_from="gun", voltage_kv=84, current_a=42))
        text = c.get("/run?" + q).text
        assert "α from the gun:" in text and "not checked against data" in text
        assert '<option value="gun" selected>' in text
        got = c.get("/api/run?" + q).json()["alpha_from_gun"]
        assert got["known"]["alpha"] == 1.3 and got["run"]["alpha"] == pytest.approx(1.41, abs=0.01)
        assert c.get("/api/run?" + urlencode(_query())).json()["alpha_from_gun"] is None


def test_the_page_says_when_the_known_point_was_moved():
    """Nate's first run on testing: 84 kV typed as the known point, not as the run's voltage."""
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from mugs_web.app import app
    from mugs_web.runner import Runner

    app.state.runner = Runner(timeout=120)
    with TestClient(app) as c:
        q = urlencode(_query(alpha_from="gun", known_voltage_kv=84))
        assert "Check the known point" in c.get("/run?" + q).text
        j = c.get("/api/run?" + q).json()
        assert j["alpha_from_gun"]["run"]["alpha"] == pytest.approx(1.215, abs=0.001)
        row = next(r for r in j["comparison"] if r["quantity"].startswith("Pitch factor at the cavity"))
        assert row["published"] == "1.215 (input)"      # the run's own input, not the preset's
        ok = c.get("/run?" + urlencode(_query(alpha_from="gun", voltage_kv=84))).text
        assert "α from the gun:" in ok and "Check the known point" not in ok
