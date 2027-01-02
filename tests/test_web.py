"""mugs-web: form validation, runner and endpoints (M3)."""

import asyncio
import math
from urllib.parse import urlencode

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from mugs.chain import w7x_params  # noqa: E402
from mugs_web.app import app  # noqa: E402
from mugs_web.forms import RunForm, params_for, parse, preset_form  # noqa: E402
from mugs_web.runner import Runner, RunTimeout  # noqa: E402

W7X = {k: v for k, v in preset_form("w7x").model_dump().items() if v is not None}


@pytest.fixture(scope="module")
def client():
    app.state.runner = Runner(timeout=120)
    with TestClient(app) as c:
        yield c


# ---- forms --------------------------------------------------------------------------

def test_preset_round_trip():
    assert RunForm.from_params(w7x_params()).to_params(name=w7x_params().name) == w7x_params()
    assert params_for(preset_form("w7x")).name == w7x_params().name
    assert params_for(RunForm(**{**W7X, "alpha": 1.2})).name.startswith("custom, from W7-X")
    assert params_for(RunForm(**{**W7X, "tube": None, "alpha": 1.2})).name == "custom"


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


def test_dark_theme_by_default_with_a_toggle(client):
    page = client.get("/").text
    assert '<html lang="en" data-theme="dark">' in page
    assert 'id="theme-toggle"' in page
    assert ':root[data-theme="dark"]' in page and ':root[data-theme="light"]' in page
    assert 'localStorage.getItem("mugs-theme")' in page   # a chosen theme is remembered


def test_run_rejects_bad_input(client):
    r = client.get("/run?" + urlencode({**W7X, "alpha": 7}))
    assert r.status_code == 422
    assert "Not run" in r.text and "alpha" in r.text


def test_run_w7x_html_and_json(client):
    r = client.get("/run?" + urlencode(W7X))
    assert r.status_code == 200, r.text[:500]
    assert "Comparison with the published W7-X values" in r.text
    assert r.text.count("<svg") == 13 and 'class="schematic"' in r.text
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
    # non-finite scalars (e.g. an infinite start current) are sent as null
    assert all(v is None or math.isfinite(v) for v in j["scalars"].values())
    # chain 0.9.0: self-consistent linear start current (inf in fixed field)
    assert j["scalars"]["comp_TE29,8_start_current_a"] == pytest.approx(200, rel=0.05)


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


# ---- catalogue presets (R21) --------------------------------------------------------

from mugs import catalogue  # noqa: E402
from mugs_web.forms import presets, tube_of  # noqa: E402


def _form(tube, **change):
    v = {k: x for k, x in preset_form(tube).model_dump().items() if x is not None}
    return {**v, **change}


def test_every_preset_round_trips_through_the_form():
    for tube, pr in presets().items():
        for p in (pr.params, *pr.alternatives.values()):
            form = RunForm.from_params(p, tube)
            assert params_for(form) == p, tube
            assert tube_of(p) == (tube, None if p is pr.params else "alpha_before_depression")


def test_custom_run_keeps_the_tubes_hidden_inputs():
    p = params_for(RunForm(**_form("fzk-coax-170", current_a=60.0)))
    pr = catalogue.preset("fzk-coax-170")
    assert p.name.startswith("custom, from FZK 170 GHz")
    assert p.current_a == 60.0 and p.insert_radius_m == pr.params.insert_radius_m
    assert p.insert_groove_fraction == pytest.approx(pr.params.insert_groove_fraction, abs=1e-6)
    mit = params_for(RunForm(**_form("mit-110-te22-6-v2005", alpha=1.35)))
    assert mit.cavity_profile_m == catalogue.preset("mit-110-te22-6-v2005").params.cavity_profile_m
    assert tube_of(mit) == (None, None)


def test_insert_fields_only_for_coaxial_tubes():
    _, errors = parse({**W7X, "insert_radius_mm": 8.0})
    assert "coaxial tube only" in errors[0][1]
    coax = _form("kit-demo-238")
    del coax["insert_taper_deg"]
    _, errors = parse(coax)
    assert "every insert field" in errors[0][1]
    _, errors = parse(_form("kit-demo-238", insert_radius_mm=11.0))
    assert "insert radius" in errors[0][1]
    form, errors = parse({**W7X, "tube": "../../etc"})
    assert form is None and "unknown tube" in errors[0][1]


