"""Magnet system: axisymmetric coils built from circular current loops.

Physics
-------
Every coil is split into thin circular filaments (loops). The exact field of a
single loop is written with complete elliptic integrals K(m) and E(m); the field
of a coil is the sum over its filaments (superposition: the field is linear in
the currents).

For an axisymmetric field it is convenient to use the magnetic flux function

    psi(r, z) = 2 * pi * r * A_phi(r, z)

which is the magnetic flux through a disc of radius r at height z. Field lines
are curves of constant psi. That is why a thin electron beam's guiding centre
follows psi = const as the field compresses from gun to cavity.

Learning links: Griffiths "Introduction to Electrodynamics" ch. 5 (Biot-Savart,
vector potential) [@griffiths_electrodynamics]; Jackson ch. 5.5 for the
elliptic-integral loop solution [@jackson_classical].
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.special import ellipe, ellipk

from .constants import MU_0

_R_AXIS = 1e-9  # below this radius use on-axis (paraxial) limits [m]


# --------------------------------------------------------------------------- #
# Single loop
# --------------------------------------------------------------------------- #
def loop_field(a, z0, current, r, z):
    """Field (B_r, B_z) [T] of circular loops at points (r, z).

    a, z0, current : loop radius [m], axial position [m], current [A]
    r, z           : field points [m]
    All arguments broadcast together (use it to sum many loops at many points).
    """
    a, z0, current, r, z = np.broadcast_arrays(
        *(np.asarray(v, dtype=float) for v in (a, z0, current, r, z))
    )
    dz = z - z0
    r_safe = np.where(r < _R_AXIS, _R_AXIS, r)

    q = (a + r_safe) ** 2 + dz**2
    m = 4.0 * a * r_safe / q                     # elliptic parameter k^2
    K, E = ellipk(m), ellipe(m)
    d = (a - r_safe) ** 2 + dz**2
    pref = MU_0 * current / (2.0 * np.pi * np.sqrt(q))

    bz = pref * (K + (a**2 - r_safe**2 - dz**2) / d * E)
    br = pref * dz / r_safe * (-K + (a**2 + r_safe**2 + dz**2) / d * E)

    # On-axis limits (exact for r -> 0)
    on_axis = r < _R_AXIS
    if np.any(on_axis):
        bz_axis = MU_0 * current * a**2 / (2.0 * (a**2 + dz**2) ** 1.5)
        bz = np.where(on_axis, bz_axis, bz)
        br = np.where(on_axis, 0.0, br)
    return br, bz


def loop_flux(a, z0, current, r, z):
    """Magnetic flux psi = 2*pi*r*A_phi [Wb] of circular loops at (r, z)."""
    a, z0, current, r, z = np.broadcast_arrays(
        *(np.asarray(v, dtype=float) for v in (a, z0, current, r, z))
    )
    dz = z - z0
    r_safe = np.where(r < _R_AXIS, _R_AXIS, r)
    m = 4.0 * a * r_safe / ((a + r_safe) ** 2 + dz**2)
    k = np.sqrt(m)
    K, E = ellipk(m), ellipe(m)
    a_phi = MU_0 * current / (np.pi * k) * np.sqrt(a / r_safe) * ((1 - m / 2) * K - E)
    # Small-r limit: A_phi ~ B_z(axis) * r / 2
    small = m < 1e-6
    if np.any(small):
        bz_axis = MU_0 * current * a**2 / (2.0 * (a**2 + dz**2) ** 1.5)
        a_phi = np.where(small, bz_axis * r_safe / 2.0, a_phi)
    return np.where(r < _R_AXIS, 0.0, 2.0 * np.pi * r_safe * a_phi)


# --------------------------------------------------------------------------- #
# Coils and magnet systems
# --------------------------------------------------------------------------- #
@dataclass
class Coil:
    """A solenoid with a rectangular winding cross-section.

    r_inner, r_outer : winding radii [m]
    z_center, length : axial centre and length [m]
    ampere_turns     : total N*I [A-turns] (sign sets field direction)
    n_r, n_z         : filament discretisation of the winding cross-section
    """

    name: str
    r_inner: float
    r_outer: float
    z_center: float
    length: float
    ampere_turns: float = 0.0
    n_r: int = 6
    n_z: int = 12

    def filaments(self):
        """Return (a, z0, I) arrays of the filaments representing this coil."""
        dr = (self.r_outer - self.r_inner) / self.n_r
        dz = self.length / self.n_z
        rs = self.r_inner + dr * (np.arange(self.n_r) + 0.5)
        zs = self.z_center - self.length / 2 + dz * (np.arange(self.n_z) + 0.5)
        a, z0 = np.meshgrid(rs, zs, indexing="ij")
        i = np.full(a.shape, self.ampere_turns / a.size)
        return a.ravel(), z0.ravel(), i.ravel()


@dataclass
class Magnet:
    """A set of coaxial coils. Field and flux are sums over all filaments."""

    coils: list[Coil] = field(default_factory=list)
    _cache: tuple = field(default=(None, None), init=False, repr=False, compare=False)

    def _filaments(self):
        # Cached: an orbit evaluates the field ~10^4 times with the same coils.
        # The key holds every coil parameter, so tune() or any edit invalidates it.
        key = tuple(
            (c.r_inner, c.r_outer, c.z_center, c.length, c.ampere_turns, c.n_r, c.n_z)
            for c in self.coils
        )
        if self._cache[0] != key:
            parts = [c.filaments() for c in self.coils]
            self._cache = (key, tuple(np.concatenate(p) for p in zip(*parts)))
        return self._cache[1]

    def field(self, r, z):
        """(B_r, B_z) [T] at points (r, z) (any matching shapes)."""
        r = np.asarray(r, dtype=float)
        z = np.asarray(z, dtype=float)
        a, z0, i = self._filaments()
        br, bz = loop_field(a, z0, i, r[..., None], z[..., None])
        return br.sum(-1), bz.sum(-1)

    def flux(self, r, z):
        """Flux function psi(r, z) [Wb]."""
        r = np.asarray(r, dtype=float)
        z = np.asarray(z, dtype=float)
        a, z0, i = self._filaments()
        return loop_flux(a, z0, i, r[..., None], z[..., None]).sum(-1)

    def on_axis(self, z):
        """B_z on the axis [T]."""
        z = np.asarray(z, dtype=float)
        return self.field(np.zeros_like(z), z)[1]

    def field_xyz(self, pos):
        """Cartesian field vector [T] at a Cartesian position (3,) or (N, 3)."""
        pos = np.asarray(pos, dtype=float)
        if pos.shape == (3,):
            x, y, z = (float(v) for v in pos)
            r = math.hypot(x, y)
            if r >= _R_AXIS:
                return self._field_point(x, y, z, r)
        x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
        r = np.hypot(x, y)
        br, bz = self.field(r, z)
        safe = np.where(r > 0, r, 1.0)
        bx = np.where(r > 0, br * x / safe, 0.0)
        by = np.where(r > 0, br * y / safe, 0.0)
        return np.stack([bx, by, bz], axis=-1)

    def _field_point(self, x, y, z, r):
        """``field_xyz`` at one off-axis point: ``loop_field``'s formula without
        broadcasting, for the orbit tracker's ~10^4 single-point calls."""
        a, z0, i = self._filaments()
        dz = z - z0
        q = (a + r) ** 2 + dz**2
        m = 4.0 * a * r / q
        K, E = ellipk(m), ellipe(m)
        d = (a - r) ** 2 + dz**2
        pref = MU_0 * i / (2.0 * np.pi * np.sqrt(q))
        bz = float(np.sum(pref * (K + (a**2 - r**2 - dz**2) / d * E)))
        br = float(np.sum(pref * dz / r * (-K + (a**2 + r**2 + dz**2) / d * E)))
        return np.array([br * x / r, br * y / r, bz])

    def tune(self, targets):
        """Set coil ampere-turns so that on-axis B_z hits target values.

        targets: list of (z_position, B_target) with one entry per coil.
        Because B is linear in the currents this is a single linear solve.
        """
        if len(targets) != len(self.coils):
            raise ValueError("need exactly one target per coil")
        zs = np.array([t[0] for t in targets])
        b_target = np.array([t[1] for t in targets])
        # Response matrix: field at each target per 1 A-turn in each coil
        resp = np.empty((len(zs), len(self.coils)))
        for j, c in enumerate(self.coils):
            for k, other in enumerate(self.coils):
                other.ampere_turns = 1.0 if k == j else 0.0
            resp[:, j] = self.on_axis(zs)
        nis = np.linalg.solve(resp, b_target)
        for c, ni in zip(self.coils, nis):
            c.ampere_turns = float(ni)
        return nis

    def field_line_radius(self, r_start, z_start, z_new):
        """Radius at z_new of the field line through (r_start, z_start).

        Solves psi(r, z_new) = psi(r_start, z_start) by bisection.
        """
        from scipy.optimize import brentq

        psi0 = float(self.flux(r_start, z_start))
        z_new = np.atleast_1d(np.asarray(z_new, dtype=float))
        out = np.empty_like(z_new)
        r_max = max(c.r_inner for c in self.coils) * 0.95
        for n, zz in enumerate(z_new):
            if float(self.flux(r_max, zz)) < psi0:
                raise ValueError(
                    f"the field line through r = {r_start * 1e3:.2f} mm leaves the magnet's bore "
                    f"before z = {zz * 1e3:.0f} mm: the coils cannot carry this compression")
            out[n] = brentq(lambda rr: float(self.flux(rr, zz)) - psi0, 1e-7, r_max)
        return out


