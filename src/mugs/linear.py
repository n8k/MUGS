"""Self-consistent linear start currents (C1, start currents with the beam shaping the field).

Why
---
MUGS-2's start current (``interaction.start_current_amps``) is a fixed-field
energy balance: it keeps the cold field shape f(z), takes the beam power from
∫ f* j and the stored energy from ∫ |f|². That is exact only for a closed
cavity with a real f. A leaky mode near cutoff carries a large net
forward-travelling wave: in the 0.33 THz cavity of li2016thz330 the
forward/backward amplitude ratio in the midsection is 1.13 for q = 1 and 1.27,
1.43, 1.62 for q = 2, 3, 4 (the group velocity is small, so little power flow
needs a large travelling part). The beam then changes the field shape already
at first order in the current, and the fixed-field balance, which ignores this,
over-weights the forward-wave lobe: it puts the lowest start current of axial
modes q ≥ 2 at lower field, where every source has them at higher field
(backward wave: torrezan2010tunable, tax2013startup, li2016thz330,
jawla2020dnp527, hornstein2005phd; research/NOTES_LINEAR_START.md).

Here the start current is the current at which the beam-loaded cavity has a
real frequency: the field equation with the beam as a source,

    f'' + (ε ω²/c² − k⊥²(z)) f = σ ω² I j(z),     ε = 1 + i/Q_ohm,

with the cold cavity's outgoing-wave conditions at both ends (``cavity``) and
the beam's exact small-signal response to f, from Danly and Temkin's slow
equations linearised about the unperturbed orbit and averaged over entry
phases (F = 1):

    j(ζ) = ⟨a^n⟩ = e^{iΔζ} ∫_0^ζ [(ζ − ζ') − i n] f(ζ') e^{−iΔζ'} dζ'.

The two terms are ballistic (phase) bunching and the n-dependent term of the
energy change. The double integral becomes two ODEs, X' = s(iΔX + f),
Y' = s(iΔY + X), j = Y − i n X, so one shot is four complex ODEs and no
electrons: the response is exact, there is no ensemble and no round-off floor.

σ follows from energy conservation: the slow equations give the beam power as
2∫Im(f* j)dζ (``interaction``: η⊥ = g F² in the small-signal limit), and the
field equation turns Im ∫ f* (σ ω² I j) dz into outgoing flux, so

    σ = 2 s ∫|f̂|² dz · (I_norm per ampere) / (c² Q),

with s = dζ/dz and f̂ the cold profile at peak 1. Q cancels (I_norm ∝ Q), so σ
depends only on the beam and the coupling. Checks (tests/test_linear.py): in a
closed cavity with a real f, the growth rate at small current is the
fixed-field one; on W7-X the start current is MUGS-3's
(``selfconsistent.start_current_curve``, which tracks electrons).

Assumptions: those of MUGS-2 (cold beam, single mode, uniform B over the
cavity, RF magnetic field neglected, weakly relativistic) and of the cold
cavity (one TE mode, smooth taper, one Q_ohm from the field peak). No
velocity spread.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .constants import C, E_CHARGE, M_E
from .modes import chi_prime


@dataclass(frozen=True)
class LinearSetup:
    """One or more cold modes of one cavity with one beam, ready for ``shoot``.

    Per-mode quantities are arrays over the modes (last axis); several modes
    are solved together, which costs little more than one.
    """

    z: np.ndarray            # RK4 nodes [m], (nz,)
    k_perp2: np.ndarray      # (χ/R)² at the nodes, (nz, M)
    k_perp2_mid: np.ndarray  # and at the midpoints, (nz − 1, M)
    s: np.ndarray            # dζ/dz [1/m], (M,)
    sigma: np.ndarray        # σ: source = σ · ω² · I[A] · j, (M,)
    n: np.ndarray            # cyclotron harmonic, (M,)
    q_ohmic: np.ndarray
    q_total: np.ndarray
    gamma: float
    beta_perp: float
    omega_cold: np.ndarray   # cavity.py's cold frequency (no ohmic loss) [rad/s], (M,)

    @property
    def modes(self) -> int:
        return int(self.s.size)


def _kz(k2):
    """Physical root, vectorised: Re > 0 if propagating, Im > 0 if evanescent."""
    k = np.sqrt(k2 + 0j)
    k = np.where(k.real < 0, -k, k)
    return np.where(k2.real >= 0, k, 1j * np.sqrt(-k2 + 0j))


def setup_many(pairs, delta_max=3.0, points_per_radian=4.0, b_range=None) -> LinearSetup:
    """A ``LinearSetup`` for several (cp, mode) pairs, cp = interaction.couple(beam,
    mode, ...), all with the same beam and the same axial extent.

    The RK4 grid resolves the fastest phase of any of them, max(|k_z|,
    s(|Δ| + 1)) with |Δ| up to ``delta_max``, at ``points_per_radian`` steps
    (4: start currents converged to 2e-3, tested). With ``b_range`` (the fields
    to be solved), |Δ| up to 0.5 above its largest value there is resolved
    instead, if that is more.
    """
    pairs = list(pairs)
    cp0, md0 = pairs[0]
    b = cp0.beam
    z0, z1 = float(md0.z[0]), float(md0.z[-1])
    rate, rows = 0.0, []
    for cp, mode in pairs:
        if cp.beam != b:
            raise ValueError("all modes need the same beam")
        if abs(mode.z[0] - z0) > 1e-12 or abs(mode.z[-1] - z1) > 1e-12:
            raise ValueError("all modes need the same axial extent")
        chi = chi_prime(abs(mode.m), mode.p)
        s = np.pi * b.beta_perp**2 / b.beta_par / cp.wavelength_m
        zz = np.linspace(z0, z1, 2001)
        k2 = (2 * np.pi * cp.frequency_hz / C) ** 2 - (chi / mode.profile.radius(zz)) ** 2
        dmax = delta_max
        if b_range is not None:
            omc = E_CHARGE * np.asarray(b_range, dtype=float) / (b.gamma * M_E)
            d = 2 * (1 - cp.n * omc / (2 * np.pi * cp.frequency_hz)) / b.beta_perp**2
            dmax = max(dmax, float(np.abs(d).max()) + 0.5)
        rate = max(rate, np.sqrt(np.abs(k2)).max(), s * (dmax + 1))
        fhat = np.abs(np.asarray(mode.f))
        fhat = fhat / fhat.max()
        sigma = 2 * s / C**2 * np.trapezoid(fhat**2, mode.z) * cp.current_per_amp / cp.q_total
        rows.append((chi, mode.profile, s, sigma, cp.n, cp.q_ohmic, cp.q_total, complex(mode.omega)))
    steps = int(np.ceil((z1 - z0) * rate * points_per_radian))
    z = np.linspace(z0, z1, steps + 1)
    zm = 0.5 * (z[1:] + z[:-1])
    kp = np.stack([(r[0] / r[1].radius(z)) ** 2 for r in rows], -1)
    kpm = np.stack([(r[0] / r[1].radius(zm)) ** 2 for r in rows], -1)
    col = [np.array([r[i] for r in rows]) for i in range(2, 8)]
    return LinearSetup(z, kp, kpm, col[0].astype(float), col[1].astype(float), col[2].astype(int),
                       col[3].astype(float), col[4].astype(float), float(b.gamma),
                       float(b.beta_perp), col[5].astype(complex))


def setup(cp, mode, **kw) -> LinearSetup:
    """A ``LinearSetup`` for one coupled cold mode (``setup_many``)."""
    return setup_many([(cp, mode)], **kw)


def detuning(ls: LinearSetup, omega, b_t, row=0):
    """Δ = 2(1 − n ω_c/ω)/β⊥² at a real frequency ω [rad/s] and field B [T]."""
    omc = E_CHARGE * np.asarray(b_t, dtype=float) / (ls.gamma * M_E)
    return 2 * (1 - ls.n[row] * omc / np.asarray(omega, dtype=float)) / ls.beta_perp**2


def shoot(ls: LinearSetup, omega, current_a, b_t, row=0, history=False):
    """Output mismatch (f' − i k_out f)/(k_out f) of the field started at the gun
    end with the outgoing (decaying) condition, beam on (RK4).

    omega may be complex (the detuning uses its real part); omega, current,
    b_t and row (the mode) broadcast to one shape. Zero at an eigenfrequency of
    the beam-loaded cavity. b_t None: no beam (the current is then ignored).
    The grid is set for |Δ| up to ``setup``'s delta_max; far beyond it RK4 is
    unstable and returns NaN. history=True also returns f at the nodes
    (unscaled, leading axis z).
    """
    cold = b_t is None
    omega, cur, b, row = np.broadcast_arrays(np.asarray(omega, dtype=complex),
                                             np.asarray(current_a, dtype=float),
                                             np.asarray(0.0 if cold else b_t, dtype=float),
                                             np.asarray(row, dtype=int))
    shape = omega.shape
    omega, cur, b, row = omega.ravel(), cur.ravel(), b.ravel(), row.ravel()
    s = ls.s[row]
    ek = (omega / C) ** 2 * (1 + 1j / ls.q_ohmic[row])
    src = ls.sigma[row] * omega**2 * cur
    srx = -1j * ls.n[row] * src
    ids = 0j * b if cold else 1j * detuning(ls, omega.real, b, row) * s
    z = ls.z
    kp, kpm = ls.k_perp2[:, row], ls.k_perp2_mid[:, row]
    h = z[1] - z[0]

    def rhs(v, k2):   # v = (f, f', X, Y), shape (4, K)
        d = np.empty_like(v)
        d[0] = v[1]
        d[1] = (k2 - ek) * v[0] + srx * v[2] + src * v[3]
        d[2] = s * v[0] + ids * v[2]
        d[3] = s * v[2] + ids * v[3]
        return d

    v = np.zeros((4, omega.size), complex)
    v[0] = 1
    v[1] = -1j * _kz(ek - kp[0])
    logs = np.zeros(omega.size)   # ln of the accumulated rescaling
    hist = [(v[0].copy(), logs.copy())] if history else None
    for i in range(z.size - 1):
        k1 = rhs(v, kp[i])
        k2 = rhs(v + h / 2 * k1, kpm[i])
        k3 = rhs(v + h / 2 * k2, kpm[i])
        k4 = rhs(v + h * k3, kp[i + 1])
        v = v + h / 6 * (k1 + 2 * (k2 + k3) + k4)
        if i % 64 == 63:   # the system is linear: rescale against overflow in long cut-off tapers
            sc = np.maximum(np.abs(v[0]), np.abs(v[1]) / s)
            v = v / sc
            logs = logs + np.log(sc)
        if history:
            hist.append((v[0], logs.copy()))
    f, g = v[0], v[1]
    k_out = _kz(ek - kp[-1])
    r = ((g - 1j * k_out * f) / (k_out * f)).reshape(shape)
    if not history:
        return r
    # f relative to its value at the output end (the gun end underflows to 0 if need be)
    f_hist = np.array([fv * np.exp(lg - logs) for fv, lg in hist])
    return r, f_hist.reshape((-1,) + shape)


def cold_frequency(ls: LinearSetup, max_iter=20):
    """Complex eigenfrequencies [rad/s] at zero current, ohmic loss included, (M,)."""
    row = np.arange(ls.modes)
    w = ls.omega_cold.real + 1j * (ls.omega_cold.imag - ls.omega_cold.real / (2 * ls.q_ohmic))
    for _ in range(max_iter):
        dw = np.abs(w) * 1e-9
        r = shoot(ls, np.r_[w, w + dw], 0.0, None, row=np.r_[row, row])
        step = r[: row.size] / ((r[row.size:] - r[: row.size]) / dw)
        w = w - step
        if np.all(np.abs(step) < np.abs(w) * 1e-14):
            break
    return w


def _kappa(ls: LinearSetup, b):
    """First-order shift per ampere κ = δω/I, (M, nb), and the cold ω, (M,)."""
    m = ls.modes
    row = np.arange(m)
    w = cold_frequency(ls)
    _, f = shoot(ls, w, 0.0, None, row=row, history=True)          # (nz, M)
    f = f / f[np.argmax(np.abs(f), axis=0), row]
    z = ls.z
    h = z[1] - z[0]
    ek = (w / C) ** 2 * (1 + 1j / ls.q_ohmic)
    k_in, k_out = _kz(ek - ls.k_perp2[0]), _kz(ek - ls.k_perp2[-1])
    eps = 1 + 1j / ls.q_ohmic
    norm = (2 * eps * w / C**2 * np.trapezoid(f**2, z, axis=0)
            + 1j * eps * w / C**2 * (f[-1] ** 2 / k_out + f[0] ** 2 / k_in))
    s = ls.s[:, None]
    nn = ls.n[:, None]
    ids = 1j * detuning(ls, w.real[:, None], b[None, :], row[:, None]) * s
    fm = 0.5 * (f[1:] + f[:-1])
    x = np.zeros((m, b.size), complex)
    y = np.zeros((m, b.size), complex)
    acc = np.zeros((m, b.size), complex)

    def rhs(fv, x, y):
        fv = fv[:, None]
        return ids * x + s * fv, ids * y + s * x, fv * (y - 1j * nn * x)

    for i in range(z.size - 1):   # RK4 for X, Y and ∫ f j dz together
        a1 = rhs(f[i], x, y)
        a2 = rhs(fm[i], x + h / 2 * a1[0], y + h / 2 * a1[1])
        a3 = rhs(fm[i], x + h / 2 * a2[0], y + h / 2 * a2[1])
        a4 = rhs(f[i + 1], x + h * a3[0], y + h * a3[1])
        x = x + h / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
        y = y + h / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
        acc = acc + h / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
    return (ls.sigma * w**2 / norm)[:, None] * acc, w


def _squeeze(ls, *arrays):
    return tuple(a[0] for a in arrays) if ls.modes == 1 else arrays


def first_order(ls: LinearSetup, b_t):
    """First-order (perturbation-theory) start current [A] and frequency [Hz].

    The beam moves the complex eigenfrequency of the open cavity by δω = κ I,

        κ = σ ω² ∫ f j[f] dz / N,
        N = ∫ 2εω/c² f² dz + i εω/c² (f_out²/k_out + f_in²/k_in),

    with f the cold mode itself, not its conjugate: the adjoint of a reciprocal
    open resonator is the mode (the boundary terms come from the ω-dependence of
    the outgoing-wave conditions). The start current cancels the cold decay,
    I = −Im ω_cold / Im κ (inf where Im κ ≤ 0). Exact to first order in I and
    cheap, but the second-order change of the field shape, which
    ``start_current`` includes, is not small: 15–20 percent for q ≥ 2 of the
    0.33 THz cavity, up to a factor 2.5 on W7-X's low-field side (tested).
    Returns (current, frequency), shape (nb,) for one mode, (M, nb) for several.
    """
    b = np.atleast_1d(np.asarray(b_t, dtype=float))
    kappa, w = _kappa(ls, b)
    with np.errstate(divide="ignore", invalid="ignore"):
        cur = np.where(kappa.imag > 0, -w.imag[:, None] / kappa.imag, np.inf)
    shift = kappa.real * np.where(np.isfinite(cur), cur, np.nan)
    return _squeeze(ls, cur, (w.real[:, None] + shift) / (2 * np.pi))


def _newton_real(ls, b, row, u, y, max_iter=30, tol=1e-9):
    """Newton for the start condition in u = (ω/ω_ref − 1)·Q and y = ln I, with
    ω_ref the cavity.py frequency of each entry's mode."""
    w_ref, q = ls.omega_cold.real[row], ls.q_total[row]
    du = dy = 1e-6
    b, u, y = (np.atleast_1d(np.asarray(v, dtype=float)).copy() for v in (b, u, y))
    res = np.full(b.size, np.inf)
    k = b.size
    for _ in range(max_iter):
        w = w_ref * (1 + u / q)
        cur = np.exp(y)
        r = shoot(ls, np.r_[w, w * (1 + du / q), w], np.r_[cur, cur, cur * np.exp(dy)],
                  np.r_[b, b, b], row=np.r_[row, row, row])
        r0, ru, ry = r[:k], (r[k:2 * k] - r[:k]) / du, (r[2 * k:] - r[:k]) / dy
        res = np.abs(r0)
        live = res >= tol
        if not live.any():
            break
        det = ru.real * ry.imag - ry.real * ru.imag
        with np.errstate(divide="ignore", invalid="ignore"):
            su = -(r0.real * ry.imag - ry.real * r0.imag) / det
            sy = -(ru.real * r0.imag - r0.real * ru.imag) / det
        u = np.where(live, u + np.clip(np.nan_to_num(su), -0.3, 0.3), u)
        y = np.where(live, y + np.clip(np.nan_to_num(sy), -0.5, 0.5), y)
    return u, y, res < tol


def _start_current(ls, b_t, i_max, ratio, tol):
    """Body of ``start_current`` (which wraps it in np.errstate)."""
    b = np.atleast_1d(np.asarray(b_t, dtype=float))
    m, nb = ls.modes, b.size
    current = np.full((m, nb), np.inf)
    freq = np.full((m, nb), np.nan)
    found = np.zeros((m, nb), bool)
    kappa, w_c = _kappa(ls, b)
    with np.errstate(divide="ignore", invalid="ignore"):
        cur1 = np.where(kappa.imag > 0, -w_c.imag[:, None] / kappa.imag, np.inf)
    base = cur1.min(axis=1)                          # lowest first-order start current per mode
    cap = 30 * base if i_max is None else np.full(m, float(i_max))
    with np.errstate(divide="ignore", invalid="ignore"):
        top = np.where(np.isfinite(base), cap / base, 0.0).max(initial=0.0)
    if top <= 0.1:
        return _squeeze(ls, current, freq, found)
    fac = 0.1 * ratio ** np.arange(int(np.ceil(np.log(top / 0.1) / np.log(ratio))) + 1)
    # flattened entries (mode, B)
    row = np.repeat(np.arange(m), nb)
    col = np.tile(np.arange(nb), m)
    bb = b[col]
    base_e = np.where(np.isfinite(base), base, 0.0)[row]
    kap = kappa.ravel()
    bw = (w_c.real / ls.q_total)[row]               # loaded bandwidth [rad/s]
    live = np.isfinite(base)[row]
    # start from first order (accurate at small current): ω = ω_c + κ I
    x0, x1, x2 = 0.0, fac[0] / ratio**2, fac[0] / ratio
    w2 = w_c[row] + 0j * kap
    w1 = w_c[row] + kap * x1 * base_e
    w0 = w_c[row] + kap * x2 * base_e
    bracket = np.full((m * nb, 4), np.nan, complex)  # I_a, ω_a, I_b, ω_b
    for xf in fac:
        live &= xf * base_e <= cap[row]
        idx = np.nonzero(live)[0]
        if idx.size == 0:
            break
        l0 = (xf - x1) * (xf - x2) / ((x0 - x1) * (x0 - x2))
        l1 = (xf - x0) * (xf - x2) / ((x1 - x0) * (x1 - x2))
        l2 = (xf - x0) * (xf - x1) / ((x2 - x0) * (x2 - x1))
        pred = l0 * w2[idx] + l1 * w1[idx] + l2 * w0[idx]
        ww = pred.copy()
        conv = np.zeros(idx.size, bool)
        for _ in range(8):
            todo = np.nonzero(~conv)[0]
            e = idx[todo]
            wt = ww[todo]
            dw = np.abs(wt) * 1e-9
            r = shoot(ls, np.r_[wt, wt + dw], np.r_[xf * base_e[e], xf * base_e[e]],
                      np.r_[bb[e], bb[e]], row=np.r_[row[e], row[e]])
            step = r[: todo.size] / ((r[todo.size:] - r[: todo.size]) / dw)
            ww[todo] = wt - step
            conv[todo] = np.abs(step) < 1e-8 * bw[e]
            if conv.all():
                break
        # lost: no convergence, or a jump far beyond the predictor's reach
        lost = ~conv | (np.abs(ww - pred) > 0.5 * bw[idx])
        started = ~lost & (ww.imag >= 0)
        st = idx[started]
        bracket[st] = np.stack([x2 * base_e[st], w0[st], xf * base_e[st], ww[started]], -1)
        w2[idx], w1[idx], w0[idx] = w1[idx], w0[idx], np.where(lost, w0[idx], ww)
        live[idx[lost | started]] = False
        x0, x1, x2 = x1, x2, xf
    has = np.nonzero(np.isfinite(bracket[:, 0].real))[0]
    uu = np.full(m * nb, np.nan)
    yy = np.full(m * nb, np.nan)
    ok_e = np.zeros(m * nb, bool)
    w_ref, q_e = ls.omega_cold.real[row], ls.q_total[row]
    if has.size:
        ia, wa, ib, wb = (bracket[has, i] for i in range(4))
        t = np.clip(-wa.imag / (wb.imag - wa.imag), 0, 1)
        i0 = (ia + t * (ib - ia)).real
        u0 = ((wa + t * (wb - wa)).real / w_ref[has] - 1) * q_e[has]
        u, y, conv = _newton_real(ls, bb[has], row[has], u0, np.log(i0), tol=tol)
        near = conv & (np.abs(y - np.log(i0)) < 0.5) & (np.abs(u - u0) < 0.3)
        uu[has[near]], yy[has[near]] = u[near], y[near]
        ok_e[has[near]] = True
    tried = ok_e.copy()
    for _ in range(3):   # repair from neighbours in B (same mode)
        okg = ok_e.reshape(m, nb)
        left = np.c_[np.zeros((m, 1), bool), okg[:, :-1]].ravel()
        right = np.c_[okg[:, 1:], np.zeros((m, 1), bool)].ravel()
        todo = np.nonzero(~tried & (left | right))[0]
        if todo.size == 0:
            break
        src_i = np.where(left[todo], todo - 1, todo + 1)
        u2, y2, conv = _newton_real(ls, bb[todo], row[todo], uu[src_i], yy[src_i], max_iter=12,
                                    tol=tol)
        good = (conv & (np.abs(u2 - uu[src_i]) < 0.3) & (np.abs(y2 - yy[src_i]) < 0.5)
                & (np.exp(y2) < cap[row[todo]]))
        tried[todo] = True
        k = todo[good]
        uu[k], yy[k] = u2[good], y2[good]
        ok_e[k] = True
    found = ok_e.reshape(m, nb)
    current[found] = np.exp(yy.reshape(m, nb)[found])
    freq[found] = (w_ref * (1 + uu / q_e) / (2 * np.pi)).reshape(m, nb)[found]
    return _squeeze(ls, current, freq, found)


def start_current(ls: LinearSetup, b_t, i_max=None, ratio=1.3, tol=1e-9):
    """Self-consistent linear start current [A] and frequency [Hz] against B.

    The start problem has a root (ω, I) for every axial mode, and in a long
    cavity the next one is only a few loaded bandwidths away, so a root found
    from a guess may belong to another mode. Here each cold mode's complex
    eigenfrequency is followed as the current rises (geometric steps of
    ``ratio`` from 0.1 × the mode's lowest first-order start current, quadratic
    predictor, Newton), at every B and for every mode at once; the start current
    is where its imaginary part reaches zero, refined by Newton on the real
    start condition. A point lost on the way (a step too long near another
    eigenvalue) is retried from a found neighbour in B and kept if it lands
    close to it. Currents above ``i_max`` (default 30 × the lowest first-order
    start current of the mode) are not followed. b_t must be sorted.

    Returns (current, frequency, found), shape (nb,) for one mode, (M, nb) for
    several; current is inf and frequency NaN where the mode does not start
    below i_max or could not be followed.
    """
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        # far off resonance (|Δ| beyond the grid) or past a lost eigenvalue the
        # shots overflow to NaN; those points are simply not found
        return _start_current(ls, b_t, i_max, ratio, tol)


def first_order_amps(cp, mode, b_t, **kw):
    """``first_order`` for a coupled cold mode; returns the current [A] only."""
    return first_order(setup(cp, mode, **kw), b_t)[0]


def start_current_amps(cp, mode, b_t, **kw):
    """``start_current`` for a coupled cold mode; returns the current [A] only."""
    return start_current(setup(cp, mode), b_t, **kw)[0]
