"""M8 P3 step 3: the mode-map inputs (``modemap``). The runs themselves are long
(tools/mit_modemap.py); here only the beam at a map point and the scoring grid."""

import csv

import pytest

from mugs import modemap as mm
from mugs.catalogue import preset


@pytest.fixture(scope="module")
def mit():
    return preset("mit-110-te22-6").params


def test_anchor_gives_its_alpha(mit):
    a = mm.ANDERSON
    q = mm.params_at(mit, a.b_cavity_t, a.b_cathode_t)
    assert q.alpha == pytest.approx(a.alpha, rel=1e-6)
    assert q.beam_radius_m == pytest.approx(mit.beam_radius_m, rel=1e-12)
    assert q.b_cavity_t == a.b_cavity_t


def test_cathode_field_scaling(mit):
    """Lower cathode field: higher α, smaller beam; p⊥ ∝ B_cath^(-3/2)."""
    from mugs.beam import split_momentum

    a = mm.ANDERSON
    lo = mm.params_at(mit, a.b_cavity_t, 0.98 * a.b_cathode_t)
    hi = mm.params_at(mit, a.b_cavity_t, 1.02 * a.b_cathode_t)
    assert lo.alpha > a.alpha > hi.alpha
    assert lo.beam_radius_m < mit.beam_radius_m < hi.beam_radius_m
    ratio = (split_momentum(lo.voltage_v - lo.depression_v, lo.alpha)[0]
             / split_momentum(hi.voltage_v - hi.depression_v, hi.alpha)[0])
    assert ratio == pytest.approx((1.02 / 0.98) ** 1.5, rel=1e-9)
    assert mm.params_at(mit, a.b_cavity_t, 0.12) is None       # reflected


def test_follows_egun_along_the_band(mit):
    """Fig. 6's EGUN α at the low and high ends of the TE22,6 sweep, within 7 percent."""
    pts = [x for x in mm.measured_points() if x[0] == "TE22,6"]
    egun = [(float(r["b_cavity_t"]), float(r["alpha_egun"])) for r in csv.DictReader(
        ln for ln in (mm.REF / "anderson2004_fig6_alpha.csv").read_text().splitlines()
        if not ln.startswith("#"))]
    for b_e, a_e in (egun[0], egun[-1]):
        _, b, g = min(pts, key=lambda x: abs(x[1] - b_e))
        assert abs(b - b_e) < 0.006
        assert mm.params_at(mit, b, g).alpha == pytest.approx(a_e, rel=0.07)


def test_scoring_grid():
    pts = mm.measured_points()
    assert len(pts) == 42
    assert {m for m, *_ in pts} == {"TE19,7", "TE20,7", "TE21,6", "TE22,6", "TE23,6"}
    assert mm.same_mode("TE19,7", "TE-19,7") and mm.same_mode("TE22,6", "TE22,6")
    assert not mm.same_mode("TE21,6", "TE-21,7")
    rs = [dict(measured="TE22,6", mode="TE22,6"), dict(measured="TE19,7", mode="TE22,6")]
    assert mm.score(rs) == 0.5


def test_run_point_keeps_a_noise_floor(mit, monkeypatch):
    """Without one, a mode that decays early in the rise can never start."""
    from mugs import timedep as td

    class Seen(Exception):
        pass

    def fake(*a, **k):
        raise Seen(k["floor_w"])

    monkeypatch.setattr(td, "run_modes", fake)
    for startup, floor in ((mm.StartUp(), 10.0), (mm.StartUp(floor_w=0.0), 0.0)):
        with pytest.raises(Seen) as e:
            mm.run_point(mit, 4.40, 0.1846, [], startup=startup, spread_phases=4)
        assert e.value.args == (floor,)
