"""Electron beam kinematics: relativity, cyclotron motion, adiabatic compression.

Physics
-------
A gyrotron electron spirals around a magnetic field line. Its velocity splits
into v_perp (the gyration, which carries the energy the gyrotron extracts) and
v_par (drift along the axis). Their ratio is the pitch factor alpha.

Key relations (gamma = relativistic factor, B in tesla):

    gamma          = 1 + T / (m c^2)                kinetic energy T
    f_c            = e B / (2 pi gamma m)            cyclotron frequency (~28 GHz/T / gamma)
    r_L            = p_perp / (e B)                  Larmor (gyration) radius
    alpha          = p_perp / p_par

Adiabatic compression: when B changes slowly compared with one gyration
("slowly" = over many Larmor radii and periods), the magnetic moment

    p_perp^2 / B  = const        (relativistic first adiabatic invariant)

is conserved, and with no electric field the total momentum p is constant too.
So as B rises from gun to cavity, p_perp grows like sqrt(B), p_par shrinks and
alpha increases. If p_perp would exceed p the electron is reflected (a
"magnetic mirror"), which is why alpha cannot be pushed arbitrarily high.

Learning links: Chen "Introduction to Plasma Physics" ch. 2 (single-particle
motion, adiabatic invariants, magnetic mirrors) [@chen_plasma]; any
special-relativity text for gamma and relativistic momentum.
"""

from __future__ import annotations

import numpy as np

from .constants import C, E_CHARGE, M_E, MC2_EV


def gamma_from_kinetic(t_ev):
    """Relativistic factor for kinetic energy t_ev [eV]."""
    return 1.0 + np.asarray(t_ev, dtype=float) / MC2_EV


def momentum_from_kinetic(t_ev):
    """Momentum magnitude p [kg m/s] for kinetic energy t_ev [eV]."""
    g = gamma_from_kinetic(t_ev)
    return M_E * C * np.sqrt(g**2 - 1.0)


def beta_from_kinetic(t_ev):
    """v / c for kinetic energy t_ev [eV]."""
    g = gamma_from_kinetic(t_ev)
    return np.sqrt(1.0 - 1.0 / g**2)


def cyclotron_frequency(b, t_ev):
    """Relativistic electron cyclotron frequency f_c [Hz]."""
    return E_CHARGE * np.asarray(b, dtype=float) / (
        2.0 * np.pi * gamma_from_kinetic(t_ev) * M_E
    )


def split_momentum(t_ev, alpha):
    """(p_perp, p_par) [kg m/s] from kinetic energy and pitch factor."""
    p = momentum_from_kinetic(t_ev)
    p_par = p / np.sqrt(1.0 + np.asarray(alpha, dtype=float) ** 2)
    return alpha * p_par, p_par


def larmor_radius(b, t_ev, alpha):
    """Larmor radius r_L [m]."""
    p_perp, _ = split_momentum(t_ev, alpha)
    return p_perp / (E_CHARGE * np.asarray(b, dtype=float))


def adiabatic_alpha(alpha_ref, b_ref, b):
    """Pitch factor at field b, given alpha_ref at b_ref (energy constant).

    Uses p_perp^2 / B = const and p = const. Returns NaN where the electron
    would be magnetically reflected (p_perp > p).
    """
    alpha_ref = np.asarray(alpha_ref, dtype=float)
    frac_perp_ref = alpha_ref**2 / (1.0 + alpha_ref**2)      # (p_perp/p)^2 at ref
    frac_perp = frac_perp_ref * np.asarray(b, dtype=float) / b_ref
    with np.errstate(invalid="ignore", divide="ignore"):
        alpha = np.sqrt(frac_perp / (1.0 - frac_perp))
    return np.where(frac_perp < 1.0, alpha, np.nan)


def mirror_field(alpha_ref, b_ref):
    """Field at which an electron with alpha_ref at b_ref is reflected."""
    alpha_ref = np.asarray(alpha_ref, dtype=float)
    return b_ref * (1.0 + alpha_ref**2) / alpha_ref**2


def paraxial_beam_radius(r_ref, b_ref, b):
    """Guiding-centre radius under flux conservation, near-axis approximation.

    B * r^2 = const. (magnet.Magnet.field_line_radius gives the exact version.)
    """
    return r_ref * np.sqrt(b_ref / np.asarray(b, dtype=float))
