"""The EU 170 GHz TE32,9 ITER cavity (jelonnek2013ppps Fig. 2, digitised;
research/NOTES_JELONNEK_2013.md) against KIT's numbers.

- Cold TE32,9: 170.23 GHz (jelonnek2013ppps Table 2; avramidis2015interaction
  gives 170.204 GHz).
- KIT's code benchmark (avramidis2015interaction): 79.5 kV beam voltage, 40 A,
  uniform 6.78 T, alpha 1.3, beam radius 9.44 mm, ideal beam: EURIDICE with a
  floating carrier and PIC both give about 1087 kW at 170.232 GHz.
"""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from scipy.signal import savgol_filter

from mugs import cavity as cv
from mugs.catalogue import preset
from mugs.chain import run_chain

CSV = Path(__file__).resolve().parents[1] / "data" / "reference" / "jelonnek2013_fig2.csv"


def profile():
    with CSV.open() as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    z = np.array([float(r["z_mm"]) for r in rows]) * 1e-3
    r = savgol_filter(np.array([float(r["R_mm"]) for r in rows]), 7, 3) * 1e-3
    return z - z[0], r


def test_cold_mode():
    z, r = profile()
    mode = cv.solve_mode(cv.CavityProfile(z=z, r=r), 32, 9)
    assert mode.frequency == pytest.approx(170.23e9, rel=1e-3)
    assert 800 < mode.q_diffractive < 1200


def test_kit_benchmark():
    z, r = profile()
    p = replace(preset("th1507").params, name="egyc-bench", voltage_v=79.5e3, current_a=40.0,
                depression_v=0.0, alpha=1.3, beam_radius_m=9.44e-3, velocity_spread=0.0,
                electron_model="slow", b_cavity_t=6.78, mode_m=32, mode_p=9,
                cavity_profile_m=tuple(zip(z.tolist(), r.tolist())))
    s = run_chain(p, stages=("modes", "cavity", "interaction", "selfconsistent")).scalars
    assert s["sc_power_rf_w"] == pytest.approx(1.087e6, rel=0.03)
    assert s["sc_frequency_hz"] == pytest.approx(170.232e9, rel=2e-4)
