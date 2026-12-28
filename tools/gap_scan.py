"""Are there still holes or wrong states in MUGS-3's power curves away from the presets'
own settings? (research/NOTES_MUGS3.md, "Holes and false upper ends of the branch")

Each preset at 11 settings: its own; voltage, current and alpha one at a time (voltage
+-6 percent, current -40/+40, alpha +-10); and four mixed corners. At each, a first run finds the
curve's lower end, then 13 fields 0.1 to 2.5 percent above it are entered one by one, as a
user would. The depression stays the preset's, as on the site.

Each finished setting appends its 13 lines to the CSV, so a stopped scan resumes.

    python tools/gap_scan.py run --out gap_scan.csv --jobs 6      # 110 settings, 1540 runs
    python tools/gap_scan.py summary gap_scan.csv

One run takes 5 to 40 s on one core; all of it took under 5 h at 6 jobs on the EliteDesk.
"""

import argparse
import csv
import json
import os
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")       # one core a job; before numpy

import numpy as np  # noqa: E402

SETTINGS = ((1, 1, 1), (0.94, 1, 1), (1.06, 1, 1), (1, 0.6, 1), (1, 1.4, 1), (1, 1, 0.9),
            (1, 1, 1.1), (0.94, 0.6, 0.9), (0.94, 1.4, 1.1), (1.06, 0.6, 1.1), (1.06, 1.4, 0.9))
ABOVE = np.arange(0.001, 0.0265, 0.002)     # fields, as a share above the curve's lower end
STAGES = ("cavity", "interaction", "selfconsistent")
FIELDNAMES = ["tube", "voltage_x", "current_x", "alpha_x", "b_cavity_t", "converged", "eta_el",
              "power_w", "energy_error", "unbalanced_error", "curve_b_t", "curve_eta", "error",
              "chain", "seconds"]
WRONG = 0.03    # a state this far (in efficiency) from the curve through its neighbours


def one(p):
    from mugs import chain
    t = time.time()
    try:
        r = chain.run_chain(p, stages=STAGES)
        s, a, err = r.scalars, r.arrays, "; ".join(f"{k}: {v}" for k, v in r.errors.items())
    except Exception as e:      # noqa: BLE001 - recorded, the scan goes on
        s, a, err = {}, {}, repr(e)
    return s, a, err[:200], time.time() - t


def setting(job):
    """The rows of one preset at one setting: [first run's row] alone if it has no curve."""
    from mugs import beam, catalogue, chain
    tube, v, i, al = job
    p0 = catalogue.preset(tube).params
    p = replace(p0, voltage_v=p0.voltage_v * v, current_a=p0.current_a * i, alpha=p0.alpha * al)
    # the resonance moves with the beam's energy
    g = [float(beam.gamma_from_kinetic(q.voltage_v - q.depression_v)) for q in (p0, p)]
    p = replace(p, b_cavity_t=p0.b_cavity_t * g[1] / g[0])

    def row(b, got):
        s, a, err, sec = got
        return dict(tube=tube, voltage_x=v, current_x=i, alpha_x=al, b_cavity_t=f"{b:.6f}",
                    converged=int(s.get("sc_converged", 0)), eta_el=f"{s.get('sc_eta_el', 0):.6f}",
                    power_w=f"{s.get('sc_power_rf_w', 0):.1f}",
                    energy_error=s.get("sc_energy_error", ""),
                    unbalanced_error=s.get("sc_unbalanced_error", ""),
                    curve_b_t=json.dumps([round(float(x), 5) for x in a.get("sc_b", [])]),
                    curve_eta=json.dumps([round(float(x), 5) for x in a.get("sc_eta_el", [])]),
                    error=err, chain=chain.__version__, seconds=f"{sec:.1f}")

    first = one(p)
    low = first[0].get("sc_branch_b_min")
    if low is None:
        return [row(p.b_cavity_t, first)]
    return [row(b, one(replace(p, b_cavity_t=b))) for b in low * (1 + ABOVE)]


