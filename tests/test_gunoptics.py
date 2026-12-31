"""mugs.gunoptics: exact fields first, then the MIT 170 GHz triode against EGUN and measurement."""

import sys
from pathlib import Path

import numpy as np
import pytest

from mugs import gunoptics as go

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))


def circle(radius, n=60):
    t = np.linspace(0, np.pi, n + 1)
    return tuple(zip(radius * np.cos(t), np.abs(radius * np.sin(t))))


def test_concentric_spheres():
    a, b, v = 0.02, 0.05, 1000.0
    f = go.ElectrodeField([go.Electrode("in", v, circle(a, 80)), go.Electrode("out", 0.0, circle(b, 80))], panel_m=2e-3)
    k = v / (1 / a - 1 / b)
    for rad in (a * 1.005, 0.021, 0.03, 0.045):
        for th in (0.7, 1.571, 2.2):
            r, z = rad * np.sin(th), rad * np.cos(th)
            er, ez = f.field(r, z)
            assert f.potential(r, z)[0] == pytest.approx(k * (1 / rad - 1 / b), abs=0.004 * v)
            assert (er * np.sin(th) + ez * np.cos(th))[0] == pytest.approx(k / rad**2, rel=0.01)
            assert abs(er * np.cos(th) - ez * np.sin(th))[0] < 0.01 * k / rad**2


class Uniform:
    """Constant fields: E along r at large radius is nearly plane."""

    def __init__(self, er=0.0, ez=0.0):
        self.er, self.ez = er, ez

    def field(self, r, z):
        return np.full_like(r, self.er), np.full_like(r, self.ez)


class UniformB:
    def __init__(self, b):
        self.b = b

    def field_xyz(self, x):
        return np.broadcast_to([0.0, 0.0, self.b], np.shape(x))


def test_acceleration_along_the_axis_gives_the_potential_drop():
    beam = go.trace([Uniform(ez=-1e6)], UniformB(0.2), ((0.0, 0.05), (0.0, 0.049)), 0.08, n_rays=2)
    k = np.nanargmax(beam.z[:, 0])
    gamma = np.sqrt(1 + np.sum(beam.p[k, 0] ** 2))
    assert (gamma - 1) * 510998.95 == pytest.approx(1e6 * beam.z[k, 0], rel=1e-3)


def test_crossed_fields_give_the_drift_momentum():
    """From rest in E ⟂ B an electron gyrates about the drift E/B: p⊥ swings between 0 and 2E/B (slow)."""
    e, b = 1e6, 0.5
    beam = go.trace([Uniform(er=-e, ez=-1e5)], UniformB(b), ((0.0, 5.0), (0.0, 4.999)), 0.01, n_rays=1)
    p_perp = np.nanmax(np.hypot(beam.p[:, 0, 0], beam.p[:, 0, 1]))
    assert p_perp == pytest.approx(2 * e / b / 299792458.0, rel=0.01)


def test_space_charge_of_a_long_beam_in_a_pipe():
    """A thin ring beam, current density uniform along z: phi = lambda ln(R/r) / (2 pi eps0) outside it."""
    sc = go.SpaceCharge(0.0, 0.2, 0.02, 0.5e-3)
    z = np.linspace(0.0, 0.2, 2001)
    lam = 1e-9
    sc.solve(np.full_like(z, 0.01), z, np.full_like(z, lam * 0.2 / len(z)))
    want = lam * np.log(2) / (2 * np.pi * 8.8541878128e-12)
    assert sc.potential(np.array([0.005, 0.01]), np.array([0.1, 0.1])) == pytest.approx([want, want], rel=0.02)


@pytest.fixture(scope="module")
def gun():
    return go.Gun.load(Path(__file__).resolve().parents[1] / "geometries" / "mig" / "mit-170-te28-8.toml")


def test_mit_gun_file_matches_the_published_table(gun):
    (za, ra), (zb, rb) = gun.emitter
    assert np.hypot(zb - za, rb - ra) == pytest.approx(3.5e-3, rel=0.01)
    assert (ra + rb) / 2 == pytest.approx(49.5e-3, abs=1e-4)
    assert np.degrees(np.arctan2(ra - rb, zb - za)) == pytest.approx(35, abs=0.5)
    b = float(np.hypot(*gun.magnet.field(np.array(0.0495), np.array(0.0155))))
    assert b == pytest.approx(0.189, abs=0.0005)            # stated, not used in the coil fit


