"""MUGS-0 validation: analytic limits first, then the W7-X benchmark."""

import numpy as np
import pytest

from mugs import beam, magnet, modes, orbit
from mugs.constants import MU_0
from mugs.reference import W7X_140GHZ as W


# --- Magnet: analytic limits ------------------------------------------------ #
def test_loop_on_axis_matches_textbook():
    a, i = 0.1, 1000.0
    z = np.array([0.0, 0.05, 0.2])
    _, bz = magnet.loop_field(a, 0.0, i, 0.0, z)
    expected = MU_0 * i * a**2 / (2 * (a**2 + z**2) ** 1.5)
    assert np.allclose(bz, expected, rtol=1e-12)


def test_loop_off_axis_continuous_near_axis():
    # The elliptic-integral formula must join the on-axis limit smoothly.
    _, bz_axis = magnet.loop_field(0.1, 0.0, 1000.0, 0.0, 0.03)
    _, bz_near = magnet.loop_field(0.1, 0.0, 1000.0, 1e-5, 0.03)
    assert bz_near == pytest.approx(bz_axis, rel=1e-6)


def test_long_solenoid_centre_field():
    n_i = 1e5  # ampere-turns
    length = 2.0
    coil = magnet.Coil("long", 0.05, 0.051, 0.0, length, n_i, n_r=1, n_z=400)
    mag = magnet.Magnet([coil])
    assert mag.on_axis(0.0) == pytest.approx(MU_0 * n_i / length, rel=2e-3)


def test_divergence_free():
    # div B = (1/r) d(r B_r)/dr + dB_z/dz = 0 away from the windings
    mag = magnet.illustrative_w7x_magnet()
    r, z, h = 0.02, -0.12, 1e-5
    def rbr(rr):
        return rr * mag.field(rr, z)[0]

    def bz(zz):
        return mag.field(r, zz)[1]
    div = (rbr(r + h) - rbr(r - h)) / (2 * h) / r + (bz(z + h) - bz(z - h)) / (2 * h)
    scale = abs(mag.field(r, z)[1]) / 0.1  # B / (characteristic length)
    assert abs(div) < 1e-5 * scale


def test_flux_derivative_gives_bz():
    # psi = 2 pi r A_phi  =>  B_z = (1 / (2 pi r)) d psi / dr
    mag = magnet.illustrative_w7x_magnet()
    r, z, h = 0.03, -0.1, 1e-6
    dpsi = (mag.flux(r + h, z) - mag.flux(r - h, z)) / (2 * h)
    assert dpsi / (2 * np.pi * r) == pytest.approx(mag.field(r, z)[1], rel=1e-6)


def test_tuned_magnet_hits_targets():
    mag = magnet.illustrative_w7x_magnet()
    assert mag.on_axis(0.0) == pytest.approx(W["b_cavity_t"], rel=1e-9)
    assert mag.on_axis(-0.35) == pytest.approx(W["b_gun_t"], rel=1e-9)


# --- Beam kinematics ------------------------------------------------------- #
def test_cyclotron_frequency_28ghz_per_tesla():
    assert beam.cyclotron_frequency(1.0, 0.0) == pytest.approx(27.99e9, rel=1e-3)


def test_adiabatic_alpha_roundtrip_and_mirror():
    a = beam.adiabatic_alpha(1.3, 5.56, 0.237)
    assert beam.adiabatic_alpha(a, 0.237, 5.56) == pytest.approx(1.3)
    b_m = beam.mirror_field(1.3, 5.56)
    assert np.isnan(beam.adiabatic_alpha(1.3, 5.56, b_m * 1.01))


def test_point_field_matches_vector_path():
    # field_xyz's single-point fast path must agree with the broadcast path.
    mag = magnet.illustrative_w7x_magnet()
    pts = np.array([[0.01, 0.0, 0.0], [0.003, -0.004, -0.2], [0.02, 0.03, 0.15], [1e-12, 0, 0.1]])
    batch = mag.field_xyz(pts)
    for p, b in zip(pts, batch, strict=True):
        assert np.allclose(mag.field_xyz(p), b, rtol=1e-13, atol=1e-15)


def test_filament_cache_follows_coil_changes():
    mag = magnet.illustrative_w7x_magnet()
    b1 = mag.on_axis(0.0)
    for c in mag.coils:
        c.ampere_turns *= 2
    assert mag.on_axis(0.0) == pytest.approx(2 * b1, rel=1e-12)
    mag.coils[0].length *= 1.1
    assert mag.on_axis(0.0) != pytest.approx(2 * b1, rel=1e-6)


