"""Redraw two figures from Kern 1996 and add one MUGS figure for the notes.

Made for research/NOTES_KERN_1996.md. These are new drawings, not copies:

- Fig. 2.6 (cavity types): a new schematic of the three rotationally
  symmetric cavity types (hollow, coaxial, stepped), longitudinal sections.
- Fig. 2.10 (power limits): recomputed here from Kern's Eqs. (2.30) and
  (2.31) with the parameters printed on his figure, English labels.
- W7-X competitors (not in Kern): TE modes within +-5 % of TE28,8 for the
  W7-X cavity radius, with their coupling at the W7-X beam radius, computed
  with mugs.modes. Illustrates Kern's Sec. 2.3.5 for the tube MUGS models.

Content after S. Kern, Numerische Simulation der Gyrotron-Wechselwirkung in
koaxialen Resonatoren, FZKA 5837 (1996), Figs. 2.6 and 2.10
[@kern1996coaxial].

Run from the repository root:  python research/figures/make_kern_figures.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from mugs import modes  # noqa: E402
from mugs.constants import C  # noqa: E402

OUT = Path(__file__).parent
plt.rcParams.update({"font.size": 10, "svg.fonttype": "none"})
MU0 = 4e-7 * np.pi


def fig_cavity_types():
    """Schematic longitudinal sections: hollow, coaxial, stepped."""
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 2.2), sharey=True)

    def wall(z_in, r_in, z_flat, r_flat, z_out, r_out):
        z = [0, z_in, z_in + z_flat, z_in + z_flat + z_out]
        r = [r_in, r_flat, r_flat, r_out]
        return np.array(z), np.array(r)

    beam_r = 0.62
    for ax in axes:
        ax.axhline(0, color="0.5", lw=0.6, ls="-.")
        ax.set_xlim(-0.3, 10.3)
        ax.set_ylim(-1.75, 1.45)
        ax.set_aspect("equal")
        ax.axis("off")
        for s in (1, -1):
            ax.plot([0, 10], [s * beam_r] * 2, color="tab:blue", lw=1.0, ls="--")

    # a) hollow-waveguide cavity
    z, r = wall(3.0, 0.95, 3.5, 1.1, 3.5, 1.35)
    for s in (1, -1):
        axes[0].plot(z, s * r, color="k", lw=1.6)
    axes[0].set_title("a) hollow-waveguide cavity", fontsize=10)

    # b) coaxial cavity: same outer wall plus an inner conductor (rod)
    for s in (1, -1):
        axes[1].plot(z, s * r, color="k", lw=1.6)
    rod_z = np.array([-0.3, 3.0, 6.5, 10.0])
    rod_r = np.array([0.30, 0.38, 0.38, 0.30])
    axes[1].fill_between(rod_z, -rod_r, rod_r, color="0.75", ec="k", lw=1.2)
    axes[1].text(5.0, -1.62, "grey: inner conductor (rod)", ha="center", fontsize=7)
    axes[1].set_title("b) coaxial cavity", fontsize=10)

    # c) stepped cavity: two flat sections of different radius
    zc = np.array([0, 2.5, 4.5, 4.6, 7.0, 10.0])
    rc = np.array([0.95, 1.05, 1.05, 1.17, 1.17, 1.35])
    for s in (1, -1):
        axes[2].plot(zc, s * rc, color="k", lw=1.6)
    axes[2].set_title("c) stepped cavity", fontsize=10)

    axes[0].text(0.0, -1.62, "← from gun", fontsize=7)
    axes[0].text(10.0, -1.62, "to collector →", fontsize=7, ha="right")
    axes[0].text(0.1, beam_r + 0.08, "electron beam", fontsize=7, color="tab:blue")
    fig.tight_layout()
    fig.savefig(OUT / "kern1996_fig2_6_cavity_types.svg", bbox_inches="tight")
    plt.close(fig)


def power_limits(chi, coaxial):
    """P_out [W] from Kern Eqs. (2.30) (hollow) and (2.31) (coaxial).

    Parameters as printed on Kern's Fig. 2.10; P_out = 0.85 P_dif (Fig. 2.10
    caption: 15 % wall and output-coupling losses).
    """
    f, u_b, alpha, eta = 140e9, 100e3, 1.5, 0.35
    rho_max, sigma, q_ratio, l_over_lam = 3e7, 1.42e7, 1.2, 10.0
    gamma = 1 + u_b / 511e3
    beta = np.sqrt(1 - 1 / gamma**2)
    beta_par = beta / np.sqrt(1 + alpha**2)
    a = (
        2.8
        * np.sqrt(np.pi)
        / (C**3 * np.sqrt(MU0 * sigma))
        * f**2.5
        * 4
        * np.pi
        * l_over_lam
        * q_ratio
    )
    if coaxial:
        m_over_chi = 0.33
        p_dif = rho_max * (1 - m_over_chi**2) / a * chi**2
        return 0.85 * p_dif
    k = 17070 * u_b * eta * gamma * (beta_par / np.sqrt(3)) ** 3 / 2

    def rhs(p):  # chi^2 needed for power p, Eq. (2.30)
        return a * p / (rho_max * (1 - np.exp(-k / p)))

    lo, hi = 1.0, 1e9
    for _ in range(200):  # bisection: rhs grows with p
        mid = np.sqrt(lo * hi)
        if rhs(mid) > chi**2:
            hi = mid
        else:
            lo = mid
    return 0.85 * lo


def fig_power_limits():
    chis = np.linspace(1, 160, 320)
    hollow = np.array([power_limits(c, False) for c in chis]) / 1e6
    coax = np.array([power_limits(c, True) for c in chis]) / 1e6
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot(chis, hollow, color="k", label="hollow-waveguide cavity, Eq. (2.30)")
    ax.plot(chis, coax, color="tab:red", label="coaxial cavity (m/χ = 0.33), Eq. (2.31)")
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 8)
    ax.set_xlabel("eigenvalue χ of the operating mode")
    ax.set_ylabel("upper bound on P_out [MW]")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right", fontsize=8)
    ax.axvline(60.1, color="0.5", ls=":", lw=1)
    ax.text(61.5, 5.4, "W7-X TE28,8\n(χ = 60.1)", fontsize=7, color="0.35")
    params = (
        "f = 140 GHz, U_B = 100 kV, α = 1.5, η_elec = 35 %\n"
        "ρ_ohm,max = 3 kW/cm², σ = 1.42·10⁷ S/m\n"
        "Q_dif/Q_min = 1.2, L/λ₀ = 10, P_out = 0.85 P_dif"
    )
    ax.text(3, 7.75, params, fontsize=7, va="top")
    ax.set_title("Upper bounds on CW output power (after Kern 1996, Fig. 2.10)", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "kern1996_fig2_10_power_limits.svg")
    plt.close(fig)
    return chis, hollow, coax


def w7x_competitors(radius=20.48e-3, beam_radius=10.1e-3, window=0.05, floor=0.15):
    """TE modes near TE28,8 with relative co/counter-rotating coupling."""
    f0 = modes.cutoff_frequency(28, 8, radius)
    g0 = modes.coupling_factor(28, 8, radius, beam_radius)
    rows = []
    for m in range(15, 41):
        for p in range(1, 15):
            f = modes.cutoff_frequency(m, p, radius)
            if abs(f / f0 - 1) > window:
                continue
            co = float(modes.coupling_factor(m, p, radius, beam_radius, rotation="co") / g0)
            ctr = float(modes.coupling_factor(m, p, radius, beam_radius, rotation="counter") / g0)
            if max(co, ctr) >= floor:
                rows.append((m, p, (f / f0 - 1) * 100, co, ctr))
    return rows


def fig_w7x_competitors():
    rows = w7x_competitors()
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.annotate(
        "", xy=(3.3, 1.15), xytext=(0, 1.15), arrowprops=dict(arrowstyle="<->", color="tab:green")
    )
    ax.text(
        1.65,
        1.17,
        "excitation-band width, Eq. (2.5): 3.3-4.5 % (position set by B)",
        fontsize=6.5,
        color="tab:green",
        ha="center",
        va="bottom",
    )
    named = {
        (28, 8): "operating",
        (27, 8): "azimuthal neighbour",
        (29, 8): "azimuthal neighbour",
        (25, 9): "|m|-3, p+1",
        (26, 9): "|m|-2, p+1",
        (30, 7): "|m|+2, p-1",
        (31, 7): "|m|+3, p-1",
    }
    for m, p, df, co, ctr in rows:
        key = (m, p)
        colour = "tab:red" if key == (28, 8) else ("k" if key in named else "0.6")
        ax.plot(df, co, "o", color=colour, ms=5)
        ax.plot(df, ctr, "x", color=colour, ms=5)
        if key in named:
            ax.annotate(
                f"TE{m},{p}\n{named[key]}",
                (df, max(co, ctr)),
                textcoords="offset points",
                xytext=(4, -16) if key == (26, 9) else (4, 4),
                fontsize=6.5,
            )
    ax.plot([], [], "o", color="0.3", label="co-rotating (same sense as electrons)")
    ax.plot([], [], "x", color="0.3", label="counter-rotating")
    ax.set_xlabel("cutoff frequency relative to TE28,8 [%]")
    ax.set_ylabel("coupling at R_e = 10.1 mm (TE28,8 co = 1)")
    ax.set_xlim(-5, 5)
    ax.set_ylim(0, 1.3)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=7)
    ax.set_title("W7-X cavity (R = 20.48 mm): TE modes near TE28,8 (MUGS, mugs.modes)", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "kern1996_w7x_competitors.svg")
    plt.close(fig)
    return rows


if __name__ == "__main__":
    fig_cavity_types()
    chis, hollow, coax = fig_power_limits()
    for c in (40, 60, 100, 129, 160):
        i = int(np.argmin(abs(chis - c)))
        print(f"chi={chis[i]:6.1f}  hollow {hollow[i]:.2f} MW  coaxial {coax[i]:.2f} MW")
    for row in fig_w7x_competitors():
        print("TE%d,%d  df=%+.2f%%  co=%.2f  ctr=%.2f" % row)
