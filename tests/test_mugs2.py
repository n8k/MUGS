"""MUGS-2 fixed-field interaction (M4) against Danly and Temkin [@danly1986generalized]."""

import numpy as np
import pytest

from mugs import interaction as it

# Peak transverse efficiency after optimising Δ, Gaussian profile (NOTES_DANLY_TEMKIN.md).
DT_PEAKS = [
    (2, 0.22, 16.0, 0.72),
    (3, 0.15, 16.75, 0.57),
    (4, 0.09, 21.0, 0.45),
    (5, 0.055, 26.0, 0.36),
]


@pytest.mark.parametrize(("n", "F", "mu", "eta"), DT_PEAKS)
def test_danly_temkin_peak_efficiency(n, F, mu, eta):
    # n = 2 is the M4 target (±0.01, PROJECT.md); n = 3-5 are extra checks.
    opt = it.optimise_detuning(F, n, it.gaussian(mu))
    assert opt.value == pytest.approx(eta, abs=0.01)
    assert 0 < opt.delta < 1


def test_second_harmonic_peak_over_f_and_mu():
    # The table gives the peak's location read off a contour plot. Searched
    # over (F, μ) with 256 electrons the peak is 0.7163 at F = 0.227, μ = 16.3
    # (2026-12-20), within the ±0.01 target and above the (0.22, 16) value.
    peak = it.optimise_detuning(0.227, 2, it.gaussian(16.3)).value
    assert peak == pytest.approx(0.7163, abs=5e-4)
    assert peak >= it.optimise_detuning(0.22, 2, it.gaussian(16.0)).value


def test_converged_in_ensemble_and_step():
    # u_out is discontinuous in Δ for single electrons, so η⊥ converges as 1/N.
    prof, ds = it.gaussian(16.0), np.linspace(0.3, 0.8, 51)
    ref = it.efficiency(0.22, ds, 2, prof, n_electrons=1024, steps_per_unit=40)
    got = it.efficiency(0.22, ds, 2, prof)
    assert np.abs(got - ref).max() < 0.008
    assert got.max() == pytest.approx(ref.max(), abs=2e-4)


def test_vectorised_matches_scalar():
    prof = it.gaussian(16.0)
    Fs, ds = np.array([0.1, 0.22, 0.3]), np.array([0.3, 0.55, 0.8])
    batch = it.efficiency(Fs, ds, 2, prof)
    for F, d, e in zip(Fs, ds, batch, strict=True):
        assert it.efficiency(F, d, 2, prof) == pytest.approx(e, rel=1e-12)


def test_tabulated_and_phase_shifted_profiles():
    # A tabulated copy of the Gaussian gives the same η⊥; a constant phase on f
    # only rotates the entry phases (exact for a shift of one phase spacing).
    g = it.gaussian(16.0)
    z = np.linspace(g.start, g.end, 4001)
    tab = it.tabulated(z, g.f(z))
    assert it.efficiency(0.22, 0.55, 2, tab) == pytest.approx(
        it.efficiency(0.22, 0.55, 2, g), abs=1e-5
    )
    shift = np.exp(1j * 2 * np.pi / 32)
    rot = it.tabulated(z, g.f(z) * shift)
    assert it.efficiency(0.22, 0.55, 2, rot) == pytest.approx(
        it.efficiency(0.22, 0.55, 2, g), abs=1e-5
    )


@pytest.mark.parametrize(("n", "mu"), [(1, 15.0), (2, 16.0), (3, 20.0)])
def test_small_signal_start_current_matches_eq17(n, mu):
    # Independent check: Eq. 17 is the closed form for an untruncated Gaussian;
    # the nonlinear equations at small F give it numerically.
    prof = it.gaussian(mu, half_width=2.5)
    deltas = np.array([0.6, 0.8, 1.0, 1.2]) * it.min_start_current(mu, n).delta
    num = it.start_current_numeric(deltas, n, prof, n_electrons=64, steps_per_unit=40)
    assert num == pytest.approx(it.start_current(deltas, mu, n), rel=1e-3)


def test_min_start_current_is_minimum():
    for n, mu in [(1, 15.0), (2, 16.0), (4, 21.0)]:
        opt = it.min_start_current(mu, n)
        grid = np.linspace(0.5, 2.0, 3001) * opt.delta
        assert opt.value <= it.start_current(grid, mu, n).min() * (1 + 1e-9)


def test_universal_start_curve_is_the_long_cavity_limit():
    # Eq. 20 / Fig. 12: for n/μ ≪ 1, I_ST/I_MIN depends on Δ/Δ_MIN only.
    r = np.linspace(0.7, 1.6, 10)
    for n, mu in [(1, 400.0), (3, 1200.0)]:
        opt = it.min_start_current(mu, n)
        ratio = it.start_current(r * opt.delta, mu, n) / opt.value
        assert ratio == pytest.approx(it.universal_start_ratio(r), rel=0.01)
    assert it.universal_start_ratio(1.0) == pytest.approx(1.0)


