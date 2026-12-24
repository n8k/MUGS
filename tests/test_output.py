"""Converter (Q0), window (W1), collector (K0) and the whole-tube energy balance (M6, R5a-R5d)."""

import numpy as np
import pytest

from mugs import collector, converter, window
from mugs.chain import GyrotronParams, run_chain, w7x_params
from mugs.constants import C

D = 1.80e-3   # W7-X disc


# ---- W1: lossy slab (R5d) ------------------------------------------------------

def test_lossless_slab_conserves_power_and_is_transparent_on_resonance():
    f = np.linspace(100e9, 180e9, 801)
    r = window.slab(f, D, tan_delta=0.0)
    np.testing.assert_allclose(r.reflected + r.transmitted, 1.0, atol=1e-12)
    for n in (3, 4, 5):
        fn = n * C / (2 * D * np.sqrt(window.DIAMOND_EPS_R))   # analytic resonance
        assert window.resonance_hz(D, order=n) == pytest.approx(fn)
        assert window.slab(fn, D, tan_delta=0.0).reflected < 1e-20


def test_slab_reflection_peaks_between_resonances():
    # Away from resonance a slab reflects like two interfaces in phase:
    # R_max = (ε_r − 1)² / (ε_r + 1)² at the quarter-wave points.
    eps = window.DIAMOND_EPS_R
    f = window.resonance_hz(D, order=4) + window.resonance_hz(D) / 2
    assert window.slab(f, D, tan_delta=0.0).reflected == pytest.approx(
        ((eps - 1) / (eps + 1)) ** 2, rel=1e-9)


def test_w7x_window_matches_model_md_worked_numbers():
    # MODEL.md §5.2a: N = 4 at 139.9 GHz; R at 139.8 / 140.3 / 141 GHz;
    # A ≈ 3.5e-4 at tan δ = 2e-5.
    order, f4 = window.nearest_resonance(140e9, D)
    assert order == 4 and f4 / 1e9 == pytest.approx(139.89, abs=0.01)
    r = window.slab([139.8e9, 140.3e9, 141e9], D)
    np.testing.assert_allclose(r.reflected, [6e-5, 1.3e-3, 9e-3], rtol=0.06)
    assert r.absorbed[1] == pytest.approx(3.5e-4, rel=0.02)



def test_w7x_window_at_101_ghz_reflects_as_measured():
    # [@polei2026lowfield]: W7-X gyrotron (and torus) windows, resonant at 140
    # and 105 GHz, reflect about 10.5 percent at 101 GHz (TH1507 SN001 at
    # 100.9 GHz). The 1.80 mm disc's N = 3 resonance is at 104.9 GHz.
    assert window.nearest_resonance(105e9, D)[0] == 3
    assert window.slab(100.9e9, D).reflected == pytest.approx(0.105, abs=0.01)


def test_qst_window_resonances():
    # [@oda2017qst]: the 1.853 mm diamond window transmits at 102, 136, 170 and
    # 204 GHz (QST's TE19,7 / TE25,9 / TE31,11 / TE37,13 family).
    for n, f in ((3, 102e9), (4, 136e9), (5, 170e9), (6, 204e9)):
        order, f_n = window.nearest_resonance(f, 1.853e-3)
        assert order == n and f_n == pytest.approx(f, abs=0.25e9)


def test_jt60sa_window_resonances():
    # [@sakamoto2015tst]: QST's JT-60SA tube, 2.29 mm diamond, 110 and 137.5 GHz
    # (and 82 GHz, the third frequency of the tube's name).
    for n, f in ((3, 82e9), (4, 110e9), (5, 137.5e9)):
        order, f_n = window.nearest_resonance(f, 2.29e-3)
        assert order == n and f_n == pytest.approx(f, abs=0.5e9)

def test_kit_worst_case_absorption():
    # [@avramidis_towards15mw]: tan δ = 5.68e-5 absorbs 1.5 kW of 1.5 MW (0.1 %).
    assert window.slab(140.2e9, D, tan_delta=5.68e-5).absorbed == pytest.approx(1e-3, rel=0.03)


# ---- Q0: converter (R5c) -------------------------------------------------------

def test_converter_books_every_watt():
    q = converter.convert(1e6, loss=0.05, stray=0.0165)
    assert q.to_window_w + q.stray_w + q.ohmic_w == pytest.approx(1e6)
    assert q.stray_w == pytest.approx(16.5e3) and q.to_window_w == pytest.approx(0.95e6)
    assert q.gaussian_w == pytest.approx(0.99 * 0.95e6)


