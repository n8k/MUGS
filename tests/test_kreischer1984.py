"""MIT 140 GHz tube, TE2,3 at 64 kV [@kreischer1984efficiency]: best field against measurement and MIT's theory."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from mugs import beam, catalogue
from mugs.chain import run_chain

DATA = Path(__file__).resolve().parents[1] / "data" / "reference"


def table(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def test_best_field_of_te23():
    current = 3.0
    p = catalogue.preset("mit-140-te2-3").params
    dep = beam.space_charge_depression(p.voltage_v, current, p.alpha, p.beam_radius_m, p.cavity_radius_m)
    p = replace(p, current_a=current, depression_v=float(dep), b_cavity_t=5.30)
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