def illustrative_w7x_magnet(b_cavity=5.56, b_gun=0.237, z_gun=-0.350, main_length=0.30,
                            gun_r_inner=0.12):
    """An INVENTED two-coil magnet tuned to W7-X-like fields.

    Geometry is made up (the real magnet design is not used here). The main coil
    is centred on the cavity at z = 0 and the gun coil near the cathode at
    z = z_gun; ampere-turns are solved so B(0) = b_cavity and B(z_gun) = b_gun.
    ``main_length`` and ``gun_r_inner`` default to the W7-X-like set.
    """
    mag = Magnet(
        coils=[
            Coil("main", r_inner=0.09, r_outer=0.13, z_center=0.0, length=main_length),
            Coil("gun", r_inner=gun_r_inner, r_outer=gun_r_inner + 0.03, z_center=z_gun,
                 length=0.06, n_r=4, n_z=6),
        ]
    )
    mag.tune([(0.0, b_cavity), (z_gun, b_gun)])
    return mag


# (main coil length, gun coil inner radius) [m], tried in order: the W7-X-like set
# first, then shorter main coils with a wider gun coil for strong compressions
GEOMETRIES = ((0.30, 0.12), (0.25, 0.12), (0.20, 0.12), (0.15, 0.16), (0.10, 0.16),
              (0.08, 0.16), (0.06, 0.16))
