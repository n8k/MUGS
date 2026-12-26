"""MUGS-1 validation: cold-cavity eigenmode solver (mugs.cavity).

Order of trust: exact closed resonator -> semi-analytic open step cavity ->
internal identities (energy balance, boundary placement, two integrators) ->
W7-X TH1507 benchmark (published geometry; uptaper shape and the reading of
"rounded over 4/6 mm" are modelled, see cavity.w7x_cavity).
"""

import numpy as np
import pytest
from scipy.optimize import fsolve

from mugs import cavity as cv
from mugs.constants import C
from mugs.modes import chi_prime
from mugs.reference import ANDERSON_2004_FIG2 as ANDERSON_FIG2
from mugs.reference import CHOI_2006_FIG2 as CHOI_FIG2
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
    return cv.solve_mode(cv.w7x_cavity(), M, P)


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


def test_transfer_matrix_matches_adaptive_shooter(w7x_mode):
    # Two independent integrators (Magnus steps vs adaptive DOP853) of the same ODE.
    prof = w7x_mode.profile
    for w in (w7x_mode.omega, w7x_mode.omega * (1 + 2e-3), w7x_mode.omega * (1 - 5e-3)):
        _, f, df = cv.shoot(w, prof, CHI, rtol=1e-12)
        y = cv.transfer_matrix(w, prof, CHI) @ cv._start_state(w, prof, CHI, "outgoing")
        scale = max(abs(f[-1]), abs(df[-1]) / abs(w / C))
        assert abs(y[0] - f[-1]) < 1e-9 * scale
        assert abs(y[1] - df[-1]) < 1e-9 * scale * abs(w / C)


def test_transfer_matrix_exact_for_uniform_guide():
    # Constant radius: f'' + k^2 f = 0 has the transfer matrix [[cos, sin/k], [-k sin, cos]].
    prof = cv.CavityProfile(z=np.array([0.0, 0.0123]), r=np.array([0.02, 0.02]))
    w = 2 * np.pi * 141e9 * (1 - 0.5j / 500)
    k = cv.kz_branch(cv.kz_squared(w, 0.02, CHI))
    kl = k * 0.0123
    exact = np.array([[np.cos(kl), np.sin(kl) / k], [-k * np.sin(kl), np.cos(kl)]])
    got = cv.transfer_matrix(w, prof, CHI, dz=1e-3)
    assert np.allclose(got, exact, rtol=1e-12, atol=1e-12 * abs(k))


def test_fundamental_is_highest_q(w7x_mode):
    lo, hi = 0.998 * cv.estimate_frequency(w7x_mode.profile, M, P, q=0), 141.6e9
    spectrum = cv.find_modes(w7x_mode.profile, M, P, lo, hi)
    assert len(spectrum) >= 2
    assert max(md.q_diffractive for md in spectrum) == pytest.approx(w7x_mode.q_diffractive)


def test_w7x_cold_cavity_benchmark(w7x_mode):
    # Published cold-cavity calculation: Q = 855, 140.3 GHz (short pulse).
    # Q is held to 10 %: about the spread from the modelled rounding (see below).
    f_cut = C * CHI / (2 * np.pi * R0)
    assert f_cut < w7x_mode.frequency
    assert w7x_mode.frequency == pytest.approx(W["frequency_short_pulse_hz"], rel=1e-3)
    assert w7x_mode.q_diffractive == pytest.approx(W["q_cold"], rel=0.10)


def test_roundings_are_smooth():
    prof = cv.w7x_cavity()
    slope = np.diff(prof.r) / np.diff(prof.z)
    # No kink: the slope never jumps by more than a few percent of the 3 deg taper
    # (a sharp corner would jump by the full taper slope).
    assert np.max(np.abs(np.diff(slope))) < 0.05 * np.tan(np.radians(3.0))
    # The middle of the cylindrical part keeps the published radius.
    z_mid = W["cavity_downtaper_length_m"] + W["cavity_length_m"] / 2
    assert prof.radius(z_mid) == pytest.approx(R0, abs=1e-12)