def key(r):
    return r["tube"], float(r["voltage_x"]), float(r["current_x"]), float(r["alpha_x"])


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run(out, jobs, tubes=None, settings=None):
    from mugs import catalogue
    ids = [t if isinstance(t, str) else t.id for t in catalogue.complete_presets()]
    todo = [(t, *map(float, s)) for s in (settings or SETTINGS) for t in ids if not tubes or t in tubes]
    path = Path(out)
    done = {key(r) for r in read(path)} if path.exists() else set()
    todo = [j for j in todo if j not in done]
    print(f"{len(done)} settings done, {len(todo)} to run", flush=True)
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f, ProcessPoolExecutor(jobs) as ex:
        w = csv.DictWriter(f, FIELDNAMES)
        if new:
            w.writeheader()
        got = {ex.submit(setting, j): j for j in todo}
        for n, fut in enumerate(as_completed(got), 1):
            w.writerows(fut.result())
            f.flush()
            print(f"{n}/{len(todo)} {got[fut]}", flush=True)


def faults(rows):
    """{fault: [(field, text)]} of one setting's rows."""
    rows = sorted(rows, key=lambda r: float(r["b_cavity_t"]))
    out = defaultdict(list)
    ok = [r for r in rows if r["converged"] == "1"]
    if not any(json.loads(r["curve_b_t"]) for r in rows):
        out["no curve"].append((float(rows[0]["b_cavity_t"]), rows[0]["error"]))
        return out
    b = np.array([float(r["b_cavity_t"]) for r in ok])
    eta = np.array([float(r["eta_el"]) for r in ok])
    for r in rows:
        x = float(r["b_cavity_t"])
        if r["error"]:
            out["error"].append((x, r["error"]))
        if r["converged"] != "1" and b.size and x < b.max():
            out["hole"].append((x, "unbalanced" if r["unbalanced_error"] else ""))
    for k in range(1, len(ok) - 1):
        mid = np.interp(b[k], b[[k - 1, k + 1]], eta[[k - 1, k + 1]])
        if abs(eta[k] - mid) > WRONG:
            out["off the curve"].append((b[k], f"{eta[k]:.3f}, neighbours {mid:.3f}"))
    lows = [json.loads(r["curve_b_t"])[0] for r in rows if json.loads(r["curve_b_t"])]
    if max(lows) - min(lows) > 0.002 * min(lows):
        out["lower end moves"].append((min(lows), f"to {max(lows):.4f} T with the entered field"))
    for r in rows:
        e = json.loads(r["curve_eta"])
        if not e:
            continue
        weak = [k for k in range(int(np.argmax(e)) + 1, len(e)) if e[k - 1] < 0.1 and e[k] > e[k - 1] + 0.003]
        if weak:
            out["rises at the weak end"].append((float(r["b_cavity_t"]), f"{e[weak[0]]:.3f}"))
            break
    return out


def summary(path):
    by = defaultdict(list)
    for r in read(path):
        by[key(r)].append(r)
    total = defaultdict(int)
    print(f"{len(by)} settings, {sum(map(len, by.values()))} fields, "
          f"chain {sorted({r['chain'] for rs in by.values() for r in rs})}")
    for k in sorted(by):
        for name, xs in faults(by[k]).items():
            total[name] += len(xs)
            print(f"{k[0]:22s} V x{k[1]:g} I x{k[2]:g} alpha x{k[3]:g}  {name}: "
                  + "; ".join(f"{x:.4f} T {t}".strip() for x, t in xs))
    print("total:", dict(total) or "no faults")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--jobs", type=int, default=6)
    r.add_argument("--tubes", nargs="*")
    r.add_argument("--first", type=int, help="only the first N settings")
    s = sub.add_parser("summary")
    s.add_argument("csv")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.out, a.jobs, a.tubes, SETTINGS[:a.first] if a.first else None)
    else:
        summary(a.csv)


if __name__ == "__main__":
    main()
