"""Result records, sweeps and the batch CLI (M5)."""

import math
from dataclasses import replace

import numpy as np
import pytest

from mugs import results as rs
from mugs import sweep as sw
from mugs.__main__ import main as cli
from mugs.chain import GyrotronParams, run_chain, w7x_params

# The cheap stages: enough to fill every part of a record in well under a second.
FAST = ("magnet", "modes")


def test_params_toml_round_trip():
    p = replace(w7x_params(), name='quote " and ünïcode', mode_m=27, b_cavity_t=5.6123456789)
    q = rs.params_from_toml(rs.params_to_toml(p))
    assert q == p
    assert isinstance(q.mode_m, int)


def test_params_from_dict_rejects_unknown_and_non_integer():
    with pytest.raises(ValueError, match="unknown"):
        rs.params_from_dict({"voltage": 80e3})
    with pytest.raises(ValueError, match="integer"):
        rs.params_from_dict({"mode_m": 27.5})
    assert rs.params_from_dict({"mode_m": 27.0}).mode_m == 27


def test_write_and_read_record(tmp_path):
    res = run_chain(w7x_params(), FAST)
    res.scalars["an_infinity"] = math.inf
    path = rs.write_record(res, tmp_path, commit="abc123")
    assert path.name == w7x_params().digest()
    assert {f.name for f in path.iterdir()} >= {"params.toml", "outputs.json", "arrays.npz",
                                                "magnet.svg", "coupling.svg"}
    rec = rs.read_record(tmp_path, path.name)
    assert rec.params == w7x_params()
    o = rec.outputs
    assert o["mugs_commit"] == "abc123" and o["chain_version"] == res.version
    assert o["stages"] == list(FAST) and o["sweep"] is None
    assert rec.scalars["an_infinity"] is None  # JSON has no infinity
    assert rec.scalars["cutoff_hz"] == pytest.approx(res.scalars["cutoff_hz"])
    np.testing.assert_array_equal(rec.arrays()["magnet_b"], res.arrays["magnet_b"])
    assert list(rec.svgs()) == o["plots"]
    assert all(t.startswith("<svg") for t in rec.svgs().values())


def test_rewriting_a_record_replaces_it_and_leaves_no_debris(tmp_path):
    res = run_chain(w7x_params(), FAST)
    rs.write_record(res, tmp_path, svgs={"a": "<svg/>"}, commit="one")
    rs.write_record(res, tmp_path, svgs={"b": "<svg/>"}, commit="two")
    rec = rs.read_record(tmp_path, w7x_params().digest())
    assert rec.outputs["mugs_commit"] == "two" and list(rec.svgs()) == ["b"]
    assert sorted(p.name for p in tmp_path.iterdir()) == [w7x_params().digest()]


def test_list_records_skips_junk_and_bad_ids(tmp_path):
    rs.write_record(run_chain(w7x_params(), FAST), tmp_path, svgs={}, commit="x")
    (tmp_path / "0123456789abcdef").mkdir()           # half-written: no files
    (tmp_path / "not-a-record").mkdir()
    (tmp_path / ".hidden.tmp").mkdir()
    assert [r.id for r in rs.list_records(tmp_path)] == [w7x_params().digest()]
    assert rs.list_records(tmp_path / "missing") == []
    for bad in ("../etc", "0123", "0123456789ABCDEF", ""):
        with pytest.raises(ValueError):
            rs.record_path(tmp_path, bad)


def test_git_commit_from_environment(monkeypatch):
    monkeypatch.setenv("MUGS_GIT_COMMIT", "deadbeef")
    assert rs.git_commit() == "deadbeef"


def _sweep_file(tmp_path, body):
    f = tmp_path / "s.toml"
    f.write_text(body, encoding="utf-8")
    return f


def test_sweep_file_points(tmp_path):
    s = sw.load_sweep(_sweep_file(tmp_path, """
name = "demo"
stages = ["modes", "magnet"]
[params]
alpha = 1.25
[axes]
b_cavity_t = { start = 5.5, stop = 5.6, num = 3 }
mode_m = [27, 28]
"""))
    assert s.stages == ("magnet", "modes")              # chain order
    pts = s.points()
    assert len(pts) == 6 and len({p.digest() for p in pts}) == 6
    assert [p.b_cavity_t for p in pts[::2]] == [5.5, 5.55, 5.6]
    assert all(p.alpha == 1.25 and p.name == "demo" and isinstance(p.mode_m, int) for p in pts)
    assert s.meta == {"name": "demo", "axes": ["b_cavity_t", "mode_m"]}


