"""Self-consistent linear start currents (linear.py; research/NOTES_LINEAR_START.md)."""

import numpy as np
import pytest

from mugs import cavity as cv
from mugs import interaction as it
from mugs import linear as ln
from mugs import selfconsistent as sc
from mugs.chain import GyrotronParams
from test_mugs1 import LI2016_PROFILE, _axial_mode, _sections

LI2016_BEAM = it.Beam(12e3, 1.75, 0.93e-3, 0.15)   # li2016thz330: 12 kV, alpha 1.75, 0.93 mm
LI2016_MODES = {1: 330.01e9, 2: 330.08e9, 3: 330.20e9, 4: 330.37e9}   # TE-3,4,q, Table 1


def _li(q):
    r_in, secs = LI2016_PROFILE
    prof = cv.CavityProfile.from_sections(r_in, _sections(r_in, secs), name="Li 2016")
    mode = _axial_mode(prof, 3, 4, LI2016_MODES[q])
    cp = it.couple(LI2016_BEAM, mode, n=2, rotation="counter",
                   conductivity=cv.COPPER_CONDUCTIVITY / 2)
    return cp, mode


@pytest.fixture(scope="module")
def w7x():
    p = GyrotronParams()
    prof = cv.tapered_cavity(radius=p.cavity_radius_m, length=p.cavity_length_m,
                             downtaper_deg=p.downtaper_deg, downtaper_length=p.downtaper_length_m,
                             uptaper_deg=p.uptaper_deg, uptaper_length=p.uptaper_length_m,
                             rounding_in=p.rounding_in_m, rounding_out=p.rounding_out_m)
    mode = cv.solve_mode(prof, p.mode_m, p.mode_p)
    bm = it.Beam(p.voltage_v - p.depression_v, p.alpha, p.beam_radius_m, p.current_a)
    return bm, mode, it.couple(bm, mode, rotation="co")


def test_first_order_is_the_eigenvalue_shift():
    # The analytic κ = σω²∫f j dz / N (biorthogonal norm with boundary terms)
    # against the eigenfrequency of the loaded cavity at a small current.
    cp, mode = _li(2)
    ls = ln.setup(cp, mode)
    b, cur = 6.041, 1e-6
    kappa, w_c = ln._kappa(ls, np.array([b]))
    w = w_c[0]
    for _ in range(10):
        dw = abs(w) * 1e-9
        r = ln.shoot(ls, np.array([w, w + dw]), cur, b)
        w -= r[0] / ((r[1] - r[0]) / dw)
    shift = (w - w_c[0]) / cur
    assert shift.real == pytest.approx(kappa[0, 0].real, rel=2e-3)
    assert shift.imag == pytest.approx(kappa[0, 0].imag, rel=2e-3)


def test_w7x_agrees_with_mugs3(w7x):
    # MUGS-3 tracks electrons through the same beam-loaded cavity
    # (selfconsistent.start_current); linear.py uses the exact linear response.
    # Measured 2026-12-26: 61.15 / 28.10 / 17.08 A against 61.08 / 28.10 / 17.09.
    bm, mode, cp = w7x
    b = np.array([5.515, 5.56, 5.60])
    cur, freq, found = ln.start_current(ln.setup(cp, mode), b)
    assert found.all()
    st, _ = sc.setup(bm, mode, rotation="co", n_electrons=16)
    c3, f3, conv = sc.start_current(st, b, np.stack([freq, cur], -1))
    assert conv.all()
    assert cur == pytest.approx(c3, rel=5e-3)
    assert freq == pytest.approx(f3, abs=1e6)
    assert cur[1] == pytest.approx(28.1, rel=0.01)


def test_grid_is_converged(w7x):
    _, mode, cp = w7x
    b = np.array([5.56, 5.60])
    coarse = ln.start_current(ln.setup(cp, mode), b)[0]
    fine = ln.start_current(ln.setup(cp, mode, points_per_radian=8.0), b)[0]
    assert coarse == pytest.approx(fine, rel=2e-3)


@pytest.mark.parametrize("q, i_ma, b_t", [(2, 21.6, 6.039), (3, 31.8, 6.051), (4, 42.7, 6.062)])
def test_li2016_axial_modes_start_on_the_backward_wave(q, i_ma, b_t):
    # li2016thz330 (and torrezan2010tunable, tax2013startup, jawla2020dnp527,
    # hornstein2005phd): higher axial modes start at higher field. MUGS-2's
    # fixed-field balance puts their lowest start current at lower field
    # (forward wave); with the beam shaping the field it moves to the backward
    # lobe. Measured 2026-12-26 (no spread, half copper): q = 2–4 at 21.6, 31.8,
    # 42.7 mA, 6.039, 6.051, 6.062 T; fixed field 30.7, 42.8, 59.9 mA at 6.014,
    # 6.0075, 6.0025 T.
    cp, mode = _li(q)
    b = np.round(np.arange(5.995, 6.070001, 0.001), 6)
    cur, _, _ = ln.start_current(ln.setup(cp, mode), b)
    fixed = it.start_current_amps(cp, b)
    j = int(np.argmin(cur))
    assert cur[j] * 1e3 == pytest.approx(i_ma, rel=0.03)
    assert b[j] == pytest.approx(b_t, abs=0.002)
    assert b[int(np.argmin(fixed))] < b[j] - 0.02     # fixed field: lower field, forward wave
    assert cur[j] < fixed.min()


def test_several_modes_at_once_match_one_by_one(w7x):
    _, mode, cp = w7x
    cp2, mode2 = _li(1)
    b = np.array([5.56, 5.60])
    one = ln.start_current(ln.setup(cp, mode), b)[0]
    with pytest.raises(ValueError):
        ln.setup_many([(cp, mode), (cp2, mode2)])        # another beam
    both = ln.start_current(ln.setup_many([(cp, mode), (cp, mode)]), b)[0]
    assert both.shape == (2, 2)
    assert both[0] == pytest.approx(one, rel=1e-6)
    assert both[1] == pytest.approx(one, rel=1e-6)
