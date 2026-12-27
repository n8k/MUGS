"""MUGS-1's diffractive Q against measured cold Q (yadav2013cavitygeometry,
research/NOTES_YADAV_2013.md): a 42 GHz TE0,3 cavity built with input and
output tapers of 1-5 degrees and middle sections of 36-54 mm.

Not stated, so assumed: the radius (from 42 GHz), taper lengths of 20 and
40 mm (Q moves by 1.6 percent for half or double), 44 mm for the taper scan
and 2/3 degrees for the length scan (the paper's final design).
"""

import csv
from pathlib import Path

import numpy as np
import pytest
from scipy.special import jnp_zeros

from mugs import cavity as cv

CSV = Path(__file__).resolve().parents[1] / "data" / "reference" / "yadav2013_q.csv"
RADIUS = jnp_zeros(0, 3)[-1] * 299792458.0 / (2 * np.pi * 42e9)


def rows(scan):
    with CSV.open() as f:
        return [r for r in csv.DictReader(line for line in f if not line.startswith("#"))
                if r["scan"] == scan]


def q(length_mm, theta_in, theta_out):
    prof = cv.tapered_cavity(RADIUS, length_mm * 1e-3, theta_in, 0.02, theta_out, 0.04)
    return cv.solve_mode(prof, 0, 3).q_diffractive


@pytest.fixture(scope="module")
def taper():
    return [(float(r["q_measured"]), float(r["q_cascade"]),
             q(44.0, float(r["theta_in_deg"]), float(r["theta_out_deg"]))) for r in rows("taper")]


def test_taper_scan_against_measurement(taper):
    """25 cavities: rms 1.9 percent, worst 4.2 percent (chain 0.9.1)."""
    dev = np.array([m / meas - 1 for meas, _, m in taper])
    assert np.sqrt(np.mean(dev**2)) < 0.03
    assert np.abs(dev).max() < 0.05


def test_taper_scan_against_cascade(taper):
    """MUGS sits 0.5-4 percent above Cascade, everywhere above (mean 1.7)."""
    dev = np.array([m / sim - 1 for _, sim, m in taper])
    assert 0.0 < dev.min() and dev.max() < 0.05


def test_length_scan():
    """Within 3.5 percent from 42 mm up; 4-7 percent low at 36-40 mm, where
    Cascade is low too (885 against 977 measured at 40 mm)."""
    for r in rows("length"):
        length, meas = float(r["length_mm"]), float(r["q_measured"])
        dev = q(length, 2.0, 3.0) / meas - 1
        assert abs(dev) < (0.035 if length >= 42 else 0.08), (length, dev)
