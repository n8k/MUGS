"""Digitise Schlaich 2015 (schlaich2015timedependent) Figs. 3.1 and 3.3.

The thesis's plots are vector graphics, so the points are read from the PDF's
drawing operators (marker centres), not from a picture: each axis is fitted
to its tick labels (residuals printed), and each marker's centre is mapped
through that fit. Numbers only; the figures are not copied.

    python tools/digitise_schlaich2015.py <the thesis PDF> data/reference

writes schlaich2015_sn6_sweep.csv: the short-pulse cathode-voltage sweep of
W7-X series gyrotron SN6 (Fig. 3.1: beam current, alpha from ESRAY, measured
frequency and power, and the cavity-power corridor of Section 3.1.3), with
the beam voltage in the cavity from Fig. 3.3 (whose first point is Fig. 3.1's
second: the frequency steps match only that way). Fig. 3.1's own beam-voltage
axis is mislabelled in the thesis and is not used.

The thesis is CC BY-SA 3.0 DE (cover excluded); the CSV says so.
Needs pdfplumber (not a MUGS dependency).
"""

import sys
from pathlib import Path

import numpy as np

SOURCE = ("A. Schlaich, 'Time-dependent spectrum analysis of high power gyrotrons', "
          "PhD thesis, KIT, KIT Scientific Publishing 2015, doi 10.5445/KSP/1000046919, "
          "schlaich2015timedependent")
BLUE = "(0.156982, 0.607422, 0.902344)"
PURPLE = "(0.470703, 0.305908, 0.447021)"
GREEN = "(0.0, 0.785156, 0.0)"
GREY = "0.39209"


def _num(t):
    try:
        return float(t)
    except ValueError:
        return None


def _fit(pairs, label):
    px, val = map(np.array, zip(*pairs))
    a, b = np.polyfit(px, val, 1)
    res = float(np.abs(np.polyval([a, b], px) - val).max())
    print(f"{label}: axis fit residual {res:.1e}", file=sys.stderr)
    return (lambda x: a * x + b), res


def _labels(words, cond, axis):
    out = []
    for w in words:
        v = _num(w["text"])
        if v is not None and cond(w):
            out.append((((w["x0"] + w["x1"]) / 2) if axis == "x" else ((w["top"] + w["bottom"]) / 2), v))
    return out


def _centre(o):
    return (o["x0"] + o["x1"]) / 2, (o["top"] + o["bottom"]) / 2


def fig31(pdf):
    pg = pdf.pages[70]                       # thesis page 45
    w = pg.extract_words()
    vc_top, r1 = _fit(_labels(w, lambda o: abs(o["top"] - 100.0) < 1, "x"), "Fig. 3.1 Vcath (top) [kV]")
    vc, r2 = _fit(_labels(w, lambda o: abs(o["top"] - 334.5) < 1, "x"), "Fig. 3.1 Vcath (bottom) [kV]")
    ib, r3 = _fit(_labels(w, lambda o: o["x0"] < 90 and 100 < o["top"] < 165, "y"), "Fig. 3.1 Ib [A]")
    al, r4 = _fit(_labels(w, lambda o: o["x0"] > 340 and 100 < o["top"] < 165, "y"), "Fig. 3.1 alpha")
    fr, r5 = _fit(_labels(w, lambda o: o["x0"] < 80 and 185 < o["top"] < 330, "y"), "Fig. 3.1 f [GHz]")
    pw, r6 = _fit(_labels(w, lambda o: o["x0"] > 340 and 185 < o["top"] < 330, "y"), "Fig. 3.1 P [kW]")

    def legend(p):
        return 110 < p[0] < 160 and (105 < p[1] < 135 or 235 < p[1] < 285)

    def pick(objs):
        return sorted(p for p in (_centre(o) for o in objs) if not legend(p))

    sq = pick(r for r in pg.rects if abs(r["x1"] - r["x0"] - 2.7) < 0.2)
    dia = pick(c for c in pg.curves if len(c["pts"]) == 5 and str(c.get("stroking_color")) == PURPLE)
    grn = pick(c for c in pg.curves if len(c["pts"]) == 5 and c.get("fill")
               and str(c.get("non_stroking_color")) == GREEN)
    gry = pick(c for c in pg.curves if len(c["pts"]) == 5 and str(c.get("stroking_color")) == GREY)
    plus = sorted(p for p in (((ln["x0"] + ln["x1"]) / 2, ln["top"]) for ln in pg.lines
                              if str(ln.get("stroking_color")) == BLUE and abs(ln["x1"] - ln["x0"] - 3.3) < 0.2)
                  if not legend(p))
    rows = []
    for k, (x, y) in enumerate(sq):
        v = round(float(vc_top(x)), 2)
        a = float(al(dia[k][1]))
        p = float(pw(grn[k][1]))
        lo, hi = sorted(float(pw(c[1])) for c in gry[2 * k:2 * k + 2])
        f = float(fr(plus[k][1])) if k < len(plus) else None
        rows.append([v, float(ib(y)), a, f, p, lo, hi])
    return rows, max(r1, r2), (r3, r4, r5, r6)


