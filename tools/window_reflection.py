"""What a window reflection does to the MIT 140 GHz (1984) tube's field and frequency.

MUGS-3 with part of the output power sent back into the cavity: at the cavity's end the incoming
wave is Gamma times the outgoing one, |Gamma|^2 = R2, with the phase of a 0.8 m line to the window
[@kreischer1984frequency] and an unknown constant, which is scanned. An experiment on a copy of the
boundary condition; the solver itself has no reflection. research/NOTES_WINDOW_REFLECTION.md.

    python tools/window_reflection.py [--workers 2]        (about 15 minutes)
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

C = 2.99792458e8
LINE_M, GUIDE_M = 0.8, 11e-3            # cavity to window; radius of the 22 mm guide (1982 report)
MODES = {(4, 2): (9.2824, 127.4e9, 4.93), (2, 3): (9.9695, 136.75e9, 5.30)}     # chi, f [Hz], B [T]


def slab_reflectance(mode, thickness=5.54e-3, eps=3.82, radius=GUIDE_M):
    """Power reflected by a plain fused-quartz disc in the guide."""
    chi, f, _ = MODES[mode]
    k, kp = 2 * np.pi * f / C, chi / radius
    k1, k2 = np.sqrt(k**2 - kp**2), np.sqrt(eps * k**2 - kp**2)
    r, e = (k1 - k2) / (k1 + k2), np.exp(2j * k2 * thickness)
    return abs(r * (1 - e) / (1 - r**2 * e)) ** 2


def run(job):
    from mugs import beam, catalogue
    from mugs import selfconsistent as sc
    from mugs.chain import run_chain

    mode, r2, phase, current = job
    chi, f0, b = MODES[mode]
    plain = sc.shoot

    def k_par(omega):
        return np.sqrt((omega / C) ** 2 - (chi / GUIDE_M) ** 2)

    def shoot(st, omega, *args, **kw):
        out = plain(st, omega, *args, **kw)             # r = -(incoming / outgoing)
        turn = 2 * LINE_M * (k_par(np.asarray(omega, float)) - k_par(2 * np.pi * f0)) + phase
        out["r"] = out["r"] + np.broadcast_to(np.sqrt(r2) * np.exp(1j * turn), np.shape(out["r"]))
        return out

    p = replace(catalogue.preset("mit-140-te2-3").params, mode_m=mode[0], mode_p=mode[1],
                current_a=current, b_cavity_t=b)
    p = replace(p, depression_v=float(beam.space_charge_depression(
        p.voltage_v, current, p.alpha, p.beam_radius_m, p.cavity_radius_m)))
    sc.shoot = shoot
    try:
        r = run_chain(p, ("cavity", "interaction", "selfconsistent"))
    finally:
        sc.shoot = plain
    return job, r.scalars, r.arrays


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    for mode in MODES:
        print(f"TE{mode[0]},{mode[1]}: a quartz disc reflects {slab_reflectance(mode):.0%}")
    jobs = [((4, 2), 0, 0, 3.0)]
    jobs += [((4, 2), r2, ph, 3.0) for r2 in (0.05, 0.2) for ph in np.arange(6) * np.pi / 3]
    jobs += [((2, 3), 0, 0, 3.0)] + [((2, 3), 0.2, ph, 3.0) for ph in np.arange(4) * np.pi / 2]
    with ProcessPoolExecutor(a.workers) as ex:
        for (mode, r2, ph, _), s, arr in ex.map(run, jobs):
            b, f = np.array(arr["sc_b"]), np.array(arr["sc_frequency_hz"]) / 1e6
            print(f"TE{mode[0]},{mode[1]} R2 {r2:4.0%} phase {np.degrees(ph):3.0f}: best {s['sc_best_eta_el_b_t']:.4f} T, "
                  f"range {b[0]:.4f}-{b[-1]:.4f} T, {(f[-1] - f[0]) / (b[-1] - b[0]) / 1e3:.2f} MHz/mT", flush=True)


if __name__ == "__main__":
    main()
