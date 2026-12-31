"""Table of the MIT 170 GHz triode gun: p_perp in the cavity against cathode voltage, modulation-anode
ratio and current, by electron trajectories (mugs.gunoptics, level G3), and a test of whether it
carries alpha from one known point better than leaving alpha alone. It does not, against the
measurement: research/NOTES_GUN_G3.md.

    python tools/gun_table.py --compare        (seconds, from the stored table)
    python tools/gun_table.py [--jobs 2]       (about 20 minutes; points already in the file are kept)
"""

import argparse
import csv
import itertools
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GUN = ROOT / "geometries" / "mig" / "mit-170-te28-8.toml"
OUT = ROOT / "research" / "figures" / "gun_g3_mit170_table_2026-12-31.csv"
CURVES = ROOT / "data" / "reference" / "kimura1997_gun_curves.csv"
BEAM_RADIUS_M, WALL_RADIUS_M = 8.4e-3, 16.89e-3     # for the depression
AXES = dict(voltage_kv=[60 + 2.5 * k for k in range(17)], mod_ratio=[0.21, 0.225, 0.24, 0.255, 0.27],
            current_a=[20.0, 35.0, 50.0])
NUMERICS = dict(n_rays=12, grid_m=0.35e-3)       # alpha within 0.5 percent of the finer settings
HEAD = """# MIT 170 GHz triode gun (geometries/mig/mit-170-te28-8.toml) by electron trajectories: tools/gun_table.py, research/NOTES_GUN_G3.md.
# mod_ratio: cathode to modulation anode over cathode voltage. p_perp: rms, in the cavity at the design field, in units of m c.
# spread: rms of p_perp over the rays. Gun and cavity field are the design's (0.189 T at the emitter).
"""


def p_perp(voltage_kv, mod_ratio, current_a, **kw):
    """(rms p_perp/mc in the cavity, relative rms spread)."""
    from mugs.gunoptics import Gun

    g = Gun.load(GUN)
    v = 1e3 * voltage_kv
    beam, _ = g.solve({"cathode": -v, "mod_anode": -v * (1 - mod_ratio), "anode": 0.0}, current_a, **{**NUMERICS, **kw})
    w = beam.invariant(g.z_stop - 0.04) * float(g.magnet.on_axis(np.array(g.z_cavity)))
    p = np.sqrt(w[np.isfinite(w)])
    return float(np.sqrt(np.mean(p**2))), float(np.std(p) / np.mean(p))


def read(path):
    if not Path(path).exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return {(float(r["voltage_kv"]), float(r["mod_ratio"]), float(r["current_a"])): (float(r["p_perp"]), float(r["spread"]))
                for r in csv.DictReader(x for x in f if x[0] != "#")}


def write(path, table):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write(HEAD + "voltage_kv,mod_ratio,current_a,p_perp,spread\n")
        f.writelines(f"{v:g},{m:g},{i:g},{p:.5f},{s:.4f}\n" for (v, m, i), (p, s) in sorted(table.items()))


def interpolator(table):
    """p_perp/mc(voltage, ratio, current): cubic in the first two, a parabola through the three currents."""
    from scipy.interpolate import RegularGridInterpolator

    ax = [sorted({k[i] for k in table}) for i in range(3)]
    planes = [RegularGridInterpolator(ax[:2], np.array([[table[(v, m, i)][0] for m in ax[1]] for v in ax[0]]), method="cubic")
              for i in ax[2]]

    def f(v, m, i):
        y = [float(p((v, m))) for p in planes]
        return sum(y[k] * np.prod([(i - ax[2][j]) / (ax[2][k] - ax[2][j]) for j in range(3) if j != k]) for k in range(3))
    return f


def _depression(v_kv, amps, alpha):
    from mugs.beam import space_charge_depression

    return float(space_charge_depression(1e3 * v_kv, amps, min(alpha, 3.5), BEAM_RADIUS_M, WALL_RADIUS_M))


def alpha_of(p, v_kv, amps, cap=4.0):
    """Alpha for p_perp/mc = ``p``; ``cap`` where the beam is nearly or fully reflected."""
    from mugs.beam import momentum_from_kinetic
    from mugs.constants import M_E, C

    a = 1.3
    for _ in range(60):
        q = (momentum_from_kinetic(1e3 * v_kv - _depression(v_kv, amps, a)) / (M_E * C)) ** 2 - p**2
        a = min(p / np.sqrt(q), 9.0) if q > 0 else 9.0
    return min(a, cap)


def p_of(alpha, v_kv, amps):
    from mugs.beam import momentum_from_kinetic
    from mugs.constants import M_E, C

    return momentum_from_kinetic(1e3 * v_kv - _depression(v_kv, amps, alpha)) / (M_E * C) * alpha / np.hypot(1, alpha)


def compare(table, v_min=72.0, v_max=97.5):
    """{scan: (points, {method: rms error in alpha})}, over every choice of the known point."""
    f = interpolator(table)
    scans = {}
    with open(CURVES, encoding="utf-8") as fh:
        for r in csv.DictReader(x for x in fh if x[0] != "#"):
            v, m = float(r["cathode_kv"]), float(r["mod_anode_kv"]) / float(r["cathode_kv"])
            if r["figure"] in ("3.13", "4.13") or not v_min <= v <= v_max or m > AXES["mod_ratio"][-1]:
                continue        # the gun field is not an axis of the table
            key = f"{r['figure']} {r['source']}" + (f", ratio {m:.3f}" if r["figure"] == "4.11" else "")
            scans.setdefault(key, []).append((v, m, float(r["current_a"]), float(r["alpha"])))
    out = {}
    for key, s in scans.items():
        err = {"alpha held constant": [], "table": []}
        for known in s:
            c = p_of(known[3], known[0], known[2]) / f(*known[:3])
            for q in s:
                if q is not known:
                    err["alpha held constant"].append(known[3] - q[3])
                    err["table"].append(alpha_of(c * f(*q[:3]), q[0], q[2]) - q[3])
        out[key] = len(s), {k: float(np.sqrt(np.mean(np.square(e)))) for k, e in err.items()}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args(argv)
    table = read(a.out)
    if a.compare:
        for key, (n, rms) in compare(table).items():
            print(f"{key} ({n} points): " + ", ".join(f"{k} {v:.2f}" for k, v in rms.items()))
        return
    todo = [k for k in itertools.product(*AXES.values()) if k not in table]
    with ProcessPoolExecutor(a.jobs) as ex:
        jobs = {ex.submit(p_perp, *k): k for k in todo}
        for n, job in enumerate(as_completed(jobs), 1):
            table[jobs[job]] = job.result()
            if n % 10 == 0 or n == len(todo):
                write(a.out, table)
                print(f"{n} of {len(todo)}", flush=True)


if __name__ == "__main__":
    main()