def fig33(pdf):
    pg = pdf.pages[79]                       # thesis page 54
    w = pg.extract_words()
    vb, r = _fit(_labels(w, lambda o: abs(o["top"] - 272) < 2, "x"), "Fig. 3.3 Vb [kV]")
    pts = sorted(_centre(c) for c in pg.curves
                 if len(c["pts"]) == 5 and str(c.get("stroking_color")) == BLUE)
    pts = [p for p in pts if not (p[0] < 150 and p[1] < 150)]          # not the legend
    return [round(float(vb(x)), 2) for x, _ in pts], r


def main(pdf_path, out_dir):
    import pdfplumber
    with pdfplumber.open(pdf_path) as pdf:
        rows, rx, ry = fig31(pdf)
        vbs, rv = fig33(pdf)
    if len(vbs) != 13 or len(rows) != 15:
        raise SystemExit(f"unexpected point counts: {len(rows)} in Fig. 3.1, {len(vbs)} in Fig. 3.3")
    head = [f"# {SOURCE}. Licence: CC BY-SA 3.0 DE (attribution, share alike).",
            "# Figs. 3.1 and 3.3: short-pulse cathode-voltage sweep of W7-X series gyrotron SN6",
            "# (TE28,8, factory acceptance test). Cavity field 5.604 T, from Fig. 3.3's cyclotron-",
            "# frequency axis (constant to 0.02 percent). alpha and v_beam (beam voltage in the",
            "# cavity, after depression) are ESRAY values; power is the calorimeter's; the corridor",
            "# is the thesis's estimate of the power leaving the cavity (Eqs. 3.8-3.9). v_beam is",
            "# empty for the first point (not in Fig. 3.3); f is empty for the last (the mode had",
            "# switched to about 137.5 GHz, probably TE27,8). Marker centres; axis fit residuals",
            f"# {rx:.0e} kV, {rv:.0e} kV, {ry[0]:.0e} A, {ry[1]:.0e}, {ry[2]:.0e} GHz, {ry[3]:.0e} kW.",
            "# tools/digitise_schlaich2015.py"]
    lines = ["v_cathode_kv,v_beam_kv,current_a,alpha,frequency_ghz,power_kw,cavity_power_min_kw,"
             "cavity_power_max_kw"]
    for k, (v, i, a, f, p, lo, hi) in enumerate(rows):
        vb = vbs[k - 1] if 1 <= k <= 13 else ""
        fs = "" if (f is None or k == 14) else f"{f:.4f}"
        lines.append(f"{v:.2f},{vb},{i:.2f},{a:.3f},{fs},{p:.1f},{lo:.1f},{hi:.1f}")
    out = Path(out_dir) / "schlaich2015_sn6_sweep.csv"
    out.write_text("\n".join(head + lines) + "\n")
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
