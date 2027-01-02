"""Does an off-centre beam explain the modes MUGS-4 misses? (M9, plan of 2027-01-02)

    PYTHONPATH=src python tools/beam_shift.py bveri --jobs 6 --out results/shift_bveri.csv
    PYTHONPATH=src python tools/beam_shift.py sn6 --jobs 4 --out results/shift_sn6.csv

bveri: BVERI 140 GHz TE22,6 at 68 kV, 28 A [@bentianliu2018te22, p. 300], a start-up at each field and
shift. Measured: TE-19,7 at 5.40-5.45 T, TE22,6 at 5.45-5.55 T.
sn6: W7-X SN6 at 5.604 T, a slowly rising voltage [@schlaich2015timedependent, p. 64]. Measured: TE28,8 to
87.7 kV, another mode near 137.5 GHz from 88.3 kV.
One CSV line per run, written as it ends; runs already in the file are skipped. The rule, set before the
runs: a shift explains a tube only if 0.6 mm or less gives the measured modes without losing a point that
is right at 0.

--noise 1 2 gives each mode its own floor, log-uniform in 3-100 W, one set per seed. --traces DIR saves each
sn6 run's voltage sweep: power leaving the cavity and frequency of every mode.
"""

import argparse
import csv
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SHIFTS_MM = (0.0, 0.3, 0.6, 0.9)
FIELDS = (5.40, 5.43, 5.46, 5.48, 5.50, 5.54, 5.58)
BVERI_MODES = [(19, 7, "counter"), (21, 6, "co"), (23, 6, "co"), (20, 7, "counter")]
B_GUN_T = 0.297         # assumed (compression 18.5 of the first gun), held over the scan
COLUMNS = ("case", "field_t", "shift_mm", "floor_w", "mode", "power_kw", "detail", "n_angles",
           "energy_error", "seconds")


def bveri(job):
    from mugs import catalogue, modemap as mm

    _, b, shift, floor = job
    p = replace(catalogue.preset("bveri-140-te22-6").params, velocity_spread=0.0)
    start = mm.StartUp(v_start_v=42e3, rise_s=250e-9, hold_s=120e-9, floor_w=floor)
    anchor = mm.Anchor(5.5, B_GUN_T, p.alpha, p.beam_radius_m)
    o = mm.run_point(p, b, B_GUN_T, BVERI_MODES, start, anchor, spread_phases=None, n_electrons=64,
                     shift_m=shift * 1e-3)
    ms = o["series"]
    each = " ".join(f"{k}:{w / 1e3:.0f}" for k, w in zip(ms.labels, ms.power_w[-1]))
    return o["mode"], o["power_w"] / 1e3, each, ms.n_angles, o["energy_error"]


def noise_set(seed, n):
    """One floor per mode [W], log-uniform in 3-100."""
    import numpy as np

    return tuple(float(x) for x in np.round(10 ** np.random.default_rng(seed).uniform(np.log10(3), 2, n), 2))


def save_trace(path, ms, kv, step_kv=0.1):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_ns", "v_cathode_kv", *(f"{x} kW" for x in ms.labels), *(f"{x} GHz" for x in ms.labels)])
        last = None
        for i in range(len(kv)):
            if ms.t[i] >= 40e-9 and (last is None or kv[i] - last >= step_kv or i == len(kv) - 1):
                last = kv[i]
                w.writerow([f"{ms.t[i] * 1e9:.2f}", f"{kv[i]:.3f}",
                            *(f"{x / 1e3:.2f}" for x in ms.power_diffracted_w[i]),
                            *(f"{x / 1e9:.4f}" for x in ms.frequency_hz[i])])


def sn6(job, traces=None):
    import numpy as np

    import sn6_mode_switch as sw

    _, b, shift, floor = job
    v0, v1, rate = 82.0, 92.0, 10.0
    ms = sw.run(sw.params(0.0, b), [(27, 8, "co"), (27, 8, "counter"), (29, 8, "co"), (25, 9, "counter")],
                (0.0, 40.0, 40.0 + (v1 - v0) * 1e3 / rate), (v0, v0, v1), 0.3, floor_w=floor,
                shift_m=shift * 1e-3)
    lead = np.argmax(ms.power_w, axis=1)
    kv = ms.voltage_v / 1e3
    if traces:
        save_trace(Path(traces) / f"sn6_{b:g}T_{shift:g}mm_{'-'.join(f'{x:g}' for x in np.atleast_1d(floor))}W.csv", ms, kv)
    turns = [i for i in range(1, lead.size) if lead[i] != lead[i - 1] and ms.t[i] > 40e-9]
    steps = " ".join(f"{kv[i]:.1f}kV:{ms.labels[lead[i]]}@{ms.frequency_hz[i, lead[i]] / 1e9:.2f}" for i in turns[:8])
    k = lead[-1]
    return (ms.labels[k], ms.power_w[-1, k] / 1e3, steps or "no switch", ms.n_angles,
            float(np.nanmax(ms.energy_error[-20:])))


def work(job, traces=None):
    t = time.time()
    return job, bveri(job) if job[0] == "bveri" else sn6(job, traces), time.time() - t


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("case", choices=("bveri", "sn6"))
    ap.add_argument("--shifts", type=float, nargs="+", default=SHIFTS_MM, help="mm")
    ap.add_argument("--fields", type=float, nargs="+", help="T")
    ap.add_argument("--floor", type=float, nargs="+", default=[10.0],
                    help="noise floor [W]: one for all modes, or one per mode (design mode first)")
    ap.add_argument("--noise", type=int, nargs="+", help="seeds of noise sets, in place of --floor")
    ap.add_argument("--traces", type=Path, help="folder for the sweeps (sn6)")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    floors = [a.floor[0] if len(a.floor) == 1 else tuple(a.floor)]
    if a.noise:
        floors = [noise_set(k, 1 + len(BVERI_MODES)) for k in a.noise]       # both cases: five modes
    if a.traces:
        a.traces.mkdir(parents=True, exist_ok=True)
    fields = a.fields or (FIELDS if a.case == "bveri" else (5.604,))
    jobs = [(a.case, b, d, fl) for fl in floors for d in sorted(a.shifts, reverse=True) for b in fields]
    done = set()
    if a.out.exists():
        with open(a.out, encoding="utf-8") as f:
            done = {(r["case"], float(r["field_t"]), float(r["shift_mm"]), r["floor_w"]) for r in csv.DictReader(f)}
    jobs = [j for j in jobs if (j[0], j[1], j[2], str(j[3])) not in done]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    new = not a.out.exists()
    with open(a.out, "a", newline="", encoding="utf-8") as f, ProcessPoolExecutor(a.jobs) as pool:
        w = csv.writer(f)
        if new:
            w.writerow(COLUMNS)
        for r in as_completed([pool.submit(work, j, a.traces) for j in jobs]):
            (case, b, d, fl), (mode, kw, detail, n, err), sec = r.result()
            w.writerow((case, b, d, fl, mode, f"{kw:.0f}", detail, n, f"{err:.2g}", f"{sec:.0f}"))
            f.flush()
            print(case, b, "T", d, "mm", mode, f"{kw:.0f} kW", detail, f"{sec:.0f} s", flush=True)


if __name__ == "__main__":
    main()
