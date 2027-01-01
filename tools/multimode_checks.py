"""Two multimode checks (research/NOTES_MUGS4.md, "Three checks"):

fzk   FZK 140 GHz coaxial TE28,16 (kern1996coaxial ch. 7) against its neighbours:
      50 -> 87 kV in 300 ns, held to 450 ns, then on to 97 kV at 850 ns, or
      (--overshoot KV) up to KV for 100 ns and back to 87 kV.
mit   the MIT 110 GHz tube with the V-2003 and V-2005 cavities and the same beam:
      60 -> 96 kV in 300 ns, held to 330 ns.

    python tools/multimode_checks.py fzk --b 5.62 [--depression 0] [--spread] [--overshoot 91]
    python tools/multimode_checks.py mit --b 4.41 --cavity v2003 [--floor 10] [--rb 10.02]

One run takes about 10 minutes on one core.
"""

import argparse
from dataclasses import replace

import numpy as np

FZK = [(27, 16, "co"), (29, 16, "co"), (25, 17, "counter"), (26, 17, "counter")]
MIT = [(21, 6, "co"), (23, 6, "co"), (20, 7, "counter"), (19, 7, "counter")]
NS = 1e-9


def _cache_coax():
    """Coupling and wall loss of a coaxial mode do not change with the voltage, but
    every beam rebuild computes them again (0.6 s for five modes)."""
    from mugs import coax

    def memo(f):
        seen = {}

        def g(*a, **k):
            key = repr((a, sorted(k.items())))
            if key not in seen:
                seen[key] = f(*a, **k)
            return seen[key]
        return g

    coax.ohmic_q, coax.coupling_factor = memo(coax.ohmic_q), memo(coax.coupling_factor)


def run(p, modes, t_ns, kv, floor_w=10.0, rebuild_tol=1e-3, **kw):
    """``timedep.run_modes`` through a voltage history at constant current."""
    from mugs import timedep as td

    gun = td.modes_gun_for(p, modes, **kw)
    pairs = td.setups_for(p, modes, **kw)
    seeds = [td.seed_profile(st, cp, 1e-3) for st, cp in pairs]
    dt = min(td._field_time(st, td._Grid(st, st.omega_cold), A)
             for (st, _), A in zip(pairs, seeds)) * 0.1
    t, v = tuple(x * NS for x in t_ns), tuple(x * 1e3 for x in kv)
    sts = gun[1](gun[0].beam(v[0], p.current_a))
    A0s = [td._regrid(st.z, A, new.z) for (st, _), A, new in zip(pairs, seeds, sts)]
    return td.run_modes(sts, p.b_cavity_t, t[-1], A0s, dt_s=dt, ramp=td.Ramp(t=t, voltage_v=v),
                        gun=gun, record_every=20, floor_w=floor_w, rebuild_tol=rebuild_tol)


def report(ms, t_ns):
    for q in t_ns:
        i = int(np.argmin(abs(ms.t - q * NS)))
        print(f"{ms.t[i] / NS:5.0f} ns {ms.voltage_v[i] / 1e3:5.1f} kV  " + "  ".join(
            f"{lab} {x / 1e6:.3f} MW" for lab, x in zip(ms.labels, ms.power_w[i]) if x > 2e3))
    last = None
    for i, w in enumerate(ms.power_w):
        k = int(np.argmax(w))
        if w[k] > 5e4 and k != last:
            print(f"strongest from {ms.voltage_v[i] / 1e3:.1f} kV ({ms.t[i] / NS:.0f} ns): {ms.labels[k]}")
            last = k


def main(argv=None):
    from mugs import catalogue

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("case", choices=["fzk", "mit"])
    ap.add_argument("--b", type=float, required=True, help="cavity field [T]")
    ap.add_argument("--depression", type=float, default=1600.0, help="fzk: depression [V]")
    ap.add_argument("--spread", action="store_true", help="fzk: the preset's spread, not a cold beam")
    ap.add_argument("--overshoot", type=float, help="fzk: peak voltage [kV]")
    ap.add_argument("--cavity", choices=["v2003", "v2005"], default="v2003")
    ap.add_argument("--rb", type=float, default=10.02, help="mit: beam radius [mm]")
    ap.add_argument("--floor", type=float, default=10.0, help="noise floor per mode [W]")
    ap.add_argument("--alpha-scale", type=float, default=1.0, help="factor on alpha (at 87 kV for fzk)")
    a = ap.parse_args(argv)
    if a.case == "fzk":
        _cache_coax()
        p = replace(catalogue.preset("fzk-coax-140").params, b_cavity_t=a.b,
                    depression_v=a.depression)
        p = replace(p, alpha=p.alpha * a.alpha_scale)
        kw = dict(spread_phases=8) if a.spread else dict(n_electrons=32)
        p = p if a.spread else replace(p, velocity_spread=0.0)
        t, v = [0, 300, 450, 850], [50, 87, 87, 97]
        if a.overshoot:
            t, v = [0, 300, 340, 440, 480, 580], [50, 87, a.overshoot, a.overshoot, 87, 87]
        ms = run(p, FZK, t, v, a.floor, **kw)
    else:
        p = replace(catalogue.preset("mit-110-te22-6").params, alpha=1.45 * a.alpha_scale, b_cavity_t=a.b,
                    beam_radius_m=a.rb * 1e-3)
        if a.cavity == "v2005":
            q = catalogue.preset("mit-110-te22-6-v2005").params
            p = replace(p, cavity_profile_m=q.cavity_profile_m, cavity_radius_m=q.cavity_radius_m,
                        cavity_length_m=q.cavity_length_m)
        t, v = [0, 300, 330], [60, 96, 96]
        ms = run(p, MIT, t, v, a.floor, rebuild_tol=1e-4, spread_phases=8)
    report(ms, t[1:])


if __name__ == "__main__":
    main()