def test_boris_push_matches_vector_formula():
    # The float-arithmetic push equals the textbook vector form.
    from mugs.constants import C
    rng = np.random.default_rng(1)
    for _ in range(5):
        x, u, b = rng.normal(size=3), rng.normal(size=3) * 1e8, rng.normal(size=3) * 5
        dt = 1e-13
        gamma = np.sqrt(1 + u @ u / C**2)
        tv = orbit.QM * dt / (2 * gamma) * b
        s = 2 * tv / (1 + tv @ tv)
        u_new = u + np.cross(u + np.cross(u, tv), s)
        x_new = x + u_new / np.sqrt(1 + u_new @ u_new / C**2) * dt
        xg, ug = orbit.boris_push(x, u, b, dt)
        assert np.allclose(ug, u_new, rtol=1e-14) and np.allclose(xg, x_new, rtol=1e-14)


# --- Orbit vs adiabatic theory -------------------------------------------- #
def test_boris_conserves_energy_and_gyroradius_uniform_field():
    coil = magnet.Coil("long", 0.5, 0.51, 0.0, 20.0, 5e6, n_r=1, n_z=800)
    mag = magnet.Magnet([coil])
    b0 = mag.on_axis(0.0)
    x, u = orbit.electron_on_field_line(mag, 0.01, 0.0, 80e3, 1.0)
    res = orbit.track(mag, x, u, z_stop=0.05, record_every=1)
    assert np.ptp(res["gamma"]) / res["gamma"][0] < 1e-12
    r_l = np.linalg.norm(res["x"][:, :2] - res["gc"][:, :2], axis=1)
    assert r_l.mean() == pytest.approx(beam.larmor_radius(b0, 80e3, 1.0), rel=1e-3)


@pytest.fixture(scope="module")
def w7x_orbit():
    mag = magnet.illustrative_w7x_magnet()
    z_gun, r_cav = -0.35, W["beam_radius_m"]
    r_gun = mag.field_line_radius(r_cav, 0.0, z_gun)[0]
    b_cav = np.linalg.norm(mag.field_xyz([r_cav, 0, 0]))
    b_gun = np.linalg.norm(mag.field_xyz([r_gun, 0, z_gun]))
    a_gun = float(beam.adiabatic_alpha(W["alpha"], b_cav, b_gun))
    x, u = orbit.electron_on_field_line(mag, r_gun, z_gun, W["voltage_v"], a_gun)
    return orbit.track(mag, x, u, z_stop=0.0)


def test_orbit_reaches_cavity_with_predicted_alpha(w7x_orbit):
    assert w7x_orbit["alpha"][-1] == pytest.approx(W["alpha"], rel=0.01)


def test_orbit_follows_field_line_to_beam_radius(w7x_orbit):
    assert w7x_orbit["gc_r"][-1] == pytest.approx(W["beam_radius_m"], rel=0.01)


# --- Cavity mode vs W7-X ---------------------------------------------------- #
def test_te28_8_cutoff_near_140ghz():
    f = modes.cutoff_frequency(*W["mode"], W["cavity_radius_m"])
    assert f == pytest.approx(W["frequency_hz"], rel=0.002)


def test_beam_radius_at_first_coupling_maximum():
    from scipy.signal import argrelmax

    m, p = W["mode"]
    rb = np.linspace(8e-3, 14e-3, 4001)
    c = modes.coupling_factor(m, p, W["cavity_radius_m"], rb, rotation="co")
    first_max = rb[argrelmax(c)[0][0]]
    assert first_max == pytest.approx(W["beam_radius_m"], rel=0.02)


# --- Published W7-X numbers are mutually consistent ------------------------ #
def test_maquette_record_efficiency_bookkeeping():
    # eta_total = P_out / (P_beam - P_recovered), MODEL.md 0.7 / 6.2b.
    p_beam = W["maquette_record_voltage_v"] * W["current_a"]
    v_dep = W["maquette_record_depression_v"]
    eta = W["maquette_record_power_w"] / (p_beam - v_dep * W["current_a"])
    assert eta == pytest.approx(W["maquette_record_efficiency_total"], abs=0.005)


