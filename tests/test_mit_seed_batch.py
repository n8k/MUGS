"""The MIT V-2003/V-2005 seed batch (tools/mit_seed_batch.py) without its long runs."""

import csv
import sys
from concurrent.futures import Future
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import mit_seed_batch as sb  # noqa: E402

MIXED = {"TE22,6": 0.65e6, "TE21,6": 0.27e6, "TE23,6": 0.11e6, "TE-20,7": -1e3, "TE-19,7": 1e3}


class Inline:
    """A ProcessPoolExecutor that runs each job at once, in this process."""

    def __init__(self, *_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def submit(self, f, *a):
        fut = Future()
        try:
            fut.set_result(f(*a))
        except Exception as e:  # noqa: BLE001
            fut.set_exception(e)
        return fut


@pytest.fixture
def quick(monkeypatch):
    def run_one(cavity, b_t, draw, hold_ns):
        return dict(cavity=cavity, b_cavity_t=b_t, draw=draw, hold_ns=hold_ns, **sb.ending(MIXED),
                    floors_w="", seed_scales="", energy_error="0", seconds=1)

    monkeypatch.setattr(sb, "ProcessPoolExecutor", Inline)
    monkeypatch.setattr(sb, "run_one", run_one)


def _rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def test_noise_draws():
    floors, scales = sb.draw_noise(0, 5, 4.41)
    assert np.all(floors == 10.0) and np.all(scales == 1.0)
    f1, s1 = sb.draw_noise(1, 5, 4.41)
    assert np.array_equal(f1, sb.draw_noise(1, 5, 4.41)[0])
    assert np.all((f1 >= 3.0) & (f1 <= 100.0)) and np.all((abs(s1) >= 0.1) & (abs(s1) <= 10.0))
    # other noise for another draw, and at another field: the fields can be pooled
    assert not np.allclose(f1, sb.draw_noise(2, 5, 4.41)[0])
    assert not np.allclose(f1, sb.draw_noise(1, 5, 4.405)[0])


def test_ending_keeps_every_mode():
    e = sb.ending(MIXED)
    assert (e["mode"], e["power_w"], e["power_TE21,6_w"]) == ("TE22,6", 650000, 270000)
    assert e["share"] == pytest.approx(0.65 / 1.031, abs=1e-4) and e["share"] < sb.PURE
    assert set(e) < set(sb.FIELDNAMES)


@pytest.mark.parametrize("start", [None, "", "header"])
def test_a_stopped_batch_resumes(quick, tmp_path, capsys, start):
    """Also from an empty file: a batch killed before its first result."""
    out = tmp_path / "seeds.csv"
    if start is not None:
        out.write_text(",".join(f'"{x}"' if "," in x else x for x in sb.FIELDNAMES) + "\n"
                       if start else "")
    sb.main(["run", "--out", str(out), "--fields", "4.41", "--draws", "1"])
    sb.main(["run", "--out", str(out), "--fields", "4.41", "--draws", "1", "2"])
    assert sorted((r["cavity"], r["draw"]) for r in _rows(out)) == [
        ("v2003", "1"), ("v2003", "2"), ("v2005", "1"), ("v2005", "2")]
    assert "2 runs to do" in capsys.readouterr().out.splitlines()[-3]
    with pytest.raises(SystemExit, match="hold-ns"):
        sb.main(["run", "--out", str(out), "--hold-ns", "30"])
    sb.main(["summary", str(out)])
    assert "mixed: v2005 4.410 T draw 2: TE22,6 0.65 MW, TE21,6 0.27 MW" in capsys.readouterr().out


def test_an_older_file_is_refused(quick, tmp_path):
    out = tmp_path / "old.csv"
    out.write_text("cavity,b_cavity_t,draw,mode\nv2003,4.41,1,TE-19;7\n")
    with pytest.raises(SystemExit, match="another version"):
        sb.main(["run", "--out", str(out)])


def test_the_default_batch(quick, tmp_path):
    out = tmp_path / "all.csv"
    sb.main(["run", "--out", str(out)])
    rows = _rows(out)
    assert len(rows) == 60 and {r["draw"] for r in rows} == {str(n) for n in range(1, 11)}
    assert {r["hold_ns"] for r in rows} == {"150.0"}


def test_summary_pools_the_fields():
    def rows(cavity, b, n19):
        return [dict(cavity=cavity, b_cavity_t=str(b), mode="TE-19,7" if i < n19 else "TE22,6")
                for i in range(10)]

    data = [r for b in sb.FIELDS for r in rows("v2003", b, 2) + rows("v2005", b, 0)]
    *each, both = sb.summarise(data)
    assert [s["b_cavity_t"] for s in each] == list(sb.FIELDS) and both["b_cavity_t"] is None
    assert all(s["p"] > 0.4 for s in each)
    assert (both["v2003"], both["v2005"]) == ((6, 30), (0, 30)) and both["p"] == pytest.approx(0.0237, abs=1e-4)
