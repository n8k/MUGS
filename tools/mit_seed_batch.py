"""M8 P3 step 3: does the cavity, not the start-up noise, pick TE19,7 in V-2003?

research/NOTES_MUGS4.md ("Three checks"): with the same beam in both cavities,
between about 4.400 and 4.415 T the noise floor decides whether TE19,7 or TE22,6
ends the start-up, so a handful of runs cannot tell V-2003 from V-2005. This
runs the same start-up (tools/multimode_checks.py mit: 60 -> 96 kV in 300 ns;
TE22,6 with TE21,6, TE23,6, TE-20,7, TE-19,7) many times with different noise. The
voltage is held for 150 ns, not the notes' 30 ns: in the first mode map TE22,6 had
1.70 MW at 96 kV at two points and lost it during the hold.

- draw 0 is the notes' noise: every mode seeded at the same peak, 10 W floor each
  (with --hold-ns 30 the notes' run). It raised the question, so it is not in the
  default batch;
- draw n > 0 (the same in both cavities, another one at each field, so that the
  fields can be pooled): each mode's
  floor log-uniform in 3-100 W (the floors tried in the notes; Schlaich's
  EURIDICE floor is 10-100 W), and its seed's peak scaled by 10^U(-1, 1) with a
  random phase.

Each finished run appends one line to the CSV, with every mode's final power, so a
stopped batch resumes. A run whose strongest mode has less than 90 percent of the
power counts for that mode, and ``summary`` lists it as mixed.

    python tools/mit_seed_batch.py run --out mit_seeds.csv --jobs 6   # 60 runs
    python tools/mit_seed_batch.py run --out mit_seeds.csv --fields 4.41 --draws 0 --hold-ns 30
    python tools/mit_seed_batch.py summary mit_seeds.csv

One run takes about 12 minutes on one core (2.5 percent spread, 8 phases per
class): the default 3 fields x 2 cavities x 10 draws is 2 to 3 h at 6 jobs on
the EliteDesk. The test of the cavity difference, fixed before the runs: TE19,7's
share over all fields together, V-2003 against V-2005 (Fisher's exact test, two-sided,
p < 0.05; ``summary``). Each field alone has too few runs: 10 against 10 needs 5 to 0.
"""

import argparse
import csv
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")       # one core a job; before numpy

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

FIELDS = (4.405, 4.410, 4.415)
CAVITIES = ("v2003", "v2005")
RISE_NS, HOLD_NS, KV = 300.0, 150.0, (60.0, 96.0, 96.0)
LABELS = ("TE22,6", "TE21,6", "TE23,6", "TE-20,7", "TE-19,7")
PURE = 0.9      # below this share of the power the end is called mixed
FIELDNAMES = ["cavity", "b_cavity_t", "draw", "hold_ns", "mode", "power_w", "share",
              *(f"power_{lab}_w" for lab in LABELS), "floors_w", "seed_scales",
              "energy_error", "seconds"]


def draw_noise(draw: int, n_modes: int, b_t: float, b_cathode_t: float | None = None):
    """Per-mode floors [W] and complex seed factors for one draw at one field
    (0: the notes' noise, the same at every field). ``b_cathode_t``: other noise at
    each cathode field too (the mode map, tools/mit_modemap.py)."""
    if draw == 0:
        return np.full(n_modes, 10.0), np.ones(n_modes, dtype=complex)
    key = [draw, round(b_t * 1e4)] + ([] if b_cathode_t is None else [round(b_cathode_t * 1e4)])
    rng = np.random.default_rng(key)
    floors = 10 ** rng.uniform(np.log10(3.0), 2.0, n_modes)
    scales = 10 ** rng.uniform(-1.0, 1.0, n_modes) * np.exp(2j * np.pi * rng.uniform(size=n_modes))
    return floors, scales


