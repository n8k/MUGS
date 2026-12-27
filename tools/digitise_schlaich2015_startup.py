"""Digitise Schlaich 2015 (schlaich2015timedependent) Figs. 3.5 and 3.6: two start-ups.

Fig. 3.6 is the EVRIDIKI (EURIDICE) multimode start-up of W7-X series tube SN6
at the benchmark point V_b = 77 kV (41.7 A, alpha 1.34, rms alpha spread
8 percent; Section 3.3.4): the cathode voltage rises from 25 kV over 2 µs,
the mode list is Table 3.2's, and the legend lists the modes that pass 1 kW.
Fig. 3.5 is the same start-up with SELFT (KIT's CAVITY package), without
TE28,7 co; its legend lists the modes that pass 10 W. Together they show how
far two codes of one group agree on the transients.
The plot is vector graphics, so each mode's curve is read from the PDF's
drawing operators: the axes are fitted to their tick marks (time linear,
power logarithmic; residuals printed) and every vertex of the mode's polyline
is mapped through the fit. Numbers only; the figure is not copied.

    python tools/digitise_schlaich2015_startup.py <the thesis PDF> data/reference

writes schlaich2015_startup.csv: per code and legend mode, the largest power
in each 10 ns bin of simulated time. The curves are noisy at the noise floor
(about 10–100 W); values at the axis bottom (10 W) mean "10 W or less".

KIT writes co-rotating modes with a minus sign (TE−28,8 is the operating mode),
the opposite of MUGS: the CSV uses MUGS's names with the rotation spelled out.

The thesis is CC BY-SA 3.0 DE (cover excluded); the CSV says so.
Needs pdfplumber (not a MUGS dependency).
"""

import sys
from pathlib import Path

import numpy as np

SOURCE = ("A. Schlaich, 'Time-dependent spectrum analysis of high power gyrotrons', "
          "PhD thesis, KIT, KIT Scientific Publishing 2015, doi 10.5445/KSP/1000046919, "
          "schlaich2015timedependent")
BLUE, GREEN, ORANGE = (0.156982, 0.607422, 0.902344), (0.0, 0.785156, 0.0), (1.0, 0.693359, 0.39209)
PURPLE, OLIVE = (0.470703, 0.305908, 0.447021), (0.666016, 0.666016, 0.0)
# (code, PDF page, legend colour -> MUGS mode); legends in order, KIT's signs in comments
FIGURES = [
    ("EVRIDIKI", 87, {BLUE: ("TE28,8", "co"),          # −28,8
                      GREEN: ("TE27,9", "counter"),    # +27,9
                      ORANGE: ("TE28,7", "co"),        # −28,7
                      PURPLE: ("TE29,8", "co")}),      # −29,8
    ("SELFT", 86, {BLUE: ("TE28,8", "co"),             # −28,8
                   GREEN: ("TE26,9", "counter"),       # +26,9
                   ORANGE: ("TE29,7", "co"),           # −29,7
                   PURPLE: ("TE29,8", "co"),           # −29,8
                   OLIVE: ("TE30,9", "co")}),          # −30,9
]
LEGEND_LINE = 15.6            # length of a legend's sample line [pt]
BIN_NS = 10.0


def _exp_label(text):
    """'104' -> 4, '100' -> 0, '10−2' -> -2 (the superscript is run into the base)."""
    t = text.replace("−", "-")
    return int(t[2:]) if t.startswith("10") and len(t) > 2 else None


