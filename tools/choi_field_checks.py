"""MIT 110 GHz tube, V-2005 cavity: is the stated field 36 mT low? Two measured curves of
Choi's thesis [@choi2007phd] that do not use the output power: start current (Fig. 5-38)
and frequency (Fig. 5-39b) against field. See research/NOTES_CHOI_2007_PHD.md.

    python tools/choi_field_checks.py        (about 10 minutes)
"""

import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

REF = Path(__file__).resolve().parents[1] / "data" / "reference"
B = np.arange(4.34, 4.62, 0.002)
KV = 96e3


def rows(name):
    text = (REF / name).read_text(encoding="utf-8").splitlines()
    return list(csv.DictReader(ln for ln in text if not ln.startswith("#")))


def lowest_field(y, current):
    """Lowest field on B at which the start current ``y`` is at most ``current``."""
    y = np.where(np.isfinite(y) & (y > 0), y, 1e9)
    k = np.nonzero(y <= current)[0]
    if not k.size:
        return np.nan
    i = k[0]
    if i == 0 or y[i - 1] > 1e8:
        return B[i]
    return B[i - 1] + (y[i - 1] - current) / (y[i - 1] - y[i]) * (B[i] - B[i - 1])


def context(p, alpha, current):
    from mugs import beam, chain
    dep = beam.space_charge_depression(KV, current, alpha, p.beam_radius_m, p.cavity_radius_m)
    q = replace(p, voltage_v=KV, current_a=current, alpha=alpha, depression_v=dep, velocity_spread=0.0)
    return q, chain.run_chain(q, stages=("cavity",)).context


def frequency(p):
    """Self-consistent frequency [GHz] at the entered field; nan without a steady state."""
    from mugs import chain
    s = chain.run_chain(p, stages=("cavity", "interaction", "selfconsistent")).scalars
    return s["sc_frequency_hz"] / 1e9 if s["sc_converged"] else np.nan


def main():
    from mugs import catalogue, linear
    from mugs import interaction as it

    p = catalogue.preset("mit-110-te22-6-v2005").params
    data = rows("choi2007phd_fig5-38_start_current.csv")
    print("lowest field where TE22,6 can start, MUGS minus measured [mT]")
    for alpha in (1.2, 1.3, 1.4, 1.5, 1.6):
        for out in ("axial", "converter"):
            d = []
            for r in data:
                i, b = float(r["start_current_a"]), float(r["b_t"])
                if r["output"] != out or b > 4.46:
                    continue
                _, c = context(p, alpha, i)
                y = linear.start_current_amps(it.couple(c["beam"], c["mode"]), c["mode"], B)
                d.append((i, (lowest_field(y, i) - b) * 1e3))
            print(f"alpha {alpha} {out:9s}", " ".join(f"{i:.0f}A{x:+.0f}" for i, x in d),
                  f"  median {np.nanmedian([x for _, x in d]):+.0f}", flush=True)
    print("frequency, MUGS minus measured [MHz], at the stated field and 36 mT above it")
    for alpha in (1.3, 1.4):
        q, _ = context(p, alpha, 40.0)
        for shift in (0.0, 0.036):
            fs = [r for r in rows("choi2007phd_fig5-39_frequency.csv") if r["scan"] == "b_t"]
            with ProcessPoolExecutor(2) as ex:
                got = ex.map(frequency, [replace(q, b_cavity_t=float(r["value"]) + shift) for r in fs])
                d = [(f - float(r["frequency_ghz"])) * 1e3 for f, r in zip(got, fs)]
            print(f"alpha {alpha} shift {shift * 1e3:.0f} mT:", " ".join(f"{x:+.0f}" for x in d),
                  f"  mean {np.nanmean(d):+.0f}, no state at {int(np.isnan(d).sum())} of {len(d)}",
                  flush=True)


if __name__ == "__main__":
    main()