def params(cavity: str, b_t: float, rb_mm: float = 10.02):
    """The notes' MIT beam (96 kV, 40 A, α 1.45, r_b 10.02 mm, 2.5 percent spread)
    in either cavity."""
    from mugs import catalogue

    p = replace(catalogue.preset("mit-110-te22-6").params, alpha=1.45, b_cavity_t=b_t,
                beam_radius_m=rb_mm * 1e-3)
    if cavity == "v2005":
        q = catalogue.preset("mit-110-te22-6-v2005").params
        p = replace(p, cavity_profile_m=q.cavity_profile_m, cavity_radius_m=q.cavity_radius_m,
                    cavity_length_m=q.cavity_length_m)
    return p


def run_one(cavity: str, b_t: float, draw: int, hold_ns=HOLD_NS, kv=KV, spread_phases=8):
    from mugs import timedep as td
    from multimode_checks import MIT, NS

    t0 = time.perf_counter()
    t_ns = (0.0, RISE_NS, RISE_NS + hold_ns)
    p = params(cavity, b_t)
    kw = dict(spread_phases=spread_phases)
    gun = td.modes_gun_for(p, MIT, **kw)
    pairs = td.setups_for(p, MIT, **kw)
    floors, scales = draw_noise(draw, len(pairs), b_t)
    seeds = [s * td.seed_profile(st, cp, 1e-3) for (st, cp), s in zip(pairs, scales)]
    dt = min(td._field_time(st, td._Grid(st, st.omega_cold), A)
             for (st, _), A in zip(pairs, seeds)) * 0.1
    t, v = tuple(x * NS for x in t_ns), tuple(x * 1e3 for x in kv)
    sts = gun[1](gun[0].beam(v[0], p.current_a))
    A0s = [td._regrid(st.z, A, new.z) for (st, _), A, new in zip(pairs, seeds, sts)]
    ms = td.run_modes(sts, p.b_cavity_t, t[-1], A0s, dt_s=dt, ramp=td.Ramp(t=t, voltage_v=v),
                      gun=gun, record_every=20, floor_w=floors, rebuild_tol=1e-4)
    return dict(cavity=cavity, b_cavity_t=b_t, draw=draw, hold_ns=hold_ns,
                **ending(dict(zip(ms.labels, ms.power_w[-1]))),
                floors_w=" ".join(f"{x:.1f}" for x in floors),
                seed_scales=" ".join(f"{abs(x):.3f}" for x in scales),
                energy_error=f"{float(np.nanmax(ms.energy_error[-20:])):.1e}",
                seconds=round(time.perf_counter() - t0))


def ending(powers):
    """The strongest mode, its power, its share of all the modes' and each mode's power."""
    powers = {lab: float(x) for lab, x in powers.items()}
    mode = max(powers, key=powers.get)
    total = sum(max(x, 0.0) for x in powers.values())
    return dict(mode=mode, power_w=round(powers[mode]),
                share=round(powers[mode] / total, 4) if total else 0.0,
                **{f"power_{lab}_w": round(x) for lab, x in powers.items()})


