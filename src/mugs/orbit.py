"""Single-electron orbit tracking with the relativistic Boris pusher.

Why this exists
---------------
`beam.adiabatic_alpha` and `Magnet.field_line_radius` are *theory*. This module
integrates the actual equation of motion

    d(gamma m v)/dt = q v x B

for one electron, so the theory can be checked against brute force. The Boris
scheme is the standard particle pusher used in particle-in-cell (PIC) codes: it
rotates the momentum exactly, so energy is conserved to round-off in a pure
magnetic field, even over millions of steps.

Learning links: Birdsall & Langdon "Plasma Physics via Computer Simulation"
(Boris pusher) [@birdsall_langdon]; Qin et al., Phys. Plasmas 20, 084503 (2013)
on why it works [@qin2013boris].
"""

from __future__ import annotations

import math

import numpy as np

from .beam import gamma_from_kinetic, split_momentum
from .constants import C, M_E, Q_ELECTRON

QM = Q_ELECTRON / M_E  # charge-to-mass ratio of the electron [C/kg]


def electron_on_field_line(magnet, r_gc, z, t_ev, alpha, phase=0.0):
    """Initial (position, u = gamma*v) for an electron whose guiding centre is
    at radius r_gc, height z, with kinetic energy t_ev and pitch factor alpha."""
    gc = np.array([r_gc, 0.0, z])
    b = magnet.field_xyz(gc)
    bmag = np.linalg.norm(b)
    bhat = b / bmag
    # Two unit vectors perpendicular to b
    e1 = np.cross(bhat, [0.0, 1.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(bhat, e1)
    p_perp, p_par = split_momentum(t_ev, alpha)
    p_vec = p_par * bhat + p_perp * (np.cos(phase) * e1 + np.sin(phase) * e2)
    u = p_vec / M_E                                   # u = gamma * v
    # Guiding centre R = x + (u x B) / (QM * B^2)  =>  solve for x
    x = gc - np.cross(u, b) / (QM * bmag**2)
    return x, u


def boris_push(x, u, b, dt):
    """One relativistic Boris step in a pure magnetic field (E = 0).

    Written out in Python floats: for 3-vectors, np.cross and np.dot cost far
    more in call overhead than in arithmetic, and the push runs ~10^4 times
    per orbit.
    """
    ux, uy, uz = float(u[0]), float(u[1]), float(u[2])
    c2 = C**2
    gamma = math.sqrt(1.0 + (ux * ux + uy * uy + uz * uz) / c2)
    f = QM * dt / (2.0 * gamma)
    tx, ty, tz = f * float(b[0]), f * float(b[1]), f * float(b[2])
    g = 2.0 / (1.0 + (tx * tx + ty * ty + tz * tz))
    sx, sy, sz = g * tx, g * ty, g * tz
    px, py, pz = ux + (uy * tz - uz * ty), uy + (uz * tx - ux * tz), uz + (ux * ty - uy * tx)
    nx, ny, nz = ux + (py * sz - pz * sy), uy + (pz * sx - px * sz), uz + (px * sy - py * sx)
    h = dt / math.sqrt(1.0 + (nx * nx + ny * ny + nz * nz) / c2)
    return (
        np.array([x[0] + nx * h, x[1] + ny * h, x[2] + nz * h]),
        np.array([nx, ny, nz]),
    )


def track(magnet, x0, u0, z_stop, steps_per_turn=40, b_max=None,
          record_every=20, max_steps=2_000_000):
    """Push an electron until it reaches z_stop (or turns back).

    The time step resolves the fastest gyration: dt = T_c(b_max) / steps_per_turn.
    Returns a dict of recorded arrays: t, x, u, b, gc (guiding centre),
    alpha (local pitch factor), gamma.
    """
    x, u = np.array(x0, dtype=float), np.array(u0, dtype=float)
    gamma0 = np.sqrt(1.0 + np.dot(u, u) / C**2)
    if b_max is None:
        b_max = float(np.max(np.abs(magnet.on_axis(np.linspace(x[2], z_stop, 400)))))
    t_c = 2.0 * np.pi * gamma0 * M_E / (abs(Q_ELECTRON) * b_max)
    dt = t_c / steps_per_turn
    direction = np.sign(z_stop - x[2])

    rec_t, rec_x, rec_u = [0.0], [x.copy()], [u.copy()]
    for n in range(1, max_steps + 1):
        b = magnet.field_xyz(x)
        x, u = boris_push(x, u, b, dt)
        if n % record_every == 0:
            rec_t.append(n * dt)
            rec_x.append(x.copy())
            rec_u.append(u.copy())
        if direction * (x[2] - z_stop) >= 0:
            break
        if direction * u[2] < 0:          # reflected by the magnetic mirror
            break
    rec_x, rec_u = np.array(rec_x), np.array(rec_u)
    return diagnostics(magnet, np.array(rec_t), rec_x, rec_u)


def diagnostics(magnet, t, x, u):
    """Guiding centre, local pitch factor and gamma along a recorded orbit."""
    b = magnet.field_xyz(x)
    b2 = np.sum(b * b, axis=-1)
    bhat = b / np.sqrt(b2)[:, None]
    u_par = np.sum(u * bhat, axis=-1)
    u_perp = np.linalg.norm(u - u_par[:, None] * bhat, axis=-1)
    gc = x + np.cross(u, b) / (QM * b2[:, None])
    gamma = np.sqrt(1.0 + np.sum(u * u, axis=-1) / C**2)
    return dict(
        t=t, x=x, u=u, b=b, gc=gc,
        gc_r=np.hypot(gc[:, 0], gc[:, 1]),
        alpha=u_perp / u_par,
        gamma=gamma,
    )


def initial_gamma(t_ev):
    return float(gamma_from_kinetic(t_ev))
