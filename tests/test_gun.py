"""mugs.gun (G1) against published guns and its own limits (PROJECT.md M9; NOTES_GUN_G1.md)."""

import sys
from pathlib import Path

import numpy as np
import pytest

from mugs import gun, validate
from mugs.chain import w7x_params

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gun_checks  # noqa: E402

FLAT = gun.MagnetronInjectionGeometry(0.05, 0.0, 1e-5)


def test_field_formula_limits():
    assert gun.cathode_field(FLAT, 1.0) == pytest.approx(1e5, rel=2e-4)          # V/d for a narrow gap
    coax = gun.MagnetronInjectionGeometry(0.05, 0.0, 0.05)
    assert gun.cathode_field(coax, 1.0) == pytest.approx(1 / (0.05 * np.log(2)))   # coaxial cylinders


def test_beam_radius_of_the_published_guns_within_3_percent():
    assert all(abs(r["radius"]) < 0.03 for r in gun_checks.compare())


def test_needed_field_within_10_percent_of_the_published_one():
    rows = [r for r in gun_checks.compare() if r["e_pub"]]
    assert len(rows) == 3 and all(abs(r["need"] / r["e_pub"] - 1) < 0.10 for r in rows)


def test_the_gap_formula_is_10_percent_low_for_diodes_and_fails_for_the_mit_triode():
    got = {r["name"]: r["e_gap"] / r["need"] for r in gun_checks.compare() if r["e_gap"]}
    assert got["EU 170 GHz 1995, 79 kV"] == pytest.approx(0.89, abs=0.01)
    assert got["MIT 170 GHz (triode)"] == pytest.approx(0.69, abs=0.02)       # non-adiabatic by design


def test_w7x_diode_acceptance():
    """MODEL.md 1.5: pinned at alpha 1.3 (81 kV, 40 A), G1 gives 1.359 and 1.287 at the two measured points."""
    p = w7x_params()
    g = gun.MagnetronInjectionGeometry(0.0489, 21.8, 0.02)              # radius and gap invented: the pin removes them
    bg, b = 0.237, 5.56
    dep = validate.diode_alpha(81e3, 40.0)[1]
    g = gun.calibrated(g, 1.3, 81e3, bg, b, depression_v=dep)
    for v, i, a in ((81e3, 40.0, 1.3), (84e3, 40.0, 1.359), (80.1e3, 41.0, 1.287)):
        r = gun.cavity_beam(g, v, bg, b, current_a=i, wall_radius_m=p.cavity_radius_m)
        assert r.alpha == pytest.approx(a, abs=0.003)
        assert r.alpha == pytest.approx(validate.diode_alpha(v, i)[0], abs=0.003)


def test_needed_field_inverts_cavity_beam():
    g = gun.MagnetronInjectionGeometry(0.049, 22, 0.0194)
    e = gun.needed_field(g, 1.4, 80e3, 0.2, 6.5)
    assert gun.cavity_beam(g, 80e3, 0.2, 6.5, field_v_per_m=e).alpha == pytest.approx(1.4, rel=1e-9)


def test_too_strong_a_field_mirrors_the_beam():
    g = gun.MagnetronInjectionGeometry(0.049, 22, 0.0194)
    assert gun.cavity_beam(g, 80e3, 0.2, 6.5, field_v_per_m=2e7).mirrored


def test_a_triode_needs_its_gap_voltage():
    g = gun.MagnetronInjectionGeometry(0.0495, 35, 0.005, gun_type="triode")
    with pytest.raises(ValueError, match="gap_voltage_v"):
        gun.cavity_beam(g, 83e3, 0.19, 6.7)
