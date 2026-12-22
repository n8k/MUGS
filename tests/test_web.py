"""mugs-web: form validation, runner and endpoints (M3)."""

import asyncio
from urllib.parse import urlencode

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from mugs.chain import w7x_params  # noqa: E402
from mugs_web.app import app  # noqa: E402
from mugs_web.forms import RunForm, params_for, parse, preset_form  # noqa: E402
from mugs_web.runner import Runner, RunTimeout  # noqa: E402

W7X = preset_form("w7x").model_dump()


@pytest.fixture(scope="module")
def client():
    app.state.runner = Runner(timeout=120)
    with TestClient(app) as c:
        yield c


# ---- forms --------------------------------------------------------------------------

def test_preset_round_trip():
    assert RunForm.from_params(w7x_params()).to_params(name=w7x_params().name) == w7x_params()
    assert params_for(preset_form("w7x")).name == w7x_params().name
    assert params_for(RunForm(**{**W7X, "alpha": 1.2})).name == "custom"


@pytest.mark.parametrize("field, value", [
    ("voltage_kv", 500), ("current_a", 0), ("depression_kv", -1), ("alpha", 0), ("b_cavity_t", 40), ("mode_p", 0), ("mode_m", 1.5),
    ("cavity_radius_mm", "abc"),
])
def test_bounds(field, value):
    form, errors = parse({**W7X, field: value})
    assert form is None and errors[0][0] == field


def test_consistency_rules():
    _, errors = parse({**W7X, "beam_radius_mm": 25})
    assert "beam radius" in errors[0][1]
    _, errors = parse({**W7X, "b_gun_t": 1.0, "b_cavity_t": 0.9})
    assert "cathode field" in errors[0][1]
    _, errors = parse({**W7X, "depression_kv": 45})
    assert "depression" in errors[0][1]


def test_unknown_field_rejected():
    form, errors = parse({**W7X, "path": "/etc/passwd"})
    assert form is None and errors[0][0] == "path"


# ---- runner -------------------------------------------------------------------------

def test_runner_timeout_kills_the_run():
    runner = Runner(timeout=0.05)
    with pytest.raises(RunTimeout):
        asyncio.run(runner.run(w7x_params(), ("orbit", "beam", "magnet")))
    assert not runner.busy


# ---- endpoints ----------------------------------------------------------------------

def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and "cavity" in body["stages"]


def test_index_has_w7x_values(client):
    r = client.get("/")
    assert r.status_code == 200
    assert 'name="cavity_radius_mm"' in r.text and 'value="20.48"' in r.text


def test_run_rejects_bad_input(client):
    r = client.get("/run?" + urlencode({**W7X, "alpha": 7}))
    assert r.status_code == 422
    assert "Not run" in r.text and "alpha" in r.text


def test_run_w7x_html_and_json(client):
    r = client.get("/run?" + urlencode(W7X))
    assert r.status_code == 200, r.text[:500]
    assert "Comparison with the published W7-X values" in r.text
    assert r.text.count("<svg") == 12
    assert "Output and energy balance" in r.text
    assert "self-consistent field, MUGS-3" in r.text
    assert "independent check" in r.text

    j = client.get("/api/run?" + urlencode(W7X)).json()
    assert j["cached"] is True  # same inputs as the HTML run
    assert set(j["timings"]) == {"magnet", "beam", "orbit", "modes", "cavity", "interaction",
                                 "competitors", "selfconsistent", "output", "plots"}
    assert j["preset"] == w7x_params().name
    assert j["scalars"]["cavity_frequency_hz"] / 1e9 == pytest.approx(140.201, abs=0.002)
    assert {r["kind"] for r in j["comparison"]} >= {"independent check"}
    assert j["scalars"]["best_eta_el"] == pytest.approx(0.28, abs=0.01)
    assert j["scalars"]["comp_TE29,8_start_current_a"] is None  # inf -> null


def test_run_hint_wording():
    from mugs_web.app import run_hint

    tail = ", and results of previous runs are cached."
    assert run_hint(None) == "Results of previous runs are cached."
    assert run_hint(0.4) == "A run takes about a second" + tail
    assert run_hint(3.4) == "A run takes about 3 seconds" + tail
    assert run_hint(17.0) == "A run takes about 15–25 seconds" + tail


def test_run_hint_uses_measured_runs(client):
    runner = client.app.state.runner
    client.get("/run?" + urlencode(W7X))
    assert runner.typical_seconds is not None
    page = client.get("/").text
    assert "A run takes about" in page and "results of previous runs are cached" in page
    assert "on the Pi" not in page
