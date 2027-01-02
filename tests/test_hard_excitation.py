"""Efficient points at the low-field end of the branch: two published cavities.

Case A, the MIT 140 GHz minimum-Q cavity [@kreischer1986minimumq], and case B, the UESTC 250 GHz
TE45,18 design [@jia2024demo250]; inputs in tools/hard_excitation.py, findings in
research/NOTES_MUGS4.md ("Hard excitation"). Case A's efficient sheet reaches the paper's optimum
(the chain's own following of it is platform-dependent); case B's branch folds 52 mT above the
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


def test_minimum_q_cavity_sheet_reaches_the_paper_optimum():
    """Paper (Fliflet's self-consistent code): 60 percent, 195 kW at 5.37 T. MUGS-3's efficient sheet,
    followed from 5.40 T with 256 electrons on the chain's grid, ends at a fold 3 mT above, at 60.4
    percent (data/reference/saito1986_mugs3_branch.csv). Not the chain itself: with its 128 electrons
    the following stops short of the fold on some platforms (5.386 T, 46.5 percent under CI's Nix
    Python 3.14; 5.373 T elsewhere), research/NOTES_MUGS4.md."""
    from mugs import selfconsistent as sc

    make, b0, seeds, (lo, _) = hx.SEEDS["saito1986"]
    _, f, eps = seeds[0]
    st = hx.setup(make(b_t=b0))
    x0 = sc.solve_many(st, [b0], [(f, eps)], tol=1e-6)[0]
    assert x0.converged and x0.eta_el == pytest.approx(0.449, abs=0.01)
    down, _ = sc.trace(st, x0, -1, b_stop=lo, n_max=200, tol=1e-6)
    best = max(down, key=lambda y: y.eta_el)
    assert min(y.b_t for y in down) == pytest.approx(5.3732, abs=1e-3)
    assert best.eta_el == pytest.approx(0.604, abs=0.01)
    assert best.power_rf_w == pytest.approx(196e3, rel=0.02)
    assert best.energy_error < 0.05


def test_250ghz_design_folds_above_the_paper_field():
    """Paper: 1070 kW, 38.21 percent at 9.96 T after a voltage ramp (22 modes). MUGS-3 (and a
    single-mode MUGS-4 ramp) has no steady state there: the branch folds at 10.0115 T, 30.4 percent
    at best (research/NOTES_MUGS4.md)."""
    s = chain.run_chain(hx.case_b(b_t=9.96), SC).scalars
    assert s["sc_power_rf_w"] == 0.0
    assert s["sc_best_eta_el"] == pytest.approx(0.304, abs=0.005)
    assert s["sc_branch_ends_below"] == 1.0
    assert s["sc_branch_b_min"] == pytest.approx(10.0116, abs=1e-3)
