"""R19 reference tables (data/reference/): transcription checks.

The coaxial solver (M7) is checked against these; here we only check that the
transcribed numbers are self-consistent, so a typo is caught before it is
blamed on the solver.
"""

import csv
from pathlib import Path

import pytest
from scipy.special import jnp_zeros

REF = Path(__file__).resolve().parents[1] / "data" / "reference"


def _rows(name):
    with open(REF / name) as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def test_rzesnicki_a1_has_46_modes_and_one_operating_mode():
    # 46 rows in the printed table (the notes had said 45).
    rows = _rows("rzesnicki2007_a1.csv")
    assert len(rows) == 46
    assert len({(r["m"], r["p"]) for r in rows}) == 46
    op = [r for r in rows if r["role"] == "operating"]
    assert [(op[0]["m"], op[0]["p"])] == [("34", "19")]
    assert float(op[0]["coupling_minus"]) == 1


def test_rzesnicki_a1_far_from_insert_is_the_hollow_eigenvalue():
    # For m >= 33 the caustic m/chi lies far out from the insert: the coaxial
    # eigenvalue sits just below the hollow root j'_mp (within 1e-3), and for the
    # three modes with the largest caustic within 2e-5, which checks every digit.
    for r in _rows("rzesnicki2007_a1.csv"):
        m, p = int(r["m"]), int(r["p"])
        chi, j = float(r["chi"]), jnp_zeros(m, p)[-1]
        if m >= 33:
            assert 0 <= j - chi < 1e-3 * j
        if (m, p) in {(34, 18), (35, 19), (36, 19)}:
            assert chi == pytest.approx(j, rel=2e-5)


def test_rzesnicki_a1_eigenvalues_rise_with_p():
    rows = _rows("rzesnicki2007_a1.csv")
    for a, b in zip(rows, rows[1:]):
        if a["m"] == b["m"] and int(b["p"]) == int(a["p"]) + 1:
            assert 3.0 < float(b["chi"]) - float(a["chi"]) < 4.5
            assert float(b["f_ghz"]) > float(a["f_ghz"])


def test_franck_table_3_1_ratios_and_corrected_typos():
    rows = _rows("franck2017_t31.csv")
    assert len(rows) == 10
    for r in rows:
        ratio = float(r["f_360_ghz"]) / float(r["f_sim_ghz"])
        assert ratio == pytest.approx(float(r["ratio"]), abs=3e-7)
    fixed = [(r["m"], r["p"]) for r in rows if r["f_360_ghz"] != r["f_360_printed"]]
    assert fixed == [("50", "29"), ("49", "29")]
