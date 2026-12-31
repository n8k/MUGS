"""Electron paths in a magnetron injection gun, level G3 (docs/MODEL.md 1.5).

Axisymmetric. Three parts:

* ``ElectrodeField``: the electrostatic field of electrodes given by their outlines, by the
  boundary element method. Each outline is cut into short conical rings carrying a uniform charge;
  the charges follow from the electrodes' potentials. No mesh in the volume, so the field is
  accurate right at the emitter.
* ``SpaceCharge``: the beam's own field on a regular grid (Poisson's equation, zero on the
  grid's edge). The electrodes' charges then make up for it at the electrodes.
* ``trace``: relativistic electrons from rest at the emitter through both fields and the magnet's.

Checked against exact fields and against EGUN and measurements for the MIT 170 GHz triode
[@kimura1997phd] in tests/test_gunoptics.py and research/NOTES_GUN_G3.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.special import ellipe, ellipk

from .constants import C, E_CHARGE, EPS_0, M_E

_GX, _GW = np.polynomial.legendre.leggauss(4)
_NEAR = 4.0          # panels closer than this many half-lengths get the logarithm analytically


@dataclass(frozen=True)
class Electrode:
    """An outline (z, r) [m], as a list of corners, at one potential [V]. Only the parts that
    the beam sees matter; carry open ends well away from it."""

    name: str
    potential_v: float
    outline: tuple


def _ring_potential(r, z, a, b):
    """Potential of a ring (radius a, at b) per unit charge per length of circumference, times ε0:
    a K(m) / (π q), q² = (a + r)² + (z − b)². Tends to −ln(d)/(2π) near the ring."""
    q2 = (a + r) ** 2 + (z - b) ** 2
    m1 = ((a - r) ** 2 + (z - b) ** 2) / q2
    return a * ellipk(1 - m1) / (np.pi * np.sqrt(q2))


def _ring_field(r, z, a, b):
    """(E_r, E_z) of the same ring, times ε0."""
    dz = z - b
    q2 = (a + r) ** 2 + dz**2
    d2 = (a - r) ** 2 + dz**2
    m = 1 - d2 / q2
    K, E = ellipk(m), ellipe(m)
    q = np.sqrt(q2)
    ez = a * dz * E / (np.pi * q * d2)
    small = r < 1e-7
    rs = np.where(small, 1.0, r)
    er = a / (2 * np.pi * rs * q) * (K - (a**2 - r**2 + dz**2) / d2 * E)
    return np.where(small, 0.0, er), ez


def _segment_log(x, y, h):
    """∫ over a straight segment of half-length h of −ln(d)/(2π), and minus its gradient, at local
    coordinates x (along) and y (across)."""
    xp, xm = x + h, x - h
    rp2, rm2 = xp**2 + y**2, xm**2 + y**2
    ay = np.where(np.abs(y) < 1e-15, 1e-15, y)
    ang = np.arctan(xp / ay) - np.arctan(xm / ay)
    lp, lm = 0.5 * np.log(rp2 + 1e-300), 0.5 * np.log(rm2 + 1e-300)
    pot = -(xp * lp - xm * lm - 2 * h + y * ang) / (2 * np.pi)
    return pot, (lp - lm) / (2 * np.pi), ang / (2 * np.pi)


class ElectrodeField:
    """Field of electrodes. ``panel_m``: longest panel; ``fine``: [(z, r, radius, panel)], shorter
    panels near a point (the emitter)."""

    def __init__(self, electrodes, panel_m=1.5e-3, fine=()):
        ends, owner = [], []
        for k, e in enumerate(electrodes):
            p = np.asarray(e.outline, float)
            for a, b in zip(p[:-1], p[1:]):
                cuts, L = [0.0], float(np.hypot(*(b - a)))
                while cuts[-1] < L * (1 - 1e-12):
                    at = a + (b - a) * cuts[-1] / L
                    size = panel_m
                    for zf, rf, rad, s in fine:
                        dist = np.hypot(at[0] - zf, at[1] - rf)
                        size = min(size, s + 0.25 * max(dist - rad, 0.0))
                    cuts.append(cuts[-1] + size)
                cuts = np.array(cuts) * L / cuts[-1]
                pts = a + np.outer(cuts / L, b - a)
                ends += list(zip(pts[:-1], pts[1:]))
                owner += [k] * (len(pts) - 1)
        ends = np.array(ends)
        self.electrodes, self.owner = list(electrodes), np.array(owner)
        self.mid = ends.mean(1)                                    # (z, r)
        d = ends[:, 1] - ends[:, 0]
        self.half = np.hypot(d[:, 0], d[:, 1]) / 2
        self.tangent = d / (2 * self.half[:, None])
        keep = self.mid[:, 1] > 0
        for name in ("owner", "mid", "half", "tangent"):
            setattr(self, name, getattr(self, name)[keep])
        self._gauss = self.mid[:, None] + _GX[None, :, None] * (self.half[:, None] * self.tangent)[:, None]
        self._matrix = self._influence(self.mid[:, 1], self.mid[:, 0], field=False)
        self.solve()

    def solve(self, potentials=None, background=None):
        """Charges for the electrodes' potentials [V]; ``background``: potential of the space charge
        at the panels, which the electrodes must cancel."""
        v = np.array([e.potential_v for e in self.electrodes] if potentials is None else potentials, float)[self.owner]
        self.sigma = np.linalg.solve(self._matrix, v - (0.0 if background is None else background))
        return self

    def _influence(self, r, z, field):
        r, z = np.atleast_1d(r).astype(float), np.atleast_1d(z).astype(float)
        a, b = self._gauss[..., 1], self._gauss[..., 0]
        w = _GW * self.half[:, None]
        R, Z = r[:, None, None], z[:, None, None]
        near = np.hypot(z[:, None] - self.mid[:, 0], r[:, None] - self.mid[:, 1]) < _NEAR * self.half
        i, j = np.nonzero(near)
        t = self.tangent[j]
        dz, dr = z[i] - self.mid[j, 0], r[i] - self.mid[j, 1]
        x, y, h = dz * t[:, 0] + dr * t[:, 1], -dz * t[:, 1] + dr * t[:, 0], self.half[j]
        pot, gx, gy = _segment_log(x, y, h)
        xg = x[:, None] - _GX * h[:, None]
        d2 = xg**2 + y[:, None] ** 2
        wj = _GW * h[:, None]
        if not field:
            m = (_ring_potential(R, Z, a, b) * w).sum(-1)
            smooth = _ring_potential(r[i][:, None], z[i][:, None], a[j], b[j]) + np.log(d2) / (4 * np.pi)
            m[i, j] = pot + (smooth * wj).sum(-1)
            return m
        er, ez = _ring_field(R, Z, a, b)
        mr, mz = (er * w).sum(-1), (ez * w).sum(-1)
        sr, sz = _ring_field(r[i][:, None], z[i][:, None], a[j], b[j])
        ex, ey = xg / d2 / (2 * np.pi), y[:, None] / d2 / (2 * np.pi)
        mz[i, j] = gx * t[:, 0] - gy * t[:, 1] + ((sz - (ex * t[:, :1] - ey * t[:, 1:])) * wj).sum(-1)
        mr[i, j] = gx * t[:, 1] + gy * t[:, 0] + ((sr - (ex * t[:, 1:] + ey * t[:, :1])) * wj).sum(-1)
        return mr, mz

    def potential(self, r, z):
        return self._influence(r, z, field=False) @ self.sigma

    def field(self, r, z):
        """(E_r, E_z) [V/m] at points off the electrodes."""
        mr, mz = self._influence(r, z, field=True)
        return mr @ self.sigma, mz @ self.sigma


class SpaceCharge:
    """Field of an axisymmetric charge cloud on a grid, with zero potential on the grid's edge.
    The edge has to lie inside or behind the electrodes, or far from the beam."""

    def __init__(self, z0, z1, r1, h):
        from scipy.sparse import coo_matrix
        from scipy.sparse.linalg import splu

        self.z0, self.h = z0, h
        self.nz, self.nr = int(round((z1 - z0) / h)) + 1, int(round(r1 / h)) + 1
        nz, nr = self.nz, self.nr
        r = np.arange(nr) * h
        lo, hi = np.maximum(r - h / 2, 0), r + h / 2
        self.volume = np.pi * (hi**2 - lo**2) * h                  # finite volumes: charge is conserved
        idx = np.full((nz, nr), -1)
        idx[1:-1, :-1] = np.arange((nz - 2) * (nr - 1)).reshape(nz - 2, nr - 1)
        rows, cols, vals = [], [], []
        area_z = np.pi * (hi**2 - lo**2) / h
        for dz, dr, g in ((1, 0, area_z), (-1, 0, area_z), (0, 1, 2 * np.pi * hi), (0, -1, 2 * np.pi * lo)):
            i, j = np.nonzero(idx >= 0)
            ii, jj = i + dz, np.maximum(j + dr, 0)
            me, other, w = idx[i, j], idx[ii, jj], g[j]
            rows += [me, me[other >= 0]]
            cols += [me, other[other >= 0]]
            vals += [w, -w[other >= 0]]
        n = (nz - 2) * (nr - 1)
        self._lu = splu(coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsc())
        self._inside = idx >= 0
        self.phi = np.zeros((nz, nr))
        self._gradient()

    def _cell(self, r, z):
        x, y = (np.asarray(z) - self.z0) / self.h, np.asarray(r) / self.h
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        ok = (i >= 0) & (i < self.nz - 1) & (j >= 0) & (j < self.nr - 1)
        return np.clip(i, 0, self.nz - 2), np.clip(j, 0, self.nr - 2), x - i, y - j, ok

    def solve(self, r, z, charge):
        """Potential of point charges (rings) [C] at (r, z)."""
        q = np.zeros((self.nz, self.nr))
        i, j, a, b, ok = self._cell(r, z)
        for di, dj, w in ((0, 0, (1 - a) * (1 - b)), (1, 0, a * (1 - b)), (0, 1, (1 - a) * b), (1, 1, a * b)):
            np.add.at(q, (i[ok] + di, j[ok] + dj), (w * charge)[ok])
        self.phi = np.zeros((self.nz, self.nr))
        self.phi[self._inside] = self._lu.solve(q[self._inside] / EPS_0)
        self._gradient()

    def _gradient(self):
        self._ez, self._er = (-g for g in np.gradient(self.phi, self.h, edge_order=2))
        self._er[:, 0] = 0.0

    def _at(self, grid, r, z):
        i, j, a, b, ok = self._cell(r, z)
        g = (1 - a) * ((1 - b) * grid[i, j] + b * grid[i, j + 1]) + a * ((1 - b) * grid[i + 1, j] + b * grid[i + 1, j + 1])
        return np.where(ok, g, 0.0)

    def potential(self, r, z):
        return self._at(self.phi, r, z)

    def field(self, r, z):
        return self._at(self._er, r, z), self._at(self._ez, r, z)


@dataclass
class Beam:
    """Traced electrons: ``z``, ``r``, ``p`` (momentum / mc, Cartesian) by step and ray, NaN after a
    ray ends; ``dt`` [s] per step; ``hit``: rays that struck an electrode or turned back."""

    t: np.ndarray
    x: np.ndarray
    p: np.ndarray
    weight: np.ndarray
    hit: np.ndarray
    magnet: object = field(repr=False, default=None)

    @property
    def z(self):
        return self.x[..., 2]

    @property
    def r(self):
        return np.hypot(self.x[..., 0], self.x[..., 1])

    def invariant(self, z_from):
        """p⊥²/B [1/T], in units of (mc)², of each ray, averaged over whole gyrations beyond z_from."""
        out = np.full(self.x.shape[1], np.nan)
        for k in range(self.x.shape[1]):
            s = np.nonzero(self.z[:, k] >= z_from)[0]
            if len(s) < 3 or self.hit[k]:
                continue
            b = self.magnet.field_xyz(self.x[s, k])
            bn = np.linalg.norm(b, axis=1)
            p = self.p[s, k]
            par = np.sum(p * b, axis=1) / bn
            gamma = np.sqrt(1 + np.sum(p**2, axis=1))
            phase = np.concatenate([[0], np.cumsum(E_CHARGE * bn[:-1] / (M_E * gamma[:-1]) * np.diff(self.t[s]))])
            turns = int(phase[-1] // (2 * np.pi))
            if turns < 1:
                continue
            use = phase <= 2 * np.pi * turns
            out[k] = np.mean((np.sum(p**2, axis=1) - par**2)[use] / bn[use])
        return out

    def cavity(self, kinetic_ev, b_cavity_t, z_from):
        """(mean α, rms relative spread of p⊥, α of each ray) in the cavity, adiabatically from beyond
        ``z_from``; ``kinetic_ev`` after the depression. α is infinite for a mirrored ray."""
        from .beam import momentum_from_kinetic

        p2 = (momentum_from_kinetic(kinetic_ev) / (M_E * C)) ** 2
        w = self.invariant(z_from) * b_cavity_t
        with np.errstate(divide="ignore", invalid="ignore"):
            alpha = np.where(w < p2, np.sqrt(w / np.maximum(p2 - w, 1e-300)), np.inf)
        ok = np.isfinite(w)
        pp, q = np.sqrt(w[ok]), self.weight[ok] / self.weight[ok].sum()
        mean = float(q @ pp)
        a = mean / np.sqrt(p2 - mean**2) if mean**2 < p2 else np.inf
        return float(a), float(np.sqrt(q @ (pp - mean) ** 2) / mean), alpha


def trace(fields, magnet, emitter, z_stop, n_rays=16, steps_per_turn=80, max_steps=20000):
    """Electrons from rest at ``emitter`` ((z, r), (z, r)) to ``z_stop``. ``fields``: objects with
    ``field(r, z)``, added up. Rays leave evenly spaced along the emitter; each carries the current
    of its ring (weight ∝ radius). Relativistic Boris steps."""
    (za, ra), (zb, rb) = emitter
    s = (np.arange(n_rays) + 0.5) / n_rays
    z, r = za + s * (zb - za), ra + s * (rb - ra)
    length = np.hypot(zb - za, rb - ra)
    normal = np.array([-(rb - ra), zb - za]) / length              # away from the cathode, (z, r)
    x = np.stack([r + 1e-7 * normal[1], np.zeros(n_rays), z + 1e-7 * normal[0]], -1)
    p = np.zeros_like(x)
    alive, hit = np.ones(n_rays, bool), np.zeros(n_rays, bool)
    ts, xs, ps, t = [0.0], [x.copy()], [p.copy()], 0.0

    def e_field(x):
        rr = np.hypot(x[:, 0], x[:, 1])
        er, ez = (sum(c) for c in zip(*(f.field(rr, x[:, 2]) for f in fields)))
        return np.stack([er * x[:, 0] / rr, er * x[:, 1] / rr, ez], -1)

    for _ in range(max_steps):
        i = np.nonzero(alive)[0]
        if not len(i):
            break
        xi, pi = x[i], p[i]
        b = magnet.field_xyz(xi)
        g = np.sqrt(1 + np.sum(pi**2, axis=1))
        dt = float(np.min(2 * np.pi * M_E * g / (E_CHARGE * np.linalg.norm(b, axis=1)))) / steps_per_turn
        half = xi + 0.5 * dt * C * pi / g[:, None]
        k = -E_CHARGE * dt / (2 * M_E)
        e, b = e_field(half) * k / C, magnet.field_xyz(half) * k
        u = pi + e
        tv = b / np.sqrt(1 + np.sum(u**2, axis=1))[:, None]
        u2 = u + np.cross(u + np.cross(u, tv), 2 * tv / (1 + np.sum(tv**2, axis=1))[:, None])
        pi = u2 + e
        x[i] = half + 0.5 * dt * C * pi / np.sqrt(1 + np.sum(pi**2, axis=1))[:, None]
        p[i] = pi
        t += dt
        ts.append(t)
        xs.append(np.where(alive[:, None], x, np.nan))
        ps.append(np.where(alive[:, None], p, np.nan))
        back = x[:, 2] < min(za, zb) - 2e-3
        hit |= alive & back
        alive &= (x[:, 2] < z_stop) & ~back
    else:
        hit |= alive
    return Beam(np.array(ts), np.array(xs), np.array(ps), r / r.sum(), hit, magnet)


@dataclass
class Gun:
    """A gun from ``geometries/mig/<name>.toml``."""

    name: str
    electrodes: dict
    emitter: tuple
    magnet: object
    z_stop: float
    z_cavity: float
    operating: dict
    r_grid: float | None = None          # radius of the space-charge grid: behind the electrodes around the beam

    @classmethod
    def load(cls, path):
        import tomllib

        from .magnet import Coil, Magnet

        with open(path, "rb") as f:
            d = tomllib.load(f)
        def mm(points):
            return tuple((1e-3 * z, 1e-3 * r) for z, r in points)

        coils = [Coil(f"coil {i}", *(1e-3 * c[k] for k in ("r_inner", "r_outer", "z_center", "length")), c["ampere_turns"], 3, 16)
                 for i, c in enumerate(d["coils"])]
        return cls(d["name"], {k: mm(v) for k, v in d["electrodes"].items()}, mm(d["emitter"]), Magnet(coils),
                   1e-3 * d["z_stop"], 1e-3 * d["z_cavity"], d["operating"], 1e-3 * d["r_grid"] if "r_grid" in d else None)

    def field(self, potentials, panel_m=1.5e-3, emitter_panel_m=0.15e-3):
        (za, ra), (zb, rb) = self.emitter
        fine = [((za + zb) / 2, (ra + rb) / 2, 0.6 * np.hypot(zb - za, rb - ra), emitter_panel_m)]
        return ElectrodeField([Electrode(k, potentials[k], v) for k, v in self.electrodes.items()], panel_m, fine)

    def solve(self, potentials, current_a=0.0, iterations=12, relax=0.7, grid_m=0.25e-3, n_rays=16, magnet=None, tol=1e-3, **kw):
        """(beam, fields). Potentials in V by electrode name, relative to the last electrode's.
        With a current the beam's own field is iterated until the invariant p⊥²/B settles to ``tol``."""
        magnet = magnet or self.magnet
        ef = self.field(potentials)
        beam = trace([ef], magnet, self.emitter, self.z_stop, n_rays, **kw)
        if current_a <= 0:
            return beam, [ef]
        rmax = self.r_grid or max(r for z, r in self.emitter) + 10e-3
        sc = SpaceCharge(0.0, self.z_stop + 20e-3, grid_m * round(rmax / grid_m), grid_m)
        cloud = None
        last, quiet = np.nanmean(beam.invariant(self.z_stop - 40e-3)), 0
        for _ in range(iterations):
            dt = np.diff(beam.t)[:, None]
            mid = 0.5 * (beam.x[1:] + beam.x[:-1])
            ok = np.isfinite(mid[..., 2])
            q = np.where(ok, -current_a * beam.weight * dt, 0.0)[ok]
            new = (np.hypot(mid[..., 0], mid[..., 1])[ok], mid[..., 2][ok], q)
            if cloud is None:
                cloud = new
            else:
                cloud = tuple(np.concatenate([a, b]) for a, b in zip((cloud[0], cloud[1], (1 - relax) * cloud[2]), (new[0], new[1], relax * new[2])))
            sc.solve(*cloud)
            ef.solve(background=sc.potential(ef.mid[:, 1], ef.mid[:, 0]))
            beam = trace([ef, sc], magnet, self.emitter, self.z_stop, n_rays, **kw)
            now = np.nanmean(beam.invariant(self.z_stop - 40e-3))
            # twice in a row: the first pass can give the zero-current answer again by chance
            quiet = quiet + 1 if abs(now / last - 1) < tol else 0
            if quiet == 2:
                break
            last = now
        return beam, [ef, sc]