def test_index_lists_the_catalogue(client):
    r = client.get("/")
    menu = r.text.split('id="tube-select"')[1].split("</select>")[0]
    assert menu.count("<option") == len(presets()) == 16
    assert 'selected>W7-X 140 GHz / 1 MW (TH1507)' in r.text
    r = client.get("/?tube=fzk-coax-170")
    assert 'name="insert_radius_mm"' in r.text and "assumed" in r.text
    assert "B_cavity / compression 34.8" in r.text   # a derived input and its formula
    r = client.get("/?tube=mit-110-te22-6")
    assert "Digitised wall" in r.text and 'type="hidden" name="cavity_length_mm"' in r.text
    assert client.get("/?tube=nonsense").text.count("selected>W7-X") == 1
    assert client.get("/?preset=w7x").status_code == 200


def test_preset_run_page_shows_published_values_and_the_other_reading(client, tmp_path,
                                                                       monkeypatch):
    from mugs import sweep

    alt = catalogue.preset("mit-110-te22-6-v2005").alternatives["alpha_before_depression"]
    sweep.run_point(alt, tmp_path, ("cavity", "interaction", "selfconsistent", "output"))
    monkeypatch.setenv("MUGS_RESULTS_DIR", str(tmp_path))
    client.app.state.records = None
    try:
        r = client.get("/run?" + urlencode(_form("mit-110-te22-6-v2005")))
    finally:
        client.app.state.records = None
    assert r.status_code == 200
    assert "Published values for this tube" in r.text and "837" in r.text
    assert "Variance, α read before depression" in r.text and "No steady state found" not in r.text
    assert "No converter loss is applied" in r.text
    assert "<th class=\"num\">Variance</th>" in r.text and 'href="#ref-1">[1]</a>' in r.text
    assert '<li value="1" id="ref-1">' in r.text and "Physics of Plasmas" in r.text
    assert 'id="input-ref-1"' in r.text          # the panel reuses the page's numbers
    assert "Comparison with the published W7-X values" not in r.text
    assert "Run that reading" in r.text and "the catalogue sweep gives" in r.text
    assert f"/results/{alt.digest()}" in r.text


def test_about_page_and_main_page_text(client):
    r = client.get("/about")
    assert r.status_code == 200
    for link in ("docs/MODEL.md", "docs/ARCHITECTURE.md", "blob/main/LICENSE", "data/gyrotrons.toml"):
        assert link in r.text
    assert "Mostly Unified Gyrotron Simulator" in r.text and "<b>mixed</b>" in r.text
    r = client.get("/?tube=fzk-coax-170")
    assert "Runs the MUGS chain live" not in r.text and "experiments on the tube" not in r.text
    assert "<b>Gyrotron Properties</b>" in r.text and "where every input comes from" not in r.text
    assert "Shape of the spread" in r.text and "Gaussian in α" in r.text
    assert 'href="#input-ref-1">[1]</a>' in r.text and 'id="input-ref-1"' in r.text
    assert "<td>rzesnicki2007fzka7299</td>" not in r.text and "T. Rzesnicki, “Analyse" in r.text
    assert "Cavity wall" not in r.text                   # no digitised wall on this tube
    assert "Name: <b>FZK 170 GHz" in r.text and "Inputs: " in r.text
    from mugs import catalogue
    pr = catalogue.preset("fzk-coax-170")
    line = (f"Inputs: {len(pr.published())} published, {len(pr.assumed())} assumed\n"
            f"    and {len(pr.derived())} derived")
    assert line in r.text
    assert len(pr.published()) + len(pr.assumed()) + len(pr.derived()) == len(pr.inputs) and 'href="/about"' in r.text


