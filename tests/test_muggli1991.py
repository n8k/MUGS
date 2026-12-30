"""EPFL 8 GHz tube [@muggli1991phd]: a midsection that opens by 0.2 degrees, then an output guide."""

import csv
from pathlib import Path

import numpy as np
import pytest

from mugs import cavity

DATA = Path(__file__).resolve().parents[1] / "data" / "reference"


def table(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


@pytest.fixture(scope="module")
def wall():
    z, r = np.array([[float(x["z_mm"]), float(x["r_mm"])] for x in table("muggli1991_cavity160.csv")]).T
    return cavity.CavityProfile(z * 1e-3, r * 1e-3)


def test_output_guide_is_not_the_midsection(wall):
    narrow, wide, length = cavity.midsection(wall)
    assert 22.4e-3 < narrow < wide < 23.3e-3        # the guide is 29.5 mm
    assert length == pytest.approx(0.20, abs=0.01)


def test_operating_mode(wall):
    row = [x for x in table("muggli1991_modes.csv") if (x["cavity"], x["q"]) == ("160", "1")][0]
    mode = cavity.solve_mode(wall, 0, 1)
    assert mode.frequency / 1e9 == pytest.approx(float(row["frequency_ghz"]), abs=1e-3)
    assert mode.q_diffractive == pytest.approx(float(row["q_diffractive"]), rel=0.03)


def test_constant_radius_midsection_as_before():
    straight = cavity.CavityProfile.from_angles(20e-3, 15e-3, 2.5, 14e-3, 15e-3, 3.0)
    assert cavity.midsection(straight) == pytest.approx((20e-3, 20e-3, 14e-3))
    # open at the end of the straight part, and a uniform guide: nothing else to choose
    assert cavity.midsection(cavity.CavityProfile.from_sections(19e-3, [(15e-3, 20e-3), (14e-3, 20e-3)]))[2] \
        == pytest.approx(14e-3)
    assert cavity.midsection(cavity.CavityProfile.uniform(20e-3, 14e-3))[2] == pytest.approx(14e-3)
