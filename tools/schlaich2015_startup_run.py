"""Write the MUGS-4 run files for Schlaich's EURIDICE start-up (M8 P3 step 4).

schlaich2015timedependent Sections 3.3.3-3.3.5: W7-X series tube SN6 at the
benchmark point V_b = 77 kV (V_cath 82.3 kV, 41.7 A, alpha 1.34, rms alpha
spread 8 percent), 5.604 T. The cathode voltage rises from 25 kV over 2 µs
(linear here; the thesis gives the end points and the duration), then holds to
2.5 µs. The current follows the Schottky effect: ln I = a + b sqrt(V) fitted
to the measured sweep (data/reference/schlaich2015_sn6_sweep.csv, residual
0.05 A), scaled to the 41.7 A the thesis states at this point. alpha follows
p_perp ∝ V^k, k fitted to ESRAY's alpha and beam voltage along the same sweep
(0.15 percent). The mode list is Table 3.2 without the bracketed modes, with
TE28,7 co, which the EVRIDIKI run kept. KIT's minus sign is MUGS's co-rotation.

    python tools/schlaich2015_startup_run.py

writes timedep/manual/mugs4_p3_w7x_schlaich_startup.toml (cold beam, hours) and
timedep/manual/mugs4_p3_w7x_schlaich_startup_spread.toml (the 8 percent alpha
spread, about a day); both are run by hand on the EliteDesk, not by CI.
"""

import csv
from pathlib import Path

import numpy as np

from mugs.beam import split_momentum

ROOT = Path(__file__).resolve().parents[1]
SWEEP = ROOT / "data/reference/schlaich2015_sn6_sweep.csv"
# Table 3.2 (KIT's signs), the bracketed modes left out; TE−28,8 is the operating mode
TABLE_3_2 = ["+18,10", "-26,7", "-27,8", "-29,8", "-30,9", "+19,10", "+24,9", "+27,8",
             "+28,8", "-29,9", "-31,8", "+26,9", "+27,9", "+28,9", "+29,9", "-23,10", "+25,9",
             "-28,7", "-29,7", "-30,8"]
V_CATH_KV, V_B_KV, CURRENT_A, ALPHA, ALPHA_SPREAD = 82.3, 77.0, 41.7, 1.34, 0.08
B_T, V_START_KV, T_RAMP_NS, T_END_NS = 5.604, 25.0, 2000.0, 2500.0


def sweep():
    with SWEEP.open(encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def fits():
    """(a, b) of ln I = a + b sqrt(V/kV), and k of p_perp ∝ V^k, from the SN6 sweep."""
    rows = sweep()
    v = np.array([float(r["v_cathode_kv"]) for r in rows])
    i = np.array([float(r["current_a"]) for r in rows])
    b, a = np.polyfit(np.sqrt(v), np.log(i), 1)
    rb = [r for r in rows if r["v_beam_kv"]]
    pp = [split_momentum(1e3 * float(r["v_beam_kv"]), float(r["alpha"]))[0] for r in rb]
    k = np.polyfit(np.log([float(r["v_cathode_kv"]) for r in rb]), np.log(pp), 1)[0]
    return float(a), float(b), float(k)


def modes():
    out = []
    for s in TABLE_3_2:
        m, p = s[1:].split(",")
        out.append(f'[{m}, {p}, "{"co" if s[0] == "-" else "counter"}"]')
    return out


def name(spread):
    return f"mugs4_p3_w7x_schlaich_startup{'_spread' if spread else ''}.toml"


def text(spread):
    a, b, k = fits()
    scale = CURRENT_A / np.exp(a + b * np.sqrt(V_CATH_KV))
    t = np.linspace(0.0, T_RAMP_NS, 41)
    v = V_START_KV + (V_CATH_KV - V_START_KV) * t / T_RAMP_NS
    i = scale * np.exp(a + b * np.sqrt(v))
    dv = ALPHA_SPREAD / (1 + ALPHA**2)          # δα/α = (1 + α²) δv⊥/v⊥
    lines = [
        "# MUGS-4 P3 step 4 (R26, R27): Schlaich's EURIDICE start-up of W7-X SN6",
        "# (schlaich2015timedependent Sections 3.3.3-3.3.5, Fig. 3.6;",
        "# data/reference/schlaich2015_startup.csv). V_cath 25 -> 82.3 kV over 2 us,",
        "# held to 2.5 us; 41.7 A, alpha 1.34 and 77.0 kV in the cavity at the end; 5.604 T;",
        "# Table 3.2's 21 modes. EVRIDIKI: TE29,8 co to 36 kW near 1350 ns, then TE28,8 co,",
        "# 753 kW at 140.304 GHz. Ramp from tools/schlaich2015_startup_run.py: current",
        f"# ln I = {a:.4f} + {b:.4f} sqrt(V/kV) (Schottky, the measured sweep) x {scale:.4f};",
        f"# p_perp ∝ V^{k:.3f} (ESRAY's alpha along the sweep). Noise floor 10 W per mode",
        "# (Fig. 3.6's floor is 10-100 W).",
    ]
    if spread:
        lines += [f"# rms alpha spread 8 percent: δv⊥/v⊥ = {dv:.4f} (alpha distribution), "
                  "16 phases per class.",
                  "# Long: about a day on the EliteDesk."]
    else:
        lines += ["# Cold beam. A few hours on one core."]
    lines += ["# Not run by CI (timedep/manual/):",
              f"#   nix run .#mugs-cli -- timedep timedep/manual/{name(spread)} --out results"]
    params = (f"voltage_v = {V_CATH_KV * 1e3:.1f}, current_a = {CURRENT_A}, alpha = {ALPHA}, "
              f"depression_v = {(V_CATH_KV - V_B_KV) * 1e3:.1f}, b_cavity_t = {B_T}")
    if spread:
        params += f", velocity_spread = {dv:.4f}"
    lines += [
        f'name = "MUGS-4 P3: W7-X SN6 EURIDICE start-up (Schlaich 2015){", spread" if spread else ""}"',
        'tube = "th1507"',
        f"b_t = {B_T}",
        f"t_end_ns = {T_END_NS:.0f}",
        "record_every = 20",
        f"perp_exponent = {k:.4f}",
        "rebuild_tol = 1e-3",
        "floor_w = 10.0",
        "n_electrons = 64",
    ]
    if spread:
        lines.append("spread_phases = 16")
    lines += [f"params = {{ {params} }}", "modes = [", *[f"  {m}," for m in modes()], "]", "",
              "[ramp]",
              "t_ns = [" + ", ".join(f"{x:.0f}" for x in t) + "]",
              "voltage_kv = [" + ", ".join(f"{x:.4f}" for x in v) + "]",
              "current_a = [" + ", ".join(f"{x:.4f}" for x in i) + "]", ""]
    return "\n".join(lines)


def main():
    for spread in (False, True):
        (ROOT / "timedep/manual" / name(spread)).write_text(text(spread), encoding="utf-8")
    print("wrote the cold and spread run files")


if __name__ == "__main__":
    main()