def test_measured_points_are_self_consistent():
    # Each point's total efficiency follows from its own V, I, V_dep and power
    # (the prototype's voltage is inferred that way, so it closes exactly).
    from mugs.reference import W7X_MEASURED
    for pt in W7X_MEASURED:
        eta = pt["output_power_w"] / ((pt["voltage_v"] - pt["collector_depression_v"])
                                      * pt["current_a"])
        assert eta == pytest.approx(pt["efficiency_total"], abs=0.005), pt["id"]


def test_prototype_budget_adds_up():
    # Table 3 of [@dammertz_w7x_kit]: generated = ohmic + internal stray +
    # window + output, within the stated ±5 %.
    from mugs.reference import W7X_PROTOTYPE_BUDGET
    for name, b in W7X_PROTOTYPE_BUDGET.items():
        parts = b["ohmic"][0] + b["stray_internal"][0] + b["window"][0] + b["output"][0]
        assert parts == pytest.approx(b["generated"][0], abs=2), name
        assert b["output"][0] - b["stray_external"][0] == pytest.approx(b["directed"][0], abs=2)


def test_space_charge_depression_matches_the_design_table():
    from mugs.beam import space_charge_depression
    v = space_charge_depression(81e3, 40.0, W["alpha"], W["beam_radius_m"], W["cavity_radius_m"])
    assert v == pytest.approx(W["space_charge_depression_v"], rel=0.02)


def test_output_efficiency_below_electronic():
    # Q.O., stray and window losses come after the cavity (MODEL.md 3.6).
    assert W["efficiency_output_no_depression"] < W["efficiency_electronic_design"]


def test_th1507u_efficiency_definitions():
    # MODEL.md 3.2b: KIT's "transverse interaction efficiency" relates to the
    # interaction efficiency by alpha^2/(1+alpha^2), not by the relativistic
    # factor beta_perp^2 / (2 (1 - 1/gamma)).
    from mugs.reference import W7X_TH1507U as U

    p_beam = U["kinetic_energy_ev"] * U["current_a"]
    assert U["power_extracted_ideal_beam_w"] / p_beam == pytest.approx(
        U["efficiency_interaction_ideal"], abs=0.002)
    a = U["alpha"]
    assert U["efficiency_transverse_ideal"] * a**2 / (1 + a**2) == pytest.approx(
        U["efficiency_interaction_ideal"], abs=0.001)
    g = beam.gamma_from_kinetic(U["kinetic_energy_ev"])
    beta2 = 1 - 1 / g**2
    rel = beta2 * a**2 / (1 + a**2) / (2 * (1 - 1 / g))
    assert U["efficiency_transverse_ideal"] * rel != pytest.approx(
        U["efficiency_interaction_ideal"], abs=0.01)


def test_cpi_te28_7_cutoff_matches_design_radius():
    """Erckmann 2007 Table II [@erckmann2007ecrh]: CPI 140.2 GHz tube, 19.26 mm.

    Settles the TE28,7 vs TE27,8 discrepancy in Thumm's tables (2023 and 2025
    updates: Table 4 against the SDC table) for this tube.
    """
    radius = 19.26e-3
    assert modes.cutoff_frequency(28, 7, radius) == pytest.approx(140.2e9, rel=0.003)
    assert modes.cutoff_frequency(27, 8, radius) > 145e9


def test_kern_coax_140_beam_radius_at_coupling_maximum():
    """fzk-coax-140: Kern gives about 10 mm (Re/Ro about 1/3); the first
    co-rotating coupling maximum of TE28,16 at Ro = 29.81 mm (hollow-guide form)."""
    from scipy.signal import argrelmax

    rb = np.linspace(8e-3, 12e-3, 4001)
    c = modes.coupling_factor(28, 16, 29.81e-3, rb, rotation="co")
    assert rb[argrelmax(c)[0][0]] == pytest.approx(10.0e-3, rel=0.01)



@pytest.mark.parametrize("m, p, rb_mm", [(19, 7, 9.25), (25, 9, 9.19), (31, 11, 9.13), (37, 13, 9.10)])
def test_qst_mode_family_beam_radii_at_coupling_maxima(m, p, rb_mm):
    """oda2017qst: QST's injection beam radii for its four-mode family in one
    20.87 mm cavity sit on each mode's first co-rotating coupling maximum."""
    from scipy.signal import argrelmax

    rb = np.linspace(7e-3, 11e-3, 8001)
    c = modes.coupling_factor(m, p, 20.87e-3, rb, rotation="co")
    assert rb[argrelmax(c)[0][0]] == pytest.approx(rb_mm * 1e-3, abs=0.02e-3)


