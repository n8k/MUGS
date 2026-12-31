"""The MIT 170 GHz triode gun by electron trajectories (mugs.gunoptics, level G3) against EGUN and
measurement [@kimura1997phd]. research/NOTES_GUN_G3.md.

    python tools/gun_trajectories.py [--jobs 2] [--csv out.csv]        (about 8 minutes)

The gun field is varied as in the thesis, by moving the gun along the magnet. Nothing is fitted to alpha.
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GUN = ROOT / "geometries" / "mig" / "mit-170-te28-8.toml"
CURVES = ROOT / "data" / "reference" / "kimura1997_gun_curves.csv"
B_CAVITY = {"4.12": 6.635, "4.13": 6.64}          # T; the others: the design field


def curves():
    with open(CURVES, encoding="utf-8") as f:
        return [{k: v if k in ("figure", "source") else float(v) if v else None for k, v in r.items()}
                for r in csv.DictReader(x for x in f if x[0] != "#")]


def moved(magnet, dz, scale=1.0):
    from mugs.magnet import Magnet

    return Magnet([replace(c, z_center=c.z_center + dz, ampere_turns=c.ampere_turns * scale) for c in magnet.coils])


def alpha(cathode_kv, mod_anode_kv, current_a, b_gun_t=None, b_cavity_t=None, **kw):
    """(alpha, rms spread of p_perp, depression [V]) in the cavity."""
    from scipy.optimize import brentq

    from mugs.beam import space_charge_depression
    from mugs.gunoptics import Gun

    g = Gun.load(GUN)
    b0 = float(g.magnet.on_axis(np.array(g.z_cavity)))
    scale = (b_cavity_t or b0) / b0
    z, r = np.mean(g.emitter, axis=0)

    def b_at(dz):
        return float(np.hypot(*moved(g.magnet, dz, scale).field(np.array(r), np.array(z))))

    dz = brentq(lambda d: b_at(d) - b_gun_t, -0.03, 0.03, xtol=1e-6) if b_gun_t else 0.0
    v = 1e3 * cathode_kv
    beam, _ = g.solve({"cathode": -v, "mod_anode": -v + 1e3 * mod_anode_kv, "anode": 0.0}, current_a,
                      magnet=moved(g.magnet, dz, scale), **kw)
    a, wall = g.operating["alpha"], 1e-3 * g.operating["wall_radius"]
    for _ in range(15):            # the depression depends on alpha; kept below 3.5 while iterating
        dep = float(space_charge_depression(v, current_a, min(a, 3.5), 8.4e-3, wall)) if current_a else 0.0
        a, spread, _ = beam.cavity(v - dep, b0 * scale, g.z_stop - 0.04)
    return a, spread, dep


def _job(row):
    return alpha(row["cathode_kv"], row["mod_anode_kv"], row["current_a"], row["b_gun_t"], B_CAVITY.get(row["figure"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--csv")
    a = ap.parse_args(argv)
    rows = curves()
    with ProcessPoolExecutor(a.jobs) as ex:
        got = list(ex.map(_job, rows))
    groups = {}
    for row, (al, sp, dep) in zip(rows, got):
        row.update(alpha_mugs=round(al, 4), spread_mugs=round(sp, 4), depression_v=round(dep))
        key = (row["figure"], row["source"], round(row["mod_anode_kv"] / row["cathode_kv"], 3) if row["figure"] == "4.11" else "")
        groups.setdefault(key, []).append(row)
    for key, rs in groups.items():
        d = np.array([r["alpha_mugs"] - r["alpha"] for r in rs])
        e = np.array([r["error"] for r in rs])
        print(f"\nFig. {key[0]} {key[1]} {key[2]}: mean {d.mean():+.2f}, rms {np.sqrt((d**2).mean()):.2f}, "
              f"within the error bar {(abs(d) <= e).sum()} of {len(d)}, within twice {(abs(d) <= 2 * e).sum()}")
        for r in rs:
            print(f"  {r['cathode_kv']:5.1f} kV {r['mod_anode_kv']:6.2f} kV {r['b_gun_t'] or 0.189:.4f} T: "
                  f"{r['alpha']:.2f}  MUGS {r['alpha_mugs']:.2f}")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
