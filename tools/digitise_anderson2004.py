"""Digitise Anderson et al. 2004 (PSFC/JA-04-8, anderson2004psfc) Figs. 3, 6 and 8.

The report's plots are vector graphics, so the measured points are read from
the PDF's drawing operators (marker centres), not from a picture: each axis is
fitted to its tick marks (residuals printed), and each marker's centre is
mapped through that fit. Numbers only; the figures are not copied.

    python tools/digitise_anderson2004.py <the report's PDF> data/reference

writes
  anderson2004_fig3_modemap.csv   mode, cavity B, cathode B (measured lower and
                                  upper cathode-field limits of each mode at
                                  each cavity field; "best" = highest efficiency)
  anderson2004_fig6_alpha.csv     cavity B, measured alpha (probe), EGUN alpha
  anderson2004_fig8_voltage.csv   mode, beam energy, measured alpha (B = 4.4 T)

Needs pdfplumber (not a MUGS dependency).
"""

import sys
from pathlib import Path

import numpy as np

SOURCE = ("Anderson, Shapiro, Temkin, Mastovsky, Cauffman, 'Studies of the 1.5-MW, 110-GHz "
          "Gyrotron Experiment', MIT PSFC/JA-04-8 (2004), anderson2004psfc")


def _fit(px, val, label):
    a, b = np.polyfit(px, val, 1)
    res = float(np.abs(np.polyval([a, b], px) - val).max())
    print(f"{label}: axis fit residual {res:.1e}", file=sys.stderr)
    return lambda x: a * x + b, res


def _centre(o):
    return (o["x0"] + o["x1"]) / 2, (o["top"] + o["bottom"]) / 2


def fig3(pdf):
    pg = pdf.pages[8]
    B, rx = _fit(np.array([230.92, 281.92, 333.16, 384.04]), np.array([4.35, 4.40, 4.45, 4.50]),
                 "Fig. 3 cavity B [T]")
    G, ry = _fit(np.array([592.8, 553.8, 514.92, 475.56, 436.68, 397.68]),
                 np.array([0.17, 0.18, 0.19, 0.20, 0.21, 0.22]), "Fig. 3 cathode B [T]")
    inside = lambda o: 395 < o["top"] < 600 and 205 < o["x0"] < 420  # noqa: E731
    rows = []
    for c in pg.curves:
        if not inside(c) or c.get("linewidth", 1) > 0.5:     # the boundary splines
            continue
        x, y = _centre(c)
        n = len(c["pts"])
        if c["x1"] - c["x0"] > 6:
            mode = "best"
        elif n == 5:
            mode = "TE22,6" if c.get("fill") else "TE23,6"
        else:
            mode = {4: "TE19,7", 6: "TE21,6"}[n]
        rows.append((mode, B(x), G(y)))
    lines = [ln for ln in pg.lines if inside(ln)]
    hs = [ln for ln in lines if abs(ln["bottom"] - ln["top"]) < 0.05 and 2 < ln["x1"] - ln["x0"] < 5]
    vs = [ln for ln in lines if abs(ln["x1"] - ln["x0"]) < 0.05 and 2 < ln["bottom"] - ln["top"] < 5]
    for h in hs:                                              # '+' markers: TE20,7
        x, y = (h["x0"] + h["x1"]) / 2, h["top"]
        if 216 < x < 410 and any(abs(v["x0"] - x) < 0.3 and abs(_centre(v)[1] - y) < 0.3 for v in vs):
            rows.append(("TE20,7", B(x), G(y)))
    rows = sorted({(m, round(b, 4), round(g, 4)) for m, b, g in rows})
    head = [f"# {SOURCE}, Fig. 3: mode map at 96 kV, 40 A.",
            "# Measured lower and upper cathode-field limits of each mode at each cavity field",
            "# (marker centres read from the PDF's vector drawing; 'best' = the points of",
            "# highest measured efficiency, TE22,6 at the lower and TE23,6 at the upper).",
            f"# Axis fits to the tick marks: residual {rx:.0e} T (cavity), {ry:.0e} T (cathode).",
            "# Unlabelled areas of the map: unstable operation or oscillation between modes;",
            "# below the band the beam reflects (alpha too high), above it the body current",
            "# rises (interception). tools/digitise_anderson2004.py",
            "mode,b_cavity_t,b_cathode_t"]
    return head + [f'"{m}",{b:.4f},{g:.4f}' for m, b, g in rows]


