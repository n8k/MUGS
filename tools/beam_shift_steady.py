"""Steady single-mode W7-X SN6 with a displaced beam, independent of ``timedep``'s shift code.

    PYTHONPATH=src python tools/beam_shift_steady.py --kv 82 84 86.05 87.62 --shifts 0 0.7 0.8 0.9

Each beamlet is put at its true distance R from the cavity axis and couples to TE28,8 with the real factor
J27(k R) / J27(k R_b): no angular phases, no sum over harmonics, no time steps, its own integrator and root
finder. The beam, cavity wall and coupling constant are MUGS's. Checks the frequency and power that
tools/beam_shift.py gives before the switch (research/NOTES_MUGS4.md, 2027-01-02).
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import root
from scipy.special import jnp_zeros, jv

sys.path.insert(0, str(Path(__file__).resolve().parent))

C, E, ME = 299792458.0, 1.602176634e-19, 9.1093837015e-31
ELL, CHI = 27, jnp_zeros(28, 8)[-1]         # TE28,8 co: couples with J_(m-1)
B_T = 5.604


def sn6_setup(kv):
    """MUGS's Setup of TE28,8 with SN6's beam at this cathode voltage, as tools/sn6_mode_switch.py."""
    import schlaich2015_startup_run as sn6
    import sn6_mode_switch as sw

    from mugs import timedep as td

    _, b, k = sn6.fits()
    amps = sn6.CURRENT_A * np.exp(b * (np.sqrt(kv) - np.sqrt(sn6.V_CATH_KV)))
    gun = td.modes_gun_for(sw.params(0.0, B_T), [], perp_exponent=k, n_electrons=64, spread_phases=None)
    return gun[1](gun[0].beam(kv * 1e3, amps))[0]


def _outgoing(k2):
    return np.sqrt(k2 + 0j) if k2.real >= 0 else 1j * np.sqrt(-k2 + 0j)


def shot(st, f_hz, eps, shift_m, b_t=B_T, n_phase=48, n_angle=40):
    """(reflection at the output, power leaving the cavity [W]) from a gun-end amplitude."""
    beam, w = st.beam, 2 * np.pi * f_hz
    k0, s = w / C, beam.beta_perp**2 * w / (2 * beam.beta_par * C)
    big_k = 2 * k0**2 * np.sqrt(np.pi / 8) * st.k_const * (2 * np.pi / k0) * beam.current_a / s
    delta = 2 * (1 - E * b_t / (beam.gamma * ME) / w) / beam.beta_perp**2
    psi = 2 * np.pi * (np.arange(n_angle) + 0.5) / n_angle
    r = np.sqrt(shift_m**2 + beam.radius_m**2 + 2 * shift_m * beam.radius_m * np.cos(psi))
    kt = CHI / st.coupling_radius
    g = (jv(ELL, kt * r) / jv(ELL, kt * beam.radius_m))[:, None]
    a = np.broadcast_to(np.exp(2j * np.pi * np.arange(n_phase) / n_phase), (n_angle, n_phase))
    k2 = (k0**2 - (CHI / st.radius) ** 2 + 1j * k0**2 / st.q_ohmic) / s**2
    A, P = complex(eps), -1j * _outgoing(k2[0]) * eps
    flux_in, h = (np.conj(A) * P).imag, (st.z[2] - st.z[0]) * s

    def rhs(y, q):
        A, P, a = y
        return P, big_k * (g * a).mean() - q * A, 1j * a * (delta - 1 + abs(a) ** 2) - 1j * A * g

    y = (A, P, a)
    for i in range((st.z.size - 1) // 2):
        k1 = rhs(y, k2[2 * i])
        k_2 = rhs([u + h / 2 * v for u, v in zip(y, k1)], k2[2 * i + 1])
        k3 = rhs([u + h / 2 * v for u, v in zip(y, k_2)], k2[2 * i + 1])
        k4 = rhs([u + h * v for u, v in zip(y, k3)], k2[2 * i + 2])
        y = [u + h / 6 * (p + 2 * q + 2 * r + t) for u, p, q, r, t in zip(y, k1, k_2, k3, k4)]
    A, P, a = y
    k_out = _outgoing(k2[-1])
    eta = 1 - (abs(a) ** 2).mean()
    from_beam = float(beam.electronic_efficiency(eta)) * beam.voltage_v * beam.current_a
    power = from_beam * ((np.conj(A) * P).imag - flux_in) / (big_k / 2 * eta)
    return (P - 1j * k_out * A) / (P + 1j * k_out * A), power


def steady(st, shifts_mm, step_mm=0.1, **kw):
    """{shift: (frequency [Hz], power [W])}, followed from MUGS-3's centred state."""
    from mugs import selfconsistent as sc

    f0 = st.omega_cold / (2 * np.pi)
    starts = [(f0 + df, np.exp(e)) for df in (-3e7, 0.0) for e in (-13, -12, -11, -10)]
    best = max((x for x in sc.solve_many(st, [B_T] * len(starts), starts) if x.converged), key=lambda x: x.power_rf_w)
    f, eps, out = best.frequency_hz, best.eps, {}
    path = np.arange(0.0, max(shifts_mm) + step_mm / 2, step_mm)
    for d in sorted({round(float(x), 6) for x in (*path, *shifts_mm)}):
        def fun(x, f=f, eps=eps, d=d):
            r, _ = shot(st, f + 1e7 * x[0], eps * np.exp(x[1]), d * 1e-3, **kw)
            return [r.real, r.imag]

        o = root(fun, [0.0, 0.0], tol=1e-9, options=dict(eps=1e-5))
        if np.hypot(*o.fun) > 1e-7:
            raise RuntimeError(f"no steady state at {d} mm")
        f, eps = f + 1e7 * o.x[0], eps * np.exp(o.x[1])
        out[d] = (f, shot(st, f, eps, d * 1e-3, **kw)[1])
    return {d: out[round(float(d), 6)] for d in shifts_mm}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kv", type=float, nargs="+", default=[82.0, 84.0, 86.05, 87.62])
    ap.add_argument("--shifts", type=float, nargs="+", default=[0.0, 0.7, 0.8, 0.9], help="mm")
    a = ap.parse_args(argv)
    for kv in a.kv:
        for d, (f, p) in steady(sn6_setup(kv), a.shifts).items():
            print(f"{kv:6.2f} kV  {d:.1f} mm  {f / 1e9:.4f} GHz  {p / 1e3:.0f} kW")


if __name__ == "__main__":
    main()
