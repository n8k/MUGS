"""Full-orbit (Boris) check of the slow-variable equations, after ROCK's unit
tests [@wu2025rock, Fig. 1]: a probe beam of 63 electrons around one guiding
centre, in a fixed field. See research/NOTES_FULLORBIT.md for the numbers."""

from math import factorial

import numpy as np
import pytest

from mugs import fullorbit as fo
from mugs import interaction as it
from mugs.constants import C, E_CHARGE, M_E
from mugs.orbit import QM


def test_boris_em_static_field_gyration_is_exact():
    # Plain Boris rotates by 2·atan(ω_c dt/2): a frequency error (ω_c dt)²/12,
    # which in Δ = 2(1 − nω_c/ω)/β⊥² would be 0.2 at β⊥ = 0.15. The corrected
    # rotation is exact.
    b0, beta = 5.5, 0.3
    gamma = 1 / np.sqrt(1 - beta**2)
    omega_c = E_CHARGE * b0 / (gamma * M_E)
    dt = 2 * np.pi / omega_c / 20
    u = np.array([[gamma * beta * C], [0.0], [0.0]])
    x = np.zeros((3, 1))
    b = np.array([[0.0], [0.0], [b0]])
    steps = 1000
    for _ in range(steps):
        x, u = fo.boris_em(x, u, np.zeros((3, 1)), b, dt)
    angle = np.arctan2(u[1, 0], u[0, 0])  # electrons turn counter-clockwise in +B
    expected = (omega_c * dt * steps + np.pi) % (2 * np.pi) - np.pi
    assert angle == pytest.approx(expected, abs=1e-9)
    assert np.hypot(u[0, 0], u[1, 0]) == pytest.approx(gamma * beta * C, rel=1e-12)


def test_boris_em_uniform_electric_field_is_exact():
    e = np.array([[0.0], [0.0], [1e6]])
    u, x = np.zeros((3, 1)), np.zeros((3, 1))
    dt = 1e-12
    for _ in range(100):
        x, u = fo.boris_em(x, u, e, np.zeros((3, 1)), dt)
    assert u[2, 0] == pytest.approx(QM * 1e6 * 100 * dt, rel=1e-12)


@pytest.mark.parametrize("n", [1, 2, 3])
def test_amplitude_matches_danly_temkin_small_larmor_radius(n):
    # F = (E₀/cB₀) β⊥^(n−4) n^(n−1)/(2^(n−1) n!) with E₀ = |A| k⊥, up to O(β⊥²).
    p = it.gaussian(16.0)
    for bp, tol in [(0.05, 5e-3), (0.01, 2e-4)]:
        s = fo.setup(0.1, 0.5, n, p, beta_perp=bp, beta_par=bp)
        e0 = s.amplitude * s.k_perp
        f_dt = e0 / (C * s.b0) * bp ** (n - 4) * n ** (n - 1) / (2 ** (n - 1) * factorial(n))
        assert f_dt == pytest.approx(0.1, rel=tol)


def test_rf_field_obeys_faraday_and_is_divergence_free():
    p = it.gaussian(16.0)
    s = fo.setup(0.2, 0.5, 2, p, beta_perp=0.2, beta_par=0.2)
    rng = np.random.default_rng(1)
    pts = rng.uniform(-1, 1, (3, 5)) * np.array([[2 * s.r_larmor], [2 * s.r_larmor],
                                                  [0.3 * s.z_end]])
    t, h, ht = 1.3e-11, 1e-3 * s.r_larmor, 1e-3 / s.omega

    def field(dx=(0, 0, 0), dt=0.0):
        d = np.array(dx, dtype=float)[:, None]
        q = pts + d
        return fo.rf_field(s, p, q[0], q[1], q[2], t + dt)

    def d_dx(i, comp):
        step = [0, 0, 0]
        step[i] = h
        plus, minus = field(step)[comp], field([-v for v in step])[comp]
        return (plus - minus) / (2 * h)

    de = [d_dx(i, 0) for i in range(3)]       # de[i][j] = ∂E_j/∂x_i
    curl_e = np.array([de[1][2] - de[2][1], de[2][0] - de[0][2], de[0][1] - de[1][0]])
    db_dt = (field(dt=ht)[1] - field(dt=-ht)[1]) / (2 * ht)
    scale = np.abs(curl_e).max()
    assert np.abs(db_dt + curl_e).max() < 1e-5 * scale
    div_e = de[0][0] + de[1][1] + de[2][2]
    assert np.abs(div_e).max() < 1e-6 * np.abs(de[0][0]).max()


