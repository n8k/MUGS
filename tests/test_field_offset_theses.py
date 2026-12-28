"""KfK 140 GHz [@gantenbein1993phd] and EPFL 260 GHz [@braunmueller2016phd] tubes."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from mugs import beam, catalogue, cavity, chain, linear
from mugs import interaction as it

REF = Path(__file__).resolve().parents[1] / "data" / "reference"
STAGES = ("cavity", "interaction", "selfconsistent")
SIGMA = 2.9e7       # EPFL: half of ideal copper


def rows(name):
    text = (REF / name).read_text(encoding="utf-8").splitlines()
    return list(csv.DictReader(ln for ln in text if not ln.startswith("#")))


def run(profile, radius, **kw):
    p = replace(catalogue.preset("mit-110-te22-6").params, cavity_radius_m=radius,
                cavity_profile_m=tuple(zip(profile.z.tolist(), profile.r.tolist())), **kw)
    return chain.run_chain(p, stages=STAGES).scalars


@pytest.fixture(scope="module")
def epfl():
    t = rows("braunmueller2016_cavity.csv")
    return cavity.CavityProfile([float(r["z_mm"]) * 1e-3 for r in t],
                                [float(r["r_mm"]) * 1e-3 for r in t])


@pytest.fixture(scope="module")
def kfk():
    return cavity.tapered_cavity(8.11e-3, 16e-3, 2.5, 12e-3, 3.0, 11e-3, 4e-3, 4e-3)


def test_kfk_second_cavity(kfk):
    md = cavity.solve_mode(kfk, 10, 4)
    assert md.q_diffractive == pytest.approx(1150, rel=0.02)
    assert md.frequency == pytest.approx(139.99e9, rel=2e-4)      # measured


@pytest.mark.parametrize("kv", [74, 80, 84])
def test_kfk_power_against_voltage(kfk, kv):
    ref = {int(r["voltage_kv"]): r for r in rows("gantenbein1993_fig32.csv")}[kv]
    dep, alpha = 4e3, 0.95
    for _ in range(30):         # beta_perp 0.335 at the depressed energy
        alpha = 0.335 / np.sqrt(beam.beta_from_kinetic(kv * 1e3 - dep) ** 2 - 0.335**2)
        dep = beam.space_charge_depression(kv * 1e3, 25.0, alpha, 3.65e-3, 8.11e-3)
    s = run(kfk, 8.11e-3, mode_m=10, mode_p=4, voltage_v=kv * 1e3, current_a=25.0,
            depression_v=dep, alpha=float(alpha), beam_radius_m=3.65e-3, b_cavity_t=5.56,
            velocity_spread=0.1 * np.sqrt(2 / 3))
    assert s["sc_power_rf_w"] / 1e3 == pytest.approx(float(ref["theory_kw"]), rel=0.05)
    assert s["sc_power_rf_w"] / 1e3 == pytest.approx(float(ref["measured_kw"]), rel=0.06)


def test_epfl_start_currents(epfl):
    modes = cavity.find_modes(epfl, 7, 2, 260.4e9, 261.2e9, q_min=200, df=8e6)
    assert modes[0].frequency == pytest.approx(260.521e9, abs=3e6)
    assert modes[0].q_diffractive == pytest.approx(11860, rel=0.03)
    b = np.array([9.51, 9.53, 9.54, 9.55])
    best = np.full(b.size, np.inf)
    for md in modes[:2]:
        cp = it.couple(it.Beam(15.5e3, 1.7, 1.394e-3, 0.05), md, conductivity=SIGMA)
        i, _, ok = linear.start_current(linear.setup(cp, md), b, i_max=0.4)
        best = np.minimum(best, np.where(ok, i, np.inf))
    t = {(r["source"], float(r["b_cavity_t"])): float(r["current_ma"])
         for r in rows("braunmueller2016_fig4-2.csv")}
    for source in ("experiment", "TWANGLIN"):
        ref = [t[source, x] for x in b]
        assert best * 1e3 == pytest.approx(ref, rel=0.15)


def test_epfl_steady_state(epfl):
    # Fig. 3.7: 35 W out at 20 mA, 9.535 T, alpha 1.9
    s = run(epfl, 2.3691e-3, mode_m=7, mode_p=2, voltage_v=15.5e3, current_a=0.020,
            depression_v=0.0, alpha=1.9, beam_radius_m=1.394e-3, b_cavity_t=9.535,
            velocity_spread=0.0, wall_loss_factor=np.sqrt(2.0))
    assert s["sc_power_diffracted_w"] == pytest.approx(35.0, rel=0.05)
    assert s["sc_energy_error"] < 0.01
