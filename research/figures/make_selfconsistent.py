"""W7-X self-consistent steady states (MUGS-3, M6) against the fixed cold field (MUGS-2).

Run inside `nix develop`:  python research/figures/make_selfconsistent.py
Writes research/figures/w7x_selfconsistent.svg and prints the table used in
research/NOTES_MUGS3.md. Beam: the W7-X preset (75.3 kV in the cavity after
the 5.7 kV depression, α = 1.3, R_e = 10.1 mm, 40 A); TE28,8 co-rotating;
cold profile from MUGS-1. The branch is followed from the nominal 5.56 T in
steps of 5 mT until no steady state is found.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mugs import cavity as cv
from mugs import interaction as it
from mugs import selfconsistent as sc
from mugs.chain import w7x_params

OUT = Path(__file__).parent
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # validated categorical slots 1-4
STEP = 0.005


def compute():
    p = w7x_params()
    mode = cv.solve_mode(cv.w7x_cavity(), p.mode_m, p.mode_p)
    beam = it.Beam(p.voltage_v - p.depression_v, p.alpha, p.beam_radius_m, p.current_a)
    st, cp = sc.setup(beam, mode)
    nominal = sc.solve(beam, mode, p.b_cavity_t)
    down = sc.follow(st, nominal, np.round(p.b_cavity_t - STEP * np.arange(1, 60), 4))
    up = sc.follow(st, nominal, np.round(p.b_cavity_t + STEP * np.arange(1, 60), 4))
    branch = [s for s in down[::-1] + [nominal] + up if s.converged]
    b = np.linspace(5.45, 5.75, 121)
    fixed = it.operating_curve(cp, b)
    return p, mode, cp, nominal, branch, b, fixed, (down[-1], up[-1])


def figure(p, mode, cp, nominal, branch, b, fixed):
    plt.rcParams.update({"svg.fonttype": "none", "font.size": 8})
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6))
    bb = np.array([s.b_t for s in branch])

    ax = axes[0]
    ax.plot(b, fixed.eta_el, color=SLOTS[1], lw=1.6, label="fixed cold field (MUGS-2)")
    ax.plot(bb, [s.eta_el for s in branch], color=SLOTS[0], lw=2.0,
            label="self-consistent (MUGS-3)")
    ax.axhline(0.35, color=TEXT2, lw=1.0, ls="--")
    ax.text(5.455, 0.355, "design 0.35", color=TEXT2, fontsize=7.5, va="bottom")
    ax.set_ylabel("electronic efficiency η_el", color=TEXT)
    ax.set_ylim(0, 0.42)
    ax.legend(loc="upper right", frameon=False, fontsize=7.5, labelcolor=TEXT)

    ax = axes[1]
    ax.plot(bb, [s.q_diffractive for s in branch], color=SLOTS[0], lw=2.0)
    ax.axhline(mode.q_diffractive, color=SLOTS[1], lw=1.6)
    ax.text(5.455, mode.q_diffractive - 25, f"cold {mode.q_diffractive:.0f}", color=TEXT2,
            fontsize=7.5, va="top")
    ax.axhline(1100, color=TEXT2, lw=1.0, ls="--")
    ax.text(5.455, 1110, "published 1100", color=TEXT2, fontsize=7.5, va="bottom")
    ax.set_ylabel("diffractive Q", color=TEXT)
    ax.set_ylim(600, 2600)

    for ax in axes[:2]:
        ax.axvline(p.b_cavity_t, color=TEXT2, lw=1.0, ls=":")
        ax.set_xlim(5.45, 5.75)
        ax.set_xlabel("cavity magnetic field B [T]", color=TEXT)

    ax = axes[2]
    z = (nominal.z - nominal.z[0]) * 1e3
    a = abs(nominal.field_profile)
    zc = (cp.profile.start + np.linspace(0, 1, 400) * cp.profile.length)
    zc_mm = (zc - cp.profile.start) / (cp.profile.length) * z[-1]
    ax.plot(zc_mm, abs(cp.profile.f(zc)), color=SLOTS[1], lw=1.6, label="cold profile")
    ax.plot(z, a / a.max(), color=SLOTS[0], lw=2.0, label=f"self-consistent, {p.b_cavity_t} T")
    ax.set_xlabel("z from the start of the cavity profile [mm]", color=TEXT)
    ax.set_ylabel("|field| / peak", color=TEXT)
    ax.legend(loc="upper right", frameon=False, fontsize=7.5, labelcolor=TEXT)
    ax.set_ylim(0, 1.15)

    for ax in axes:
        ax.grid(True, color=GRID, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(TEXT2)
        ax.tick_params(colors=TEXT2)
    fig.suptitle("W7-X TE28,8, 40 A: self-consistent steady states (one branch, followed from "
                 f"{p.b_cavity_t} T) vs the fixed cold-cavity field", fontsize=8.5, color=TEXT,
                 x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(OUT / "w7x_selfconsistent.svg")


def table(nominal, branch, ends):
    print("| B [T] | f [GHz] | η_el | P_rf [MW] | Q_D | peak F |")
    print("|---|---|---|---|---|---|")
    for s in branch:
        if abs(round(s.b_t / 0.02) * 0.02 - s.b_t) < 1e-6 or s is nominal:
            print(f"| {s.b_t:.3f} | {s.frequency_hz / 1e9:.3f} | {s.eta_el:.3f} | "
                  f"{s.power_rf_w / 1e6:.3f} | {s.q_diffractive:.0f} | {s.field_peak:.3f} |")
    best = max(branch, key=lambda s: s.eta_el)
    def end(s):
        return f"no steady state at {s.b_t:.3f} T" if not s.converged else f"followed to {s.b_t:.3f} T"

    print(f"\nbranch {branch[0].b_t:.3f}–{branch[-1].b_t:.3f} T: {end(ends[0])}, {end(ends[1])}")
    print(f"best η_el {best.eta_el:.3f} at {best.b_t:.3f} T ({best.power_rf_w / 1e6:.3f} MW, "
          f"Q {best.q_diffractive:.0f}, f {best.frequency_hz / 1e9:.3f} GHz)")
    print(f"nominal: f {nominal.frequency_hz / 1e9:.4f} GHz, η_el {nominal.eta_el:.4f}, "
          f"P_rf {nominal.power_rf_w / 1e6:.3f} MW (diffracted {nominal.power_diffracted_w / 1e6:.3f},"
          f" ohmic {nominal.power_ohmic_w / 1e3:.1f} kW), Q_D {nominal.q_diffractive:.0f}, "
          f"Q_T {nominal.q_total:.0f}, energy error {nominal.energy_error:.1e}")


if __name__ == "__main__":
    p, mode, cp, nominal, branch, b, fixed, ends = compute()
    figure(p, mode, cp, nominal, branch, b, fixed)
    table(nominal, branch, ends)