def test_small_signal_gain_matches():
    # Linear regime: both η⊥ ∝ F²; the start current depends only on this.
    p = it.gaussian(15.0)
    model = it.efficiency(0.005, 0.3, 1, p, n_electrons=63)
    boris = fo.efficiency(0.005, 0.3, 1, p, beta_perp=0.2, beta_par=0.2).eta_perp
    assert boris == pytest.approx(model, rel=0.03)


# (n, F, μ, Δ): the n = 1 and n = 2 efficiency peaks over Δ, and a point on the
# steep high-Δ side of the n = 2 peak, where the phase dynamics matter most.
CASES = [
    (1, 0.12, 15.0, 0.5032),
    (2, 0.227, 16.0, 0.5476),
    (2, 0.227, 16.0, 0.6),
]


@pytest.mark.parametrize(("n", "F", "mu", "delta"), CASES)
def test_full_orbits_reproduce_slow_variable_efficiency(n, F, mu, delta):
    p = it.gaussian(mu)
    model = it.efficiency(F, delta, n, p, n_electrons=63)
    r = fo.efficiency(F, delta, n, p, beta_perp=0.2, beta_par=0.2)
    # Measured 2026-12-20: differences +0.004, +0.012, −0.010 (η⊥ 0.68, 0.72, 0.28).
    assert r.eta_perp == pytest.approx(model, abs=0.015)
    assert r.gc_drift < 0.3  # guiding centres stay put to a fraction of r_L


def _travelling(mu, kappa):
    g = it.gaussian(mu)
    return it.Profile(lambda z: np.exp(-((2 * z / mu) ** 2) + 1j * kappa * z), g.start, g.end)


@pytest.mark.parametrize("delta", [0.2, 1.0])
def test_travelling_wave_doppler_sign(delta):
    # A forward wave f = g e^{iκζ} (e^{−iωt} convention, as cavity.py) shifts the
    # resonance to Δ − κ: the full orbits at Δ = 1.0, κ = 0.8 match the standing
    # wave at Δ = 0.2. The slow model must take f as given; its conjugate
    # (the M4 code until 2026-12-22) shifts the resonance the wrong way.
    # Measured 2026-12-22, F = 0.05, μ = 10: full 0.1755 / −0.0788 at Δ = 1.0 / 0.2,
    # slow 0.1750 / −0.0806, conjugated 0.0001 / 0.0002.
    mu, kappa, F = 10.0, 0.8, 0.05
    p = _travelling(mu, kappa)
    full = fo.efficiency(F, delta, 1, p, beta_perp=0.12, beta_par=0.12).eta_perp
    assert full == pytest.approx(it.efficiency(F, delta, 1, p, n_electrons=63), abs=0.005)
    standing = it.efficiency(F, delta - kappa, 1, it.gaussian(mu), n_electrons=63)
    assert full == pytest.approx(standing, abs=0.01)
    conj = it.efficiency(F, delta, 1, _travelling(mu, -kappa), n_electrons=63)
    assert abs(full - conj) > 0.05


def test_disagreement_shrinks_as_beta_perp_squared():
    # The slow-variable equations are the β⊥ → 0 limit (n β⊥²/2 ≪ 1): halving
    # β⊥ should cut the difference about fourfold (measured 3.7).
    p = it.gaussian(16.0)
    model = it.efficiency(0.227, 0.5476, 2, p, n_electrons=63)
    diff = [fo.efficiency(0.227, 0.5476, 2, p, beta_perp=bp, beta_par=bp).eta_perp - model
            for bp in (0.3, 0.15)]
    assert 2.5 < diff[0] / diff[1] < 5.5


def test_bad_inputs():
    p = it.gaussian(16.0)
    with pytest.raises(ValueError):
        fo.setup(0.1, 0.5, 1, p, beta_perp=0.8, beta_par=0.7)
    with pytest.raises(ValueError):
        fo.setup(0.1, 0.5, 1, p, beta_perp=0.0, beta_par=0.3)
