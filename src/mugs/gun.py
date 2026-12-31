"""Magnetron injection gun, level G1: adiabatic theory (docs/MODEL.md 1.5).

The field E_c at the emitter gives an electron starting at rest the perpendicular momentum
p⊥ = m E_c cos φ / B_c [@kimura1997phd, Eq. 2.89]. p⊥²/B is then conserved up to the cavity,
where the beam's energy fixes the rest: α = p⊥/p∥.

How far to trust it (research/NOTES_GUN_G1.md): the beam radius to 3 percent; p⊥ about 10
percent low for the two diode guns with a published gap, which is a third in α, since
dα/α = (1 + α²) dp⊥/p⊥. So α from the dimensions alone is a rough guide. ``calibrated`` fixes
the scale at one known operating point. A gun designed to be non-adiabatic (MIT 170 GHz) is
outside the theory: the report's ``needed`` field shows it.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from .beam import momentum_from_kinetic, space_charge_depression
from .constants import E_CHARGE, M_E


@dataclass(frozen=True)
class MagnetronInjectionGeometry:
    """One gun. ``gap_m`` is the cathode-anode distance perpendicular to the emitter; for a
    triode the anode is the modulation anode. ``field_factor`` scales the gap formula's field."""

    emitter_radius_m: float
    cathode_angle_deg: float
    gap_m: float | None = None
    emitter_width_m: float | None = None
    gun_type: str = "diode"
    field_factor: float = 1.0

    def __post_init__(self):
        if self.gun_type not in ("diode", "triode"):
            raise ValueError("gun_type is 'diode' or 'triode'")
        if not 0 <= self.cathode_angle_deg < 90:
            raise ValueError("cathode_angle_deg must be in [0, 90)")
        if min(self.emitter_radius_m, self.gap_m or 1.0, self.field_factor) <= 0:
            raise ValueError("lengths and field_factor must be > 0")


@dataclass(frozen=True)
class MagnetronInjectionReport:
    """The beam in the cavity. ``alpha`` is infinite where the electrons would be mirrored back."""

    alpha: float
    beam_radius_m: float           # guiding centres
    guiding_centre_width_m: float | None
    larmor_radius_m: float
    cathode_field_v_per_m: float
    depression_v: float

    @property
    def mirrored(self) -> bool:
        return not np.isfinite(self.alpha)


def cathode_field(geometry: MagnetronInjectionGeometry, gap_voltage_v):
    """Field on a conical emitter facing a coaxial cone [V/m] [@kimura1997phd, Eq. 2.90]."""
    g = geometry
    if g.gap_m is None:
        raise ValueError("the gap is not known: give the cathode field")
    curvature = np.cos(np.radians(g.cathode_angle_deg)) / g.emitter_radius_m
    return g.field_factor * gap_voltage_v * curvature / np.log1p(g.gap_m * curvature)


def cavity_beam(geometry, voltage_v, b_gun_t, b_cavity_t, *, gap_voltage_v=None, field_v_per_m=None,
                current_a=0.0, wall_radius_m=None) -> MagnetronInjectionReport:
    """The beam in the cavity. ``voltage_v`` is the accelerating voltage; a diode's gap has all of it,
    a triode needs ``gap_voltage_v``. ``field_v_per_m`` replaces the gap formula. With
    ``wall_radius_m`` the energy is lowered by the beam's space charge in the cavity."""
    g = geometry
    if field_v_per_m is None:
        if gap_voltage_v is None:
            if g.gun_type == "triode":
                raise ValueError("a triode needs gap_voltage_v (modulation anode to cathode)")
            gap_voltage_v = voltage_v
        field_v_per_m = cathode_field(g, gap_voltage_v)
    phi, squeeze = np.radians(g.cathode_angle_deg), np.sqrt(b_gun_t / b_cavity_t)
    p_perp = M_E * field_v_per_m * np.cos(phi) / b_gun_t / squeeze
    larmor = p_perp / (E_CHARGE * b_cavity_t)
    radius = float(np.hypot(g.emitter_radius_m * squeeze, larmor))       # Eq. 2.94

    def alpha_at(dep):
        p = momentum_from_kinetic(voltage_v - dep)
        return float(p_perp / np.sqrt(p**2 - p_perp**2)) if p_perp < p else np.inf

    dep, alpha = 0.0, alpha_at(0.0)
    if wall_radius_m and current_a > 0:
        for _ in range(100):
            if not np.isfinite(alpha):
                break
            last, dep = dep, float(space_charge_depression(voltage_v, current_a, alpha, radius, wall_radius_m))
            alpha = alpha_at(dep)
            if abs(dep - last) < 1e-3:
                break
        else:
            alpha = np.inf         # the depression runs away: no steady beam
    width = None if g.emitter_width_m is None else float(g.emitter_width_m * np.sin(phi) * squeeze)   # Eq. 2.96
    return MagnetronInjectionReport(alpha, radius, width, float(larmor), float(field_v_per_m), dep)


def needed_field(geometry, alpha, voltage_v, b_gun_t, b_cavity_t, *, depression_v=0.0):
    """The cathode field that adiabatic theory needs for ``alpha`` in the cavity [V/m]."""
    p_perp = momentum_from_kinetic(voltage_v - depression_v) * alpha / np.hypot(1.0, alpha)
    return float(p_perp * np.sqrt(b_gun_t / b_cavity_t) * b_gun_t / M_E / np.cos(np.radians(geometry.cathode_angle_deg)))


def calibrated(geometry, alpha, voltage_v, b_gun_t, b_cavity_t, *, gap_voltage_v=None, depression_v=0.0):
    """The same gun with ``field_factor`` set so that it gives ``alpha`` at this operating point."""
    g = replace(geometry, field_factor=1.0)
    gap_v = voltage_v if gap_voltage_v is None and g.gun_type == "diode" else gap_voltage_v
    if gap_v is None:
        raise ValueError("a triode needs gap_voltage_v (modulation anode to cathode)")
    need = needed_field(g, alpha, voltage_v, b_gun_t, b_cavity_t, depression_v=depression_v)
    return replace(g, field_factor=need / float(cathode_field(g, gap_v)))
