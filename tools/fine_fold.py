"""Where MUGS-3's high-power branch really ends on the MIT 110 GHz tube: the
fine-step folds of research/NOTES_MUGS4.md ("Review").

Written when the chain's branch end (``sc_b[0]``) could stop early by about 10 mT.
Since chain 0.9.1 the chain follows the branch to its fold itself
(``selfconsistent.trace``), and this is an independent check of it. The branch is followed down
from just above its best point in 1 mT steps; a step that fails from every
start value is halved, down to about 0.1 mT. The last state found is an upper
limit on the fold.

Beams: the best measured TE22,6 and TE23,6 points (``modemap.params_at``), cold,
with alpha read as the cavity value (after depression) or as the gun's (before:
the same perpendicular momentum, the depression taken from the parallel motion).

    python tools/fine_fold.py [--models slow relativistic] [--modes 22 23]

About 15 s a case with slow electrons and 1-2 minutes with relativistic ones.
"""

import argparse
import sys
from dataclasses import replace

import numpy as np

# mode -> (B_cavity, B_cathode) of its best point, anderson2004psfc Fig. 3 [T]
BEST = {22: (4.3638, 0.1852), 23: (4.4778, 0.2007)}
STAGES = ("magnet", "beam", "modes", "cavity", "interaction", "selfconsistent")
STEP_T, MIN_STEP_T, B_MIN_T = 1e-3, 1.2e-4, 4.30
MAX_POWER_JUMP, MAX_FREQUENCY_JUMP_HZ = 0.08, 4e7     # a larger one is another branch


def best_point(mode_m, before=False):
    from mugs import beam, catalogue, modemap

    base = replace(catalogue.preset("mit-110-te22-6").params, velocity_spread=0.0)
    p = replace(modemap.params_at(base, *BEST[mode_m]), mode_m=mode_m)
    if before:
        p = replace(p, alpha=float(beam.alpha_after_depression(p.alpha, p.voltage_v,
                                                               p.depression_v)))
    return p


def fine_fold(p, n_electrons=128):
    """(chain's branch end [T], last SteadyState of the fine-step branch)."""
    from mugs import chain
    from mugs import selfconsistent as sc

    r = chain.run_chain(p, stages=STAGES)
    if r.errors or "sc_b" not in r.arrays:
        raise RuntimeError(f"no branch: {r.errors}")
    a, c = r.arrays, r.context
    mode = c["mode"]
    st, _ = sc.setup(c["beam"], mode, n_electrons=n_electrons, steps_per_unit=3.0,
                     conductivity=c["conductivity"], electron_model=p.electron_model)
    k = min(int(np.argmax(a["sc_power_w"])) + 3, len(a["sc_b"]) - 1)
    b, f, power = (float(a[key][k]) for key in ("sc_b", "sc_frequency_hz", "sc_power_w"))
    window = 3 * mode.frequency / mode.q_diffractive
    starts = [(f + df, F * st.eps_per_F) for F in (0.06, 0.10, 0.14, 0.18)
              for df in (-2e7, 0.0, 2e7)]
    found = [x for x in sc.solve_many(st, [b] * len(starts), starts, max_iter=30, tol=1e-8)
             if x.converged and abs(x.frequency_hz - mode.frequency) < window]
    if not found:
        raise RuntimeError(f"the chain's state at {b:.4f} T was not found again")
    x = min(found, key=lambda y: abs(y.power_rf_w - power))
    last, step = None, STEP_T
    while step >= MIN_STEP_T and b > B_MIN_T:
        t = b - step
        guess = [(x.frequency_hz, x.eps)]
        guess += [(x.frequency_hz + df, x.eps * m) for df in (-1e7, 0.0, 1e7) for m in (0.8, 1.25)]
        if last is not None:                # extrapolated along the branch
            w = (t - x.b_t) / (x.b_t - last.b_t)
            guess.append((x.frequency_hz + w * (x.frequency_hz - last.frequency_hz),
                          x.eps * (x.eps / last.eps) ** w))
        near = [y for y in sc.solve_many(st, [t] * len(guess), guess, max_iter=25, tol=1e-8)
                if y.converged and abs(y.power_rf_w / x.power_rf_w - 1) < MAX_POWER_JUMP
                and abs(y.frequency_hz - x.frequency_hz) < MAX_FREQUENCY_JUMP_HZ]
        if near:
            last, x, b = x, min(near, key=lambda y: abs(y.power_rf_w - x.power_rf_w)), t
        else:
            step /= 2
    return float(a["sc_b"][0]), x


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--models", nargs="+", default=["slow", "relativistic"],
                    choices=["slow", "relativistic"])
    ap.add_argument("--modes", nargs="+", type=int, default=[22, 23], choices=sorted(BEST))
    args = ap.parse_args(argv)
    print(f"{'mode':7} {'alpha read':10} {'cavity':>6} {'electrons':12} {'chain [T]':>9} "
          f"{'fine [T]':>9} {'P [MW]':>6} {'above edge [mT]':>15}")
    for m in args.modes:
        for before in (False, True):
            for model in args.models:
                p = replace(best_point(m, before), electron_model=model)
                b_chain, x = fine_fold(p)
                print(f"TE{m},6  {'before' if before else 'after':10} {p.alpha:6.3f} {model:12} "
                      f"{b_chain:9.4f} {x.b_t:9.4f} {x.power_rf_w / 1e6:6.2f} "
                      f"{(x.b_t - BEST[m][0]) * 1e3:15.1f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
