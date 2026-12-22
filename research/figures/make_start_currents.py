"""W7-X start currents vs cavity field: TE28,8 and the Kern-family neighbours (M4, R18).

Run inside `nix develop`:  python research/figures/make_start_currents.py
Writes research/figures/w7x_start_currents.svg and prints the table used in
research/NOTES_KERN_1996.md. Fixed cold-cavity profiles (MUGS-1), Danly &
Temkin's linearised start current (MUGS-2), beam held fixed while B varies.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mugs import cavity as cv
from mugs import interaction as it
from mugs.reference import W7X_140GHZ as W

OUT = Path(__file__).parent
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
# Validated categorical slots 1-4 (dataviz reference palette, light surface).
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
MODES = [(28, 8), (27, 8), (29, 8), (30, 7), (31, 7), (25, 9), (26, 9)]
HIGHLIGHT = [((28, 8), "co"), ((27, 8), "co"), ((25, 9), "counter"), ((29, 8), "co")]
B = np.linspace(5.30, 5.90, 241)


def beam():
    return it.Beam(
        W["voltage_v"] - W["space_charge_depression_v"], W["alpha"], W["beam_radius_m"], W["current_a"]
    )


def curves():
    prof, bm, out = cv.w7x_cavity(), beam(), {}
    for m, p in MODES:
        mode = cv.solve_mode(prof, m, p)
        for rot in ("co", "counter"):
            cp = it.couple(bm, mode, rotation=rot)
            out[(m, p), rot] = (cp, it.start_current_amps(cp, B))
    return out


def label(mp, rot):
    return f"TE{mp[0]},{mp[1]} {'co' if rot == 'co' else 'counter'}"


def figure(data):
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 8})
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for key, (_, ist) in data.items():
        if key not in HIGHLIGHT:
            ax.plot(B, ist, color="#c4c4c4", lw=1.0, zorder=1)
    for colour, key in zip(SLOTS, HIGHLIGHT, strict=True):
        _, ist = data[key]
        ax.plot(B, ist, color=colour, lw=2.0, zorder=3, label=label(*key))
        k = int(np.argmin(ist))
        ax.annotate(
            label(*key), (B[k], ist[k]), xytext=(0, -11), textcoords="offset points",
            ha="center", va="top", fontsize=7.5, color=TEXT, zorder=4,
        )
    ax.axhline(W["current_a"], color=TEXT2, lw=1.0, ls="--", zorder=2)
    ax.text(
        1.01, W["current_a"], f"beam\n{W['current_a']:.0f} A", color=TEXT2, fontsize=7.5, va="center",
        transform=ax.get_yaxis_transform(),
    )
    ax.axvline(W["b_cavity_t"], color=TEXT2, lw=1.0, ls=":", zorder=2)
    ax.text(W["b_cavity_t"] + 0.004, 700, f"nominal B = {W['b_cavity_t']} T", color=TEXT2, fontsize=7.5)
    ax.set_yscale("log")
    ax.set_ylim(5, 1000)
    ax.set_xlim(B[0], B[-1])
    ax.set_xlabel("cavity magnetic field B [T]", color=TEXT)
    ax.set_ylabel("start current [A]", color=TEXT)
    ax.set_title(
        "W7-X start currents, cold-cavity fixed field (grey: other Kern neighbours, both rotations)",
        fontsize=8.5, color=TEXT, loc="left",
    )
    ax.grid(True, which="major", color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(TEXT2)
    ax.tick_params(colors=TEXT2)
    ax.legend(loc="upper right", frameon=False, fontsize=7.5, labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(OUT / "w7x_start_currents.svg")


def table(data):
    print("| Mode | Rotation | Coupling vs TE28,8 co | f [GHz] | Q_D | I_min [A] | at B [T] "
          "| below 40 A for B in | I_ST at 5.56 T [A] |")
    print("|---|---|---|---|---|---|---|---|---|")
    ref = data[(28, 8), "co"][0].coupling
    for (mp, rot), (cp, ist) in data.items():
        k = int(np.argmin(ist))
        below = B[ist < W["current_a"]]
        rng = f"{below.min():.3f}–{below.max():.3f} T" if below.size else "never"
        nominal = float(it.start_current_amps(cp, W["b_cavity_t"]))
        nominal = f"{nominal:.0f}" if np.isfinite(nominal) else "no gain"
        print(
            f"| TE{mp[0]},{mp[1]} | {rot} | {cp.coupling / ref:.2f} | {cp.frequency_hz / 1e9:.3f} | "
            f"{cp.q_diffractive:.0f} | {ist[k]:.1f} | {B[k]:.3f} | {rng} | {nominal} |"
        )


if __name__ == "__main__":
    d = curves()
    figure(d)
    table(d)
