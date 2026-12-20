"""Danly & Temkin-style I–μ map for the 2nd harmonic (M4 closure check).

Run inside `nix develop`:  python research/figures/make_closure_map.py
(about 9 min on 4 cores; add --plot-only to redraw from the CSV).
For each (μ, I): η⊥ with Δ optimised and F from the energy balance
F² = η⊥ I (``interaction.optimise_closure``), Gaussian profile. Writes
closure_map_n2.csv and closure_map_n2.svg, to lay beside the paper's Fig. 5
[@danly1986generalized]; its worked example (μ = 18.2, I = 6.35e-3,
η⊥ = 0.43 read from Fig. 5) is marked.
"""

import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mugs import interaction as it

OUT = Path(__file__).parent
N = 2
MUS = np.arange(8.0, 31.0, 2.0)
CURRENTS = np.geomspace(1e-4, 1e-1, 19)
TEXT, TEXT2, GRID, INK, SLOT2 = "#191919", "#666666", "#e6e6e6", "#1b64be", "#f47230"


def point(args):
    mu, cur = args
    opt = it.optimise_closure(cur, N, it.gaussian(mu), delta_range=(-0.3, 1.2), n_delta=31)
    return mu, cur, opt.eta, opt.delta, opt.F


def compute():
    jobs = [(mu, cur) for mu in MUS for cur in CURRENTS]
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(point, jobs))
    with open(OUT / "closure_map_n2.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["mu", "I", "eta_perp", "delta_opt", "F"])
        w.writerows(rows)
    return rows


def figure(rows):
    eta = np.array([r[2] for r in rows]).reshape(MUS.size, CURRENTS.size)
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 8})
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    cs = ax.contour(MUS, CURRENTS, eta.T, levels=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7], colors=INK, linewidths=1.2)
    ax.clabel(cs, fmt="%.1f", fontsize=7.5, colors=TEXT)
    mu_fine = np.linspace(MUS[0], MUS[-1], 200)
    i_min = [it.min_start_current(m, N).value for m in mu_fine]
    ax.plot(mu_fine, i_min, color=SLOT2, lw=2.0)
    k = 70  # label the start-current line in the empty region below it
    ax.text(mu_fine[k], i_min[k] * 0.5, "I_MIN, minimum start current (Eq. 18)", color=TEXT, fontsize=7.5, va="top")
    ax.plot([18.2], [6.35e-3], "o", ms=7, mfc="white", mec=TEXT, mew=1.5, zorder=5)
    ax.annotate(
        "worked example: Fig. 5 reads 0.43", (18.2, 6.35e-3), xytext=(8, -14), textcoords="offset points",
        fontsize=7.5, color=TEXT,
    )
    ax.set_yscale("log")
    ax.set_xlabel("normalised length μ", color=TEXT)
    ax.set_ylabel("normalised current I", color=TEXT)
    ax.set_title(
        "η⊥ with Δ optimised, F² = η⊥ I, 2nd harmonic, Gaussian profile (MUGS)", fontsize=8.5,
        color=TEXT, loc="left",
    )
    ax.grid(True, which="major", color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(TEXT2)
    ax.tick_params(colors=TEXT2)
    fig.tight_layout()
    fig.savefig(OUT / "closure_map_n2.svg")


def load():
    with open(OUT / "closure_map_n2.csv") as fh:
        return [tuple(float(v) for v in row) for row in list(csv.reader(fh))[1:]]


if __name__ == "__main__":
    import sys

    figure(load() if "--plot-only" in sys.argv else compute())
