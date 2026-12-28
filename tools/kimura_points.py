"""MUGS-3 against the five measured operating points of the MIT 170 GHz tube
(kimura1997phd Table 4.2, data/reference/kimura1997_table4-2.csv): power in the cavity,
and how far the measured field lies above the low-field end of MUGS's branch. Cold beam
and 8 percent spread (the value the thesis uses against its own codes).
research/NOTES_KIMURA_1997.md.

    python tools/kimura_points.py [--workers 2]        (about 2 minutes)
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data/reference/kimura1997_table4-2.csv"
STAGES = ("magnet", "beam", "modes", "cavity", "interaction", "selfconsistent")
TO_WINDOW = 0.89        # Sec. 3.8: cavity wall, copper guide, silica window


def points():
    rows = csv.DictReader(ln for ln in DATA.read_text().splitlines() if not ln.startswith("#"))
    return [dict(mode_m=int(r["mode"][2:4]), voltage_v=float(r["cathode_kv"]) * 1e3,
                 current_a=float(r["current_a"]), b_cavity_t=float(r["b_cavity_t"]),
                 alpha=float(r["alpha"]), beam_radius_m=float(r["beam_radius_mm"]) * 1e-3,
                 power=float(r["power_mw"])) for r in rows]


def run(job):
    from mugs import beam, catalogue, chain

    pt, spread, d_alpha = job
    kw = {k: v for k, v in pt.items() if k != "power"}
    kw["alpha"] += d_alpha
    kw["depression_v"] = beam.space_charge_depression(
        kw["voltage_v"], kw["current_a"], kw["alpha"], kw["beam_radius_m"], 16.89e-3)
    p = replace(catalogue.preset("mit-170-te28-8").params, velocity_spread=spread, **kw)
    s = chain.run_chain(p, stages=STAGES).scalars
    # a field below the branch may stop the search from finding it: look from above
    if not s.get("sc_branch_b_min"):
        s = chain.run_chain(replace(p, b_cavity_t=p.b_cavity_t + 0.05), stages=STAGES).scalars
    on = s["sc_branch_b_min"] <= p.b_cavity_t
    return (s["sc_power_rf_w"] / 1e6 if on else 0.0), s["sc_branch_b_min"], s["sc_best_eta_el_b_t"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    jobs = [(pt, sp, da) for pt in points() for sp, da in ((0.0, 0.0), (0.08, 0.0), (0.0, 0.13))]
    with ProcessPoolExecutor(a.workers) as ex:
        for (pt, sp, da), (p, end, best) in zip(jobs, ex.map(run, jobs)):
            cav, b = pt["power"] / TO_WINDOW, pt["b_cavity_t"]
            print(f"TE{pt['mode_m']},8 {pt['current_a']:4.1f} A, spread {sp:4.0%}, alpha "
                  f"{pt['alpha'] + da:.2f}: measured {cav:.2f} MW, MUGS "
                  + (f"{p:.2f} MW ({p / cav - 1:+4.0%})" if p else "no steady state ")
                  + f"; B - low-field end {(b - end) * 1e3:+4.0f} mT, B - best "
                  f"{(b - best) * 1e3:+4.0f} mT")


if __name__ == "__main__":
    main()
