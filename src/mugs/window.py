"""W1: the output window as a lossy dielectric slab (MODEL.md §5.2a, §5.5; PROJECT.md R5d).

A plane wave at normal incidence on a disc of thickness d and complex relative
permittivity ε = ε_r (1 + i tan δ) (time convention e^{−iωt}, so a lossy
medium has Im n > 0 and e^{i n k₀ z} decays). The Fabry–Pérot (transfer-matrix)
solution for one layer in vacuum:

    n = √ε,  r₁ = (1 − n)/(1 + n),  φ = n k₀ d
    r = r₁ (1 − e^{2iφ}) / (1 − r₁² e^{2iφ})
    t = (1 − r₁²) e^{iφ} / (1 − r₁² e^{2iφ})
    R = |r|²,  T = |t|²,  A = 1 − R − T

A lossless disc is transparent (R = 0) when it is a whole number N of half
wavelengths thick in the material: f_N = N c / (2 d √ε_r).

The Gaussian output beam is treated as a plane wave (its waist, ≈ 22 mm at
W7-X, is many wavelengths). No temperature (W2): tan δ is a fixed input.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .constants import C

# CVD diamond at room temperature. Assumptions, not TH1507 measurements:
# MODEL.md §5.2a uses these to tune the 1.80 mm disc to its N = 4 resonance.
DIAMOND_EPS_R = 5.67
DIAMOND_TAN_DELTA = 2e-5


@dataclass
class SlabResult:
    reflected: np.ndarray      # R, power fraction
    transmitted: np.ndarray    # T
    absorbed: np.ndarray       # A = 1 − R − T


def slab(frequency_hz, thickness_m, eps_r=DIAMOND_EPS_R, tan_delta=DIAMOND_TAN_DELTA) -> SlabResult:
    """R, T, A of a lossy slab in vacuum at normal incidence; inputs broadcast."""
    f = np.asarray(frequency_hz, dtype=float)
    n = np.sqrt(eps_r * (1 + 1j * np.asarray(tan_delta, dtype=float)))
    r1 = (1 - n) / (1 + n)
    e2 = np.exp(2j * n * 2 * np.pi * f / C * thickness_m)
    den = 1 - r1**2 * e2
    r = r1 * (1 - e2) / den
    t = (1 - r1**2) * np.sqrt(e2) / den
    R, T = abs(r) ** 2, abs(t) ** 2
    return SlabResult(R, T, 1 - R - T)


def resonance_hz(thickness_m, eps_r=DIAMOND_EPS_R, order=1):
    """Frequency at which the lossless slab is ``order`` half wavelengths thick."""
    return order * C / (2 * thickness_m * np.sqrt(eps_r))


def nearest_resonance(frequency_hz, thickness_m, eps_r=DIAMOND_EPS_R):
    """(order N, f_N) of the transparent resonance nearest ``frequency_hz``."""
    spacing = resonance_hz(thickness_m, eps_r)
    order = max(1, int(round(frequency_hz / spacing)))
    return order, order * spacing
