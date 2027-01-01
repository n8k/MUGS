"""Validation status, the CI gate and recorded changes (src/mugs/validation.py)."""

import copy

import pytest

from mugs import validation as va

STORED = va.load()


def _data(dev, cls="code-stated", version="1"):
    r = va._row(cls, "x", "X", "power", 1 + dev, 1.0, "MW", va.INDEPENDENT, [])
    return {**{g: [] for g in va.GROUPS}, "codes": [r], "chain_version": version, "computed": "d"}


def _first(dev, **kw):
    d = _data(dev, **kw)
    va.record(None, d)
    return d


def test_thresholds():
    for key, c in va.CLASSES.items():
        assert 0 < c.drift < c.green < c.amber, key
        assert [c.status(s * x) for x in (c.green, c.amber, c.amber * 1.01) for s in (1, -1)] == [
            va.GREEN, va.GREEN, va.AMBER, va.AMBER, va.RED, va.RED]


def test_stored_rows_are_consistent():
    rows = va.rows(STORED)
    assert len({r["id"] for r in rows}) == len(rows)
    for r in rows:
        want = None if r["deviation"] is None else va.CLASSES[r["cls"]].status(r["deviation"])
        assert r["status"] == want, r["id"]
        if want in (va.AMBER, va.RED):
            assert r["note"], f"{r['id']}: say why it is {want}"
        if r["change"] and va._worse(r["status"], r["change"]["status"]):
            assert r["change"]["reason"], f"{r['id']}: fell without a reason"
    assert va.check(STORED, copy.deepcopy(STORED)) == []


def test_field_rows():
    rows = {r["id"].removeprefix("field/"): r for r in STORED["field"]}
    assert len(rows) == 14 and all(r["unit"] == "T" and r["mugs"] for r in rows.values())
    # modes the source says never reached their best field are left out
    assert not [k for k in rows if "te0-3" in k or "te28-8/te28-8" in k]
    # an open question and a clean case (research/NOTES_KREISCHER_1984.md)
    assert rows["mit-110-te22-6"]["deviation"] == pytest.approx(0.0092, abs=0.001)
    assert abs(rows["mit-140-te2-3/te2-3/3.07A"]["deviation"]) < 0.002


def test_maquette_power_against_voltage():
    """[@dammertz2002tps] Fig. 12 at 5.56 T, 40 A: five compared points, the mode loss and the
    depressed point shown without a difference (MUGS is single-mode)."""
    import csv
    from pathlib import Path

    from mugs.reference import (DAMMERTZ_2002_FIG12_DEPRESSED, DAMMERTZ_2002_FIG12_LOST,
                                DAMMERTZ_2002_FIG12_MW)

    path = Path(__file__).resolve().parents[1] / "data" / "reference" / "dammertz2002_fig12.csv"
    with open(path, encoding="utf-8") as f:
        data = {(float(r["voltage_kv"]), float(r["depression_kv"])): float(r["power_mw"])
                for r in csv.DictReader(line for line in f if not line.startswith("#"))}
    assert all(data[(kv, 0)] == mw for kv, mw in DAMMERTZ_2002_FIG12_MW)
    assert data[(DAMMERTZ_2002_FIG12_LOST[0], 0)] == DAMMERTZ_2002_FIG12_LOST[1]
    assert data[DAMMERTZ_2002_FIG12_DEPRESSED[:2]] == DAMMERTZ_2002_FIG12_DEPRESSED[2]
    rows = {r["id"].removeprefix("w7x-fixed/fig12/"): r for r in STORED["w7x"] if "/fig12/" in r["id"]}
    compared = [k for k, r in rows.items() if r["deviation"] is not None]
    assert compared == ["74kV", "76kV", "78kV", "80kV", "82kV"]
    assert all(abs(rows[k]["deviation"]) < 0.08 for k in compared)
    assert {k for k, r in rows.items() if r["kind"] == va.NOT_COMPARED} == {"83kV", "84kV-depressed"}


def test_summary_counts_every_class():
    lines = va.summary(STORED).splitlines()
    sums = [sum(int(x.split()[i]) for x in lines[1:1 + len(va.CLASSES)]) for i in (-3, -2, -1)]
    assert sums == list(va.counts(va.rows(STORED)).values())
    assert sum(sums) == sum(r["deviation"] is not None for r in va.rows(STORED))


