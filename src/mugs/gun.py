"""Magnetron injection gun, level G1: adiabatic theory (docs/MODEL.md 1.5).

The field E_c at the emitter gives an electron starting at rest the perpendicular momentum
p⊥ = m E_c cos φ / B_c [@kimura1997phd, Eq. 2.89]. p⊥²/B is then conserved up to the cavity,
where the beam's energy fixes the rest: α = p⊥/p∥.

How far to trust it (research/NOTES_GUN_G1.md): the beam radius to 3 percent; p⊥ about 10
percent low for the two diode guns with a published gap, which is a third in α, since
dα/α = (1 + α²) dp⊥/p⊥. So α from the dimensions alone is a rough guide. ``calibrated`` fixes
the scale at one known operating point. A gun designed to be non-adiabatic (MIT 170 GHz) is
outside the theory: the report's ``needed`` field shows it.

``carry`` is what the website and the sweeps use (M9): from one known point it gives α and the
depression at another voltage and current, for the tubes in ``VOLTAGE_RULES``. It sits in front of
the chain: it only fills in inputs.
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


# --------------------------------------------------------------------------- #
# From one known point to another voltage and current (M9; docs/MODEL.md 1.5)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class VoltageRule:
    """p⊥ in the cavity ∝ V^k for one tube's gun with its coils unchanged, inside the voltages
    the evidence covers. ``current_note`` is shown to the user."""

    perp_exponent: float
    v_min_v: float
    v_max_v: float
    basis: str
    current_note: str


_MIT_110 = VoltageRule(
    1.03, 66e3, 100e3, "MUGS's electron trajectories through the published gun, checked against the alpha probe "
    "marchewka2006ms; anderson2004psfc", "The current acts through the space-charge depression only.")
# By catalogue id. No default: published guns range from 0.4 to 2.2 (research/NOTES_GUN_G1.md, NOTES_ADVANI_1999.md).
# The MIT 170 GHz triode is left out on purpose: tested, and worse than a constant alpha (NOTES_GUN_G3.md).
VOLTAGE_RULES = {
    "th1507": VoltageRule(
        1.267, 71.7e3, 87.7e3, "a gun simulation (the ESRAY code) along the voltage sweep of W7-X tube SN6 schlaich2015timedependent",
        "The current acts through the space-charge depression only, which is not checked against data for this gun."),
    "mit-110-te22-6": _MIT_110,
    "mit-110-te22-6-v2005": _MIT_110,
}
MAX_ALPHA = 3.0       # as the form's limit; far above it the beam is reflected


class KnownPoint:
    """The beam of ``p`` (chain inputs: voltage, current, alpha, depression) carried to another
    voltage and current: p⊥ ∝ V^k, and the depression of ``beam.space_charge_depression`` scaled so
    that it is ``p.depression_v`` at the known point. Used by ``carry`` and ``timedep.DiodeGun``."""

    def __init__(self, p, perp_exponent=1.0):
        from .beam import split_momentum

        self.p, self.perp_exponent = p, float(perp_exponent)
        ref = self._vsc(p.voltage_v, p.current_a, p.alpha)
        self.scale = p.depression_v / ref if ref > 0 else 0.0
        self.p_perp = split_momentum(p.voltage_v - p.depression_v, p.alpha)[0]

    def _vsc(self, voltage_v, current_a, alpha):
        p = self.p
        return space_charge_depression(voltage_v, current_a, alpha, p.beam_radius_m, p.cavity_radius_m,
                                       inner_radius_m=p.insert_radius_m)

    def at(self, voltage_v, current_a):
        """(depression [V], alpha), before any neutralisation by ions."""
        p = self.p
        pp = self.p_perp * (voltage_v / p.voltage_v) ** self.perp_exponent
        a = p.alpha
        for _ in range(30):
            dep = self.scale * self._vsc(voltage_v, current_a, a)
            a = float(pp / np.sqrt(momentum_from_kinetic(voltage_v - dep) ** 2 - pp**2))
        return self.scale * self._vsc(voltage_v, current_a, a), a


def carry(p, voltage_v, current_a, rule: VoltageRule):
    """Chain inputs ``p``, whose alpha and depression belong to a known point, at another voltage and
    current. At the known point itself ``p`` comes back unchanged, so its record id does too. Raises
    ValueError outside the rule's voltages and where the gun gives no usable beam."""
    for v, what in ((p.voltage_v, "the known point's voltage"), (voltage_v, "the voltage")):
        if not rule.v_min_v <= v <= rule.v_max_v:
            raise ValueError(f"α from the gun: {what}, {v / 1e3:g} kV, is outside the range the gun model was "
                             f"checked for ({rule.v_min_v / 1e3:g} to {rule.v_max_v / 1e3:g} kV)")
    if voltage_v == p.voltage_v and current_a == p.current_a:
        return p
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        dep, alpha = KnownPoint(p, rule.perp_exponent).at(voltage_v, current_a)
    if not (np.isfinite(alpha) and np.isfinite(dep) and 0 < alpha < MAX_ALPHA):
        raise ValueError("α from the gun: the electrons would be reflected at this voltage and current")
    # rounded, so that the same numbers typed by hand are the same run
    return replace(p, voltage_v=voltage_v, current_a=current_a, alpha=round(alpha, 4), depression_v=round(dep, 1))


def provenance(known, rule: VoltageRule) -> dict:
    """What a record says about an alpha that came from the gun."""
    return dict(known_voltage_v=known.voltage_v, known_current_a=known.current_a, known_alpha=known.alpha,
                known_depression_v=known.depression_v, perp_exponent=rule.perp_exponent)