def fig6(pdf):
    pg = pdf.pages[11]
    B, rx = _fit(np.array([165.88, 222.88, 280.12, 337.48, 394.48]),
                 np.array([4.36, 4.38, 4.40, 4.42, 4.44]), "Fig. 6 cavity B [T]")
    A, ry = _fit(np.array([270.24, 205.92, 141.84, 77.52]), np.array([0.5, 1.0, 1.5, 2.0]),
                 "Fig. 6 alpha")
    inside = lambda o: 60 < o["top"] < 280  # noqa: E731
    dots = sorted(_centre(c) for c in pg.curves if inside(c) and len(c["pts"]) == 5)
    lines = sorted((c for c in pg.curves if inside(c) and len(c["pts"]) == 12),
                   key=lambda c: c["top"])
    egun = lines[0]["pts"]               # the dotted (upper) line: EGUN
    eb = np.array([B(x) for x, _ in egun])
    ea = np.array([A(y) for _, y in egun])
    order = np.argsort(eb)
    head = [f"# {SOURCE}, Fig. 6: beam alpha along the TE22,6 field sweep (96 kV, 40 A).",
            "# alpha_measured: alpha probe (marker centres; probe accuracy +/-10 percent);",
            "# alpha_egun: EGUN/adiabatic value at the same field (dotted line, interpolated",
            f"# at the probe fields). Axis fit residuals {rx:.0e} T, {ry:.0e}.",
            "# tools/digitise_anderson2004.py",
            "b_cavity_t,alpha_measured,alpha_egun"]
    out = []
    for x, y in dots:
        b = B(x)
        out.append(f"{b:.4f},{A(y):.3f},{np.interp(b, eb[order], ea[order]):.3f}")
    return head + out


def fig8(pdf):
    pg = pdf.pages[12]
    E, rx = _fit(np.array([180.52, 216.4, 252.64, 288.4, 324.28, 360.16, 396.4, 432.16]),
                 np.arange(65.0, 101.0, 5.0), "Fig. 8 energy [keV]")
    A, ry = _fit(np.array([642.36, 625.2, 608.4, 591.24, 574.44, 557.28, 540.24, 523.44]),
                 np.arange(0.0, 1.41, 0.2), "Fig. 8 alpha")
    rows = []
    for c in pg.curves:
        if not (455 < c["top"] < 600 and c.get("linewidth", 1) < 0.5):   # not the legend
            continue
        x, y = _centre(c)
        n = len(c["pts"])
        mode = {6: "TE23,6", 5: "TE22,6", 4: "TE21,6"}[n]
        rows.append((E(x), mode, A(y)))
    head = [f"# {SOURCE}, Fig. 8: mode and measured alpha as the beam voltage is varied",
            "# at B = 4.4 T, 40 A (alpha about 1.2 at 96 kV). Marker centres;",
            f"# axis fit residuals {rx:.0e} keV, {ry:.0e}. tools/digitise_anderson2004.py",
            "mode,beam_energy_kev,alpha_measured"]
    return head + [f'"{m}",{e:.2f},{a:.3f}' for e, m, a in sorted(rows)]


def main(pdf_path, out_dir):
    import pdfplumber

    out = Path(out_dir)
    with pdfplumber.open(pdf_path) as pdf:
        for name, fn in (("anderson2004_fig3_modemap.csv", fig3),
                         ("anderson2004_fig6_alpha.csv", fig6),
                         ("anderson2004_fig8_voltage.csv", fig8)):
            (out / name).write_text("\n".join(fn(pdf)) + "\n", encoding="utf-8")
            print(f"wrote {out / name}", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:3])
