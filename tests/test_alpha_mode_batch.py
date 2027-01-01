"""The alpha and spread batch (tools/alpha_mode_batch.py, M9 item 4) without its long runs."""

import csv
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import alpha_mode_batch as ab  # noqa: E402
import mit_modemap as mt  # noqa: E402
import mit_seed_batch as sb  # noqa: E402

from mugs import modemap as mm  # noqa: E402


def test_the_batch_is_the_approved_plan():
    assert len(ab.SINGLE) == 11 and len(ab.MAPS) == 5
    assert len(mm.measured_points()) == ab.MAP_POINTS
    assert len(ab.SINGLE) + len(ab.MAPS) * ab.MAP_POINTS == 221
    assert ab.ALPHA == mm.ANDERSON.alpha


def test_noise_differs_between_cathode_fields():
    a, b = (sb.draw_noise(1, 5, 4.41, g)[0] for g in (0.185, 0.192))
    assert not np.allclose(a, b)
    assert np.array_equal(a, sb.draw_noise(1, 5, 4.41, 0.185)[0])


def test_a_map_point_gets_its_beam_and_noise(monkeypatch):
    seen = {}

    def run_point(p, b, g, modes, startup, anchor, spread_phases):
        seen.update(p=p, startup=startup, anchor=anchor)
        return dict(b_cavity_t=b, b_cathode_t=g, mode="TE22,6", series=None)

    monkeypatch.setattr(mm, "run_point", run_point)
    job = ("mit-110-te22-6", "TE22,6", 4.41, 0.19, 8, 3e-7, 1.5e-7, 10.0)
    r = mt._one((*job, 1.305, 0.06, 0))
    assert seen["anchor"].alpha == 1.305 and seen["p"].velocity_spread == 0.06
    assert seen["startup"].floor_w == 10.0 and seen["startup"].seed == mm.StartUp.seed
    assert (r["anchor_alpha"], r["spread"], r["draw"], r["match"]) == (1.305, 0.06, 0, 1)
    mt._one((*job, 1.45, 0.025, 1))
    assert len(seen["startup"].floor_w) == len(seen["startup"].seed) == 5
    assert len(set(seen["startup"].floor_w)) == 5


def test_a_map_file_is_not_mixed(tmp_path):
    out = tmp_path / "m.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, mt.FIELDS)
        w.writeheader()
        w.writerow(dict(floor_w=10.0, anchor_alpha=1.305, spread=0.025, draw=0,
                        b_cavity_t=4.3, b_cathode_t=0.19))
    with pytest.raises(SystemExit):
        mt.main([str(out), "--alpha", "1.45"])


def test_finished_runs_are_kept_and_failed_ones_are_not(tmp_path):
    (tmp_path / "a.txt").write_text("finished")
    assert ab.single(tmp_path, "a", ["no_such_tool.py"])
    assert not ab.single(tmp_path, "b", ["no_such_tool.py"])
    assert not (tmp_path / "b.txt").exists()
