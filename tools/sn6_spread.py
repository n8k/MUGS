"""Steady W7-X SN6 (MUGS-3, centred beam) against alpha spread or a lower mean alpha.

    PYTHONPATH=src python tools/sn6_spread.py --kv 85.70 87.69 --spread 0 0.2 0.4
    PYTHONPATH=src python tools/sn6_spread.py --kv 87.69 --alpha-scale 1 0.9 0.8

Voltage, current and alpha are the measured sweep's (data/reference/schlaich2015_sn6_sweep.csv, ESRAY values),
5.604 T. Prints the power leaving the cavity and the frequency against the measured ones. Each value starts from
the one before, so give them in small steps (research/NOTES_MUGS4.md, 2027-01-02).
"""

import argparse
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


def setup(row, spread=0.0, alpha_scale=1.0, n_electrons=64):
    """``spread``: rms relative spread of alpha, Gaussian in alpha."""
    import sn6_mode_switch as sw

    from mugs import timedep as td

    alpha = float(row["alpha"]) * alpha_scale
    p = replace(sw.params(0.0), voltage_v=float(row["v_beam_kv"]) * 1e3, depression_v=0.0,
                current_a=float(row["current_a"]), alpha=alpha, velocity_spread=spread / (1 + alpha**2))
    return td.setup_for(p, n_electrons=n_electrons, spread_classes=25 if spread else None)[0]


def strongest(st, guesses, b_t=5.604):
    from mugs import selfconsistent as sc

    ok = [x for x in sc.solve_many(st, [b_t] * len(guesses), guesses) if x.converged and x.eta_el > 0.1]
    return max(ok, key=lambda x: x.power_rf_w) if ok else None


def main(argv=None):
    import schlaich2015_startup_run as sn6

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kv", nargs="+", default=["84.30", "85.70", "86.30", "87.69"], help="as in the CSV")
    ap.add_argument("--spread", type=float, nargs="+", default=[0.0, 0.1, 0.2, 0.3, 0.4])
    ap.add_argument("--alpha-scale", type=float, nargs="+", default=[1.0])
    a = ap.parse_args(argv)
    rows = {r["v_cathode_kv"]: r for r in sn6.sweep()}
    st = setup(rows["85.70"])
    f0 = st.omega_cold / (2 * np.pi)
    s = strongest(st, [(f0 + d, np.exp(e)) for d in (-3e7, 0.0) for e in np.linspace(-13, -10, 8)])
    first = (s.frequency_hz, s.eps)
    for kv in a.kv:
        r, g = rows[kv], first
        print(f"{kv} kV: measured {float(r['cavity_power_min_kw']):.0f}-{float(r['cavity_power_max_kw']):.0f} kW, "
              f"{float(r['frequency_ghz']):.3f} GHz")
        for scale in a.alpha_scale:
            for spread in a.spread:
                s = strongest(setup(r, spread, scale),
                              [(g[0] + d, g[1] * m) for d in (0.0, -3e6, 3e6) for m in (1.0, 0.93, 1.07)])
                if s is None:
                    print(f"   spread {spread:.2f}, alpha x{scale:.2f}: no steady state found")
                    continue
                g = (s.frequency_hz, s.eps)
                print(f"   spread {spread:.2f}, alpha x{scale:.2f}: {s.power_diffracted_w / 1e3:.0f} kW, "
                      f"{s.frequency_hz / 1e6 - float(r['frequency_ghz']) * 1e3:+.0f} MHz")


if __name__ == "__main__":
    main()