@pytest.mark.parametrize("body, msg", [
    ('[axes]\nalpha = [1.2]', "name"),
    ('name = "x"\n[axes]\nvoltage = [1.0]', "unknown parameter"),
    ('name = "x"\n[axes]\nalpha = {start = 1, stop = 2}', "start, stop, num"),
    ('name = "x"\n[axes]\nalpha = []', "non-empty"),
    ('name = "x"\nstages = ["launcher"]\n[axes]\nalpha = [1.2]', "unknown stage"),
    ('name = "x"\npreset = "iter"\n[axes]\nalpha = [1.2]', "preset"),
    ('name = "x"\nbogus = 1\n[axes]\nalpha = [1.2]', "unknown sweep key"),
    ('name = "x"\n[axes]\nalpha = {start = 1, stop = 2, num = 200}\n'
     'b_gun_t = {start = 0.2, stop = 0.3, num = 200}', "limit"),
])
def test_sweep_file_errors(tmp_path, body, msg):
    with pytest.raises(ValueError, match=msg):
        sw.load_sweep(_sweep_file(tmp_path, body))


def test_run_sweep_writes_records_and_resumes(tmp_path):
    s = sw.Sweep("demo", replace(w7x_params(), name="demo"), {"mode_m": [27, 28]}, ("modes",))
    log = []
    out = tmp_path / "out"
    summary = sw.run_sweep(s, out, jobs=1, log=log.append, commit="c")
    assert summary == dict(points=2, ran=2, skipped=0, failed={})
    recs = rs.list_records(out)
    assert {r.params.mode_m for r in recs} == {27, 28}
    assert all(r.outputs["sweep"] == {"name": "demo", "axes": ["mode_m"]} for r in recs)
    again = sw.run_sweep(s, out, jobs=1, log=log.append, commit="c")
    assert again["ran"] == 0 and again["skipped"] == 2


def test_prune_removes_only_this_sweeps_stale_records(tmp_path):
    out = tmp_path / "out"
    old = sw.Sweep("demo", replace(w7x_params(), name="demo"), {"mode_m": [26, 27]}, ("modes",))
    other = sw.Sweep("other", replace(w7x_params(), name="other"), {"mode_m": [29]}, ("modes",))
    for s in (old, other):
        sw.run_sweep(s, out, log=lambda *_: None, commit="c")
    rs.write_record(run_chain(replace(w7x_params(), mode_m=25), ("modes",)), out, {}, commit="c")
    new = replace(old, axes={"mode_m": [27, 28]})      # 26 left the sweep (or the chain version moved)
    sw.run_sweep(new, out, log=lambda *_: None, commit="c")
    removed = sw.prune_sweep(new, out, log=lambda *_: None)
    assert removed == [replace(old.base, mode_m=26).digest()]
    left = {(r.params.name, r.params.mode_m) for r in rs.list_records(out)}
    assert left == {("demo", 27), ("demo", 28), ("other", 29), (w7x_params().name, 25)}
    assert not [e for e in out.iterdir() if e.name.startswith(".")]
    assert sw.prune_sweep(new, out, log=lambda *_: None) == []


def test_cli_run_sweep_list(tmp_path, capsys):
    out = tmp_path / "out"
    assert cli(["run", "--set", "b_cavity_t=5.6", "--stages", "modes", "--out", str(out)]) == 0
    rid = capsys.readouterr().out.strip().split("/")[-1]
    assert rs.read_record(out, rid).params.b_cavity_t == 5.6
    f = _sweep_file(tmp_path, 'name = "cli"\nstages = ["modes"]\n[axes]\nmode_p = [7, 8]\n')
    assert cli(["sweep", str(f), "--out", str(out), "--dry-run"]) == 0
    assert "2 points" in capsys.readouterr().out
    assert cli(["sweep", str(f), "--out", str(out), "--jobs", "2"]) == 0
    capsys.readouterr()
    assert cli(["list", str(out)]) == 0
    assert capsys.readouterr().out.count("\n") == 3
    assert cli(["run", "--set", "nonsense=1", "--out", str(out)]) == 2
    g = _sweep_file(tmp_path / "out", 'name = "cli"\nstages = ["modes"]\n[axes]\nmode_p = [8]\n')
    assert cli(["sweep", str(f), str(g), "--out", str(tmp_path / "two"), "--dry-run"]) == 0
    assert cli(["sweep", str(g), "--out", str(out), "--prune"]) == 0
    assert "pruned 1 record" in capsys.readouterr().out


