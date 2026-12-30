"""MUGS-3 with a reflecting load, against the EPFL 8 GHz measurements [@muggli1991phd, Table 6.4.1.1].

The same boundary condition as tools/window_reflection.py, on a tube whose reflection was set and
measured. Lengths divided and field multiplied by SCALE, which is exact apart from wall loss.
research/NOTES_WINDOW_REFLECTION.md.

    python tools/muggli_reflection.py [--field 0.312] [--phases 16]        (about 2 minutes)
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

C = 2.99792458e8
DATA = Path(__file__).resolve().parents[1] / "data" / "reference"
SCALE, GUIDE_M, CHI = 17.5, 57.35e-3, 3.8317        # guide radius of the output line
VOLT, AMP, ALPHA, BEAM_M = 80e3, 4.0, 1.75, 11.243e-3
LINES = {101: "measured line", 2.5: "short line, as the thesis calculates"}    # guide wavelengths


def table(name):
    with open(DATA / name, encoding="utf-8") as f:
        return [{k: float(v) for k, v in x.items()} for x in csv.DictReader(s for s in f if s[0] != "#")]


def k_par(f_hz):
    """Of TE0,1 in the output guide [1/m], real tube."""
    return np.sqrt((2 * np.pi * f_hz / C) ** 2 - (CHI / GUIDE_M) ** 2)


def setup():
    from mugs import beam, cavity, interaction
    from mugs import selfconsistent as sc

    z, r = np.array([[x["z_mm"], x["r_mm"]] for x in table("muggli1991_cavity225.csv")]).T * 1e-3 / SCALE
    mode = cavity.solve_mode(cavity.CavityProfile(z, r), 0, 1)
    v = VOLT - float(beam.space_charge_depression(VOLT, AMP, ALPHA, BEAM_M, 22.6e-3))
    b = interaction.Beam(voltage_v=v, alpha=ALPHA, radius_m=BEAM_M / SCALE, current_a=AMP)
    st, cp = sc.setup(b, mode, n_electrons=64, steps_per_unit=3.0, max_phase=0.45)
    return st, cp, v


def states(job):
    """[(frequency Hz, power W)] of the steady states found; rho = 0: matched."""
    from mugs import selfconsistent as sc

    b_t, rho, phase, line, f0 = job
    st, cp, v = setup()
    plain = sc.shoot

    def shoot(s, omega, *args, **kw):
        out = plain(s, omega, *args, **kw)              # r = -(incoming / outgoing)
        if rho:
            turn = 2 * line * (k_par(np.asarray(omega, float) / (2 * np.pi * SCALE)) - k_par(f0)) + phase
            out["r"] = out["r"] + np.broadcast_to(rho * np.exp(1j * turn), np.shape(out["r"]))
        return out

    b = b_t * SCALE
    eps = sc.fixed_field_guesses(st, cp, [b])[0][1]
    centre = f0 if rho else st.omega_cold / (2 * np.pi) / SCALE
    guesses = [((centre + d * 1e6) * SCALE, eps * m) for d in range(-36, 37, 9) for m in (0.6, 1.0, 1.6)]
    sc.shoot = shoot
    try:
        found = sc.solve_many(st, np.full(len(guesses), b), guesses)
    finally:
        sc.shoot = plain
    out = {round(s.frequency_hz / SCALE / 1e5): (s.frequency_hz / SCALE, s.eta_el * v * AMP)
           for s in found if s.converged and s.energy_error < 0.05}
    return sorted(out.values())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--field", type=float, default=0.312)
    ap.add_argument("--phases", type=int, default=16)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    f0, p0 = max(states((a.field, 0, 0, 0, 0)), key=lambda x: x[1])
    lam = 2 * np.pi / float(k_par(f0))
    print(f"{a.field} T, matched: {f0 / 1e9:.4f} GHz, {p0 / 1e3:.0f} kW (measured 8.015 GHz, 130 kW)")
    pick = {"nearest": lambda x: abs(x[0] - f0), "strongest": lambda x: -x[1]}
    phases = np.arange(a.phases) * 2 * np.pi / a.phases
    with ProcessPoolExecutor(a.workers) as ex:
        for n, label in LINES.items():
            print(label)
            for row in table("muggli1991_reflection225.csv"):
                got = list(ex.map(states, [(a.field, row["rho"], ph, n * lam, f0) for ph in phases]))
                for name, key in pick.items():
                    s = np.array([min(x, key=key) for x in got if x])
                    df, kw = (s[:, 0] - f0) / 1e6, s[:, 1] / 1e3
                    print(f"  rho {row['rho']}: {name:9s} {df.min():+6.1f} to {df.max():+5.1f} MHz, "
                          f"{kw.min():3.0f}-{kw.max():3.0f} kW, {len(s)}/{len(got)} phases", flush=True)


if __name__ == "__main__":
    main()
