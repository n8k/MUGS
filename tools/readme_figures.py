"""The two drawings in README.md: docs/figures/gyrotron_parts.png and phase_bunching.png.

    PYTHONPATH=src python tools/readme_figures.py

The parts and what passes between them follow docs/MODEL.md 0.3 [@novarese2025integrated];
the drawing is a sketch, not to scale. The bunching is computed: mugs.interaction, first
harmonic, Gaussian field.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
BEAM, WAVE, METAL, COIL, GLASS, INK = "#1f6fb4", "#c8501e", "#c9ced6", "#8a7bb8", "#7cc4b8", "#222222"


def parts():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set(xlim=(0, 110), ylim=(0, 62), aspect="equal")
    ax.axis("off")
    mid = 30.0

    def both(z, r, **kw):          # a wall above and below the axis
        for s in (1, -1):
            lo = [mid + s * x for x in r]
            ax.add_patch(Polygon([*zip(z, lo), *[(a, b + s * 1.3) for a, b in zip(z[::-1], lo[::-1])]],
                                 closed=True, **kw))

    wall = dict(fc=METAL, ec=INK, lw=0.8)
    both([4, 18, 24], [8.5, 8.5, 5.0], **wall)                       # gun housing
    both([24, 42], [5.0, 3.3], **wall)                               # beam tunnel
    both([42, 45, 54, 58], [2.7, 3.3, 3.3, 4.2], fc="#e9b872", ec=INK, lw=0.8)   # cavity
    both([58, 68], [4.2, 4.8], **wall)                               # launcher
    both([88, 106], [9, 9], **wall)                                  # collector
    ax.add_patch(Rectangle((106, mid - 10.3), 1.3, 20.6, **wall))
    ax.add_patch(Polygon([(4, 26), (12, 26), (15, 28.2), (15, 31.8), (12, 34), (4, 34)], fc="#777d88", ec=INK, lw=0.8))
    for s in (1, -1):              # emitter, magnet coils, beam (a hollow tube cut open)
        ax.plot([12.3, 14.6], [mid + s * 3.8, mid + s * 2.1], color="#d62728", lw=4, solid_capstyle="butt")
        ax.add_patch(Rectangle((45, mid + s * 11 - 2.5), 13, 5, fc=COIL, ec=INK, lw=0.8))
        z = np.linspace(13.5, 106, 1500)
        r = np.interp(z, [13.5, 20, 40, 60, 75, 90, 106], [3, 3.1, 1.6, 1.6, 2.4, 5, 8.9])
        amp = np.interp(z, [13.5, 40, 48, 56, 106], [.15, .6, .6, .22, .12])
        ax.plot(z, mid + s * r + amp * np.sin(2 * np.pi * z / 1.5), color=BEAM, lw=1.0)
    # wave: launcher -> mirror -> mirror -> window
    way = [(67, 33.6), (74, 43.5), (80, 37.5), (87, 50)]
    ax.add_patch(Rectangle((70.5, 44.0), 7, 1.1, angle=0, fc="#9aa3ad", ec=INK, lw=0.8))
    ax.add_patch(Rectangle((77, 36.0), 6.5, 1.1, angle=0, fc="#9aa3ad", ec=INK, lw=0.8))
    ax.add_patch(Rectangle((83, 50.4), 9, 1.5, fc=GLASS, ec=INK, lw=0.8))
    for a, b in zip(way, way[1:]):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, lw=3, color=WAVE, shrinkA=0, shrinkB=0))
    ax.add_patch(FancyArrowPatch((88, 52.2), (92, 60), arrowstyle="-|>", mutation_scale=22, lw=4.5, color=WAVE, shrinkA=0, shrinkB=0))
    zc = np.linspace(43, 57, 200)
    ax.plot(zc, mid + 1.0 * np.sin(np.pi * (zc - 43) / 14) * np.cos(zc * 4.5), color=WAVE, lw=1.3)

    def name(n, text, at, to):
        ax.annotate(f"{n}  {text}", xy=to, xytext=at, ha="center", va="center", fontsize=11, fontweight="bold",
                    color=INK, arrowprops=dict(arrowstyle="-", lw=0.8, color=INK, shrinkA=2, shrinkB=0))

    name(1, "Electron gun", (11, 46), (11, 39.8))
    name(2, "Beam tunnel", (29, 42), (32, 35.6))
    name(3, "Superconducting magnet", (51, 50), (51, 43.5))
    name(4, "Cavity", (36, 14), (43.6, 25.6))
    name(5, "Launcher", (80, 21), (66, 24.2))
    name(6, "Mirrors", (68, 55), (73, 45.1))
    name(7, "Diamond window", (102, 48), (92, 51))
    name(8, "Collector", (98, 44), (98, 40.3))
    # what passes between them
    row, step = 4.5, dict(arrowstyle="-|>", mutation_scale=14, lw=1.8, shrinkA=0, shrinkB=0)
    for x0, x1, text, c in ((9, 37, "spiralling electron beam,\nsqueezed by the magnetic field", BEAM),
                            (43, 57, "electrons give\nenergy to the wave", WAVE),
                            (61, 104, "spent electrons, with the energy that is left", BEAM)):
        ax.add_patch(FancyArrowPatch((x0, row), (x1, row), color=c, **step))
        ax.text((x0 + x1) / 2, row - 0.9, text, ha="center", va="top", color=c, fontsize=10)
    ax.add_patch(FancyArrowPatch((54, 21.6), (54, 25.2), arrowstyle="-|>", mutation_scale=13, lw=1.8, color="#5b4a94",
                                 shrinkA=0, shrinkB=0))
    ax.text(59, 16.6, "magnetic field keeps the electrons\nspiralling and sets how fast", color="#5b4a94", fontsize=10, va="center")
    ax.text(94, 58, "millimetre-wave beam,\nto the plasma", color=WAVE, fontsize=10, va="center")
    ax.text(84.8, 43.8, "wave\nbeam", color=WAVE, fontsize=10, va="center")
    fig.savefig(OUT / "gyrotron_parts.png", dpi=170, bbox_inches="tight", facecolor="white")
    return fig


def bunching(mu=16.0, F=0.12, shown=24):
    from mugs import interaction as it

    g = it.gaussian(mu)
    d = it.optimise_detuning(F, 1, g).delta
    z, u, th = it.track(F, d, 1, g, n_electrons=shown)
    stages = [(0, "Entering the cavity"), (int(np.argmin(abs(z + 4.6))), "Falling into step"),
              (int(np.argmin(abs(z - 2.3))), "Giving up energy")]
    # the wave pushes along -i in the plane of a = sqrt(1 - u) e^(i theta); on the orbit an
    # electron sits a quarter turn behind its velocity
    pos = lambda k: np.sqrt(1 - u[k]) * np.exp(1j * th[k]) * np.exp(-1j * np.pi / 2)  # noqa: E731
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 6.6), height_ratios=[1.25, 1])
    n_ring = 14
    for col, (k, title) in enumerate(stages):
        top, low = axes[:, col]
        top.set_title(title, fontsize=12, fontweight="bold")
        top.add_patch(Circle((0, 0), 5.0, fill=False, ec="#8b929c", lw=5))
        p = pos(k)
        for i in range(n_ring):
            psi = 2 * np.pi * i / n_ring
            c = 3.6 * np.exp(1j * psi)
            top.add_patch(Circle((c.real, c.imag), 0.62, fill=False, ec="#b9bec6", lw=0.8))
            e = c + 0.62 * p[(np.arange(3) * 8 + 5 * i) % shown] * np.exp(1j * psi)
            top.plot(e.real, e.imag, "o", ms=3.6, color=BEAM)
        low.add_patch(Circle((0, 0), 1, fill=False, ec="#b9bec6", lw=1.2, ls="--"))
        low.plot(0, 0, "+", color="#6b6b6b", ms=8)
        low.plot(p.real, p.imag, "o", ms=6, color=BEAM, mec="white", mew=0.6)
        eta = u[k].mean()
        low.text(0, -1.42, f"{100 * abs(eta):.0f} % of the gyration\nenergy given to the wave", ha="center", va="top", fontsize=10)
        top.set(xlim=(-5.4, 5.4), ylim=(-5.4, 5.4), aspect="equal")
        low.set(xlim=(-1.5, 1.5), ylim=(-2.2, 1.2), aspect="equal")
        top.axis("off")
        low.axis("off")
        print(title, f"zeta {z[k]:.2f} energy {eta:.3f} bunching {abs(np.exp(1j * th[k]).mean()):.2f}")
    fig.text(0.01, 0.71, "Hollow beam\nin the cavity,\nend on", fontsize=10, va="center")
    fig.text(0.01, 0.30, "One orbit,\nclose up", fontsize=10, va="center")
    fig.subplots_adjust(left=0.11, right=0.995, top=0.94, bottom=0.02, wspace=0.05, hspace=0.02)
    fig.savefig(OUT / "phase_bunching.png", dpi=170, bbox_inches="tight", facecolor="white")
    return fig


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    parts()
    bunching()
