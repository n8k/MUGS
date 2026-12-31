"""Adiabatic gun theory (mugs.gun, level G1) against published guns. research/NOTES_GUN_G1.md.

    python tools/gun_checks.py
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schlaich2015_startup_run as sn6  # noqa: E402

from mugs import gun  # noqa: E402
from mugs.beam import space_charge_depression, split_momentum  # noqa: E402

G = gun.MagnetronInjectionGeometry
DATA = Path(__file__).resolve().parents[1] / "data" / "reference"
# name, geometry, V, gap V, B_cavity, compression, alpha, I, beam radius, wall radius, published field [V/m]
GUNS = [
    ("EU 170 GHz 1995, 79 kV", G(0.049, 22, 0.0194, 3.6e-3), 79e3, 79e3, 6.67, 32.5, 1.5, 36.0, 8.4e-3, 16.89e-3, 5.1e6),
    ("the same, 85 kV", G(0.049, 22, 0.0194, 3.6e-3), 85e3, 85e3, 6.67, 32.5, 1.8, 36.0, 8.4e-3, 16.89e-3, 5.4e6),
    ("MIT 110 GHz", G(0.048, 36, 0.015, 3.6e-3), 96e3, 96e3, 4.3, 22.13, 1.4, 40.0, 10.24e-3, 19.8e-3, None),
    ("CAEP 140 GHz (triode)", G(0.0145, 25, None, 1e-3, "triode"), 48.2e3, None, 5.3, 32.0, 1.3, 3.4, 2.56e-3, 5.64e-3, 3.54e6),
    ("MIT 170 GHz (triode)", G(0.0495, 35, 0.005, 3.5e-3, "triode"), 83e3, 19e3, 6.70, 35.0, 1.6, 38.0, 8.4e-3, 16.89e-3, None),
]


def compare():
    """One dict per gun: radius ratio, field needed, the published and the gap formula's field, alpha from each."""
    out = []
    for name, g, v, vg, b, comp, al, i, rb, rw, e_pub in GUNS:
        bg = b / comp
        dep = float(space_charge_depression(v, i, al, rb, rw))
        need = gun.needed_field(g, al, v, bg, b, depression_v=dep)
        kw = dict(current_a=i, wall_radius_m=rw)
        gap = gun.cavity_beam(g, v, bg, b, gap_voltage_v=vg, **kw) if vg else None
        pub = gun.cavity_beam(g, v, bg, b, field_v_per_m=e_pub, **kw) if e_pub else None
        r = (gap or pub).beam_radius_m
        out.append(dict(name=name, alpha=al, radius=r / rb - 1, need=need, e_pub=e_pub,
                        e_gap=gap.cathode_field_v_per_m if gap else None, alpha_gap=gap.alpha if gap else None,
                        alpha_pub=pub.alpha if pub else None))
    return out


def exponents():
    """k in p⊥ ∝ V^k (gap voltage); adiabatic theory says 1."""
    def pp(v, i, al, rb, rw):
        return split_momentum(v - float(space_charge_depression(v, i, al, rb, rw)), al)[0]

    eu = [pp(v, 36.0, a, 8.4e-3, 16.89e-3) for v, a in ((79e3, 1.5), (85e3, 1.8))]
    with open(DATA / "kimura1997_gun_alpha.csv", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(x for x in f if x[0] != "#") if r["figure"] == "4.12"]
    va = np.log([float(r["mod_anode_kv"]) for r in rows])

    def k(col):
        return float(np.polyfit(va, np.log([pp(83.5e3, 44.0, float(r[col]), 8.4e-3, 16.89e-3) for r in rows]), 1)[0])

    return {"EU 170 GHz 1995 (DAPHNE)": float(np.log(eu[1] / eu[0]) / np.log(85 / 79)),
            "W7-X SN6 (ESRAY)": sn6.fits()[2],
            "MIT 170 GHz (measured)": k("alpha_measured"), "MIT 170 GHz (EGUN)": k("alpha_egun")}


def sn6_sweep():
    """(kV, ESRAY's alpha, G1's) along the SN6 sweep, G1 pinned at the 82.3 kV point."""
    rows = [r for r in sn6.sweep() if r["v_beam_kv"]]
    ref = min(rows, key=lambda r: abs(float(r["v_cathode_kv"]) - sn6.V_CATH_KV))
    p0 = split_momentum(1e3 * float(ref["v_beam_kv"]), float(ref["alpha"]))[0]
    out = []
    for r in rows:
        p = p0 * float(r["v_cathode_kv"]) / float(ref["v_cathode_kv"])
        tot = np.hypot(*split_momentum(1e3 * float(r["v_beam_kv"]), 1.0))
        out.append((float(r["v_cathode_kv"]), float(r["alpha"]), float(p / np.sqrt(tot**2 - p**2))))
    return out


def main():
    f = lambda x, s=1e-6, d=2: "  -  " if x is None else f"{x * s:.{d}f}"  # noqa: E731
    print("gun                      alpha  radius   needed  published  gap [kV/mm]   alpha from: published, gap")
    for r in compare():
        print(f"{r['name']:24s} {r['alpha']:.2f}  {r['radius']:+.1%}   {f(r['need'])}    {f(r['e_pub'])}      {f(r['e_gap'])}"
              f"                 {f(r['alpha_pub'], 1)}     {f(r['alpha_gap'], 1)}")
    for n, k in exponents().items():
        print(f"p_perp ~ V^k: {n:26s} k = {k:.2f}")
    for v, a, g in sn6_sweep():
        print(f"SN6 {v:.1f} kV: ESRAY {a:.3f}, G1 {g:.3f} ({g / a - 1:+.1%})")


if __name__ == "__main__":
    main()
