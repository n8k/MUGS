"""M7 R19: coaxial eigenvalue solver and coaxial cold cavity (src/mugs/coax.py).

References: Rzesnicki 2007 App. A.1 (170 GHz, smooth-insert eigenvalues; f and
Q of the corrugated-insert cavity) and Franck 2017 Table 3.1 (SIM column).
Transcriptions in data/reference/, see tests/test_coax_reference.py.
"""

import csv
from pathlib import Path

import numpy as np
import pytest

from mugs import cavity as cv
from mugs import coax
from mugs.modes import chi_prime

REF = Path(__file__).resolve().parents[1] / "data" / "reference"


def _rows(name):
    with open(REF / name) as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def test_thin_insert_gives_the_hollow_eigenvalue():
    for m, p in [(1, 1), (8, 3), (22, 6)]:
        assert coax.eigenvalue(m, p, 1e4) == pytest.approx(chi_prime(m, p), rel=1e-6)


def test_rzesnicki_a1_eigenvalues_within_0_1_percent():
    # R19 (1): all 46 eigenvalues of App. A.1 with the smooth insert,
    # R_O = 29.55 mm, R_I = 7.86 mm. Worst 2e-4; with R_I = 7.8547 mm the
    # worst is 7e-6, so the table used about that radius.
    for r in _rows("rzesnicki2007_a1.csv"):
        chi = coax.eigenvalue(int(r["m"]), int(r["p"]), 29.55 / 7.86)
        assert chi == pytest.approx(float(r["chi"]), rel=1e-3)


def test_franck_table_3_1_sim_frequencies():
    # SIM, R_O 31.78, R_I 8.589292, depth 0.3009566 mm, C_phi 0.5 (Sec. 3.2).
    for r in _rows("franck2017_t31.csv"):
        chi = coax.eigenvalue(int(r["m"]), int(r["p"]), 31.78 / 8.589292, 0.3009566, 0.5, 31.78)
        f = coax.cutoff_frequency(chi, 31.78e-3)
        assert f == pytest.approx(float(r["f_sim_ghz"]) * 1e9, rel=1e-6)


def test_corrugated_insert_surface_wave_is_not_counted():
    # m = 45 in Franck's geometry: one surface wave at chi 116.85 (insert-only
    # condition); without removing it TE45,30 would be read as TE45,31.
    roots = coax.eigenvalues(45, 31.78 / 8.589292, 0.3009566, 0.5, chi_max=175, r_outer=31.78)
    assert len(roots.surface) == 1
    assert roots.surface[0] == pytest.approx(116.85, abs=0.01)
    assert coax.cutoff_frequency(roots.modes[29], 31.78e-3) == pytest.approx(234.4694e9, rel=1e-6)


def rzesnicki_cavity():
    """Fig. 3.13: outer wall 22 mm 3 deg / 16 mm / 30 mm 2.5 deg, 4 mm smoothing;
    insert 1 deg narrowing towards the collector, 7.86 mm at the middle of the
    cylinder (z = 30 mm; the drawing is schematic), 75 grooves 0.35 mm wide and
    0.44 mm deep."""
    outer = cv.tapered_cavity(29.55e-3, 16e-3, 3.0, 22e-3, 2.5, 30e-3, 4e-3, 4e-3, name="Rzesnicki")
    z = np.array([outer.z[0], outer.z[-1]])
    insert = cv.CavityProfile(z, 7.86e-3 - (z - 30e-3) * np.tan(np.radians(1.0)), name="insert")
    return coax.CoaxCavity(outer, insert, 0.44e-3, 75 * 0.35 / (2 * np.pi * 7.86), "Rzesnicki 170 GHz")


@pytest.mark.parametrize("m, p", [(34, 19), (33, 19), (35, 19), (31, 20), (32, 20)])
def test_rzesnicki_operating_mode_and_competitors(m, p):
    # The operating mode, its two main competitors and the two neighbours the
    # corrugation was designed to suppress: f within 5e-4, Q within 5 %.
    r = next(r for r in _rows("rzesnicki2007_a1.csv") if (int(r["m"]), int(r["p"])) == (m, p))
    mode = coax.solve_mode(rzesnicki_cavity(), m, p)
    assert mode.frequency == pytest.approx(float(r["f_ghz"]) * 1e9, rel=5e-4)
    assert mode.q_diffractive == pytest.approx(float(r["q"]), rel=0.05)


def test_insert_lowers_q_of_small_caustic_modes():
    # TE22,22 (caustic 6.5 mm, inside the insert's reach): the tapered,
    # corrugated insert lets it leak; Q about 300 (A.1: 292) instead of about
    # 1500 with a straight insert.
    cav = rzesnicki_cavity()
    straight = coax.CoaxCavity(cav.outer, coax.insert_profile(0, cav.outer.z[-1], 7.86e-3),
                               cav.corrugation_depth, cav.fill)
    q_taper = coax.solve_mode(cav, 22, 22).q_diffractive
    q_straight = coax.solve_mode(straight, 22, 22).q_diffractive
    assert q_taper == pytest.approx(292.24, rel=0.05)
    assert q_straight > 4 * q_taper