def test_published_rows_compare_like_with_like():
    from dataclasses import replace

    from mugs import bibliography
    from mugs_web.app import published_rows

    def rows(tube, scalars, other=None, **change):
        p = replace(catalogue.preset(tube).params, **change)
        got, _ = published_rows(tube, p, scalars, bibliography.Citations(), other)
        return {r["quantity"]: r for r in got}

    s = {"sc_eta_el": 0.33, "sc_best_eta_el": 0.40, "out_power_w": 1.9e6, "out_best_power_w": 2.2e6,
         "out_best_b_t": 9.53, "sc_frequency_hz": 237.5e9, "sc_power_diffracted_w": 1.9e6}
    # a calculation: MUGS at the published field, not at its best one
    # (an interaction code's power is taken before the converter)
    r = rows("kit-demo-238", {**s, "out_power_w": 1.8e6})["Power leaving the cavity"]
    assert (r["kind"], r["variance"], r["mugs"]) == ("calculated", "0.00 %", "1.900 MW")
    assert "converter loss" not in r["note"]
    assert "stand-in converter loss" in rows("eu170-1995", s)["Output power"]["note"]
    # ... and no difference from a run at another field
    r = rows("kit-demo-238", s, b_cavity_t=9.5)["Power leaving the cavity"]
    assert r["variance"] == "—" and "published at 9.58 T" in r["note"]
    # a measurement: MUGS at its best field, with the other reading of alpha
    s = {"out_best_power_w": 1.54e6, "out_best_b_t": 4.405, "out_power_w": 1.5e6}
    got = rows("mit-110-te22-6", s, {"out_best_power_w": 1.68e6})
    r = got["Highest measured output power"]
    assert (r["kind"], r["variance"], r["other_variance"]) == ("measured", "+10.0 %", "+20.0 %")
    assert "4.405 T" in r["place"]
    # ... or at its own field where the catalogue has one (Kern Table 7.3: 5.63 T)
    s = {"out_best_power_w": 1.71e6, "out_best_b_t": 5.592, "out_power_w": 1.287e6}
    r = rows("fzk-coax-140", s)["Highest measured output power"]
    assert r["variance"] == "—" and "measured at 5.63 T: run that field" in r["note"]
    r = rows("fzk-coax-140", s, b_cavity_t=5.63)["Highest measured output power"]
    assert (r["mugs"], r["variance"]) == ("1.287 MW", "+10.0 %")
    # a target has no variance; a lower bound is only met or not
    assert got["Output power"]["kind"] == "target" and got["Output power"]["variance"] == "—"
    r = rows("ted-coax-170-2mw", {"out_best_eta_total": 0.65})["Total efficiency"]
    assert r["published"] == "above 0.45" and r["variance"] == "above"
    # changed inputs: the measurement was not made with them, the cold cavity does not care
    s = {"out_best_power_w": 2.558e6, "cavity_frequency_hz": 110.074e9}
    got = rows("mit-110-te22-6-v2005", s, voltage_v=90.24e3, current_a=56.0, alpha=1.54)
    r = got["Highest measured output power"]
    assert (r["mugs"], r["variance"], r["other_variance"]) == ("2.558 MW", "—", "—")
    assert "not compared: this run changes" in r["note"] and "current" in r["note"].lower()
    assert got["Cold-cavity frequency"]["variance"] == "0.00 %"
    got = rows("mit-110-te22-6-v2005", s, cavity_radius_m=19.9e-3)
    assert got["Cold-cavity frequency"]["variance"] == "—"
    # the other field, and what lies behind the cavity, leave the cavity's results comparable
    s = {"sc_power_diffracted_w": 1.9e6}
    r = rows("kit-demo-238", s, window_eps_r=5.5)["Power leaving the cavity"]
    assert r["variance"] == "0.00 %"
    # every preset and its other reading count as unchanged
    from mugs_web.forms import changed_inputs, presets
    for tube, pr in presets().items():
        assert all(not changed_inputs(p, tube) for p in (pr.params, *pr.alternatives.values()))
    # no steady state: nothing to compare
    r = rows("kit-demo-238", {"sc_eta_el": 0.0})["Electronic efficiency"]
    assert r["mugs"] == r["variance"] == "—" and "no steady state" in r["note"]


def test_variance_wording():
    from mugs_web.app import variance

    assert variance(1.05, 1.0) == "+5.0 %"
    assert variance(0.9, 1.0) == "−10.0 %"
    assert variance(236.054, 236.1) == "−0.02 %" and variance(1.00001, 1.0) == "0.00 %"
    assert variance(None, 1.0) == variance(1.0, 0) == "—"


# ---- visit log ------------------------------------------------------------------------

def test_visit_network():
    from mugs_web.visits import network

    assert network("203.0.113.77") == "203.0.113.0/24"
    assert network("2001:db8:1234:5678::1") == "2001:db8:1234::/48"
    assert network("::ffff:203.0.113.77") == "203.0.113.0/24"
    assert network("not an address") == ""
    assert network(None) == ""


def test_visit_log(client, caplog):
    import json

    headers = {"cf-connecting-ip": "203.0.113.77", "cf-ipcountry": "DE",
               "user-agent": "Mozilla/5.0 test", "referer": "https://example.org/",
               "host": "mugs.n8k.org"}
    with caplog.at_level("INFO", logger="mugs_web.visit"):
        assert client.get("/?tube=th1507", headers=headers).status_code == 200
        client.get("/healthz")
        client.get("/no-such-page", headers={"x-real-ip": "192.168.1.20"})
    lines = [json.loads(r.getMessage()) for r in caplog.records if r.name == "mugs_web.visit"]
    assert len(lines) == 2  # /healthz is not logged
    first, missing = lines
    assert first == {**first, "event": "visit", "host": "mugs.n8k.org", "method": "GET",
                     "path": "/", "status": 200, "tube": "th1507", "country": "DE",
                     "ip": "203.0.113.0/24", "ua": "Mozilla/5.0 test",
                     "referrer": "https://example.org/"}
    assert missing["status"] == 404 and missing["ip"] == "192.168.1.0/24"
    assert missing["country"] == ""


