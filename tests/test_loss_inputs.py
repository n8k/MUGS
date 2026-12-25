"""Neutralisation and wall-loss inputs (chain 0.8.1)."""

from dataclasses import replace

import pytest

from mugs import beam, validate
from mugs.chain import run_chain, w7x_params

CHEAP = ("cavity", "interaction")


def test_neutralise_keeps_p_perp():
    dep, a = beam.neutralise(81e3, 5.7e3, 1.3, 0.6)
    assert dep == pytest.approx(0.4 * 5.7e3)
    p_old, _ = beam.split_momentum(81e3 - 5.7e3, 1.3)
    p_new, _ = beam.split_momentum(81e3 - dep, a)
    assert p_new == pytest.approx(p_old, rel=1e-12) and a < 1.3
    assert beam.neutralise(81e3, 5.7e3, 1.3, 0.0) == (5.7e3, 1.3)
    with pytest.raises(ValueError, match="fraction"):
        beam.neutralise(81e3, 5.7e3, 1.3, 1.2)
    p = validate.neutralised(w7x_params(), 0.6)            # validate uses the same helper
    assert (p.depression_v, p.alpha) == pytest.approx((dep, a))


def test_defaults_are_the_m6_inputs():
    p = w7x_params()
    assert p.neutralisation == 0.0 and p.wall_loss_factor == 1.0


def test_chain_applies_neutralisation():
    p = w7x_params()
    base = run_chain(p, CHEAP).scalars
    s = run_chain(replace(p, neutralisation=0.6), CHEAP).scalars
    dep, a = beam.neutralise(p.voltage_v, p.depression_v, p.alpha, 0.6)
    assert s["beam_energy_cavity_ev"] == pytest.approx(p.voltage_v - dep)
    assert (s["cavity_depression_v"], s["cavity_alpha"]) == pytest.approx((dep, a))
    assert s["beta_perp"] < base["beta_perp"] and "cavity_alpha" not in base


def test_chain_applies_the_wall_loss_factor():
    p = w7x_params()
    q1 = run_chain(p, CHEAP).scalars["q_ohmic"]
    q2 = run_chain(replace(p, wall_loss_factor=1.7), CHEAP).scalars["q_ohmic"]
    assert q2 == pytest.approx(q1 / 1.7, rel=1e-9)
    with pytest.raises(ValueError, match="positive"):
        run_chain(replace(p, wall_loss_factor=0.0), CHEAP)


def test_maquette_matches_the_patched_m6_reread():
    """research/NOTES_M6_RELATIVISTIC.md, slow electrons, diode alpha, wall 1.7x:
    1.102 MW (computed there by patching the copper conductivity)."""
    m = next(x for x in validate.W7X_MEASURED if x["id"] == "maquette-record")
    p = validate.params_for(m["voltage_v"], m["current_a"], m["collector_depression_v"],
                            alpha_model="diode")
    s = run_chain(replace(p, wall_loss_factor=1.7), validate.STAGES).scalars
    assert s["out_best_power_w"] == pytest.approx(1.102e6, rel=2e-3)


def test_ted_coax_wall_loss_is_published():
    """Piosczyk 2006: 1.7 kW/cm2 for Glidcop with roughness against 1 kW/cm2 for
    ideal copper; 45 kW in the wall at the 2 MW design point. MUGS at the design
    field (1.87 MW generated): 43.9 kW (research/NOTES_CATALOGUE.md)."""
    from mugs import catalogue
    from mugs.chain import preset_params

    assert catalogue.preset("ted-coax-170-2mw").inputs["wall_loss_factor"].kind == "published"
    assert catalogue.preset("fzk-coax-170").params.wall_loss_factor == 1.0   # material not stated
    s = run_chain(preset_params("ted-coax-170-2mw"),
                  ("cavity", "interaction", "selfconsistent")).scalars
    assert s["sc_power_ohmic_w"] == pytest.approx(43.9e3, rel=0.01)
    assert s["sc_power_ohmic_w"] / s["sc_power_rf_w"] == pytest.approx(45e3 / 2.1e6, rel=0.15)
