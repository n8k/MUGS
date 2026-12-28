"""MUGS-3 against MAGY's TE22,6 power over the beam voltage at 4.4 T, 40 A
(anderson2005phd Fig. 4-19, data/reference/anderson2005_fig4-19_voltage.csv), and the
low-field end of TE21,6, TE22,6 and TE23,6 at 96 kV against the measured power scans
(Fig. 4-16). Cold beam, slow electrons, the V-2003 cavity and its 5.3 kV depression;
p_perp goes as the voltage with alpha 1.4 at 96 kV (the thesis does not give MAGY's
alpha during the scan). research/NOTES_ANDERSON_2005.md, "Read from the thesis".

    python tools/magy_voltage_scan.py [--workers 2]        (about 2 minutes)
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data/reference/anderson2005_fig4-19_voltage.csv"
STAGES = ("magnet", "beam", "modes", "cavity", "interaction", "selfconsistent")
# Fig. 4-16: lowest field with power [T]
MEASURED_END = {21: 4.2305, 22: 4.3633, 23: 4.4770}


def _run(**kw):
    from mugs import catalogue, chain

    p = replace(catalogue.preset("mit-110-te22-6").params, velocity_spread=0.0, alpha=1.4)
    return chain.run_chain(replace(p, **kw), stages=STAGES).scalars


def at_voltage(kv):
    from mugs import beam, catalogue

    dep = catalogue.preset("mit-110-te22-6").params.depression_v
    pp = beam.split_momentum(96e3 - dep, 1.4)[0] * kv / 96.0
    alpha = float(pp / (beam.momentum_from_kinetic(kv * 1e3 - dep) ** 2 - pp**2) ** 0.5)
    s = _run(b_cavity_t=4.4, voltage_v=kv * 1e3, alpha=alpha)
    on = s["sc_branch_b_min"] <= 4.4
    return alpha, s["sc_power_rf_w"] / 1e3 if on else 0.0


def low_end(m):
    return _run(mode_m=m, b_cavity_t={21: 4.33, 22: 4.45, 23: 4.57}[m])["sc_branch_b_min"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    rows = csv.DictReader(ln for ln in DATA.read_text().splitlines() if not ln.startswith("#"))
    magy = [(float(r["voltage_kv"]), float(r["power_kw"])) for r in rows if r["source"] == "MAGY"]
    with ProcessPoolExecutor(a.workers) as ex:
        for (kv, p), (alpha, w) in zip(magy, ex.map(at_voltage, [v for v, _ in magy])):
            print(f"{kv:5.1f} kV, alpha {alpha:.2f}: MAGY {p:5.0f} kW, MUGS {w:5.0f} kW")
        for (m, b), x in zip(MEASURED_END.items(), ex.map(low_end, MEASURED_END)):
            print(f"TE{m},6 low-field end: measured {b:.4f} T, MUGS {x:.4f} T ({(x - b) * 1e3:+.0f} mT)")


if __name__ == "__main__":
    main()
