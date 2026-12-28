"""MIT 110 GHz start-current minima against MAGY's (anderson2005phd Fig. 4-5, read from
a 300 dpi render; its curves have a point every 10 mT, so about ±5 mT and ±0.5 A): 96 kV, alpha 1.435, beam radius 10.5 mm, cold beam, the
V-2003 cavity. Fixed cold field (MUGS-2) and self-consistent (``linear``), with and
without a 5 kV depression. See research/NOTES_ANDERSON_2005.md.

    python tools/magy_start_currents.py        (about 1 minute)
"""

from dataclasses import replace

import numpy as np

MAGY = {21: (4.410, 6.4), 22: (4.529, 5.9), 23: (4.651, 6.1)}      # TE_m,6: T, A
B = np.arange(4.30, 4.80, 0.002)


def minima(y, i_max=15.0):
    """[(field, current)] of the local minima below ``i_max``, by a parabola."""
    y = np.where(np.isfinite(y) & (y > 0), y, 1e9)
    out = []
    for i in range(1, len(y) - 1):
        if y[i] <= y[i - 1] and y[i] < y[i + 1] and y[i] < i_max and max(y[i - 1], y[i + 1]) < 1e3:
            c = np.polyfit(B[i - 1:i + 2] - B[i], y[i - 1:i + 2], 2)
            out.append((B[i] - c[1] / 2 / c[0], c[2] - c[1] ** 2 / 4 / c[0]))
    return out


def main():
    from mugs import catalogue, chain, linear
    from mugs import interaction as it

    base = replace(catalogue.preset("mit-110-te22-6").params, voltage_v=96e3, alpha=1.435,
                   beam_radius_m=10.5e-3, velocity_spread=0.0, b_cavity_t=4.45)
    for dep in (0.0, 5000.0):
        ctx = chain.run_chain(replace(base, depression_v=dep), stages=("cavity",)).context
        found = {"fixed field": [], "self-consistent, 1st": [], "self-consistent, 2nd": []}
        for m in MAGY:
            md = ctx["mode"] if m == 22 else chain.cavity_mode(ctx["profile"], ctx["mode"], m, 6)
            cp = it.couple(ctx["beam"], md)
            sc = minima(linear.start_current_amps(cp, md, B))
            for key, x in zip(found, (minima(it.start_current_amps(cp, B))[0], sc[0], sc[1])):
                found[key].append(x)
        for key, xs in found.items():
            d = [(b - MAGY[m][0]) * 1e3 for (b, _), m in zip(xs, MAGY)]
            print(f"depression {dep / 1e3:.0f} kV, {key:21s}" + "  ".join(
                f"TE{m},6 {b:.4f} T {i:4.1f} A ({x:+.0f} mT)" for m, (b, i), x in zip(MAGY, xs, d))
                + f"   mean {np.mean(d):+.0f} mT")


if __name__ == "__main__":
    main()
