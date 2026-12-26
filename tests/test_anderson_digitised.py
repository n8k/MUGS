"""Digitised Anderson et al. 2004 Figs. 3, 6, 8 (tools/digitise_anderson2004.py): the
numbers agree with what the report's text states."""

import csv
from pathlib import Path

import numpy as np

REF = Path(__file__).resolve().parents[1] / "data" / "reference"


def _rows(name):
    lines = [ln for ln in (REF / name).read_text().splitlines() if ln and not ln.startswith("#")]
    return list(csv.DictReader(lines))


def test_mode_map():
    rows = _rows("anderson2004_fig3_modemap.csv")
    modes = {r["mode"] for r in rows}
    assert modes == {"TE19,7", "TE20,7", "TE21,6", "TE22,6", "TE23,6", "best"}
    best = sorted((float(r["b_cavity_t"]), float(r["b_cathode_t"])) for r in rows if r["mode"] == "best")
    assert abs(best[0][0] - 4.36) < 0.005          # "the point of highest efficiency, at B = 4.36 T"
    for r in rows:                                 # inside the plotted axes
        assert 4.33 < float(r["b_cavity_t"]) < 4.53 and 0.17 < float(r["b_cathode_t"]) < 0.22
    # every TE22,6 cavity field has a lower and an upper limit
    b = np.array([float(r["b_cavity_t"]) for r in rows if r["mode"] == "TE22,6"])
    assert all(np.sum(np.isclose(b, x)) == 2 for x in b)


def test_alpha_and_voltage_scan():
    a = _rows("anderson2004_fig6_alpha.csv")
    first = a[0]
    assert abs(float(first["alpha_measured"]) - 1.33) < 0.01     # "around 1.33"
    assert abs(float(first["alpha_egun"]) - 1.45) < 0.03         # "calculated alpha of 1.45"
    v = _rows("anderson2004_fig8_voltage.csv")
    top = max(v, key=lambda r: float(r["beam_energy_kev"]) if r["mode"] == "TE22,6" else 0)
    assert abs(float(top["beam_energy_kev"]) - 96) < 0.5 and abs(float(top["alpha_measured"]) - 1.2) < 0.02