GUN_FIELD_ON_LINE_MIN = 0.85   # |B| on the beam's field line at the cathode / B on axis


def magnet_for_beam(b_cavity, b_gun, z_gun, beam_radius):
    """The invented magnet whose field line through the beam radius at the cavity
    stays inside the bore back to the cathode, with |B| rising along it and at
    least 0.85 of the on-axis gun field there (the beam sits in the gun coil's
    uniform region, so the beam stage's adiabatic pitch factor is meaningful).

    A strong compression (KIT's 238 GHz design, 50:1) needs a weak gun field:
    the long W7-X-like main coil's stray field at the cathode is then stronger
    than the target, the gun coil has to buck it, and the field line bends out
    near the bucking windings. A shorter main coil and a wider gun coil avoid
    that. The magnet only feeds the magnet, beam and orbit plots, so this changes
    no result. Returns (magnet, (main coil length, gun coil inner radius));
    raises if no geometry qualifies.
    """
    z = np.linspace(z_gun, 0.0, 40)
    for geom in GEOMETRIES:
        mag = illustrative_w7x_magnet(b_cavity, b_gun, z_gun, *geom)
        try:
            r = mag.field_line_radius(beam_radius, 0.0, z)
        except ValueError:
            continue
        b = np.linalg.norm(mag.field_xyz(np.c_[r, 0 * r, z]), axis=1)
        if np.all(np.diff(b) > 0) and b[0] >= GUN_FIELD_ON_LINE_MIN * b_gun:
            return mag, geom
    raise ValueError(f"no invented magnet carries the field line through r = "
                     f"{beam_radius * 1e3:.2f} mm from B = {b_cavity:g} T to {b_gun:g} T "
                     f"(compression {b_cavity / b_gun:.0f})")
