"""Redraw the two figures used in research/NOTES_BORIE_1991.md.

These are new drawings made for MUGS, not copies of the report's figures:

- Fig. 1.4 (mode classes): computed here from the TE_mp field formulas
  (standing-wave pattern, |E| contours) for TE0,3, TE15,2 and TE10,4.
- Fig. 2.1 (resonator geometry): a schematic of the classic three-section
  cavity with the report's labels (L1-L3, theta1-theta3, R0, z1-z4).

Content after E. Borie, Review of Gyrotron Theory, KfK 4898 (1991),
Figs. 1.4 and 2.1 [@borie1991review].

Run from the repository root:  python research/figures/make_borie_figures.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.special import jv, jvp  # noqa: E402

from mugs.modes import chi_prime  # noqa: E402

OUT = Path(__file__).parent
plt.rcParams.update({"font.size": 10, "svg.fonttype": "none"})


def te_field_magnitude(m, p, n=240):
    """|E| of a standing TE_mp mode in a guide of radius 1, on an n x n grid."""
    chi = chi_prime(m, p)
    x = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(x, x)
    r = np.hypot(X, Y)
    phi = np.arctan2(Y, X)
    kr = chi * np.clip(r, 1e-9, None)
    if m == 0:
        e_r = np.zeros_like(r)
        e_phi = jvp(0, kr)
    else:
        e_r = (m / kr) * jv(m, kr) * np.sin(m * phi)
        e_phi = jvp(m, kr) * np.cos(m * phi)
    mag = np.hypot(e_r, e_phi)
    mag[r > 1] = np.nan
    return X, Y, mag / np.nanmax(mag)


def fig_mode_classes():
    modes = [
        ((0, 3), "TE$_{0,3}$", "TE$_{0n}$: azimuthal E only"),
        ((15, 2), "TE$_{15,2}$", "whispering gallery: m >> p"),
        ((10, 4), "TE$_{10,4}$", "volume mode: m >> 1, p > 2"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.6))
    t = np.linspace(0, 2 * np.pi, 400)
    for ax, ((m, p), title, sub) in zip(axes, modes, strict=True):
        X, Y, mag = te_field_magnitude(m, p)
        ax.contour(X, Y, mag, levels=[0.25, 0.5, 0.75], colors="0.2", linewidths=0.6)
        ax.plot(np.cos(t), np.sin(t), color="k", linewidth=1.2)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{title}\n{sub}", fontsize=10)
    fig.suptitle(
        "Common classes of gyrotron cavity modes: |E| contours (25, 50, 75 % of max),"
        " standing-wave pattern",
        fontsize=9,
    )
    fig.text(
        0.5,
        0.02,
        "Redrawn for MUGS from the TE$_{mp}$ field formulas; after Borie, KfK 4898 (1991), Fig. 1.4.",
        ha="center",
        fontsize=8,
        color="0.35",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(OUT / "borie1991_fig1_4_mode_classes.svg")
    plt.close(fig)


def fig_resonator_geometry():
    # Illustrative proportions (angles exaggerated so they are visible).
    L1, L2, L3 = 3.0, 3.0, 3.0
    R0 = 1.0
    t1, t2, t3 = np.radians(8), np.radians(1.5), np.radians(10)
    z = np.array([0, L1, L1 + L2, L1 + L2 + L3])
    r2 = R0
    r1 = r2 - L1 * np.tan(t1)
    r3 = r2 + L2 * np.tan(t2)
    r4 = r3 + L3 * np.tan(t3)
    r = np.array([r1, r2, r3, r4])

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(z, r, color="k", linewidth=1.6)
    ax.plot(z, -r, color="k", linewidth=1.6)
    ax.axhline(0, color="0.4", linewidth=0.8, linestyle="-.")
    ax.annotate("z", xy=(z[-1] + 0.5, 0), xytext=(z[-1] + 0.15, 0.08), fontsize=10)
    ax.annotate("", xy=(z[-1] + 0.5, 0), xytext=(z[-1] + 0.05, 0),
                arrowprops=dict(arrowstyle="->", color="0.4"))

    # section boundaries and z labels
    for zi, ri, lab in zip(z, r, ["z$_1$ = z$_{in}$", "z$_2$", "z$_3$", "z$_4$ = z$_{out}$"], strict=True):
        ax.plot([zi, zi], [-ri - 0.25, ri + 0.25], color="0.6", linewidth=0.6, linestyle=":")
        ax.text(zi, -r.max() - 0.55, lab, ha="center", fontsize=9)

    # lengths
    ytop = r.max() + 0.55
    for za, zb, lab in [(z[0], z[1], "L$_1$"), (z[1], z[2], "L$_2$"), (z[2], z[3], "L$_3$")]:
        ax.annotate("", xy=(za, ytop), xytext=(zb, ytop),
                    arrowprops=dict(arrowstyle="<->", color="k", linewidth=0.8))
        ax.text((za + zb) / 2, ytop + 0.08, lab, ha="center", fontsize=10)

    # R0
    ax.annotate("", xy=(z[1] + 0.35, 0), xytext=(z[1] + 0.35, R0),
                arrowprops=dict(arrowstyle="<->", color="k", linewidth=0.8))
    ax.text(z[1] + 0.45, R0 / 2, "R$_0$", fontsize=10, va="center")

    # angles (drawn on the lower wall against a horizontal reference)
    for za, zb, ra, th, lab in [
        (z[0], z[1], r[0], t1, "θ$_1$"),
        (z[1], z[2], r[1], t2, "θ$_2$"),
        (z[2], z[3], r[2], t3, "θ$_3$"),
    ]:
        ax.plot([za, zb], [-ra, -ra], color="0.6", linewidth=0.6, linestyle="--")
        ax.text(za + 0.55 * (zb - za), -ra - 0.12 - 0.3 * (zb - za) * np.tan(th), lab, fontsize=10)

    # section descriptions
    mid = (z[:-1] + z[1:]) / 2
    notes = [
        "input down-taper\nmostly below cutoff:\nno RF reaches the gun",
        "midsection\n(near cutoff)",
        "output up-taper\nRF leaves the\nresonator",
    ]
    for zm, note in zip(mid, notes, strict=True):
        ax.text(zm, 0.15, note, ha="center", va="bottom", fontsize=8, color="0.25")

    ax.set_xlim(-0.4, z[-1] + 0.9)
    ax.set_ylim(-r.max() - 0.9, r.max() + 0.9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Resonator geometry (side view, not to scale)", fontsize=10)
    fig.text(0.5, 0.02, "Redrawn for MUGS; after Borie, KfK 4898 (1991), Fig. 2.1. "
             "Same parameters as mugs.cavity.CavityProfile.from_angles.",
             ha="center", fontsize=8, color="0.35")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(OUT / "borie1991_fig2_1_resonator_geometry.svg")
    plt.close(fig)


if __name__ == "__main__":
    fig_mode_classes()
    fig_resonator_geometry()
    print("wrote", *sorted(p.name for p in OUT.glob("borie1991_*.svg")))
