"""A run shows specs, results and sources of its own tube only, on the page and in the JSON."""

import re
from dataclasses import replace
from html import unescape
from urllib.parse import urlencode

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from mugs import bibliography, catalogue  # noqa: E402
from mugs.chain import run_chain, w7x_comparison, w7x_params  # noqa: E402
from mugs_web.app import _clean, app  # noqa: E402
from mugs_web.forms import RunForm, preset_form, presets  # noqa: E402
from mugs_web.runner import RunOutput  # noqa: E402

TUBES = list(presets())
NAMES = {"th1507": r"W7-?X|TH1507|Wendelstein|Maquette", "eu170-1995": r"TH1506",
         "mit-110-te22-6": r"\bMIT\b", "mit-110-te22-6-v2005": r"\bMIT\b", "mit-170-te28-8": r"\bMIT\b",
         "mit-140-te2-3": r"\bMIT\b",
         # FZK became KIT: one laboratory
         **dict.fromkeys(("fzk-140-te22-6", "fzk-coax-140", "fzk-coax-165", "fzk-coax-170", "kit-demo-236", "kit-demo-238",
                          "kit-dband-140-te22-8"),
                         r"\bFZK\b|\bKIT\b"),
         "ted-coax-170-2mw": r"\bTED\b", "caep-140-te7-3": r"\bCAEP\b",
         "bveri-140-te22-6": r"\bBVERI\b"}


@pytest.fixture(scope="module")
def result():
    return run_chain(w7x_params())


@pytest.fixture
def client(result, monkeypatch):
    """The site with one W7-X result standing in for every run: only the words are tested."""
    with TestClient(app) as c:
        runner = c.app.state.runner

        async def run(params, stages):
            return RunOutput(params=params, digest=params.digest(), scalars=result.scalars,
                             comparison=w7x_comparison(result), svgs={}, timings={}, errors={},
                             seconds=1.0, cached=False)

        monkeypatch.setattr(runner, "run", run)
        monkeypatch.setattr(runner, "stored", lambda *a: None)
        yield c


def query(tube, **changes):
    return urlencode(_clean({**preset_form(tube).model_dump(), **changes}))


def own_keys(tube):
    """The citation keys of the tube's own catalogue entry."""
    entry = catalogue.entries()[tube]
    text = " ".join(str(v) for k in ("cite", "notes") for v in entry.get(k, {}).values())
    return {k for k in bibliography.entries() if re.search(rf"(?<![\w-]){re.escape(k)}(?![\w-])", text)}


def words(page):
    """The page's text without the list of tubes to choose from and the reference list."""
    main = re.sub(r"<select id=\"tube-select\".*?</select>", "", page, flags=re.S)
    main = re.sub(r"<ol class=\"refs\">.*?</ol>", "", main, flags=re.S)     # titles: tested by key
    return unescape(re.sub(r"<[^>]+>", " ", main))


@pytest.mark.parametrize("change", [{}, {"alpha": 1.23}], ids=["preset", "custom"])
@pytest.mark.parametrize("tube", TUBES)
def test_run_names_its_own_tube_only(client, tube, change):
    page = client.get("/run?" + query(tube, **change))
    assert page.status_code == 200
    own = NAMES.get(tube)
    text = words(page.text)
    for other, pattern in NAMES.items():
        if pattern != own:
            hit = re.search(pattern, text)
            assert hit is None, f"{tube} shows {other}: ...{text[max(0, hit.start() - 80):hit.end() + 40]}..."

    j = client.get("/api/run?" + query(tube, **change)).json()
    assert j["tube"]["based_on"] == tube and j["tube"]["id"] == (None if change else tube)
    assert bool(j["comparison"]) == (tube == "th1507")
    assert j["published"] and j["sources"]
    assert {s["key"] for s in j["sources"]} <= own_keys(tube)
    assert all(s["text"] and "<" not in s["text"] for s in j["sources"])
    numbers = {s["n"] for s in j["sources"]}
    assert all(set(r["refs"]) <= numbers for r in j["published"])


@pytest.mark.parametrize("tube", TUBES)
def test_inputs_panel_cites_its_own_tube_only(tube):
    from mugs_web.forms import input_rows

    _, sources = input_rows(presets()[tube], bibliography.Citations())
    assert {s["key"] for s in sources} <= own_keys(tube)


@pytest.mark.parametrize("tube", TUBES)
def test_start_page_names_its_own_tube_only(client, tube):
    text = words(client.get(f"/?tube={tube}").text)
    for pattern in set(NAMES.values()) - {NAMES.get(tube)}:
        assert not re.search(pattern, text), (tube, pattern)


def test_run_without_a_tube_shows_no_published_values(client):
    p = replace(w7x_params(), alpha=1.23)
    q = urlencode(_clean(RunForm.from_params(p).model_dump()))
    j = client.get("/api/run?" + q).json()
    assert j["tube"] == dict(id=None, reading=None, based_on=None)
    assert not j["published"] and not j["sources"] and not j["comparison"]
    assert "published W7-X" not in client.get("/run?" + q).text
