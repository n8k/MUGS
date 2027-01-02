"""Where does W7-X tube SN6 leave TE28,8? MUGS-4 along the measured voltage sweep.

[@schlaich2015timedependent Figs. 3.1, 3.3, 5.7]: at 5.604 T the measured tube runs in TE28,8 up to a
cathode voltage of 87.7 kV and in a mode near 137.5 GHz (TE27,8, the thesis thinks) at 88.3 kV. KIT's
codes keep TE28,8. Current and alpha follow the voltage as in tools/schlaich2015_startup_run.py.

    python tools/sn6_mode_switch.py slow [--spread 0.08] [--modes few|all] [--from 80 --to 92 --rate 5] [--alpha-scale 1.1]
    python tools/sn6_mode_switch.py pulse --kv 88.3       (start from 25 kV over 2 us, as the thesis)

`slow` starts in TE28,8 and raises the voltage at --rate V/ns. Writes a CSV with --csv.
"""

import argparse
import csv
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schlaich2015_startup_run as sn6  # noqa: E402

FEW = [(27, 8, "co"), (29, 8, "co"), (28, 7, "co"), (27, 8, "counter"), (25, 9, "counter")]


def table_3_2():
    out = []
    for s in sn6.TABLE_3_2:
        m, p = s[1:].split(",")
        out.append((int(m), int(p), "co" if s[0] == "-" else "counter"))
    return out


def params(spread, b_t=sn6.B_T, alpha=sn6.ALPHA):
    from mugs import catalogue

    p = replace(catalogue.preset("th1507").params, voltage_v=sn6.V_CATH_KV * 1e3, current_a=sn6.CURRENT_A,
                alpha=alpha, depression_v=(sn6.V_CATH_KV - sn6.V_B_KV) * 1e3, b_cavity_t=b_t)
    return replace(p, velocity_spread=spread / (1 + alpha**2)) if spread else p


def run(p, modes, t_ns, kv, seed_first, floor_w=10.0, record_every=50, n_electrons=64,
        rebuild_tol=1e-3, dt_fraction=0.1, shift_m=0.0):
    from mugs import timedep as td

    a, b, k = sn6.fits()
    v = np.asarray(kv, float)
    amps = sn6.CURRENT_A * np.exp(b * (np.sqrt(v) - np.sqrt(sn6.V_CATH_KV)))
    kw = dict(n_electrons=n_electrons, spread_phases=16 if p.velocity_spread else None)
    pairs = td.setups_for(p, modes, **kw)
    sts0 = [st for st, _ in pairs]
    seeds = [td.seed_profile(st, cp, seed_first if i == 0 else 1e-3) for i, (st, cp) in enumerate(pairs)]
    dt = min(td._field_time(s, td._Grid(s, s.omega_cold), A) for s, A in zip(sts0, seeds)) * dt_fraction
    gun = td.modes_gun_for(p, modes, perp_exponent=k, **kw)
    sts = gun[1](gun[0].beam(v[0] * 1e3, amps[0]))
    seeds = [td._regrid(s0.z, A, s.z) for s0, s, A in zip(sts0, sts, seeds)]
    t = tuple(1e-9 * np.asarray(t_ns, float))
    ramp = td.Ramp(t=t, voltage_v=tuple(1e3 * v), current_a=tuple(amps))
    return td.run_modes(sts, p.b_cavity_t, t[-1], seeds, dt_s=dt, ramp=ramp, gun=gun, floor_w=floor_w,
                        rebuild_tol=rebuild_tol, record_every=record_every, progress_every=5000,
                        shift_m=shift_m)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("kind", choices=("slow", "pulse"))
    ap.add_argument("--spread", type=float, default=0.0, help="rms relative spread of alpha")
    ap.add_argument("--modes", choices=("few", "all"), default="few")
    ap.add_argument("--from", dest="v0", type=float, default=80.0)
    ap.add_argument("--to", dest="v1", type=float, default=92.0)
    ap.add_argument("--rate", type=float, default=5.0, help="V/ns")
    ap.add_argument("--kv", type=float, default=88.3)
    ap.add_argument("--field", type=float, default=sn6.B_T)
    ap.add_argument("--alpha-scale", type=float, default=1.0,
                    help="factor on alpha 1.34 at 82.3 kV; the voltage rule carries it on")
    ap.add_argument("--csv")
    a = ap.parse_args(argv)
    modes = FEW if a.modes == "few" else table_3_2()
    if a.kind == "slow":
        t = [0.0, 150.0, 150.0 + abs(a.v1 - a.v0) * 1e3 / a.rate]
        kv, seed = [a.v0, a.v0, a.v1], 0.1
    else:
        ramp = np.linspace(0, 2000, 41)
        t, kv = [*ramp, 2500.0], [*(25.0 + (a.kv - 25.0) * ramp / 2000), a.kv]
        seed = 1e-3
    ms = run(params(a.spread, a.field, sn6.ALPHA * a.alpha_scale), modes, t, kv, seed)
    n = len(ms.t)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["t_ns", "v_cathode_kv", "f_strongest_ghz", *(f"{x} kW" for x in ms.labels)])
            for i in range(n):
                j = int(np.argmax(ms.power_diffracted_w[i]))
                w.writerow([f"{ms.t[i] * 1e9:.2f}", f"{ms.voltage_v[i] / 1e3:.4f}",
                            f"{ms.frequency_hz[i, j] / 1e9:.4f}", *(f"{x / 1e3:.3f}" for x in ms.power_diffracted_w[i])])
    last = None
    for i in range(n):
        kv_i, j = ms.voltage_v[i] / 1e3, int(np.argmax(ms.power_diffracted_w[i]))
        if j != last or i == n - 1 or int(2 * kv_i) != int(2 * ms.voltage_v[i - 1] / 1e3):
            print(f"{ms.t[i] * 1e9:7.0f} ns {kv_i:6.2f} kV  {ms.labels[j]:9s} {ms.frequency_hz[i, j] / 1e9:.3f} GHz  "
                  + " ".join(f"{x / 1e3:.0f}" for x in ms.power_diffracted_w[i]))
        last = j
    print("modes:", " ".join(ms.labels))


if __name__ == "__main__":
    main()