def test_unknown_uptaper_shape_matters_little(w7x_mode):
    # Only the uptaper's initial angle is published; ending it at 2 or 5 deg
    # instead of 3 must move Q by a few percent at most.
    for end in (2.0, 5.0):
        mode = cv.solve_mode(cv.w7x_cavity(uptaper_end_deg=end), M, P)
        assert mode.q_diffractive == pytest.approx(w7x_mode.q_diffractive, rel=0.03)
        assert mode.frequency == pytest.approx(w7x_mode.frequency, rel=1e-4)


def test_borie_te10_4_published_cavity():
    """Borie 1991, KfK 4898, pp. 11-12: TE10,4 cavity, R0 = 8.11 mm,
    5 deg x 10 mm / 11 mm straight / 3 deg x 12 mm. Single-mode (Vlasov)
    result: 140.128 GHz, Q = 590. MUGS-1 gave 140.129 GHz, Q = 586."""
    prof = cv.CavityProfile.from_angles(8.11e-3, 10e-3, 5.0, 11e-3, 12e-3, 3.0, "Borie TE10,4")
    mode = cv.solve_mode(prof, 10, 4)
    assert mode.frequency == pytest.approx(140.128e9, rel=1e-4)
    assert mode.q_diffractive == pytest.approx(590, rel=0.03)


def test_iatrou_te28_8_cavity():
    """EU 170 GHz ITER design, Iatrou et al. 1995 Fig. 8 and Table 3.

    Frequency 170.004 GHz (their hot value) and Q0 = 1220. MUGS's sharp
    corners (no 4 mm parabolic smoothing) give Q about 10 percent high;
    research/NOTES_IATROU_1995.md.
    """
    prof = cv.CavityProfile.from_angles(16.89e-3, 16e-3, 3.5, 12.5e-3, 15e-3, 4.5, "Iatrou TE28,8")
    mode = cv.solve_mode(prof, 28, 8)
    assert mode.frequency == pytest.approx(170.004e9, rel=1e-4)
    assert mode.q_diffractive == pytest.approx(1220, rel=0.15)


def test_rzesnicki_te34_19_cavity_hollow_approx():
    """Rzesnicki 2007 (FZKA 7299) coaxial cavity, solved without the insert.

    TE34,19's caustic (9.55 mm) lies outside the insert (7.86 mm), so the
    hollow solution is close. With the published 4 mm parabolic smoothing at
    both corners, Q comes within 1 percent of the thesis (1673 vs 1662);
    without it, Q is 19 percent high. See NOTES_RZESNICKI_2007.md.
    """
    prof = cv.tapered_cavity(29.55e-3, 16e-3, 3.0, 22e-3, 2.5, 30e-3, 4e-3, 4e-3,
                             name="Rzesnicki TE34,19")
    mode = cv.solve_mode(prof, 34, 19)
    assert mode.frequency == pytest.approx(170.024e9, rel=5e-4)
    assert mode.q_diffractive == pytest.approx(1662, rel=0.02)


@pytest.mark.parametrize(
    "m, p, f_ghz, q_pub",
    [(43, 15, 236.1, 1443), (31, 11, 170.0, 820), (37, 13, 203.0, 1171), (49, 17, 269.1, 1839)],
)
def test_kalaria_236ghz_cavity(m, p, f_ghz, q_pub):
    """Kalaria et al. 2016 (KIT 236 GHz DEMO hollow cavity), Tables 5 and 9.

    Input taper 16 mm at 2.5 deg, midsection 12 mm of radius 20.88 mm, output
    taper 16 mm at 2.0 deg; parabolic smoothing over 4 mm and 5 mm centred on
    the corners. The published f are operating frequencies, so allow 0.05
    percent; Q agrees within about 1 percent.
    """
    prof = cv.tapered_cavity(20.88e-3, 12e-3, 2.5, 16e-3, 2.0, 16e-3, 4e-3, 5e-3,
                             name="Kalaria 236 GHz")
    mode = cv.solve_mode(prof, m, p)
    assert mode.frequency == pytest.approx(f_ghz * 1e9, rel=5e-4)
    assert mode.q_diffractive == pytest.approx(q_pub, rel=0.02)



