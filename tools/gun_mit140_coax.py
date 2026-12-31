"""The inverted gun of the MIT 140 GHz coaxial tube by electron trajectories (mugs.gunoptics, level G3) against
the thesis's EGUN curves [@advani1999phd]. research/NOTES_ADVANI_1999.md.

    python tools/gun_mit140_coax.py [--jobs 2] [--csv out.csv]        (about 5 minutes)

The gun coils' settings are not published. A coil centred on the emitter is set once, for alpha 1.53 at 95 kV
and 76 A, where Figs. 4.20 and 4.21 meet; everything else is then compared.
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GUN = ROOT / "geometries" / "mig" / "mit-140-coax.toml"
CURVES = ROOT / "data" / "reference" / "advani1999_gun_curves.csv"


def curves():
    with open(CURVES, encoding="utf-8") as f:
        return [dict(figure=r["figure"], source=r["source"], x=float(r["x"]), alpha=float(r["alpha"]))
                for r in csv.DictReader(x for x in f if x[0] != "#")]


def magnet_for(gun, b_cathode_t):
    from mugs.magnet import Coil, Magnet

    z, r = np.mean(gun.emitter, axis=0)

    def at_emitter(m):
        return float(np.hypot(*m.field(np.array(r), np.array(z))))

    if not b_cathode_t:
        return gun.magnet, at_emitter(gun.magnet)
    unit = Coil("gun coil", 0.13, 0.16, z, 0.04, 1e4, 3, 16)
    extra = b_cathode_t - at_emitter(gun.magnet)
    for _ in range(3):
        m = Magnet([*gun.magnet.coils, replace(unit, ampere_turns=1e4 * extra / at_emitter(Magnet([unit])))])
        extra += b_cathode_t - at_emitter(m)
    return m, at_emitter(m)


def point(kv=95.0, amps=76.0, b_cathode_t=None, dz_mm=0.0, **kw):
    """``dz_mm``: the inner anode and its rod moved along the axis."""
    from mugs.beam import space_charge_depression
    from mugs.gunoptics import Gun

    g = Gun.load(GUN)
    if dz_mm:
        g.electrodes["inner_anode"] = tuple((z + 1e-3 * dz_mm, r) for z, r in g.electrodes["inner_anode"])
    m, bc = magnet_for(g, b_cathode_t)
    beam, _ = g.solve({"cathode": -1e3 * kv, "inner_anode": 0.0, "outer_anode": 0.0}, amps, magnet=m, **kw)
    a, op, b0 = g.operating["alpha"], g.operating, float(m.on_axis(np.array(g.z_cavity)))
    rb, rw, ri = (1e-3 * op[k] for k in ("beam_radius", "wall_radius", "inner_radius"))
    for _ in range(40):
        dep = float(space_charge_depression(1e3 * kv, amps, min(a, 3.5), rb, rw, inner_radius_m=ri)) if amps else 0.0
        a, spread, _ = beam.cavity(1e3 * kv - dep, b0, g.z_stop - 0.04)
    return dict(b_cathode_t=round(bc, 5), alpha_mugs=round(a, 4), spread_mugs=round(spread, 4), depression_v=round(dep),
                p_perp=round(float(np.sqrt(np.nanmean(beam.invariant(g.z_stop - 0.04)) * b0)), 4), lost=int(beam.hit.sum()))


def _job(kw):
    return point(**kw)


def main(argv=None):
    from scipy.interpolate import PchipInterpolator
    from scipy.optimize import brentq

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--csv")
    a = ap.parse_args(argv)
    rows = []

    def add(name, xs, published, kws, ex):
        for x, p, r in zip(xs, published, ex.map(_job, kws)):
            rows.append(dict(case=name, x=x, published=p, **r))
            print("  ".join(f"{k} {v}" for k, v in rows[-1].items()), flush=True)
        return rows[-len(xs):]

    c = curves()
    with ProcessPoolExecutor(a.jobs) as ex:
        add("field as drawn", [""], [""], [{}], ex)
        grid = [0.139, 0.141, 0.143, 0.146, 0.150, 0.155, 0.160, 0.165]
        got = add("cathode field [T]", grid, [""] * len(grid), [dict(b_cathode_t=b) for b in grid], ex)
        pp = PchipInterpolator(grid, [np.arctan(r["alpha_mugs"]) for r in got])
        bc = brentq(lambda b: float(pp(b)) - np.arctan(1.532), grid[0], grid[-1])
        for fig, name, key in (("4.20", "voltage [kV]", "kv"), ("4.21", "current [A]", "amps"), ("4.22", "inner anode [mm]", "dz_mm")):
            s = [r for r in c if r["figure"] == fig]
            # Fig. 4.22 states no current; its alpha at 0 mm is that of Fig. 4.21 near 93 A
            kws = [dict(b_cathode_t=bc, **{key: r["x"]}, **({"amps": 93.0} if fig == "4.22" else {})) for r in s]
            add(name, [r["x"] for r in s], [r["alpha"] for r in s], kws, ex)
        checks = [dict(n_rays=24), dict(steps_per_turn=160), dict(grid_m=0.35e-3), dict(grid_m=0.2e-3)]
        add("check", ["24 rays", "160 steps", "0.35 mm", "0.2 mm"], [1.532] * 4, [dict(b_cathode_t=bc, **k) for k in checks], ex)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
