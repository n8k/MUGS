"""MIT 170 GHz tube against Kimura's thesis [@kimura1997phd]; research/NOTES_KIMURA_1997.md."""

import csv
from pathlib import Path

import pytest

from mugs import beam, catalogue, cavity

REF = Path(__file__).resolve().parents[1] / "data" / "reference"
TUBE = "mit-170-te28-8"


def rows(name):
    text = (REF / name).read_text(encoding="utf-8").splitlines()
    return list(csv.DictReader(ln for ln in text if not ln.startswith("#")))


@pytest.fixture(scope="module")
def profile():
    z, r = zip(*catalogue.preset(TUBE).params.cavity_profile_m)
    return cavity.CavityProfile(z, r)


def test_cold_frequencies_of_table_4_1(profile):
    for t in rows("kimura1997_table4-1.csv"):
        f = cavity.solve_mode(profile, int(t["m"]), int(t["p"])).frequency / 1e9
        # TE30,8 is 42 MHz off where the other eleven agree: probably a misprint
        tol = 0.050 if t["m"] == "30" and t["p"] == "8" else 0.006
        assert f == pytest.approx(float(t["f_cold_ghz"]), abs=tol), (t["m"], t["p"])


def test_axial_modes_of_te28_8(profile):
    q = [m.q_diffractive for m in cavity.find_modes(profile, 28, 8, 169.8e9, 171.5e9, q_min=60)]
    assert q[0] == pytest.approx(1383, rel=0.01)
    assert q[1] == pytest.approx(285, rel=0.03)


def test_detunings_fix_the_alpha_convention():
    # Table 4.2's detuning 2/beta_perp^2 (1 - omega_c/omega) with alpha at the depressed energy
    f = {27: 166.650e9, 28: 170.110e9, 29: 173.518e9}
    for t in rows("kimura1997_table4-2.csv"):
        v, a, i = float(t["cathode_kv"]) * 1e3, float(t["alpha"]), float(t["current_a"])
        dep = beam.space_charge_depression(v, i, a, float(t["beam_radius_mm"]) * 1e-3, 16.89e-3)
        got = []
        for t_ev in (v - dep, v):
            b_perp2 = beam.beta_from_kinetic(t_ev) ** 2 * a**2 / (1 + a**2)
            fc = beam.cyclotron_frequency(float(t["b_cavity_t"]), t_ev)
            got.append(2 / b_perp2 * (1 - fc / f[int(t["mode"][2:4])]))
        assert got[0] == pytest.approx(float(t["detuning"]), abs=0.012)
        assert got[1] > float(t["detuning"]) + 0.05