@pytest.mark.parametrize("m,p,f_ghz", [(22, 6, 110.09), (24, 7, 124.57)])
def test_tax_dual_cavity_frequency(m, p, f_ghz):
    """Tax 2013 thesis, Table 5-1 (MIT dual-frequency cavity).

    R 19.8 mm, straight 17 mm, 2.5 deg in, 1.0 deg out over the published
    10 mm linear section (the cubic spline after it is not published).
    Only the frequency is checked: Q depends on the unknown spline by
    5 to 8 percent (research/NOTES_TAX_2013.md).
    """
    prof = cv.tapered_cavity(19.8e-3, 17e-3, 2.5, 15e-3, 1.0, 10e-3,
                             name="Tax dual-frequency")
    mode = cv.solve_mode(prof, m, p)
    assert mode.frequency == pytest.approx(f_ghz * 1e9, rel=1e-3)




@pytest.mark.parametrize("m,p,f_thy,q_ref", [
    (22, 6, 110.08, 935), (21, 6, 107.14, None), (19, 7, 109.63, None), (23, 6, 113.01, None),
])
def test_anderson_cavity(m, p, f_thy, q_ref):
    """Anderson 2004: TE22,6 at 110.08 GHz with Q 935 (Fig. 2); Table 2 gives
    the cold-cavity frequencies of the neighbours (measured within 0.07 percent)."""
    z, r = np.array(ANDERSON_FIG2).T / 100
    prof = cv.CavityProfile(z, r, name="Anderson 2004 Fig. 2")
    mode = cv.solve_mode(prof, m, p)
    assert mode.frequency == pytest.approx(f_thy * 1e9, rel=1e-3)
    if q_ref is not None:
        assert mode.q_diffractive == pytest.approx(q_ref, rel=0.05)


@pytest.mark.parametrize("m, p, f_calc, q_ref", [
    (24, 5, 107.055, None), (21, 6, 107.128, None), (22, 6, 110.069, 837),
    (20, 7, 112.630, None), (23, 6, 113.001, None)])
def test_choi_v2005_cavity(m, p, f_calc, q_ref):
    """Choi et al. 2006 [@choi2006v2005] Table III: cold-cavity frequencies of the
    V-2005 cavity (measured within 45 MHz), Q 837 (Table II). Fig. 2 digitised,
    radius scaled 19.794 to 19.80 mm as for Anderson's: within 0.01 percent."""
    z, r = np.array(CHOI_FIG2).T / 100
    prof = cv.CavityProfile(z, r * 19.80 / 19.794, name="Choi 2006 Fig. 2")
    mode = cv.solve_mode(prof, m, p)
    assert mode.frequency == pytest.approx(f_calc * 1e9, rel=1e-4)
    if q_ref is not None:
        assert mode.q_diffractive == pytest.approx(q_ref, rel=0.02)


def test_tax_fig5_10_q_trend():
    """Tax 2013, Fig. 5-10 and Table 5-1: diffractive Q rises with uptaper angle
    and with straight-section length; 17 mm / 1.0 deg gives Q 830.

    A 40 mm linear uptaper stands in for the unpublished spline: with only the
    published 10 mm the cut-off end reverses the angle trend
    (research/NOTES_TAX_2013.md).
    """
    def q(length, angle):
        prof = cv.tapered_cavity(19.8e-3, length, 2.5, 15e-3, angle, 40e-3)
        return cv.solve_mode(prof, 22, 6).q_diffractive

    q_ref = q(17e-3, 1.0)
    assert q_ref == pytest.approx(830, rel=0.05)
    assert q(17e-3, 0.7) < q_ref < q(17e-3, 1.3)
    assert q(16e-3, 1.0) < q_ref < q(18e-3, 1.0)


