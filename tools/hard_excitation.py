"""Two published cavities whose efficient point lies at the low-field end of the branch.

    PYTHONPATH=src python3 tools/hard_excitation.py        # writes the two branch CSVs (~15 min)

Case A: the MIT 140 GHz minimum-Q cavity [@kreischer1986minimumq] (research/NOTES_SAITO_1986.md),
TE0,3 at 65 kV, alpha 1.5, 5 A, beam radius 1.82 mm, profile data/reference/saito1986_cavity.csv.
Case B: the UESTC 250 GHz TE45,18 design [@jia2024demo250] (research/NOTES_JIA_2024.md), 80 kV,
35 A, alpha 1.3, 8.94 mm, cavity radius 22.14 mm ("about") or 22.160 mm (the paper's frequency).
Both: no depression, no spread, the other inputs as the th1507 preset (copper wall, slow electrons).

The CSVs hold MUGS-3's steady branches on the chain's grid (SC_KW) with 256 electrons, followed
along themselves (``selfconsistent.trace``) from states found at one field, in both directions.
Neither case is a catalogue tube (research/NOTES_MUGS4.md, "Hard excitation").
"""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reference"
FIELDS = ("sheet", "b_t", "eta_el", "power_rf_kw", "frequency_ghz", "eps", "energy_error")


def saito_profile():
    """(z, r) [m] of the minimum-Q cavity, from the drawing's dimensions."""
    with open(DATA / "saito1986_cavity.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    return tuple((float(r["z_mm"]) * 1e-3, float(r["r_mm"]) * 1e-3) for r in rows)


def case_a(b_t=5.37, current_a=5.0, **change):
    from mugs.catalogue import preset

    return replace(preset("th1507").params, name="MIT 140 GHz minimum-Q cavity (Saito 1986)",
                   voltage_v=65e3, current_a=current_a, depression_v=0.0, alpha=1.5,
                   beam_radius_m=1.82e-3, velocity_spread=0.0, b_cavity_t=b_t, mode_m=0, mode_p=3,
                   cavity_profile_m=saito_profile(), cavity_radius_m=3.48e-3, **change)


def case_b(b_t=9.96, radius_m=22.14e-3, **change):
    from mugs.catalogue import preset

    return replace(preset("th1507").params, name="UESTC 250 GHz TE45,18 design (Jia 2024)",
                   voltage_v=80e3, current_a=35.0, depression_v=0.0, alpha=1.3, beam_radius_m=8.94e-3,
                   velocity_spread=0.0, b_cavity_t=b_t, mode_m=45, mode_p=18, cavity_radius_m=radius_m,
                   cavity_length_m=10.7e-3, downtaper_deg=2.0, downtaper_length_m=24.62e-3,
                   uptaper_deg=3.0, uptaper_length_m=19.65e-3, rounding_in_m=4e-3, rounding_out_m=4e-3,
                   cavity_profile_m=None, **change)


# Where each sheet was found (field, frequency [Hz], gun-end amplitude eps), and how far to follow
SEEDS = {
    "saito1986": (case_a, 5.40, [("efficient", 139.435e9, 3.66e-6), ("upper", 139.662e9, 2.28e-5)],
                  (5.30, 5.46)),
    "jia2024": (case_b, 10.0206, [("main", 250.2589e9, 5.53e-13), ("lower", 250.211e9, 3.30e-13)],
                (9.90, 10.10)),
}


def setup(p, n_electrons=256):
    """MUGS-3's Setup as the chain builds it (chain.SC_KW), with ``n_electrons``."""
    from mugs import chain, selfconsistent as sc

    ctx = chain.run_chain(p, ("cavity",)).context
    kw = {**chain.SC_KW, "conductivity": ctx["conductivity"], "electron_model": p.electron_model,
          "n_electrons": n_electrons}
    return sc.setup(ctx["beam"], ctx["mode"], **kw)[0]


def branches(name):
    """Rows of FIELDS for each sheet, followed down and up from its seed."""
    from mugs import selfconsistent as sc

    make, b0, seeds, (lo, hi) = SEEDS[name]
    st = setup(make(b_t=b0))
    rows = []
    for sheet, f, eps in seeds:
        x0 = sc.solve_many(st, [b0], [(f, eps)], tol=1e-6)[0]
        if not x0.converged:
            raise RuntimeError(f"{name} {sheet}: no state at {b0} T")
        down, _ = sc.trace(st, x0, -1, b_stop=lo, n_max=200, tol=1e-6)
        up, _ = sc.trace(st, x0, +1, b_stop=hi, n_max=200, tol=1e-6)
        for x in sorted([*down, x0, *up], key=lambda y: y.b_t):
            rows.append(dict(sheet=sheet, b_t=f"{x.b_t:.5f}", eta_el=f"{x.eta_el:.4f}",
                             power_rf_kw=f"{x.power_rf_w / 1e3:.1f}",
                             frequency_ghz=f"{x.frequency_hz / 1e9:.5f}", eps=f"{x.eps:.4e}",
                             energy_error=f"{x.energy_error:.4f}"))
    return rows


HEADERS = {
    "saito1986": [
        "MUGS-3 steady branches of the MIT 140 GHz minimum-Q cavity (kreischer1986minimumq), TE0,3 co-rotating,",
        "65 kV, 5 A, alpha 1.5, beam radius 1.82 mm, no depression or spread; profile saito1986_cavity.csv.",
        "Chain grid (chain.SC_KW), 256 electrons, selfconsistent.trace from states at 5.40 T; tools/hard_excitation.py.",
        "sheet 'efficient' ends at a fold at 5.373 T, 60.4 percent (paper: 60 percent at 5.37 T, 195 kW);",
        "sheet 'upper' is the less efficient one the notes first found (35-40 percent near 5.40 T).",
    ],
    "jia2024": [
        "MUGS-3 steady branch of the UESTC 250 GHz TE45,18 design (jia2024demo250), co-rotating, 80 kV, 35 A,",
        "alpha 1.3, beam radius 8.94 mm, no depression or spread, cavity radius 22.14 mm.",
        "Chain grid (chain.SC_KW), 256 electrons, selfconsistent.trace from states at 10.0206 T;",
        "tools/hard_excitation.py. The two sheets meet at a fold at 10.0115 T (29.3 percent); no steady state",
        "below it (paper: 1070 kW, 38.21 percent at 9.96 T, from a voltage ramp, 22 modes).",
    ],
}


def main():
    from mugs.chain import __version__

    for name in SEEDS:
        rows = branches(name)
        path = DATA / f"{name}_mugs3_branch.csv"
        with open(path, "w", encoding="utf-8", newline="") as f:
            for line in HEADERS[name] + [f"chain {__version__}."]:
                f.write(f"# {line}\n")
            w = csv.DictWriter(f, FIELDS)
            w.writeheader()
            w.writerows(rows)
        print(path, len(rows), "rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