def _energy_by_integration(m, chi, ratio, depth, fill):
    # U⊥² / (π c² / k⊥²) from Eq. B.27 directly: annulus (rotating mode, 2π) plus
    # the electric field in M rectangular grooves, H_z ∝ cos(k⊥ (r − R_I + D)).
    from scipy.integrate import quad

    z = coax.radial_function(m, chi, ratio, depth, fill)
    dz = coax.radial_function(m, chi, ratio, depth, fill, derivative=True)
    xi = chi / ratio
    annulus = 2 * quad(lambda x: x * dz(x) ** 2 + m**2 / x * z(x) ** 2, xi, chi, limit=400)[0]
    if depth == 0:
        return annulus
    kd = chi * depth  # r_outer = 1
    # grooves: arc fraction fill of 2π R_I; E_φ = (ω/k⊥) Z(x_I)/cos(kd) sin(k⊥ s)
    grooves = 2 * fill * xi * (z(xi) / np.cos(kd)) ** 2 * (kd / 2 - np.sin(2 * kd) / 4)
    return annulus + grooves


@pytest.mark.parametrize(
    "m, p, ratio, depth, fill",
    [(34, 19, 29.55 / 7.86, 0.0, 0.5), (22, 22, 29.55 / 7.86, 0.0, 0.5),
     (34, 19, 29.55 / 7.86, 0.44 / 29.55, 0.53), (22, 22, 29.55 / 7.86, 0.44 / 29.55, 0.53),
     (45, 30, 31.78 / 8.589292, 0.3009566 / 31.78, 0.5)],
)
def test_normalisation_b29_b19_equals_the_field_energy(m, p, ratio, depth, fill):
    # Franck Eq. B.29 with the B.19 corrugation term against the integral of
    # Eq. B.27 over the annulus and the grooves.
    chi = coax.eigenvalue(m, p, ratio, depth, fill)
    closed = coax.normalisation(m, chi, ratio, depth, fill)
    assert closed == pytest.approx(_energy_by_integration(m, chi, ratio, depth, fill), rel=1e-6)
    if depth:  # the simplified ϖ′ leaves the groove energy out
        simple = coax.normalisation(m, chi, ratio, depth, fill, groove_fields=False)
        assert abs(simple / closed - 1) > 1e-6


_COMPETITORS = {(34, 19), (33, 19), (35, 19), (31, 20), (32, 20)}


def test_rzesnicki_band_statistics():
    # M7 R19 (amended 2026-12-23): the 33 App. A.1 modes with the caustic within
    # 2 mm of the insert. Base: median |Q error| 2.5 %, 24 of 33 within 5 %.
    # Guards the near-insert modes against a later change making them worse.
    rows = [r for r in _rows("rzesnicki2007_a1.csv")
            if abs(29.55 * int(r["m"]) / float(r["chi"]) - 7.86) <= 2.0]
    modes = coax.solve_modes(rzesnicki_cavity(), [(int(r["m"]), int(r["p"])) for r in rows], jobs=4)
    errors = [abs(md.q_diffractive / float(r["q"]) - 1) for md, r in zip(modes, rows, strict=True)]
    errors = np.array(errors)
    assert errors.size == 33
    assert np.median(errors) <= 0.03
    assert (errors <= 0.05).sum() >= 24


@pytest.mark.parametrize("m, p", [(28, 8), (34, 19), (8, 3)])
def test_thin_insert_coupling_and_ohmic_q_are_the_hollow_ones(m, p):
    from mugs.modes import coupling_factor

    r, rb, f = 20e-3, 0.5 * 20e-3, 140e9
    chi = coax.eigenvalue(m, p, 1e4)
    for rot in ("co", "counter"):
        assert coax.coupling_factor(m, chi, 1e4, rb, r_outer=r, rotation=rot) == pytest.approx(
            coupling_factor(m, p, r, rb, rotation=rot), rel=1e-6)
    assert coax.ohmic_q(m, chi, 1e4, f, r_outer=r) == pytest.approx(cv.ohmic_q(m, p, r, f), rel=1e-6)


def test_insert_wall_loading_and_ohmic_q():
    # Rzesnicki: outer wall 1 kW/cm2, insert below 0.1 kW/cm2 for TE34,19. The
    # loading ratio is Z^2(x_I)/Z^2(chi) (Franck Eq. B.31): 0.03 with a smooth
    # insert, which takes under 1 % of the loss (Q within 1 % of hollow).
    # TE22,22 (caustic 6.5 mm) loses much more on a smooth insert.
    r, f, ratio = 29.55e-3, 170e9, 29.55 / 7.86
    chi = coax.eigenvalue(34, 19, ratio)
    z = coax.radial_function(34, chi, ratio)
    assert z(chi / ratio) ** 2 / z(chi) ** 2 < 0.1
    q34 = coax.ohmic_q(34, chi, ratio, f, r_outer=r)
    assert q34 == pytest.approx(cv.ohmic_q(34, 19, r, f), rel=0.01)
    q22 = coax.ohmic_q(22, coax.eigenvalue(22, 22, ratio), ratio, f, r_outer=r)
    assert q22 < 0.5 * cv.ohmic_q(22, 22, r, f)