def test_no_gain_below_threshold_detuning():
    # Eq. 17 has gain only for μx > n, i.e. Δ > 4n/μ² (= 0.03125 at n = 2, μ = 16).
    assert np.isinf(it.start_current(0.03, 16.0, 2))
    assert np.isfinite(it.start_current(0.033, 16.0, 2))


def test_operating_amplitude_closes_energy_balance():
    prof, n, mu = it.gaussian(16.0), 2, 16.0
    for d, factor in [(0.3, 3.0), (0.55, 1.5)]:
        current = factor * float(it.start_current_numeric(d, n, prof))
        F = it.operating_amplitude(current, d, n, prof)
        assert F > 0
        assert F**2 == pytest.approx(it.efficiency(F, d, n, prof) * current, rel=1e-8)
    # Far below any start current the beam sustains nothing.
    assert it.operating_amplitude(1e-3 * it.min_start_current(mu, n).value, 0.3, n, prof) == 0.0


def test_rejects_bad_inputs():
    with pytest.raises(ValueError):
        it.efficiency(0.1, 0.5, 0, it.gaussian(10.0))
    with pytest.raises(ValueError):
        it.efficiency(-0.1, 0.5, 2, it.gaussian(10.0))


# --- Physical units ---------------------------------------------------------- #
def test_normalised_current_reproduces_worked_example():
    # Danly & Temkin p. 18: 241 GHz, TE11,2, n = 2, α = 1.5, 64.3 kV, 6 A,
    # Rₑ = 1.82 mm, L = 1.26 cm: μ = 18.2, I = 6.35e-3. Their I comes out with the
    # diffractive Q_D = 4800 (with Q_T = 3680 it would be 4.89e-3); see the docstring.
    from mugs.constants import C
    from mugs.modes import chi_prime, coupling_factor

    beam = it.Beam(64.3e3, 1.5, 1.82e-3, 6.0)
    lam = C / 241e9
    radius = chi_prime(11, 2) * lam / (2 * np.pi)
    assert np.pi * beam.beta_perp**2 / beam.beta_par * 1.26e-2 / lam == pytest.approx(18.2, abs=0.1)
    g = coupling_factor(11, 2, radius, 1.82e-3, s=2, rotation="co")
    cur = it.normalised_current(6.0, 4800, beam.gamma, beam.beta_perp, lam, 1.26e-2, 2, g)
    assert cur == pytest.approx(6.35e-3, rel=0.01)


def test_effective_length_of_gaussian():
    z = np.linspace(-0.03, 0.03, 6001)
    assert it.effective_length(z, 3 * np.exp(-((2 * z / 0.012) ** 2))) == pytest.approx(
        0.012, rel=1e-6
    )


def test_ohmic_q_te0n_is_r_over_skin_depth():
    from mugs.cavity import ohmic_q
    from mugs.constants import MU_0

    skin = np.sqrt(2 / (2 * np.pi * 140e9 * MU_0 * 5.8e7))
    assert ohmic_q(0, 2, 0.01, 140e9) == pytest.approx(0.01 / skin, rel=1e-12)


@pytest.fixture(scope="module")
def w7x_coupled():
    from mugs import cavity as cv
    from mugs.reference import W7X_140GHZ as W

    beam = it.Beam(
        W["voltage_v"] - W["space_charge_depression_v"],
        W["alpha"],
        W["beam_radius_m"],
        W["current_a"],
    )
    return it.couple(beam, cv.solve_mode(cv.w7x_cavity(), 28, 8))


def test_w7x_coupling_numbers(w7x_coupled):
    cp = w7x_coupled
    assert cp.q_total < cp.q_diffractive < 860
    assert 80e3 < cp.q_ohmic < 100e3  # ideal copper, TE28,8 at 140 GHz
    assert 15 < cp.mu_eff < 21
    assert float(cp.b_field(cp.delta(5.56))) == pytest.approx(5.56, rel=1e-12)


def test_w7x_fixed_field_efficiency_is_plausible(w7x_coupled):
    # Plausibility (M4), not validation: the cold-cavity profile and Q in a fixed
    # field. Best over B at 40 A: η_el ≈ 0.29 near 5.53 T (2026-12-22, after the
    # Doppler-sign fix; 0.28 near 5.61 T before). W7-X's design electronic
    # efficiency is 0.35 at 5.56 T; the self-consistent model (M6) is the real test.
    best = max(
        (it.operating_point(w7x_coupled, b) for b in np.linspace(5.48, 5.58, 11)),
        key=lambda op: op.eta_el,
    )
    assert 0.2 < best.eta_el < 0.4
    assert 5.50 <= best.b_t <= 5.56
    assert best.F**2 == pytest.approx(best.eta_perp * w7x_coupled.current, rel=1e-6)


