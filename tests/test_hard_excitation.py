"""Efficient points at the low-field end of the branch: two published cavities.

Case A, the MIT 140 GHz minimum-Q cavity [@kreischer1986minimumq], and case B, the UESTC 250 GHz
TE45,18 design [@jia2024demo250]; inputs in tools/hard_excitation.py, findings in
research/NOTES_MUGS4.md ("Hard excitation"). The chain reaches case A's optimum; case B's branch folds 52 mT above the
paper's field, a MUGS-3 limit. Tolerances: the spread over grids of 3 to 10
steps per unit, max_phase 0.45 to 0.1 and 128 to 512 electrons (2027-01-01): the fold field moved
by at most 0.15 mT (A) and 0.03 mT (B), the best efficiency by 0.01 (A) and 0.0005 (B).
"""

import importlib.util
from pathlib import Path

import pytest

from mugs import chain

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("hard_excitation", ROOT / "tools" / "hard_excitation.py")
hx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hx)

SC = ("magnet", "beam", "orbit", "modes", "cavity", "interaction", "selfconsistent")


def cold(p):
    s = chain.run_chain(p, ("cavity",)).scalars
    return s["cavity_frequency_hz"] / 1e9, s["cavity_q_diffractive"]


def test_cold_minimum_q_cavity():
    """Paper: 139.58 GHz, Q 1150 calculated (1300 +- 100 measured); MUGS 1134."""
    f, q = cold(hx.case_a())
    assert f == pytest.approx(139.581, abs=0.002)
    assert q == pytest.approx(1134, rel=0.005)
    assert q == pytest.approx(1150, rel=0.02)


@pytest.mark.parametrize("radius, f_ghz", [(22.14e-3, 250.255), (22.16e-3, 250.029)])
def test_cold_250ghz_design(radius, f_ghz):
    """Paper: 250.028 GHz, Q 1538.5 at a radius of "about 22.14 mm"; 22.160 mm gives its frequency."""
    f, q = cold(hx.case_b(radius_m=radius))
    assert f == pytest.approx(f_ghz, abs=0.002)
    assert q == pytest.approx(1538.5, abs=1.5)


def test_minimum_q_cavity_reaches_the_paper_optimum():
    """Paper (Fliflet's self-consistent code): 60 percent, 195 kW at 5.37 T. MUGS's efficient sheet ends
    at a fold 3 mT above, at 60.4 percent, so the chain is run just above it. Before the dead-end batch
    (chain.SC_DEAD_DF) the chain found it on some platforms only: under CI's Nix its one start state was
    a 46.5 percent dead end at 5.386 T (research/NOTES_MUGS4.md)."""
    s = chain.run_chain(hx.case_a(b_t=5.375), SC).scalars
    assert s["sc_eta_el"] == pytest.approx(0.599, abs=0.01)
    assert s["sc_best_eta_el"] == pytest.approx(0.603, abs=0.01)
    assert s["sc_best_power_w"] == pytest.approx(196e3, rel=0.02)
    assert s["sc_branch_ends_below"] == 1.0
    assert s["sc_branch_b_min"] == pytest.approx(5.3730, abs=1e-3)


def test_250ghz_design_folds_above_the_paper_field():
    """Paper: 1070 kW, 38.21 percent at 9.96 T after a voltage ramp (22 modes). MUGS-3 (and a
    single-mode MUGS-4 ramp) has no steady state there: the branch folds at 10.0115 T, 30.4 percent
    at best (research/NOTES_MUGS4.md)."""
    s = chain.run_chain(hx.case_b(b_t=9.96), SC).scalars
    assert s["sc_power_rf_w"] == 0.0
    assert s["sc_best_eta_el"] == pytest.approx(0.304, abs=0.005)
    assert s["sc_branch_ends_below"] == 1.0
    assert s["sc_branch_b_min"] == pytest.approx(10.0116, abs=1e-3)
