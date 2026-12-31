"""The MIT 110 GHz diode gun by electron trajectories (mugs.gunoptics, level G3) against the published
simulations and the alpha probe [@marchewka2006ms; @anderson2005phd; @anderson2004psfc].
research/NOTES_MARCHEWKA_2006.md.

    python tools/gun_mit110.py [--jobs 2] [--csv out.csv]        (about 6 minutes)

The cavity field scales the magnet; a coil centred on the emitter makes up the stated cathode field.
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GUN = ROOT / "geometries" / "mig" / "mit-110-te22-6.toml"
VOLTAGE = ROOT / "data" / "reference" / "anderson2004_fig8_voltage.csv"


def magnet_for(gun, b_cavity_t, b_cathode_t=None):
    """The gun's magnet scaled to the cavity field, plus a gun coil for the field at the emitter's middle."""
    from mugs.magnet import Coil, Magnet

    z, r = np.mean(gun.emitter, axis=0)

    def at_emitter(m):
        return float(np.hypot(*m.field(np.array(r), np.array(z))))

    s = b_cavity_t / float(gun.magnet.on_axis(np.array(gun.z_cavity)))
    coils = [replace(c, ampere_turns=c.ampere_turns * s) for c in gun.magnet.coils]
    if b_cathode_t:
        unit = Coil("gun coil", 0.12, 0.15, z, 0.05, 1e4, 3, 16)
        extra = b_cathode_t - at_emitter(Magnet(coils))
        for _ in range(3):
            c = replace(unit, ampere_turns=1e4 * extra / at_emitter(Magnet([unit])))
            extra += b_cathode_t - at_emitter(Magnet([*coils, c]))
        coils.append(c)
    return Magnet(coils)


def point(kv=96.0, amps=40.0, b_cavity_t=4.3, b_cathode_t=None, **kw):
    from mugs.beam import space_charge_depression
    from mugs.gunoptics import Gun

    g = Gun.load(GUN)
    m = magnet_for(g, b_cavity_t, b_cathode_t)
    beam, _ = g.solve({"cathode": -1e3 * kv, "anode": 0.0}, amps, magnet=m, **kw)
    a, op = g.operating["alpha"], g.operating
    for _ in range(25):
        dep = float(space_charge_depression(1e3 * kv, amps, min(a, 3.5), 1e-3 * op["beam_radius"], 1e-3 * op["wall_radius"])) if amps else 0.0
        a, spread, _ = beam.cavity(1e3 * kv - dep, b_cavity_t, g.z_stop - 0.04)
    z, r = np.mean(g.emitter, axis=0)
    bc = float(np.hypot(*m.field(np.array(r), np.array(z))))
    return dict(b_cathode_t=round(bc, 5), alpha=round(a, 4), spread=round(spread, 5), depression_v=round(dep),
                p_perp=round(float(np.sqrt(np.nanmean(beam.invariant(g.z_stop - 0.04)) * b_cavity_t)), 4), reflected=int(beam.hit.sum()))


def _job(kw):
    return point(**kw)


def main(argv=None):
    from scipy.optimize import brentq

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--csv")
    a = ap.parse_args(argv)
    table = 4.3 / 22.13
    cases = [("design, field as drawn", 1.4, {}), ("design, compression 22.13", 1.4, dict(b_cathode_t=table)),
             ("best point, EGUN", 1.45, dict(b_cavity_t=4.3638, b_cathode_t=0.1852)),
             ("band middle at 4.46 T, EGUN", 1.197, dict(b_cavity_t=4.459, b_cathode_t=0.198)),
             ("no current", None, dict(b_cathode_t=table, amps=0.0)),
             ("24 rays", None, dict(b_cathode_t=table, n_rays=24)), ("160 steps a turn", None, dict(b_cathode_t=table, steps_per_turn=160)),
             ("0.35 mm grid", None, dict(b_cathode_t=table, grid_m=0.35e-3))]
    with open(VOLTAGE, encoding="utf-8") as f:
        scan = [r for r in csv.DictReader(x for x in f if x[0] != "#")]
    with ProcessPoolExecutor(a.jobs) as ex:
        rows = [dict(case=n, published=p, **{"kv": 96.0, "b_cavity_t": 4.3, **{k: v for k, v in kw.items() if k in ("kv", "b_cavity_t")}}, **r)
                for (n, p, kw), r in zip(cases, ex.map(_job, [c[2] for c in cases]))]
        # the voltage scan does not state its cathode field: pinned at 95.9 kV, p_perp goes nearly as B^-1.5
        pin = scan[[r["beam_energy_kev"] for r in scan].index("95.90")]
        grid = [0.190, 0.198, 0.206, 0.214]
        got = [r["alpha"] for r in ex.map(_job, [dict(kv=95.9, b_cavity_t=4.4, b_cathode_t=b) for b in grid])]
        bc = brentq(lambda b: np.interp(b, grid, [np.arctan(x) for x in got]) - np.arctan(float(pin["alpha_measured"])), grid[0], grid[-1])
        jobs = [dict(kv=float(r["beam_energy_kev"]), b_cavity_t=4.4, b_cathode_t=bc) for r in scan]
        rows += [dict(case="voltage scan, probe", published=float(s["alpha_measured"]), kv=j["kv"], b_cavity_t=4.4, **r)
                 for s, j, r in zip(scan, jobs, ex.map(_job, jobs))]
    for r in rows:
        print("  ".join(f"{k} {v}" for k, v in r.items()))
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