def _sections(r_in, sections):
    """Profile from a start radius and (length, angle-in-degrees) pieces."""
    r, out = r_in, []
    for length, deg in sections:
        r = r + length * np.tan(np.radians(deg))
        out.append((length, r))
    return out


def _axial_mode(prof, m, p, f_target, rel=4e-4):
    """The found mode nearest f_target (skips the low-Q roots find_modes can
    return between real axial modes)."""
    modes = cv.find_modes(prof, m, p, f_target * (1 - rel), f_target * (1 + rel),
                          q_min=300, q_max=3e5, df=1e6, n_q=40)
    modes = [md for md in modes if md.q_diffractive > 500]
    return min(modes, key=lambda md: abs(md.frequency - f_target))


LI2016_PROFILE = (2.109e-3 - 7.5e-3 * np.tan(np.radians(3.0)),
                  [(7.5e-3, 3.0), (35.5e-3, 0.0), (21.5e-3, 0.7), (23e-3, 2.1)])


@pytest.mark.parametrize("q, f_ghz, q_pub", [
    (1, 330.01, 88034), (2, 330.08, 21992), (3, 330.20, 9751), (4, 330.37, 5455)])
def test_li2016_thz330_cavity(q, f_ghz, q_pub):
    """Li et al. 2016 [@li2016thz330] Table 1: TE-3,4,q cold modes of a 0.33 THz
    second-harmonic cavity (3 deg x 7.5 mm, 35.5 mm at R 2.109 mm, 0.7 deg x
    21.5 mm, 2.1 deg x 23 mm). Frequencies to 0.01 GHz, Q within 1 percent
    (MUGS-1: 87864, 21951, 9738, 5456)."""
    r_in, secs = LI2016_PROFILE
    prof = cv.CavityProfile.from_sections(r_in, _sections(r_in, secs), name="Li 2016")
    mode = _axial_mode(prof, 3, 4, f_ghz * 1e9)
    assert mode.frequency == pytest.approx(f_ghz * 1e9, abs=10e6)
    assert mode.q_diffractive == pytest.approx(q_pub, rel=0.01)


HORNSTEIN_R = 2.041e-3  # fitted to the short-pulse data (Table 4.4)
HORNSTEIN_PROFILE = (HORNSTEIN_R - 4e-3 * np.tan(np.radians(4.7)),
                     [(4e-3, 4.7), (20.5e-3, 0.0), (12.3e-3, 0.25), (24.6e-3, 0.56), (10e-3, 1.3)])


@pytest.mark.parametrize("m, p, f_ghz, q_pub", [
    (0, 2, 164.121, 2600), (0, 2, 164.459, 630), (2, 2, 156.891, 2320), (2, 2, 157.245, 590),
    (4, 2, 217.09, None), (2, 3, 233.148, None), (2, 3, 233.411, None), (2, 3, 233.844, None)])
def test_hornstein_460ghz_cavity(m, p, f_ghz, q_pub):
    """Hornstein 2005 thesis [@hornstein2005phd]: the MIT 460 GHz TE0,6 cavity
    (Fig. 4-16: 4.7 deg x 4 mm, 20.5 mm straight, 0.25 deg x 12.3 mm, 0.56 deg x
    24.6 mm, 1.3 deg; last taper length assumed 10 mm) at the fitted radius
    2.041 mm. Table 5.12 cold-cavity frequencies and Q of TE0,2,q and TE2,2,q,
    Table 5.2 TE4,2,1, Table 5.7 TE2,3,q: frequencies within 0.01 GHz, Q within
    4 percent."""
    r_in, secs = HORNSTEIN_PROFILE
    prof = cv.CavityProfile.from_sections(r_in, _sections(r_in, secs), name="Hornstein 460 GHz")
    mode = _axial_mode(prof, m, p, f_ghz * 1e9)
    assert mode.frequency == pytest.approx(f_ghz * 1e9, abs=10e6)
    if q_pub is not None:
        assert mode.q_diffractive == pytest.approx(q_pub, rel=0.04)