def test_catalogue_sweep_and_catalogue_preset(tmp_path):
    from pathlib import Path

    from mugs import catalogue

    s = sw.load_sweep(Path(__file__).parents[1] / "sweeps" / "catalogue_alpha_readings.toml")
    expect = sum(len(catalogue.preset(t).alternatives) for t in catalogue.complete_presets())
    assert len(s.points()) == expect >= 6 and s.meta["axes"] == []
    assert "magnet" not in s.stages      # KIT 238's illustrative beam stage fails by design
    f = _sweep_file(tmp_path, 'name = "k"\ncatalogue = "presets"')
    assert len(sw.load_sweep(f).points()) == len(catalogue.complete_presets())
    with pytest.raises(ValueError, match="alternatives"):
        sw.load_sweep(_sweep_file(tmp_path, 'name = "k"\ncatalogue = true'))
    f = _sweep_file(tmp_path, 'name = "k"\npreset = "kit-demo-238"\n[axes]\ncurrent_a = [60.0]')
    p = sw.load_sweep(f).points()[0]
    assert p.insert_radius_m == 8.66e-3 and p.current_a == 60.0
    with pytest.raises(ValueError, match="name"):
        sw.load_sweep(_sweep_file(tmp_path, 'name = "k"\ncatalogue = "presets"\n[axes]\nalpha = [1.2]'))


def test_example_sweep_file_loads():
    from pathlib import Path

    s = sw.load_sweep(Path(__file__).parents[1] / "sweeps" / "w7x_field_current.toml")
    assert len(s.points()) == 65


# ---- mugs-web ----------------------------------------------------------------------

fastapi = pytest.importorskip("fastapi")


@pytest.fixture
def web(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from mugs_web.app import app
    from mugs_web.runner import Runner

    s = sw.Sweep("demo sweep", replace(w7x_params(), name="demo sweep"),
                 {"mode_m": [28, 27]}, ("magnet", "modes"))
    sw.run_sweep(s, tmp_path, log=lambda *_: None, commit="c0ffee-dirty")
    single = run_chain(GyrotronParams(b_cavity_t=5.6), FAST)
    single.scalars["start_current_a"] = math.inf
    rs.write_record(single, tmp_path, commit="c0ffee")
    monkeypatch.setenv("MUGS_RESULTS_DIR", str(tmp_path))
    app.state.runner = Runner(timeout=60)
    app.state.records = None
    with TestClient(app) as c:
        yield c, single.params.digest()
    app.state.records = None


def test_results_list_page(web):
    c, single = web
    r = c.get("/results")
    assert r.status_code == 200
    assert "demo sweep" in r.text and "2 points over mode_m" in r.text
    assert r.text.index("<td class=\"num\">27</td>") < r.text.index("<td class=\"num\">28</td>")
    assert "Single runs" in r.text and single[:8] in r.text and "∞" in r.text


def test_record_page(web):
    c, single = web
    r = c.get(f"/results/{single}")
    assert r.status_code == 200
    assert "<svg" in r.text and "Run these parameters live" in r.text
    assert '<td class="num">inf</td>' in r.text  # an infinite start current survives the trip
    sweep_id = GyrotronParams(name="demo sweep", mode_m=27).digest()
    r = c.get(f"/results/{sweep_id}")
    assert r.status_code == 200 and "Sweep values" in r.text and "c0ffee-dirty" in r.text


@pytest.mark.parametrize("rid", ["..%2F..%2Fetc", "0123456789abcdef", "XYZ", "a" * 64])
def test_record_page_missing_or_malformed(web, rid):
    c, _ = web
    assert c.get(f"/results/{rid}").status_code == 404


def test_results_without_directory(monkeypatch):
    from fastapi.testclient import TestClient

    from mugs_web.app import app
    from mugs_web.runner import Runner

    monkeypatch.delenv("MUGS_RESULTS_DIR", raising=False)
    app.state.runner = Runner(timeout=60)
    app.state.records = None
    with TestClient(app) as c:
        assert "No results directory" in c.get("/results").text
    app.state.records = None


def test_params_toml_round_trip_with_profile_and_spread():
    p = replace(w7x_params(), velocity_spread=0.05,
                cavity_profile_m=((0.0, 0.0194), (0.01, 0.0198), (0.03, 0.021)))
    q = rs.params_from_toml(rs.params_to_toml(p))
    assert q == p and q.digest() == p.digest()


def test_concurrent_writers_of_one_record(tmp_path):
    """Several writers of the same record id at once (threads; CI pipeline 179
    had two worker processes): all succeed, one record is left."""
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(_write_w7x_record, [str(tmp_path)] * 12))
    names = [p.name for p in tmp_path.iterdir()]
    assert len(names) == 1 and not names[0].startswith(".")


def _write_w7x_record(root):
    from mugs.chain import ChainResult, w7x_params
    from mugs.results import write_record

    res = ChainResult(params=w7x_params(), scalars={"x": 1.0})
    return str(write_record(res, root, svgs={}, commit="test"))
