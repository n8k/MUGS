"""Nusinovich, Thumm and Petelin 2014 Fig. 23 (nusinovich2014gyrotron50, from
rzesnicki2010record): the KIT 170 GHz coaxial pre-prototype's power against
cathode voltage at 80 A and 6.87 T, ending at the 2.2 MW record."""

import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "data" / "reference" / "nusinovich2014_fig23.csv"


def rows():
    with CSV.open() as f:
        return [{k: float(v) for k, v in r.items()}
                for r in csv.DictReader(line for line in f if not line.startswith("#"))]


def test_ends_at_the_record():
    """The top point is the 2.2 MW, 30 percent record."""
    top = max(rows(), key=lambda r: r["power_mw"])
    assert abs(top["power_mw"] - 2.2) < 0.03 and abs(top["efficiency_percent"] - 30) < 1
    assert 93.0 <= top["voltage_kv"] <= 94.0


def test_efficiency_against_80_amps():
    """The plotted efficiency is P/(V I) with I somewhat below 80 A in mid-sweep:
    0 to 1.3 points above P/(V x 80 A), and equal at the top."""
    rs = rows()
    for r in rs:
        if r["power_mw"] > 0.3:
            eta80 = r["power_mw"] * 1e6 / (r["voltage_kv"] * 1e3 * 80.0) * 100
            assert -0.2 < r["efficiency_percent"] - eta80 < 1.3, r
    assert [r["voltage_kv"] for r in rs] == sorted(r["voltage_kv"] for r in rs)