def test_mit_gun_design_point():
    """Kimura Table 3.5: alpha 1.6, spread 2.1 percent, depression 6 kV, at 83 / 19 kV and 38 A."""
    import gun_trajectories

    a, spread, dep = gun_trajectories.alpha(83.0, 19.0, 38.0, n_rays=12, grid_m=0.35e-3)
    assert a == pytest.approx(1.6, abs=0.05)
    assert 0.012 < spread < 0.025
    assert dep == pytest.approx(6e3, rel=0.03)


def test_alpha_peaks_and_falls_with_the_cathode_voltage():
    """What adiabatic theory cannot give (Fig. 3.15); no space charge, for speed."""
    import gun_trajectories

    lo, top, hi = (gun_trajectories.alpha(v, v * 19 / 83, 0.0, n_rays=6)[0] for v in (65.0, 81.0, 95.0))
    assert top > 1.3 * lo and top > 1.2 * hi


def test_mit_110_gun_file_matches_the_published_table():
    """Marchewka p. 60: 11.1 cm2 at 36 degrees; compression about 25 on the axis, not used in the coil fit."""
    g = go.Gun.load(Path(__file__).resolve().parents[1] / "geometries" / "mig" / "mit-110-te22-6.toml")
    (za, ra), (zb, rb) = g.emitter
    assert np.pi * (ra + rb) * np.hypot(zb - za, rb - ra) == pytest.approx(11.1e-4, rel=0.01)
    assert np.degrees(np.arctan2(ra - rb, zb - za)) == pytest.approx(36, abs=0.5)
    b = g.magnet.on_axis(np.array([(za + zb) / 2, g.z_cavity]))
    assert b[1] / b[0] == pytest.approx(25, abs=0.5)


def test_mit_110_gun_at_the_stated_compression():
    """Anderson Table 3.1 (alpha 1.4 at compression 22.13): MUGS a little high (research/NOTES_MARCHEWKA_2006.md)."""
    import gun_mit110

    r = gun_mit110.point(b_cathode_t=4.3 / 22.13, n_rays=12, grid_m=0.35e-3)
    assert r["b_cathode_t"] == pytest.approx(4.3 / 22.13, abs=1e-5)
    assert r["alpha"] == pytest.approx(1.48, abs=0.03)


def test_inverted_gun_follows_the_published_curves():
    """Advani Figs. 4.20 and 4.21, cathode field set once at 95 kV, 76 A (research/NOTES_ADVANI_1999.md)."""
    import gun_mit140_coax

    g = go.Gun.load(gun_mit140_coax.GUN)
    (za, ra), (zb, rb) = g.emitter
    assert np.hypot(zb - za, rb - ra) == pytest.approx(4.68e-3, rel=0.01)
    assert np.degrees(np.arctan2(ra - rb, za - zb)) == pytest.approx(25, abs=1)
    for kv, amps, want in ((95.0, 76.0, 1.532), (85.0, 76.0, 0.972), (95.0, 40.0, 1.828)):
        r = gun_mit140_coax.point(kv, amps, 0.14268, n_rays=10, grid_m=0.4e-3)
        assert r["alpha_mugs"] == pytest.approx(want, abs=0.04)


def test_mit_170_table_does_not_beat_a_constant_alpha():
    """Why the triode has no rule in ``gun.VOLTAGE_RULES`` (research/NOTES_GUN_G3.md). If this fails, the model got better: look again."""
    import gun_table

    table = gun_table.read(gun_table.OUT)
    assert len(table) == 255
    got = gun_table.compare(table)
    for key, want in (("4.11 measured, ratio 0.236", (0.13, 0.22)), ("4.11 measured, ratio 0.258", (0.26, 1.01)), ("3.15 EGUN", (0.30, 0.13))):
        assert tuple(got[key][1].values()) == pytest.approx(want, abs=0.02)
    # a table point again, by the trajectory code
    k = (82.5, 0.225, 35.0)
    assert gun_table.p_perp(*k)[0] == pytest.approx(table[k][0], rel=1e-3)