def _done(out: Path, hold_ns: float):
    """The finished runs in ``out``. An empty file (a batch killed before its first
    result) has none; one with other columns or another hold is refused."""
    if not out.exists() or not out.stat().st_size:
        return set()
    with out.open(newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != FIELDNAMES:
            raise SystemExit(f"{out} was made by another version of this tool: use a new file")
        rows = list(rows)
    if any(float(r["hold_ns"]) != hold_ns for r in rows):
        raise SystemExit(f"{out} was made with another --hold-ns: use a new file")
    return {(r["cavity"], float(r["b_cavity_t"]), int(r["draw"])) for r in rows}


def cmd_run(a):
    out = Path(a.out)
    done = _done(out, a.hold_ns)
    todo = [(c, b, d) for d in a.draws for b in a.fields for c in a.cavities
            if (c, b, d) not in done]
    print(f"{len(todo)} runs to do, {a.jobs} at a time", flush=True)
    new, failed = not out.exists() or not out.stat().st_size, 0
    with out.open("a", newline="") as f, ProcessPoolExecutor(a.jobs) as ex:
        w = csv.DictWriter(f, FIELDNAMES)
        if new:
            w.writeheader()
            f.flush()
        futs = {ex.submit(run_one, *job, a.hold_ns): job for job in todo}
        for fut in as_completed(futs):
            try:
                r = fut.result()
            except Exception as e:  # noqa: BLE001 — report and go on with the batch
                failed += 1
                print(f"{futs[fut]} failed: {e!r}", flush=True)
                continue
            w.writerow(r)
            f.flush()
            print(f"{r['cavity']} {r['b_cavity_t']:.3f} T draw {r['draw']:2d}: {r['mode']} "
                  f"{r['power_w'] / 1e6:.2f} MW{'' if r['share'] >= PURE else ' (mixed)'} "
                  f"({r['seconds']} s)", flush=True)
    if failed:
        raise SystemExit(f"{failed} runs failed: the same command tries them again")


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test for [[a, b], [c, d]] (two-sided, by summing tables no
    more likely than the observed one)."""
    from math import comb
    n1, n2, k = a + b, c + d, a + c
    prob = lambda x: comb(n1, x) * comb(n2, k - x) / comb(n1 + n2, k)  # noqa: E731
    p0 = prob(a)
    return min(1.0, sum(prob(x) for x in range(max(0, k - n2), min(k, n1) + 1)
                        if prob(x) <= p0 * (1 + 1e-9)))


def summarise(rows):
    """TE19,7's share per field and cavity, and Fisher's test of V-2003 against V-2005;
    last, all fields together (``b_cavity_t`` None)."""
    out = []
    for b in [*sorted({float(r["b_cavity_t"]) for r in rows}), None]:
        n = {}
        for c in CAVITIES:
            modes = [r["mode"] for r in rows
                     if r["cavity"] == c and b in (None, float(r["b_cavity_t"]))]
            n[c] = (sum(m == "TE-19,7" for m in modes), len(modes))
        (a, na), (c_, nc) = n["v2003"], n["v2005"]
        out.append(dict(b_cavity_t=b, v2003=n["v2003"], v2005=n["v2005"],
                        p=fisher_two_sided(a, na - a, c_, nc - c_)))
    return out


def cmd_summary(a):
    with open(a.csv) as f:
        rows = list(csv.DictReader(f))
    print("B [T]   TE19,7 in V-2003   in V-2005   Fisher p (two-sided)")
    for s in summarise(rows):
        name = "all  " if s["b_cavity_t"] is None else f"{s['b_cavity_t']:.3f}"
        print(f"{name}   {s['v2003'][0]:2d} / {s['v2003'][1]:<2d}"
              f"            {s['v2005'][0]:2d} / {s['v2005'][1]:<2d}      {s['p']:.3f}")
    other = sorted({r["mode"] for r in rows} - {"TE-19,7", "TE22,6"})
    if other:
        print("other end modes:", ", ".join(other))
    if any(r["draw"] == "0" for r in rows):
        print("includes draw 0, the runs that raised the question")
    for r in rows:
        if float(r["share"]) < PURE:
            print(f"mixed: {r['cavity']} {float(r['b_cavity_t']):.3f} T draw {r['draw']}: " + ", ".join(
                f"{lab} {float(r[f'power_{lab}_w']) / 1e6:.2f} MW" for lab in LABELS
                if float(r[f"power_{lab}_w"]) > 1e4))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--jobs", type=int, default=6)
    r.add_argument("--fields", type=float, nargs="+", default=list(FIELDS))
    r.add_argument("--cavities", nargs="+", choices=CAVITIES, default=list(CAVITIES))
    r.add_argument("--draws", type=int, nargs="+", default=list(range(1, 11)))
    r.add_argument("--hold-ns", type=float, default=HOLD_NS, help="hold at 96 kV")
    s = sub.add_parser("summary")
    s.add_argument("csv")
    a = ap.parse_args(argv)
    (cmd_run if a.cmd == "run" else cmd_summary)(a)


if __name__ == "__main__":
    main()
