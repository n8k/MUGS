"""Full-orbit (Boris) vs slow-variable η⊥ as β⊥ grows (M4, ROCK test idea).

Run inside `nix develop`:  python research/figures/make_fullorbit_check.py
Writes research/figures/fullorbit_check.svg and .csv and prints the table in
research/NOTES_FULLORBIT.md. About 2 minutes on one core. `--plot-only`
redraws from the CSV.

63-electron probe beam around one guiding centre [@wu2025rock, Fig. 1],
β∥ = β⊥, at the efficiency peaks over Δ (63 electrons in the model too).
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mugs import fullorbit as fo
from mugs import interaction as it

OUT = Path(__file__).parent
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SLOTS = ["#257de0", "#f47230"]
CASES = [(1, 0.12, 15.0), (2, 0.227, 16.0)]   # (n, F, μ)
BETAS = [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4]
W7X_BETA_PERP = 0.39                           # 75.3 kV, α = 1.3


def compute():
    rows = []
    for n, F, mu in CASES:
        p = it.gaussian(mu)
        opt = it.optimise_detuning(F, n, p, n_electrons=63)
        for bp in BETAS:
            for rf_b in (True, False):
                r = fo.efficiency(F, opt.delta, n, p, beta_perp=bp, beta_par=bp, rf_magnetic=rf_b)
                rows.append(dict(n=n, F=F, mu=mu, delta=opt.delta, beta_perp=bp, rf_b=int(rf_b),
                                 eta_model=opt.value, eta_boris=r.eta_perp, gc_drift=r.gc_drift))
                print(rows[-1], flush=True)
    with open(OUT / "fullorbit_check.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


def load():
    with open(OUT / "fullorbit_check.csv") as fh:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(fh)]


def figure(rows):
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 8})
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for colour, (n, F, mu) in zip(SLOTS, CASES, strict=True):
        for rf_b, ls, mk in ((1, "-", "o"), (0, "--", "s")):
            sel = [r for r in rows if r["n"] == n and r["rf_b"] == rf_b]
            x = np.array([r["beta_perp"] for r in sel]) ** 2
            y = np.array([r["eta_boris"] - r["eta_model"] for r in sel])
            ax.plot(x, y, ls, color=colour, lw=1.8 if rf_b else 1.2, marker=mk, ms=3.5, zorder=3)
            ax.annotate(
                f"n = {n}, {'with' if rf_b else 'no'} RF B", (x[-1], y[-1]), xytext=(5, 0),
                textcoords="offset points", va="center", fontsize=7.5, color=TEXT,
            )
    ax.axhline(0, color=TEXT2, lw=0.8, zorder=2)
    ax.axvline(W7X_BETA_PERP**2, color=TEXT2, lw=1.0, ls=":", zorder=2)
    ax.text(W7X_BETA_PERP**2 - 0.003, 0.97, "W7-X β⊥", color=TEXT2, fontsize=7.5,
            ha="right", va="top", transform=ax.get_xaxis_transform())
    ax.set_xlim(0, 0.19)
    ax.set_xlabel("β⊥0²", color=TEXT)
    ax.set_ylabel("η⊥ (full orbits) − η⊥ (slow variables)", color=TEXT)
    ax.set_title("Boris probe beam (63 electrons) vs Danly & Temkin, at the η⊥ peaks",
                 fontsize=8.5, color=TEXT, loc="left")
    ax.grid(True, color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(TEXT2)
    ax.tick_params(colors=TEXT2)
    fig.tight_layout()
    fig.savefig(OUT / "fullorbit_check.svg")


def table(rows):
    print("| n | β⊥ | η⊥ model | η⊥ Boris (RF B) | diff | η⊥ Boris (no RF B) | diff |")
    print("|---|---|---|---|---|---|---|")
    for n, _, _ in CASES:
        for bp in BETAS:
            a, b = (next(r for r in rows if r["n"] == n and r["beta_perp"] == bp and r["rf_b"] == f)
                    for f in (1, 0))
            print(f"| {n:.0f} | {bp:.2f} | {a['eta_model']:.4f} | {a['eta_boris']:.4f} | "
                  f"{a['eta_boris'] - a['eta_model']:+.4f} | {b['eta_boris']:.4f} | "
                  f"{b['eta_boris'] - b['eta_model']:+.4f} |")


if __name__ == "__main__":
    data = load() if "--plot-only" in sys.argv else compute()
    figure(data)
    table(data)
