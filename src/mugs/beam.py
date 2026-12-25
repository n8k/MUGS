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

from .constants import C, E_CHARGE, EPS_0, M_E, MC2_EV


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


def neutralise(voltage_v, depression_v, alpha, fraction):
    """(depression, alpha) in the cavity after ions remove ``fraction`` of the
    space-charge depression.

    The electrons' energy in the cavity rises by fraction x depression; the gun
    fixes their transverse momentum (adiabatic invariant, the field unchanged),
    so the pitch factor falls ([@kalaria2017phd] Sec. 4.2.1: beta_perp =
    gamma0 beta_perp0 / gamma_eff). ``depression_v`` and ``alpha`` describe the
    unneutralised beam (a short pulse).
    """
    if not 0.0 <= fraction <= 1.0:
        raise ValueError(f"neutralisation {fraction} is not a fraction in [0, 1]")
    if fraction == 0.0:
        return float(depression_v), float(alpha)
    t_old = voltage_v - depression_v
    t_new = voltage_v - (1.0 - fraction) * depression_v
    p_perp, _ = split_momentum(t_old, alpha)
    p_par = np.sqrt(momentum_from_kinetic(t_new) ** 2 - p_perp**2)
    return float((1.0 - fraction) * depression_v), float(p_perp / p_par)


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


def space_charge_depression(voltage_v, current_a, alpha, beam_radius_m, wall_radius_m,
                            iters=40, inner_radius_m=None):
    """Potential depression V_sc [V] of a thin annular beam in a round pipe.

    The beam's own charge lowers the potential on its radius by
    V_sc = I / (2 π ε0 v_par) · ln(R_wall / R_beam); the electrons' kinetic
    energy in the cavity is e(V − V_sc). v_par itself depends on V − V_sc, so
    the relation is iterated (a few steps: V_sc is ~7 % of V). Thin beam,
    no neutralisation by ions (short pulses); alpha is taken in the cavity.
    W7-X (81 kV, 40 A, alpha 1.3, 10.1 / 20.48 mm): 5.67 kV, against 5.7 kV
    in the published design table [@gantenbein_w7x_iaea].

    With ``inner_radius_m`` (a coaxial insert at the wall's potential) the
    logarithm becomes ln(R_wall/R_b) · ln(R_b/R_i) / ln(R_wall/R_i)
    [@rzesnicki2007fzka7299, Sec. 3.2.2]. FZK 140 GHz (87 kV, 50 A, alpha 1.27,
    10.0 / 29.81 / 8.13 mm): 1.64 kV, against Kern's 1.6 kV (10.7 kV without the
    insert: "over 10 kV") [@kern1996coaxial]; FZK 170 GHz (80 kV, 75 A, alpha 1.3,
    10 / 29.55 / 7.86 mm): 2.94 kV, against 3.3 kV [@rzesnicki2007fzka7299].
    """
    log = np.log(wall_radius_m / beam_radius_m)
    if inner_radius_m:
        log *= np.log(beam_radius_m / inner_radius_m) / np.log(wall_radius_m / inner_radius_m)
    vs = 0.0
    for _ in range(iters):
        b_par = beta_from_kinetic(voltage_v - vs) / np.sqrt(1 + alpha**2)
        vs = current_a / (2 * np.pi * EPS_0 * b_par * C) * log
    return float(vs)


def alpha_after_depression(alpha_gun, voltage_v, depression_v):
    """Cavity pitch factor when ``alpha_gun`` is quoted at the full energy eV.

    Space charge takes e·V_sc from the motion along the field: p_perp is kept
    (same B, magnetic moment) and p_par falls to sqrt(p(V − V_sc)^2 − p_perp^2).
    """
    p_perp, _ = split_momentum(voltage_v, alpha_gun)
    p_new = momentum_from_kinetic(voltage_v - depression_v)
    return float(p_perp / np.sqrt(p_new**2 - p_perp**2))
