"""MIT 140 GHz tube, TE2,3 at 64 kV [@kreischer1984efficiency]: best field against measurement and MIT's theory."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from mugs import beam
from mugs.chain import run_chain, w7x_params

DATA = Path(__file__).resolve().parents[1] / "data" / "reference"
RADIUS = 3.4856e-3      # fitted to 136.715 GHz (published 3.47 to 3.48 mm)


def table(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def test_best_field_of_te23():
    # cavity of temkin1982pulsed; the 20 mm input taper is assumed (no effect from 10 to 30 mm)
    current, alpha = 3.0, 1.5
    dep = float(np.atleast_1d(beam.space_charge_depression(64e3, current, alpha, 1.82e-3, RADIUS))[0])
    p = replace(w7x_params(), name="kreischer1984", mode_m=2, mode_p=3, voltage_v=64e3, current_a=current,
                alpha=alpha, depression_v=dep, b_cavity_t=5.30, b_gun_t=0.216, beam_radius_m=1.82e-3,
                cavity_radius_m=RADIUS, cavity_length_m=5 * 2.998e8 / 140e9, downtaper_deg=0.15,
                downtaper_length_m=20e-3, uptaper_deg=4.0, uptaper_length_m=10e-3, rounding_in_m=0.0,
                rounding_out_m=0.0, converter_loss=0.0, converter_stray=0.0)
    r = run_chain(p, ("cavity", "interaction", "selfconsistent"))
    assert not r.errors
    best = r.scalars["sc_best_eta_el_b_t"]
    rows = sorted((float(x["current_a"]), float(x["b_t"]))
                  for x in table("kreischer1984_fig1_best_field.csv") if x["mode"] == "TE2,3")
    measured = np.interp(current, *zip(*rows))
    theory = [float(x["b_t"]) for x in table("kreischer1984_fig2_theory.csv") if x["current_a"] == "3"][0]
    assert best == pytest.approx(measured, abs=0.012)
    assert best == pytest.approx(theory, abs=0.018)
    assert r.scalars["cavity_q_diffractive"] == pytest.approx(1500, rel=0.03)
