"""M8 P3 step 3: MUGS's mode map of the MIT 110 GHz tube against anderson2004psfc Fig. 3.

Runs ``modemap.run_point`` at the middle of each measured mode's cathode-field
range (42 points), in parallel, and writes one CSV row per point plus the
score (the fraction of points where MUGS ends in the measured mode; the
criterion is 0.70).

    python tools/mit_modemap.py OUT.csv [--tube mit-110-te22-6] [--workers 4]
        [--spread-phases 8] [--rise-ns 300] [--hold-ns 150] [--floor-w 10] [--only N]
        [--alpha 1.45] [--spread 0.025] [--draw 0]

About 11 minutes a point on one core at 8 phases per spread class. Points
already in OUT.csv are skipped, so an interrupted batch resumes; a file made with another
noise floor (or with none, before 2026-12-27), pitch factor, spread or draw is refused.

--alpha is the pitch factor at the anchor, the best TE22,6 point; the other points follow
from the fields. --draw N > 0 takes random floors and start fields, other ones at each point
(mit_seed_batch.draw_noise), to see what the noise alone changes.
"""

import argparse
import csv
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mit_seed_batch import draw_noise  # noqa: E402

MODES = [(21, 6, "co"), (23, 6, "co"), (20, 7, "counter"), (19, 7, "counter")]
FIELDS = ["measured", "b_cavity_t", "b_cathode_t", "mode", "match", "alpha", "beam_radius_m",
          "floor_w", "power_w", "energy_error", "seconds", "anchor_alpha", "spread", "draw"] + \
    [f"power_{lab}_w" for lab in ("TE22,6", "TE21,6", "TE23,6", "TE-20,7", "TE-19,7")]


def _one(args):
    tube, measured, b, g, sp, rise, hold, floor, alpha, spread, draw = args
    from dataclasses import replace

    from mugs import modemap as mm
    from mugs.catalogue import preset

    p = replace(preset(tube).params, velocity_spread=spread)
    noise = dict(floor_w=floor)
    if draw:
        floors, scales = draw_noise(draw, len(MODES) + 1, b, g)
        noise = dict(floor_w=tuple(floors), seed=tuple(mm.StartUp.seed * scales))
    r = mm.run_point(p, b, g, MODES, startup=mm.StartUp(rise_s=rise, hold_s=hold, **noise),
                     anchor=replace(mm.ANDERSON, alpha=alpha), spread_phases=sp)
    r.pop("series", None)
    r.update(floor_w=floor, anchor_alpha=alpha, spread=spread, draw=draw)
    r["measured"] = measured
    r["match"] = int(mm.same_mode(measured, r["mode"]))
    return r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--tube", default="mit-110-te22-6")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--spread-phases", type=int, default=8)
    ap.add_argument("--rise-ns", type=float, default=300)
    ap.add_argument("--hold-ns", type=float, default=150)
    ap.add_argument("--floor-w", type=float, default=10.0, help="noise floor per mode")
    ap.add_argument("--only", type=int, default=0, help="run only the first N points")
    ap.add_argument("--alpha", type=float, help="pitch factor at the anchor (default 1.45, EGUN)")
    ap.add_argument("--spread", type=float, help="rms spread of v_perp (default: the preset's)")
    ap.add_argument("--draw", type=int, default=0, help="noise draw; 0: the same noise everywhere")
    a = ap.parse_args(argv)

    from mugs import modemap as mm
    from mugs.catalogue import preset

    alpha = mm.ANDERSON.alpha if a.alpha is None else a.alpha
    spread = preset(a.tube).params.velocity_spread if a.spread is None else a.spread

    out = Path(a.out)
    done = set()
    if out.exists():
        rd = csv.DictReader(out.open())
        old = list(rd)
        if rd.fieldnames != FIELDS:
            ap.error(f"{out} was made by another version of this tool: use a new file")
        if any((float(r["anchor_alpha"]), float(r["spread"]), int(r["draw"])) !=
               (alpha, spread, a.draw) for r in old):
            ap.error(f"{out} was made with another --alpha, --spread or --draw: use a new file")
        if any(float(r.get("floor_w") or 0) != a.floor_w for r in old):
            ap.error(f"{out} was made with another noise floor: use a new file")
        done = {(round(float(r["b_cavity_t"]), 4), round(float(r["b_cathode_t"]), 4)) for r in old}
    pts = mm.measured_points()
    if a.only:
        pts = pts[:a.only]
    todo = [(a.tube, m, b, g, a.spread_phases, a.rise_ns * 1e-9, a.hold_ns * 1e-9,
             a.floor_w, alpha, spread, a.draw)
            for m, b, g in pts if (b, g) not in done]
    print(f"{len(pts)} points, {len(todo)} to run", file=sys.stderr, flush=True)
    new = not out.exists()
    with out.open("a", newline="") as f, ProcessPoolExecutor(a.workers) as ex:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        if new:
            w.writeheader()
        for fut in as_completed([ex.submit(_one, t) for t in todo]):
            r = fut.result()
            w.writerow(r)
            f.flush()
            print(f"{r['measured']:7s} {r['b_cavity_t']:.4f} T {r['b_cathode_t']:.4f} T -> "
                  f"{r['mode']} ({r.get('power_w', 0) / 1e6:.2f} MW, {r.get('seconds', 0) / 60:.1f} min)",
                  file=sys.stderr, flush=True)
    rows = list(csv.DictReader(out.open()))
    hits = sum(int(r["match"]) for r in rows)
    print(f"score: {hits}/{len(rows)} = {hits / max(len(rows), 1):.2f} (criterion 0.70)")


if __name__ == "__main__":
    main()