def test_w7x_start_current(w7x_coupled):
    bs = np.linspace(5.50, 5.70, 21)
    ist = it.start_current_amps(w7x_coupled, bs)
    # The operating mode can start below the 40 A beam current somewhere in range,
    ist_min = np.min(ist)
    assert ist_min < 40
    # the small-signal limit needs only a few electrons,
    ref = it.start_current_amps(w7x_coupled, bs, n_electrons=128)
    fin = np.isfinite(ref)
    assert np.allclose(ist[fin], ref[fin], rtol=1e-5) and np.array_equal(np.isinf(ist), ~fin)
    # and a counter-rotating beam couples (and so starts) far less easily.
    ctr = it.couple(w7x_coupled.beam, _mode_of(w7x_coupled), rotation="counter")
    assert np.min(it.start_current_amps(ctr, bs)) > ist_min


def _mode_of(cp):
    from mugs import cavity as cv

    return cv.solve_mode(cv.w7x_cavity(), cp.m, cp.p)


def test_closure_reproduces_worked_example_reading_of_fig5():
    # Danly & Temkin p. 18: at μ = 18.2, I = 6.35e-3 (2nd harmonic), Fig. 5 (the
    # I–μ map, Δ optimised) gives η⊥ = 0.43. MUGS: 0.421 (2026-12-20), hard-excited.
    prof = it.gaussian(18.2)
    opt = it.optimise_closure(6.35e-3, 2, prof, delta_range=(0.1, 0.7), n_delta=13)
    assert opt.eta == pytest.approx(0.43, abs=0.015)
    assert opt.F**2 == pytest.approx(opt.eta * 6.35e-3, rel=1e-9)
    assert it.efficiency(opt.F, opt.delta, 2, prof) == pytest.approx(opt.eta, abs=1e-6)
    assert it.start_current(opt.delta, 18.2, 2) > 6.35e-3  # beyond the start-current line


def test_closure_below_minimum_start_current_gives_no_field():
    # Far below I_MIN no detuning sustains an oscillation from noise or otherwise.
    opt = it.optimise_closure(
        0.05 * it.min_start_current(18.2, 2).value, 2, it.gaussian(18.2), n_delta=9
    )
    assert opt.eta == 0.0 and opt.F == 0.0


def test_closure_roots_match_operating_amplitude():
    p, cur = it.gaussian(18.2), 6.35e-3
    deltas = np.array([0.2, 0.4, 0.6, 2.5])
    roots = it.closure_roots(cur, deltas, 2, p, n_F=40)
    single = [it.operating_amplitude(cur, d, 2, p, n_scan=40) for d in deltas]
    np.testing.assert_allclose(roots, single, atol=1e-6)
    assert roots[-1] == 0  # far above resonance: no steady state


def test_operating_curve_matches_operating_point():
    from mugs import cavity as cv
    from mugs.reference import W7X_140GHZ as W

    beam = it.Beam(W["voltage_v"] - W["space_charge_depression_v"], W["alpha"],
                   W["beam_radius_m"], W["current_a"])
    cp = it.couple(beam, cv.solve_mode(cv.w7x_cavity(), 28, 8))
    b = np.array([5.61, 5.68])
    curve = it.operating_curve(cp, b, n_F=40)
    for k, bt in enumerate(b):
        op = it.operating_point(cp, bt, n_scan=40)
        assert curve.F[k] == pytest.approx(op.F, abs=1e-6)
        assert curve.eta_el[k] == pytest.approx(op.eta_el, abs=1e-3)


@pytest.mark.parametrize("current", [5.0, 40.0, 150.0])
def test_closure_roots_screen_and_illinois_match_plain_scan(current):
    # The chain's fast settings (8-electron screen, 5 Illinois steps) find the
    # same steady states as a plain scan refined to convergence.
    from mugs import cavity as cv
    from mugs.reference import W7X_140GHZ as W

    beam = it.Beam(W["voltage_v"] - W["space_charge_depression_v"], W["alpha"],
                   W["beam_radius_m"], current)
    cp = it.couple(beam, cv.solve_mode(cv.w7x_cavity(), 28, 8))
    d = cp.delta(np.linspace(cp.b_field(1.0), cp.b_field(-0.6), 33))
    kw = dict(n_F=12, n_electrons=64, steps_per_unit=10.0)
    plain = it.closure_roots(cp.current, d, 1, cp.profile, n_refine=40, **kw)
    fast = it.closure_roots(cp.current, d, 1, cp.profile, n_refine=5, screen_electrons=8, **kw)
    # largest difference 1.2e-5 (150 A, cold W7-X profile; measured 2026-12-22)
    np.testing.assert_allclose(fast, plain, rtol=3e-5, atol=1e-12)