def _axes(pg):
    """(frame, t(x), log10 P(y)) from the black tick marks and their labels."""
    black = [ln for ln in pg.lines if ln.get("stroking_color") in (0, 0.0)]
    # the frame: the long black lines of the plot box (the text block's rules are above it)
    box = [ln for ln in black if 280 < ln["pts"][0][1] < 460
           and np.hypot(*np.subtract(ln["pts"][0], ln["pts"][-1])) > 100]
    xs = [p[0] for ln in box for p in ln["pts"]]
    ys = [p[1] for ln in box for p in ln["pts"]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    words = pg.extract_words()
    xt, xv, yt, yv = [], [], [], []
    for ln in black:
        (ax, ay), (bx, by) = ln["pts"][0], ln["pts"][-1]
        if abs(ax - bx) < 0.01 and min(ay, by) >= y1 - 0.1 and 1 < abs(ay - by) < 4:   # bottom tick
            lab = [w for w in words if abs((w["x0"] + w["x1"]) / 2 - ax) < 8 and 0 < w["top"] - y1 < 8]
            if lab and lab[0]["text"].isdigit():
                xt.append(ax), xv.append(float(lab[0]["text"]))
        if abs(ay - by) < 0.01 and max(ax, bx) <= x0 + 0.1 and 1 < abs(ax - bx) < 4:   # left tick
            lab = [w for w in words if w["x1"] < x0 and abs((w["top"] + w["bottom"]) / 2 - ay) < 6]
            e = _exp_label(lab[0]["text"]) if lab else None
            if e is not None:
                yt.append(ay), yv.append(float(e))
    ft, fp = np.polyfit(xt, xv, 1), np.polyfit(yt, yv, 1)
    print(f"t axis: {len(xt)} ticks, residual {np.abs(np.polyval(ft, xt) - xv).max():.1e} ns; "
          f"P axis: {len(yt)} ticks, residual {np.abs(np.polyval(fp, yt) - yv).max():.1e} decades")
    return (x0, x1, y0, y1), ft, fp


def curves(pg, legend):
    """{colour: [(t ns, log10 P/kW)]} of the legend's modes on one page."""
    (x0, x1, y0, y1), ft, fp = _axes(pg)
    pts = {k: [] for k in legend}
    for c in pg.curves + pg.lines:
        col = c.get("stroking_color")
        if col not in legend:
            continue
        x = np.array([p[0] for p in c["pts"]])
        y = np.array([p[1] for p in c["pts"]])
        if x.min() < x0 - 0.5 or x.max() > x1 + 0.5 or y.min() < y0 - 0.5 or y.max() > y1 + 0.5:
            continue
        if np.ptp(y) < 0.01 and abs(np.ptp(x) - LEGEND_LINE) < 0.2:
            continue                                  # the legend's sample line
        pts[col] += list(zip(np.polyval(ft, x), np.polyval(fp, y)))
    return pts, float(np.polyval(fp, y1))


def main(pdf_path, out_dir):
    import pdfplumber

    pdf = pdfplumber.open(pdf_path)
    rows = []
    for code, page, legend in FIGURES:
        pts, bottom = curves(pdf.pages[page - 1], legend)
        for col, (mode, rot) in legend.items():
            p = np.array(pts[col])
            b = np.round(p[:, 0] / BIN_NS) * BIN_NS
            for t in np.unique(b):
                rows.append((code, mode, rot, t, 10 ** p[b == t, 1].max()))
            print(f"{code} {mode} {rot}: {len(p)} vertices, peak {10 ** p[:, 1].max():.4g} kW "
                  f"at {p[p[:, 1].argmax(), 0]:.0f} ns (axis bottom {10 ** bottom:.3g} kW)")
    out = Path(out_dir) / "schlaich2015_startup.csv"
    head = [
        f"# {SOURCE}. Licence: CC BY-SA 3.0 DE (attribution, share alike).",
        "# Figs. 3.6 (EVRIDIKI, EURIDICE) and 3.5 (SELFT, CAVITY): multimode start-ups of W7-X",
        "# series gyrotron SN6 at V_b = 77 kV, 41.7 A, alpha 1.34, rms alpha spread 8 percent",
        "# (Sections 3.3.3-3.3.5): cathode voltage ramped from 25 kV over 2000 ns, then held;",
        "# Table 3.2's modes (SELFT without TE28,7 co). End state TE28,8 co: EVRIDIKI 140.304",
        "# GHz, 753 kW; SELFT 140.276 GHz, 763 kW. Legends: EVRIDIKI the modes passing 1 kW,",
        "# SELFT those passing 10 W. KIT's minus sign is MUGS's co-rotation (KIT TE-28,8 = MUGS",
        "# TE28,8 co). power_kw: the largest power in each 10 ns bin of simulated time, from the",
        "# curve's vertices (axes fitted to the tick marks); the axis bottom is 0.01 kW",
        "# (EVRIDIKI) and 1e-9 kW (SELFT): values there mean that or less.",
        "# tools/digitise_schlaich2015_startup.py",
        "code,mode,rotation,t_ns,power_kw",
    ]
    out.write_text("\n".join(head + [f'{c},"{m}",{r},{t:.0f},{pw:.4g}' for c, m, r, t, pw in rows])
                   + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main(*sys.argv[1:3])