def test_converter_defaults_reproduce_the_measured_budget():
    # TH1507 prototype, 922 kW pulse [@dammertz_w7x_kit]: everything lost
    # between the cavity and the output (ohmic, internal stray, window) is
    # 5.2 ± 0.7 % of the generated power. MUGS: its cavity wall loss (1.3 %)
    # plus the converter defaults plus the window.
    from mugs.validate import budget_ratio
    ratio, err = budget_ratio()
    cavity_ohmic = 0.0134                       # MUGS at W7-X, ideal copper
    after = (1 - cavity_ohmic) * (1 - converter.LOSS) * (1 - 1.3e-3)   # window R + A
    assert after == pytest.approx(ratio, abs=err)
    assert converter.STRAY == pytest.approx(13 / 972, rel=0.02)
    with pytest.raises(ValueError):
        converter.convert(1e6, loss=0.01, stray=0.02)


# ---- K0: collector (R5a) -------------------------------------------------------

def test_collector_bookkeeping_closes_with_and_without_reflection():
    rng = np.random.default_rng(1)
    loss = rng.uniform(-20e3, 45e3, 500)          # eV per electron
    for v_dep in (0.0, 26.3e3, 50e3):
        c = collector.collect(81e3, 40.0, loss, v_dep)
        p_rf = loss.mean() * 40.0
        assert c.power_spent_w == pytest.approx(c.power_beam_w - p_rf)
        assert c.power_recovered_w + c.power_heat_w + c.power_reflected_w == pytest.approx(
            c.power_spent_w)
        assert (c.reflected_fraction > 0) == (v_dep > c.max_depression_v)
    assert c.max_depression_v == pytest.approx(81e3 - loss.max())


# ---- the output stage and the whole-tube balance (R5b) --------------------------

@pytest.fixture(scope="module")
def w7x_out():
    return run_chain(w7x_params(), stages=("cavity", "interaction", "selfconsistent", "output"))


def test_whole_tube_energy_balance(w7x_out):
    s = w7x_out.scalars
    assert not w7x_out.errors
    assert s["out_balance_error"] < 1e-12
    assert s["out_power_beam_w"] == pytest.approx(81e3 * 40)
    # MUGS-3's P_rf is what the converter and walls get from the cavity
    assert s["out_qo_in_w"] + s["out_cavity_ohmic_w"] == pytest.approx(s["out_power_rf_w"])


def test_kinetic_only_booking_misses_the_space_charge_potential(w7x_out):
    # MODEL.md §0.7: in the cavity each electron carries e(V − V_sc) as kinetic
    # energy and e·V_sc as space-charge potential. Booking kinetic energy only
    # (beam power (V − V_sc) I) leaves the balance short by exactly V_sc I.
    s, p = w7x_out.scalars, w7x_out.params
    kinetic_beam = (p.voltage_v - p.depression_v) * p.current_a
    terms = s["out_power_beam_w"] * (1 - s["out_balance_error"])
    assert terms - kinetic_beam == pytest.approx(s["out_cavity_potential_w"], rel=1e-9)
    assert s["out_cavity_potential_w"] == pytest.approx(5.7e3 * 40)


def test_w7x_output(w7x_out):
    # 5.56 T, 40 A, 26.3 kV (research/NOTES_OUTPUT.md); published: 1 MW,
    # about 30 % without and 45-50 % with depression, 33 kV without power loss.
    s = w7x_out.scalars
    assert s["out_power_w"] / 1e6 == pytest.approx(0.905, abs=0.01)
    assert s["out_eta_out"] == pytest.approx(0.279, abs=0.004)
    assert s["out_eta_total"] == pytest.approx(0.4135, abs=0.005)
    assert s["out_reflected_fraction"] == 0
    assert 38e3 < s["out_max_depression_v"] < 48e3
    assert s["out_window_order"] == 4
    assert s["out_window_absorbed_w"] == pytest.approx(
        3.5e-4 * (1 - converter.LOSS) * s["out_qo_in_w"], rel=0.03)


def test_too_deep_depression_reflects_electrons_and_still_balances():
    res = run_chain(GyrotronParams(collector_depression_v=50e3),
                    stages=("cavity", "interaction", "selfconsistent", "output"))
    s = res.scalars
    assert s["out_reflected_fraction"] > 0 and s["out_collector_reflected_w"] > 0
    assert s["out_balance_error"] < 1e-12


def test_no_state_means_no_output():
    res = run_chain(GyrotronParams(current_a=5.0),
                    stages=("cavity", "interaction", "selfconsistent", "output"))
    assert not res.errors and res.scalars["out_power_w"] == 0
