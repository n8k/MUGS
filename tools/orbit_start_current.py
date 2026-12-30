"""Lowest start current from full electron orbits in the exact fields of a cold cavity mode.

A check of ``interaction.start_current_amps`` that shares none of its equations: RK4 orbits
(relativistic, guiding centres on a ring, all gyrophases and wave phases) through the TE field of
the cold profile f(z), E = f z x grad(psi) and B from Faraday's law, against the power the mode
sends out. The field shape is fixed, as in MUGS-2. research/NOTES_START_CURRENT_ORBITS.md.

    python tools/orbit_start_current.py [catalogue id ...]        (about a minute each)
"""

import argparse

import numpy as np
from scipy.special import jnp_zeros, jv, jvp

C, E, M0, MU0 = 2.99792458e8, 1.602176634e-19, 9.1093837e-31, 4e-7 * np.pi


def mean_loss(z, f, omega, m, p, wall, volts, alpha, rb, b_t, amp, steps, n_gyro, n_wave):
    """Mean loss of gamma per electron at each field ``b_t`` [T]; ``amp`` scales the wave."""
    df = np.gradient(f, z)
    chi = jnp_zeros(m, p)[-1]
    g0 = 1 + volts * E / (M0 * C * C)
    uz0 = np.sqrt(g0**2 - 1) / np.sqrt(1 + alpha**2)
    up, w = alpha * uz0, omega.real
    gyro, wave, b = (a.ravel() for a in np.meshgrid(
        2 * np.pi * (np.arange(n_gyro) + 0.5) / n_gyro, 2 * np.pi * np.arange(n_wave) / n_wave,
        b_t, indexing="ij"))
    zi = np.linspace(z[0], z[-1], 6000)
    fi, dfi = (np.interp(zi, z, a.real) + 1j * np.interp(zi, z, a.imag) for a in (f, df))
    ki, h, q = np.interp(zi, z, chi / wall), zi[1] - zi[0], -E / (M0 * C)

    def rhs(s, t):
        x, y, zz, ux, uy, uz = s
        a = np.clip((zz - zi[0]) / h, 0, zi.size - 1.001)
        i = a.astype(int)
        a = a - i
        ff, dd, k = (v[i] * (1 - a) + v[i + 1] * a for v in (fi, dfi, ki))
        r, th = np.hypot(x, y), np.arctan2(y, x)
        ph = amp * np.exp(1j * (m * th - w * t + wave)) * (zz < zi[-1])
        dr, dth = k * jvp(m, k * r), 1j * m * jv(m, k * r) / r          # grad psi
        er, et = (-dth * ff * ph).real, (dr * ff * ph).real
        br, bt = (-dr * dd * ph / (1j * w)).real, (-dth * dd * ph / (1j * w)).real
        bz = (-(k**2) * jv(m, k * r) * ff * ph / (1j * w)).real + b
        co, si = x / r, y / r
        ex, ey, bx, by = er * co - et * si, er * si + et * co, br * co - bt * si, br * si + bt * co
        g = np.sqrt(1 + ux * ux + uy * uy + uz * uz)
        vx, vy, vz = ux * C / g, uy * C / g, uz * C / g
        return np.array([vx, vy, vz, q * (ex + vy * bz - vz * by), q * (ey + vz * bx - vx * bz),
                         q * (vx * by - vy * bx)])

    rl, dt, t = up * M0 * C / (E * b), 2 * np.pi / w / steps, 0.0
    s = np.array([rb + rl * np.cos(gyro), rl * np.sin(gyro), np.full_like(b, z[0]),
                  -up * np.sin(gyro), up * np.cos(gyro), np.full_like(b, uz0)])
    while s[2].min() < z[-1]:
        k1 = rhs(s, t)
        k2 = rhs(s + dt / 2 * k1, t + dt / 2)
        k3 = rhs(s + dt / 2 * k2, t + dt / 2)
        k4 = rhs(s + dt * k3, t + dt)
        s, t = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4), t + dt
    loss = g0 - np.sqrt(1 + (s[3:] ** 2).sum(0))
    return loss.reshape(n_gyro, n_wave, -1).mean((0, 1))


def start_current(z, f, omega, m, p, wall, volts, alpha, rb, b_t, amp=300.0, steps=60,
                  n_gyro=16, n_wave=16):
    """Start current [A] at each field; inf without gain. The drift of a run without a wave is
    taken off, or it would swamp the loss in a weak one."""
    args = (z, f, omega, m, p, wall, volts, alpha, rb, b_t)
    loss = (mean_loss(*args, amp, steps, n_gyro, n_wave) - mean_loss(*args, 1e-6, steps, 4, 2))
    chi = jnp_zeros(m, p)[-1]
    area = np.pi * (chi**2 - m**2) * jv(m, chi) ** 2                    # integral of |grad psi|^2
    out = np.imag(np.conj(f) * np.gradient(f, z))[-5] / (2 * omega.real * MU0) * area * amp**2
    with np.errstate(divide="ignore"):
        return np.where(loss > 0, out / (loss * M0 * C * C / E), np.inf)


def main(argv=None):
    from mugs import catalogue, cavity
    from mugs.chain import run_chain

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tubes", nargs="*", default=["th1507", "mit-110-te22-6", "caep-140-te7-3", "mit-140-te2-3"])
    for tube in ap.parse_args(argv).tubes:
        p = catalogue.preset(tube).params
        r = run_chain(p, ("cavity", "interaction"))
        s, a = r.scalars, r.arrays
        prof = cavity.CavityProfile(np.array(a["profile_z"]), np.array(a["profile_r"]))
        md = cavity.refine_mode(prof, p.mode_m, p.mode_p, s["cavity_frequency_hz"], s["cavity_q_diffractive"])
        b = s["min_start_current_b_t"] * (1 + 0.0033 * np.arange(-4, 5))
        full = start_current(md.z, md.f, md.omega, p.mode_m, p.mode_p, prof.radius(md.z),
                             p.voltage_v - p.depression_v, p.alpha, p.beam_radius_m, b, amp=100.0, n_gyro=24)
        ist = np.array(a["int_ist_co"])
        ok = np.isfinite(ist)
        print(tube, "\n  B [T]      ", b.round(4), "\n  orbits [A] ", full.round(2),
              "\n  MUGS-2 [A] ", np.interp(b, np.array(a["ist_b"])[ok], ist[ok]).round(2), flush=True)


if __name__ == "__main__":
    main()
