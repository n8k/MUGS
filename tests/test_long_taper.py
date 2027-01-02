"""Integration steps in a long open output taper, and the energy-balance guard."""

import csv
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from mugs import catalogue, cavity, chain, coax
from mugs import interaction as it
from mugs import selfconsistent as sc
from mugs.modes import chi_prime

REF = Path(__file__).resolve().parents[1] / "data" / "reference"
STAGES = ("cavity", "interaction", "selfconsistent")


def rows(name):
    text = (REF / name).read_text(encoding="utf-8").splitlines()
    return list(csv.DictReader(ln for ln in text if not ln.startswith("#")))


@pytest.fixture(scope="module")
def epfl_75mm():
    """EPFL 260 GHz tube at 20 mA (NOTES_BRAUNMUELLER_2016), the wall carried on to 75 mm."""
    t = rows("braunmueller2016_cavity.csv")
    z = [float(r["z_mm"]) * 1e-3 for r in t]
    r = [float(r["r_mm"]) * 1e-3 for r in t]
    slope = (r[-1] - r[-2]) / (z[-1] - z[-2])
    wall = tuple(zip(z + [75e-3], r + [r[-1] + slope * (75e-3 - z[-1])]))
    return replace(catalogue.preset("mit-110-te22-6").params, cavity_profile_m=wall,
                   cavity_radius_m=2.3691e-3, mode_m=7, mode_p=2, voltage_v=15.5e3,
                   current_a=0.020, depression_v=0.0, alpha=1.9, beam_radius_m=1.394e-3,
                   b_cavity_t=9.535, velocity_spread=0.0, wall_loss_factor=np.sqrt(2.0))


def test_long_taper_keeps_the_output_power(epfl_75mm):
    # Before the steps were split: 2.4 W out, energy balance 41 percent off, "converged"
    s = chain.run_chain(epfl_75mm, stages=STAGES).scalars
    assert s["sc_converged"] == 1
    assert s["sc_power_diffracted_w"] == pytest.approx(35.0, rel=0.05)     # thesis Fig. 3.7
    assert s["sc_energy_error"] < 0.01


def test_unbalanced_state_is_not_reported(epfl_75mm, monkeypatch):
    monkeypatch.setitem(chain.SC_KW, "max_phase", None)
    s = chain.run_chain(epfl_75mm, stages=STAGES).scalars
    assert s["sc_converged"] == 0 and s["sc_power_rf_w"] == 0
    assert s["sc_unbalanced_error"] > 0.3


@pytest.mark.parametrize("tube", [t if isinstance(t, str) else t.id
                                  for t in catalogue.complete_presets()])
def test_catalogue_tubes_keep_the_even_grid(tube):
    # the CAEP tube's output horn is the exception: 5.64 to 9.6 mm, so the wave's phase
    # turns fast in it and its steps are split; so is the end of the small MIT 140 GHz tube's.
    # FZK 165 GHz (74 mm domain, low alpha 0.86): steps split over part of the domain (223 -> 293 nodes)
    # BVERI 140 GHz: its steep 5 degree input taper and the end of its output taper
    ctx = chain.run_chain(catalogue.preset(tube).params, stages=("cavity",)).context
    even, _ = sc.setup(ctx["beam"], ctx["mode"], n_electrons=8, steps_per_unit=3.0)
    split, _ = sc.setup(ctx["beam"], ctx["mode"], n_electrons=8, steps_per_unit=3.0,
                        max_phase=chain.SC_KW["max_phase"])
    assert np.array_equal(even.z, split.z) == (tube not in {"caep-140-te7-3", "mit-140-te2-3",
                                                          "fzk-coax-165", "bveri-140-te22-6"})


def test_split_grid_nodes_and_midpoints():
    prof = cavity.tapered_cavity(8.11e-3, 16e-3, 2.5, 12e-3, 3.0, 11e-3, 4e-3, 4e-3)
    md = cavity.solve_mode(prof, 10, 4)
    st, _ = sc.setup(it.Beam(76e3, 1.0, 3.65e-3, 25.0), md, n_electrons=8, steps_per_unit=1.0,
                     max_phase=0.3)
    nodes, mid = st.z[::2], st.z[1::2]
    assert np.ptp(np.diff(nodes)) > 1e-6                 # it did split
    assert mid == pytest.approx((nodes[:-1] + nodes[1:]) / 2, abs=1e-15)
    k = np.sqrt(abs((st.omega_cold / 299792458.0) ** 2 - (chi_prime(10, 4) / st.radius) ** 2))
    assert (np.maximum(k[:-2:2], k[2::2]) * np.diff(nodes)).max() < 0.301


def test_advani_coaxial_mode_frequencies():
    base = chi_prime(21, 13)
    for r in rows("advani1999phd_fig4-8_coax_modes.csv"):
        chi = coax.eigenvalue(int(r["m"]), int(r["p"]), 23.258 / float(r["insert_mm"]))
        assert chi / base == pytest.approx(float(r["relative_frequency"]), abs=0.002), r
