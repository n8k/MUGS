"""Cavity waveguide modes: TE_{m,p} cutoff, caustic and beam coupling.

Physics
-------
A gyrotron cavity is a short, slightly tapered section of circular waveguide.
It is operated very close to the cutoff of one transverse-electric mode
TE_{m,p}: m = azimuthal index (number of field variations around the
circumference), p = radial index. Near cutoff the wave bounces almost
transversely, so it can interact with the gyrating electrons for a long time.

    cutoff frequency      f_c = chi'_{m,p} * c / (2 pi R)
    chi'_{m,p}            = p-th zero of J'_m (derivative of Bessel function)
    caustic radius        R_caus = m R / chi'_{m,p}  (field ~ 0 inside it)
    coupling factor       C = J_{m-/+s}^2(chi' R_b / R) / ((chi'^2 - m^2) J_m^2(chi'))

The beam radius R_b is chosen near a maximum of the coupling factor. MUGS-0
checks this against the real W7-X tube.

Sign conventions for co-/counter-rotating modes differ between references;
here "co" uses J_{m-s} and "counter" J_{m+s}.

Learning links: Pozar "Microwave Engineering" ch. 3 (circular waveguides)
[@pozar_microwave]; Nusinovich "Introduction to the Physics of Gyrotrons"
ch. 2-3 [@nusinovich2004introduction]; Kartikeyan, Borie & Thumm "Gyrotrons"
(Springer 2004) [@kartikeyan2004gyrotrons].
"""

from __future__ import annotations

import numpy as np
from scipy.special import jn, jnp_zeros

from .beam import beta_from_kinetic, gamma_from_kinetic
from .constants import C, E_CHARGE, M_E


def chi_prime(m, p):
    """p-th zero of the derivative of the Bessel function J_m."""
    return float(jnp_zeros(m, p)[-1])


def cutoff_frequency(m, p, radius):
    return chi_prime(m, p) * C / (2.0 * np.pi * radius)


def radius_for_cutoff(m, p, freq):
    return chi_prime(m, p) * C / (2.0 * np.pi * freq)


def caustic_radius(m, p, radius):
    return m * radius / chi_prime(m, p)


def coupling_factor(m, p, radius, beam_radius, s=1, rotation="co"):
    """Beam-wave coupling factor of TE_{m,p} at cyclotron harmonic s."""
    chi = chi_prime(m, p)
    order = m - s if rotation == "co" else m + s
    x = chi * np.asarray(beam_radius, dtype=float) / radius
    return jn(order, x) ** 2 / ((chi**2 - m**2) * jn(m, chi) ** 2)


def resonance_check(m, p, radius, length, t_ev, alpha, b, s=1):
    """Compare the cavity mode with the electron cyclotron resonance.

    Uses the lowest axial mode k_z ~ pi / length (crude: a real cavity's
    effective length differs from the flat section). Returns a dict with the
    cold-cavity frequency, the cyclotron frequency and the Doppler-shifted
    resonance mismatch.
    """
    f_cut = cutoff_frequency(m, p, radius)
    k_z = np.pi / length
    f_mode = np.sqrt(f_cut**2 + (C * k_z / (2 * np.pi)) ** 2)
    gamma = gamma_from_kinetic(t_ev)
    beta = beta_from_kinetic(t_ev)
    v_par = beta * C / np.sqrt(1 + alpha**2)
    omega = 2 * np.pi * f_mode
    omega_c = E_CHARGE * b / (gamma * M_E)
    return dict(
        f_cutoff=f_cut,
        f_mode=f_mode,
        f_cyclotron=omega_c / (2 * np.pi),
        omega_over_s_omega_c=omega / (s * omega_c),
        doppler_term=k_z * v_par / omega,
        mismatch=(omega - k_z * v_par - s * omega_c) / omega,
    )
