"""Ruess et al. 2018 Fig. 2 (ruess2018kitcoaxial, CC BY 4.0): the 170 GHz coaxial
pre-prototype's power against voltage at 6.87 T and 75 A, read by eye."""

import csv
from pathlib import Path

CSV = Path(__file__).resolve().parents[1] / "data" / "reference" / "ruess2018_fig2.csv"


def rows():
    with CSV.open() as f:
        return [{k: float(v) for k, v in r.items()}
                for r in csv.DictReader(line for line in f if not line.startswith("#"))]


def test_efficiency_is_output_over_beam_power():
    """The plotted efficiency is P_out / (V I) at 75 A from 84 kV up, within the reading
    error; at 77.5-82.5 kV it implies 61-65 A (the current was lower there)."""
    for r in rows():
        if r["voltage_kv"] >= 84:
            eta = r["power_mw"] * 1e6 / (r["voltage_kv"] * 1e3 * 75.0) * 100
            assert abs(eta - r["efficiency_percent"]) < 1.5, r
        elif 77 < r["voltage_kv"] < 83:
            amps = r["power_mw"] * 1e6 / (r["voltage_kv"] * 1e3 * r["efficiency_percent"] / 100)
            assert 60 < amps < 66, r


def test_peak_and_mode_loss():
    """2.0 MW at 92 kV, then the operating mode is lost at 93 kV."""
    rs = rows()
    best = max(rs, key=lambda r: r["power_mw"])
    assert (best["voltage_kv"], best["power_mw"]) == (92.0, 2.0)
    assert rs[-1]["voltage_kv"] == 93.0 and rs[-1]["power_mw"] < 1.0
    assert [r["voltage_kv"] for r in rs] == sorted(r["voltage_kv"] for r in rs)
