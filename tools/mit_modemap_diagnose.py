"""Why MUGS's mode map of the MIT 110 GHz tube misses the measured one
(research/NOTES_MUGS4.md, "The mode map with a noise floor").

    python tools/mit_modemap_diagnose.py field MAP.csv    # field shift each point needs
    python tools/mit_modemap_diagnose.py alpha MAP.csv    # alpha each missed point needs
    python tools/mit_modemap_diagnose.py start            # start currents: Fig. 8's voltage
                                                          # scan, and the map's edges

MAP.csv is tools/mit_modemap.py's output. ``field`` and ``alpha`` solve the measured
mode alone (no competitors, cold beam, the point's beam radius) from a grid of
starting values and give its highest power; a state counts from 0.2 MW. A single zero
between two states is a missed solve, not a gap. About 1, 8 and 6 minutes, 2 workers.
"""

import argparse
import csv
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

TUBE = "mit-110-te22-6"
MODES = [(21, 6, "co"), (23, 6, "co"), (20, 7, "counter"), (19, 7, "counter")]
NAMES = ["TE22,6", "TE21,6", "TE23,6", "TE20,7", "TE19,7"]
SHIFTS = np.arange(0.0, 0.1201, 0.015)
ALPHAS = np.round(np.arange(1.0, 2.41, 0.1), 2)
P_MIN = 0.2         # MW
# anderson2004psfc Fig. 8: beam energy [keV], measured alpha, at 4.4 T
FIG8 = ([66.42, 70.12, 75.59, 77.40, 81.11, 83.01, 86.72, 90.29, 95.90, 99.60],
        [0.836, 0.885, 0.929, 0.951, 0.993, 0.997, 1.049, 1.086, 1.202, 1.241])


def _params():
    from mugs import catalogue

    return replace(catalogue.preset(TUBE).params, velocity_spread=0.0)


def best_power(p, mode, fields, offsets_hz, amps):
    """Highest steady single-mode power [MW] of ``mode`` at each field (0: none found)."""
    from mugs import selfconsistent as sc
    from mugs import timedep as td

    st = td.setups_for(p, MODES, n_electrons=64)[NAMES.index(mode)][0]
    fc = st.omega_cold / 2 / np.pi
    guess = [(i, fc + df, F * st.eps_per_F) for i in range(len(fields))
             for df in offsets_hz for F in amps]
    out = np.zeros(len(fields))
    states = sc.solve_many(st, [fields[g[0]] for g in guess], [g[1:] for g in guess],
                           max_iter=20, tol=1e-6)
    for (i, *_), s in zip(guess, states):
        if s.converged and s.eta_el > 0.03 and abs(s.frequency_hz - fc) < 8e8 \
                and s.energy_error < 0.02:
            out[i] = max(out[i], s.power_rf_w / 1e6)
    return out


def _point(row):
    from mugs import modemap as mm

    return mm.params_at(_params(), float(row["b_cavity_t"]), float(row["b_cathode_t"]))


def by_field(row):
    p = _point(row)
    return best_power(p, row["measured"], p.b_cavity_t + SHIFTS, (5e7, 2e8), (0.07, 0.13))


def by_alpha(row):
    p = _point(row)
    return np.array([best_power(replace(p, alpha=float(a)), row["measured"], [p.b_cavity_t],
                                (3e7, 1.2e8, 2.5e8), (0.05, 0.08, 0.11, 0.15))[0] for a in ALPHAS])


def start_current(p, m, fields):
    """Self-consistent start current [A] of TE_m,6 at each field (nan: not found)."""
    from mugs import chain, linear
    from mugs import interaction as it

    ctx = chain.run_chain(p, stages=("cavity",)).context
    md = ctx["mode"] if m == 22 else chain.cavity_mode(ctx["profile"], ctx["mode"], m, 6)
    y = np.array(linear.start_current_amps(it.couple(ctx["beam"], md), md, fields), dtype=float)
    return np.where(np.isfinite(y) & (y > 0), y, np.nan)


def start_job(job):
    from mugs import modemap as mm

    if job[0] == "fig8":
        _, dep, m, kv = job
        fields = np.arange(4.37, 4.4301, 0.0025)
        y = start_current(replace(_params(), b_cavity_t=4.4, voltage_v=kv * 1e3, depression_v=dep,
                                  alpha=float(np.interp(kv, *FIG8))), m, fields)
        ok = np.isfinite(y)
        return float(np.interp(4.4, fields[ok], y[ok])) if ok.sum() > 4 else np.nan
    _, m, b, b_cath = job
    fields = np.arange(b - 0.01, b + 0.15, 0.004)
    hit = fields[start_current(mm.params_at(_params(), b, b_cath), m, fields) <= 40.0]
    return float(hit[0]) if hit.size else np.nan


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["field", "alpha", "start"])
    ap.add_argument("map", nargs="?")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    if a.what != "start" and not a.map:
        ap.error("MAP.csv is needed")
    with ProcessPoolExecutor(a.workers) as ex:
        if a.what == "start":
            jobs = [("fig8", dep, m, kv) for dep in (5000.0, 0.0) for m in (23, 22)
                    for kv in (66, 70, 74, 77.4, 81, 84, 88, 92, 96)]
            jobs += [("edge", 22, 4.3636, 0.1850), ("edge", 23, 4.4782, 0.2027)]
            for job, y in zip(jobs, ex.map(start_job, jobs)):
                if job[0] == "fig8":
                    print(f"4.4 T, depression {job[1] / 1e3:.0f} kV, TE{job[2]},6 at {job[3]} kV: {y:.0f} A")
                else:
                    print(f"TE{job[1]},6 at the point {job[2]} T: starts below 40 A from {y:.4f} T")
            return
        rows = list(csv.DictReader(open(a.map, newline="")))
        grid, f = (SHIFTS * 1e3, by_field) if a.what == "field" else (ALPHAS, by_alpha)
        rows = [r for r in rows if a.what == "field" or r["match"] == "0"]
        unit = "mT higher" if a.what == "field" else "alpha"
        for r, y in zip(rows, ex.map(f, rows)):
            first = next((f"{x:g}" for x, w in zip(grid, y) if w > P_MIN), "none")
            print(f"{r['measured']} {float(r['b_cavity_t']):.4f} T (alpha {float(r['alpha']):.2f}, MUGS "
                  f"{r['mode']}): first state at {unit} {first}  {np.round(y, 2).tolist()}", flush=True)


if __name__ == "__main__":
    main()
