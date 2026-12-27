"""MUGS's coaxial cross sections against Feuerstein et al. 2023 Fig. 1
(feuerstein2023secondharmonic, research/NOTES_FEUERSTEIN_2023.md).

The 170 GHz second-harmonic coaxial cavity: TE34,19 and its fundamental
competitors with a corrugated insert, outer radius 29.55 mm, groove depth
0.4 λc. The groove width is not stated; 0.5 (grooves as wide as the lands)
reproduces the figure. KIT labels a fundamental by its smooth continuation from
a thin insert (large R_out/R_in). MUGS counts the roots in the cross section, so
up to R_out/R_in of about 4.3 KIT's TE_{m,10} is MUGS's TE_{m,9}; from about 5
the two agree. Between them a surface wave appears on the insert.
"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest

from mugs import coax

CSV = Path(__file__).resolve().parents[1] / "data" / "reference" / "feuerstein2023_fig1.csv"
RO = 29.55e-3
DEPTH = 0.4 * 299792458.0 / 170e9


@pytest.fixture(scope="module")
def curves():
    out = defaultdict(list)
    with CSV.open() as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            out[(int(r["m"]), int(r["p"]))].append((float(r["ratio"]), float(r["cutoff_ghz"])))
    return {k: np.array(sorted(v)) for k, v in out.items()}


def mugs_ghz(m, p, ratio):
    return coax.cutoff_frequency(coax.eigenvalue(m, p, ratio, depth=DEPTH, fill=0.5, r_outer=RO),
                                 RO) / 1e9


def paper(curve, ratio):
    return float(np.interp(ratio, curve[:, 0], curve[:, 1]))


def test_operating_mode(curves):
    """TE34,19, same label: MUGS 0.35-0.55 GHz (0.3 percent) below the figure."""
    for ratio in (1.8, 2.0, 2.5, 2.94):
        diff = mugs_ghz(34, 19, ratio) - paper(curves[(34, 19)], ratio)
        assert -0.7 < diff < -0.2, (ratio, diff)


@pytest.mark.parametrize("m", [16, 17, 18])
def test_fundamental_competitors(curves, m):
    """KIT's TE_{m,10} is MUGS's TE_{m,9} through the cavity section and TE_{m,10}
    once the insert is thin, within 0.8 GHz."""
    c = curves[(m, 10)]
    for ratio in (2.0, 2.5, 2.94, 3.5, 4.0, 4.33):
        assert mugs_ghz(m, 9, ratio) == pytest.approx(paper(c, ratio), abs=0.8), ratio
    assert mugs_ghz(m, 10, 5.0) == pytest.approx(paper(c, 5.0), abs=0.6)
    # in the cavity section the corrugation pulls the competitor below its
    # thin-insert cutoff, which suppresses it (the paper's design idea)
    assert mugs_ghz(m, 9, 3.5) < mugs_ghz(m, 10, 5.0) - 4.5
