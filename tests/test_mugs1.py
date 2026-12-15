"""MUGS-1 validation: cold-cavity eigenmode solver (mugs.cavity).

Order of trust: exact closed resonator -> semi-analytic open step cavity ->
internal identities (energy balance, boundary placement, two integrators) ->
W7-X plausibility (NOT a validation: the taper geometry is assumed).
"""

import numpy as np
import pytest
from scipy.optimize import fsolve

from mugs import cavity as cv
from mugs.constants import C
from mugs.modes import chi_prime
from mugs.reference import W7X_140GHZ as W

M, P = W["mode"]
CHI = chi_prime(M, P)
R0 = W["cavity_radius_m"]


@pytest.mark.parametrize("q", [1, 2, 3])
def test_closed_uniform_cavity_exact(q):
    # Uniform guide shorted at both ends: f = sin(q pi z / L), and
    # (omega/c)^2 = (chi/R)^2 + (q pi / L)^2 exactly.
    length = 15e-3
    prof = cv.CavityProfile.uniform(R0, length)
    f_exact = C / (2 * np.pi) * np.hypot(CHI / R0, q * np.pi / length)
    mode = cv.refine_mode(prof, M, P, f_exact * (1 + 3e-4), bc_in="closed", bc_out="closed")
    assert mode.omega.imag == 0
    assert mode.frequency == pytest.approx(f_exact, rel=1e-10)
    shape = np.abs(np.sin(q * np.pi * mode.z / length))
    shape /= shape.max()  # same normalisation as the solver: max of the samples = 1
    assert np.max(np.abs(np.abs(mode.f) - shape)) < 1e-6


def test_open_step_cavity_semi_analytic():
    # Shorted at z = 0, radius R1 for 0 < z < L, then a step up to R2 where the
    # wave propagates out. Matching f and f' at the step gives
    #   k1 cot(k1 L) = i k2,   k_j = sqrt(omega^2/c^2 - (chi/R_j)^2),
    # solved here with fsolve, independently of the shooting solver.
    r1, r2, length = R0, R0 * 1.006, 15e-3

    def eq(v):
        w = complex(v[0], v[1]) * 1e12
        k1 = cv.kz_branch(cv.kz_squared(w, r1, CHI))
        k2 = cv.kz_branch(cv.kz_squared(w, r2, CHI))
        e = k1 * np.cos(k1 * length) - 1j * k2 * np.sin(k1 * length)
        return [e.real, e.imag]

    w0 = C * np.hypot(CHI / r1, np.pi / length)
    sol = fsolve(eq, [w0 / 1e12, -w0 / 2000 / 1e12], xtol=1e-12)
    w_ref = complex(*sol) * 1e12
    q_ref = w_ref.real / (2 * abs(w_ref.imag))

    # The step is a 0.1 um taper (the profile needs strictly increasing z).
    prof = cv.CavityProfile.from_sections(r1, [(length, r1), (1e-7, r2), (5e-3, r2)])
    mode = cv.refine_mode(prof, M, P, w_ref.real / (2 * np.pi) * (1 + 1e-4), q_ref, "closed")
    # 1e-7: the 0.1 um "step" itself shifts the phase by ~k * 1e-7 m.
    assert mode.omega.real == pytest.approx(w_ref.real, rel=1e-7)
    assert mode.q_diffractive == pytest.approx(q_ref, rel=1e-3)


@pytest.fixture(scope="module")
def w7x_mode():
    return cv.solve_mode(cv.illustrative_w7x_cavity(), M, P)


def test_energy_balance_q(w7x_mode):
    # Q from the eigenvalue must equal Q from outgoing flux / stored energy.
    assert w7x_mode.q_energy() == pytest.approx(w7x_mode.q_diffractive, rel=1e-4)


def test_result_independent_of_output_guide_length(w7x_mode):
    # Adding straight guide after the output taper must not change the mode:
    # the outgoing-wave condition is exact in a uniform guide.
    prof = w7x_mode.profile
    longer = cv.CavityProfile(np.append(prof.z, prof.z[-1] + 10e-3), np.append(prof.r, prof.r[-1]))
    mode = cv.refine_mode(longer, M, P, w7x_mode.frequency, w7x_mode.q_diffractive)
    assert mode.omega == pytest.approx(w7x_mode.omega, rel=1e-9)


def test_input_side_is_cut_off(w7x_mode):
    # The field must decay to almost nothing on the gun side of the cavity.
    assert abs(w7x_mode.f[0]) < 1e-3


def test_vectorised_scan_matches_adaptive_shooter(w7x_mode):
    prof = w7x_mode.profile
    w = w7x_mode.omega * (1 + 2e-4)
    _, f, df = cv.shoot(w, prof, CHI)
    k = cv.kz_branch(cv.kz_squared(w, prof.r[-1], CHI))
    ref = (df[-1] - 1j * k * f[-1]) / (abs(k) * abs(f[-1]) + abs(df[-1]))
    assert cv.mismatch_many(np.array([w]), prof, CHI)[0] == pytest.approx(ref, abs=1e-6)


def test_fundamental_is_highest_q(w7x_mode):
    lo, hi = 0.998 * cv.estimate_frequency(w7x_mode.profile, M, P, q=0), 141.6e9
    spectrum = cv.find_modes(w7x_mode.profile, M, P, lo, hi)
    assert len(spectrum) >= 2
    assert max(md.q_diffractive for md in spectrum) == pytest.approx(w7x_mode.q_diffractive)


def test_w7x_like_plausibility(w7x_mode):
    # NOT a validation: the tapers are assumed (see illustrative_w7x_cavity).
    # Compared with the published COLD-cavity values (short-pulse frequency, cold Q).
    f_cut = C * CHI / (2 * np.pi * R0)
    assert f_cut < w7x_mode.frequency
    assert w7x_mode.frequency == pytest.approx(W["frequency_short_pulse_hz"], rel=2e-3)
    assert 0.5 * W["q_cold"] < w7x_mode.q_diffractive < 2 * W["q_cold"]
