"""What do errors in the pitch factor and in the velocity spread do to a tube? (PROJECT.md M9, item 4)

MUGS-3 with alpha 10 percent down and up, and with the perpendicular velocity spread (rms) at 0, 3 and
6 percent, for three tubes. Prints the best power, its field, and the start current at the preset's field.

    python tools/gun_sensitivity.py [--jobs 2]        (about 10 minutes)
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

TUBES = ("th1507", "mit-110-te22-6", "mit-170-te28-8")
CASES = [(1.0, 0.0), (0.9, 0.0), (1.1, 0.0), (1.0, 0.03), (1.0, 0.06)]


def run(job):
    from mugs import catalogue
    from mugs.chain import run_chain

    tube, factor, spread = job
    p = catalogue.preset(tube).params
    p = replace(p, alpha=p.alpha * factor, velocity_spread=spread)
    s = run_chain(p, ("cavity", "interaction", "selfconsistent")).scalars
    return tube, p.alpha, spread, s.get("sc_best_power_w"), s.get("sc_best_eta_el_b_t"), s.get("sc_min_start_current_a")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args(argv)
    base = {}
    with ProcessPoolExecutor(a.jobs) as ex:
        for tube, al, sp, pw, b, ist in ex.map(run, [(t, *c) for t in TUBES for c in CASES]):
            base.setdefault(tube, (pw, b))
            p0, b0 = base[tube]
            print(f"{tube:16s} alpha {al:.3f} spread {sp:.2f}: {pw / 1e6:.3f} MW ({pw / p0 - 1:+.1%}) at {b:.4f} T "
                  f"({1e3 * (b - b0):+.0f} mT), lowest start current {ist:.1f} A", flush=True)


if __name__ == "__main__":
    main()
