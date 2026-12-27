"""Schlaich 2015 Figs. 3.5-3.6, KIT's start-ups of W7-X SN6, and the MUGS-4 run files.

M8 P3 step 4 (R26): schlaich2015timedependent Sections 3.3.3-3.3.5, digitised by
tools/digitise_schlaich2015_startup.py, run files written by
tools/schlaich2015_startup_run.py (research/NOTES_MUGS4.md, P3 step 4).
"""

import csv
import importlib.util
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest

from mugs import timedep as td

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data/reference/schlaich2015_startup.csv"
RUNS = [ROOT / "timedep/manual/mugs4_p3_w7x_schlaich_startup.toml",
        ROOT / "timedep/manual/mugs4_p3_w7x_schlaich_startup_spread.toml"]


def _curves():
    out = defaultdict(list)
    with CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            out[(r["code"], r["mode"], r["rotation"])].append((float(r["t_ns"]), float(r["power_kw"])))
    return {k: np.array(sorted(v)) for k, v in out.items()}


def test_digitised_startups_against_the_text():
    """The text: TE28,8 settles at 753 kW (EVRIDIKI) and 763 kW (SELFT); EVRIDIKI's
    legend lists the modes that pass 1 kW, SELFT's those that pass 10 W; all start
    from the noise floor."""
    allc = _curves()
    c = {k[1:]: v for k, v in allc.items() if k[0] == "EVRIDIKI"}
    s = {k[1:]: v for k, v in allc.items() if k[0] == "SELFT"}
    assert set(c) == {("TE28,8", "co"), ("TE27,9", "counter"), ("TE28,7", "co"), ("TE29,8", "co")}
    assert set(s) == {("TE28,8", "co"), ("TE26,9", "counter"), ("TE29,7", "co"), ("TE29,8", "co"),
                      ("TE30,9", "co")}
    so = s[("TE28,8", "co")]
    assert so[so[:, 0] >= 2000, 1].mean() == pytest.approx(763, rel=0.03)
    assert all(v[:, 1].max() >= 0.01 for v in s.values())
    op = c[("TE28,8", "co")]
    flat = op[op[:, 0] >= 2000, 1]
    assert flat.mean() == pytest.approx(753, rel=0.05)
    assert all(v[:, 1].max() >= 1.0 for v in c.values())
    assert all(v[v[:, 0] < 500, 1].max() < 0.1 for v in c.values())
    # the order: TE29,8 peaks (36 kW) before TE28,8 passes 10 kW, and is gone after
    t29 = c[("TE29,8", "co")]
    assert t29[:, 1].max() == pytest.approx(36, rel=0.05)
    t_peak = t29[t29[:, 1].argmax(), 0]
    t_op = op[op[:, 1] > 10, 0].min()
    assert 1250 <= t_peak < t_op <= 1450
    assert t29[t29[:, 0] > 1600, 1].max() < 1.0


@pytest.mark.parametrize("path", RUNS, ids=["cold", "spread"])
def test_run_files_are_the_generators(path):
    spec = importlib.util.spec_from_file_location("gen", ROOT / "tools/schlaich2015_startup_run.py")
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    spread = path.name.endswith("_spread.toml")
    assert path.read_text(encoding="utf-8") == gen.text(spread)
    run = td.load_run(path)
    assert len(run.modes) == 20 and run.floor_w == 10.0
    assert run.ramp_voltage_v[0] == 25e3 and run.ramp_voltage_v[-1] == pytest.approx(82.3e3)
    assert run.ramp_current_a[-1] == pytest.approx(41.7)
    assert run.perp_exponent == pytest.approx(1.267, abs=1e-3)
    assert (run.params.velocity_spread > 0) == spread