# ---- public pages: validation, about, headers -----------------------------------------

def test_validation_page(client):
    from mugs import validation

    data = validation.load()
    assert {r["tube"] for r in data["power"]} == set(presets())    # recompute with --write
    r = client.get("/validation")
    assert r.status_code == 200
    for label in (validation.INDEPENDENT, validation.GEOMETRY, validation.INFERRED,
                  validation.NOT_COMPARED):
        assert label in r.text
    assert "Amber and red" in r.text and "Cold frequency" in r.text and "−19.8 %" in r.text      # EU 170 cold Q
    assert "no steady state" in r.text
    assert 'href="#ref-1">[1]</a>' in r.text and 'id="ref-1"' in r.text
    # every citation on the page is in the bibliography
    from mugs.bibliography import entries

    keys = {k for g in validation.GROUPS for x in data[g]
            for k in x["cite"]}
    assert keys and keys <= set(entries())


def test_validation_rows():
    from mugs import validation

    data = validation.load()
    for g in validation.GROUPS:
        for r in data[g]:
            compared = r["mugs"] is not None and r["kind"] != validation.NOT_COMPARED
            assert (r["deviation"] is not None) == compared, r["point"]
            if compared:
                assert r["deviation"] == pytest.approx(r["mugs"] / r["published"] - 1, abs=2e-4)
            else:
                assert r["status"] is None


def test_validation_page_says_when_it_is_older_than_the_chain(client, monkeypatch):
    from mugs import validation

    old = {**validation.load(), "chain_version": "0.0.1"}
    monkeypatch.setattr(validation, "load", lambda: old)
    assert "a live run can differ" in client.get("/validation").text


def test_about_has_limits_contact_and_citation(client, monkeypatch):
    from mugs.chain import __version__ as chain_version

    text = client.get("/about").text
    assert 'id="limits"' in text and "One mode, steady state" in text
    assert 'id="contact"' in text and "/issues" in text and "mailto:" not in text
    assert "title   = {{MUGS}: Mostly Unified Gyrotron Simulator}" in text
    assert "version = {%s}" % chain_version in text
    monkeypatch.setenv("MUGS_CONTACT", "someone@example.org")
    assert 'href="mailto:someone@example.org"' in client.get("/about").text


def test_contact_accepts_only_links_and_addresses():
    from mugs_web.app import contact

    assert contact("https://example.org/me/") == dict(href="https://example.org/me/",
                                                      text="example.org/me")
    assert contact("javascript:alert(1)") is None and contact("") is None and contact(None) is None


def test_citation_file_has_the_current_version():
    from pathlib import Path

    from mugs.chain import __version__ as chain_version

    text = (Path(__file__).resolve().parents[1] / "CITATION.cff").read_text(encoding="utf-8")
    assert f"\nversion: {chain_version}\n" in text


def test_security_headers_and_script_nonces(client):
    import re

    seen = set()
    for path in ("/", "/about", "/validation", "/robots.txt", "/no-such-page"):
        r = client.get(path)
        policy = r.headers["content-security-policy"]
        assert "default-src 'none'" in policy and "frame-ancestors 'none'" in policy
        assert r.headers["x-content-type-options"] == "nosniff"
        nonce = re.search(r"script-src 'nonce-([^']+)'", policy)[1]
        seen.add(nonce)
        scripts = re.findall(r"<script[^>]*>", r.text)
        assert all(s == f'<script nonce="{nonce}">' for s in scripts)
        assert not re.search(r"\son\w+=", re.sub(r"<script.*?</script>", "", r.text, flags=re.S))
    assert len(seen) == 5       # a new nonce for every response


def test_head_robots_and_favicon(client):
    for path in ("/", "/about", "/validation", "/results", "/healthz", "/robots.txt"):
        assert client.head(path).status_code == 200, path
    assert client.head("/run?" + urlencode(W7X)).status_code == 405     # never costs a run
    robots = client.get("/robots.txt")
    assert robots.headers["content-type"].startswith("text/plain")
    assert "Disallow: /\n" in robots.text                                # not production
    for path in ("/favicon.svg", "/favicon.ico"):
        assert client.get(path).headers["content-type"] == "image/svg+xml"
    assert 'rel="icon"' in client.get("/").text