def test_check_reports_any_unrecorded_change():
    base = _first(-0.020)
    assert va.check(base, _data(-0.012))[0].startswith("moved:")     # better, but not recorded
    assert va.check(base, _data(-0.026))[0].startswith("worse:")     # small, but now amber
    gone = {**_data(0), "codes": []}
    assert "no longer computed" in va.check(base, gone)[0]
    assert "not stored" in va.check(gone, base)[0]
    none = _data(0)
    none["codes"][0].update(mugs=None, deviation=None, status=None)  # no steady state any more
    assert va.check(base, none)[0].startswith("worse:")


def test_a_fall_needs_a_reason():
    base = _first(-0.020)
    with pytest.raises(va.Fell, match="code-stated/x"):
        va.record(base, _data(-0.030, version="2"))
    with pytest.raises(va.Fell):
        va.record(base, _data(-0.030, version="2"), "  ")
    with pytest.raises(va.Fell, match="no longer computed"):
        va.record(base, {**_data(0), "codes": []})
    new = _data(-0.030, version="2")
    assert len(va.record(base, new, "better electrons")) == 1
    change = new["codes"][0]["change"]
    assert change == dict(deviation=-0.02, status="green", chain_version="2", date="d",
                          reason="better electrons")
    # nothing moves: the change stays on record
    again = _data(-0.030, version="3")
    assert va.record(new, again) == [] and again["codes"][0]["change"] == change
    # an improvement needs none, and is recorded too
    better = _data(-0.010, version="4")
    va.record(again, better)
    assert better["codes"][0]["change"]["status"] == "amber"
    assert better["codes"][0]["change"]["reason"] is None


def test_small_steps_add_up_to_a_recorded_change():
    d = _first(0.000)
    said = []
    for dev in (0.004, 0.008):          # each step is within the drift of 0.005
        new = _data(dev, version=str(dev))
        said.append(va.record(d, new))
        d = new
    assert [len(x) for x in said] == [0, 1]
    assert d["codes"][0]["change"]["deviation"] == 0.0


def test_changed_results_need_a_new_chain_version():
    base = _first(-0.020)
    moved = _data(-0.0215)                                  # well within the drift
    assert "not bumped" in va.check(base, moved)[0]
    with pytest.raises(va.NotBumped, match="code-stated/x"):
        va.record(base, moved)
    assert va.unversioned(base, _data(-0.020 + 0.5e-4)) == []       # another host's rounding
    # with a new version it is stored, and until then the check says it is outdated
    bumped = _data(-0.0215, version="2")
    assert va.check(base, bumped) == ["outdated: the stored numbers are chain 1's, this is 2"]
    assert va.record(base, bumped) == [] and "no_bump" not in bumped
    assert va.check(bumped, _data(-0.0215, version="2")) == []
    # or under the same version, with a reason, which stays until the next version
    va.record(base, moved, no_bump="not deployed yet")
    assert moved["no_bump"] == "not deployed yet"
    again, later = _data(-0.0215), _data(-0.0215, version="2")
    va.record(moved, again)
    va.record(moved, later)
    assert again["no_bump"] == "not deployed yet" and "no_bump" not in later


def test_changed_inputs_need_no_new_version():
    base, new = _first(-0.020), _data(-0.021)
    base["codes"][0]["inputs"], new["codes"][0]["inputs"] = "a", "b"
    assert va.unversioned(base, new) == [] and va.check(base, new) == []
    new["codes"][0]["inputs"] = "a"
    assert va.unversioned(base, new)
    # the branch maximum of the power table counts too
    base["codes"][0]["best"], new["codes"][0] = 1.5, {**base["codes"][0], "best": 1.6}
    assert va.unversioned(base, new) == ["code-stated/x: best 1.5 -> 1.6"]


def test_page_shows_status_and_changes(monkeypatch):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from mugs_web.app import app

    data = copy.deepcopy(STORED)
    row = data["codes"][0]
    row.update(status="amber", deviation=-0.03, change=dict(
        deviation=-0.01, status="green", chain_version="9.9", date="d", reason="a <reason>"))
    monkeypatch.setattr(va, "load", lambda: data)
    text = TestClient(app).get("/validation").text
    n = va.counts(va.rows(data))
    assert f"<b>{n['red']}</b> <span class=\"status status-red\">red</span>" in text
    assert "▼ worse, was −1.0 %" in text and "a &lt;reason&gt;" in text
