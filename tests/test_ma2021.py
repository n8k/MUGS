"""CAEP 140 GHz TE7,3 [@ma2021caep140]: start current, frequency and power, all measured against field."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from mugs import beam, catalogue
from mugs.chain import run_chain
from mugs.validation import CAEP_RADIUS_SCALE as K

DATA = Path(__file__).resolve().parents[1] / "data" / "reference"
TUBE = "caep-140-te7-3"


def table(name):
    with open(DATA / name, encoding="utf-8") as f:
        rows = list(csv.reader(line for line in f if not line.startswith("#")))
    return np.array(rows[1:], float).T


def run(current, alpha=1.4, scale=K, b=5.34):
    p = catalogue.preset(TUBE).params
    dep = beam.space_charge_depression(p.voltage_v, current, alpha, p.beam_radius_m, p.cavity_radius_m)
    p = replace(p, current_a=current, alpha=alpha, depression_v=dep, b_cavity_t=b,
                cavity_radius_m=p.cavity_radius_m * scale,
                cavity_profile_m=tuple((z, r * scale) for z, r in p.cavity_profile_m))
    r = run_chain(p, ("cavity", "interaction", "selfconsistent", "output"))
    assert not r.errors
    return r


@pytest.fixture(scope="module")
def high():
    return run(3.4)


def test_cold_cavity():
    s = run_chain(catalogue.preset(TUBE).params, ("cavity",)).scalars
    assert s["cavity_frequency_hz"] == pytest.approx(140.1e9, abs=0.05e9)
    assert s["cavity_q_diffractive"] == pytest.approx(1270.7, rel=0.06)


def test_power_against_field(high):
    # one input fitted: the radius, to the measured frequency
    b, p = table("ma2021_fig19_power.csv")
    s, a = high.scalars, high.arrays
    through = s["out_best_power_w"] / s["sc_best_power_w"]
    mine = np.interp(b[1:], a["sc_b"], a["sc_power_w"]) * through / 1e3
    d = np.abs(mine - p[1:])
    assert d.max() < 4.2 and np.median(d) < 2           # [kW], of 56 to 18
    assert s["out_best_power_w"] == pytest.approx(56e3, rel=0.06)


def test_start_current_has_no_field_offset(high):
    # the steep low-field side, 1.9 to 3.8 A; the MIT 110 GHz tube is about 36 mT off here
    b, i = table("ma2021_fig16_start_current.csv")
    bs, ist = np.asarray(high.arrays["ist_b"]), np.asarray(high.arrays["sc_ist"], float)
    low = np.isfinite(ist) & (bs <= high.scalars["sc_min_start_current_b_t"])
    order = np.argsort(ist[low])
    steep = i > 1.85
    gap = np.interp(i[steep], ist[low][order], bs[low][order]) - b[steep]
    assert steep.sum() == 6 and np.abs(gap).max() < 0.010


def test_frequency_against_field():
    b, f = table("ma2021_fig18a_frequency.csv")
    a = run(1.9, alpha=1.3).arrays
    d = np.interp(b, a["sc_b"], np.asarray(a["sc_frequency_hz"]) / 1e6) - f * 1e3
    assert np.ptp(d) < 12 and abs(d.mean()) < 25       # [MHz]; the mean is what the radius was set by