def test_sakamoto_2015_qst_numbers():
    """sakamoto2015tst: TE31,8 at 17.9 mm with a 9.13 mm beam (coupling
    maximum); Table 3 launcher bounce angles arccos(m/chi) for TE37,13,
    TE31,11, TE25,9; JT-60SA tube TE22,8 / TE27,10 in a 22.8 mm cavity."""
    from scipy.signal import argrelmax

    rb = np.linspace(7e-3, 11e-3, 8001)
    c = modes.coupling_factor(31, 8, 17.9e-3, rb, rotation="co")
    assert rb[argrelmax(c)[0][0]] == pytest.approx(9.13e-3, abs=0.02e-3)
    assert modes.cutoff_frequency(31, 8, 17.9e-3) == pytest.approx(170e9, rel=1e-3)
    for (m, p), deg in (((37, 13), 65.3665), ((31, 11), 65.3492), ((25, 9), 65.3235)):
        assert np.degrees(np.arccos(m / modes.chi_prime(m, p))) == pytest.approx(deg, abs=0.002)
    assert modes.cutoff_frequency(22, 8, 22.8e-3) == pytest.approx(110e9, rel=3e-3)
    assert modes.cutoff_frequency(27, 10, 22.8e-3) == pytest.approx(137.5e9, rel=3e-3)

def test_th1507u_cutoff_near_frequency():
    from mugs.reference import W7X_TH1507U as U

    f = modes.cutoff_frequency(*U["mode"], U["cavity_radius_m"])
    assert f == pytest.approx(U["frequency_cold_hz"], rel=0.003)


def test_magnet_reconstructs_korean_170ghz_design():
    """Nam, Lee & Jang 2021 (MT-27 poster, nam2021gyromagnet), Table II.

    One solenoid (r 100–147.7 mm, 53 x 174 turns) and two end coils
    (r 100.7–133.3 mm, 37 x 50 turns) 5.3 mm from it, 257.2 mm overall, 150 A.
    The layout follows from the table (0.9 mm turn pitch fits every
    dimension); axial positions are not printed. Published: centre field
    7.2 T, uniformity 0.07 percent on a 10 mm diameter sphere.
    """
    amps, l1, l2, gap = 150.0, 174 * 0.9e-3, 50 * 0.9e-3, 5.3e-3
    z2 = l1 / 2 + gap + l2 / 2
    assert l1 + 2 * (gap + l2) == pytest.approx(257.2e-3, abs=1e-6)
    m = magnet.Magnet([
        magnet.Coil("solenoid", 0.100, 0.1477, 0.0, l1, 53 * 174 * amps, n_r=12, n_z=30),
        magnet.Coil("end+", 0.1007, 0.1333, z2, l2, 37 * 50 * amps, n_r=8, n_z=10),
        magnet.Coil("end-", 0.1007, 0.1333, -z2, l2, 37 * 50 * amps, n_r=8, n_z=10),
    ])
    b0 = m.on_axis(np.array([0.0]))[0]
    assert b0 == pytest.approx(7.2, rel=0.01)
    th = np.linspace(0.0, np.pi, 19)
    br, bz = m.field(5e-3 * np.sin(th), 5e-3 * np.cos(th))
    assert np.abs(np.hypot(br, bz) / b0 - 1).max() == pytest.approx(7e-4, abs=2e-4)


def test_magnet_for_beam_keeps_the_w7x_set_and_carries_kit_238():
    """The W7-X-like coils where they carry the beam; a shorter main coil with a
    wider gun coil for KIT's 50:1 compression (it left the bore with the default
    set, mugs-web 0.7.0 run error 2026-12-25)."""
    from mugs.chain import preset_params, run_chain

    mag, geom = magnet.magnet_for_beam(W["b_cavity_t"], 0.237, -0.350, 10.1e-3)
    assert geom == magnet.GEOMETRIES[0]
    p = preset_params("kit-demo-238")
    r = run_chain(p, ("magnet", "beam", "orbit"))
    assert r.errors == {}
    assert r.scalars["magnet_main_coil_length_m"] < 0.30
    assert r.scalars["orbit_alpha"] == pytest.approx(p.alpha, rel=0.10)   # 1.31 vs 1.22
