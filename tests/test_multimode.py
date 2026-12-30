"""MUGS-4 P3 step 2: several modes in one time-dependent run (``timedep.run_modes``, R26).

W7-X at 5.60 T and 40 A: TE28,8 and the counter-rotating TE25,9, the strongest
competitor (``chain.competitor_candidates``). Each can start alone there
(fixed-profile start currents about 22 and 26 A). 64 electrons per beamlet:
about 1.4 percent below 128 in power, enough for who wins.
"""

import numpy as np
import pytest

from mugs import timedep as td
from mugs.chain import w7x_params

B = 5.60
RAMP = td.Ramp((0.0, 30e-9), (0.0, 40.0))


@pytest.fixture(scope="module")
def pair():
    return td.setups_for(w7x_params(), [(25, 9, "counter")], n_electrons=64)


@pytest.fixture(scope="module")
def alone(pair):
    """Each mode alone, started from a small seed (150 ns)."""
    out = []
    for st, cp in pair:
        out.append(td.run_modes([st], B, 150e-9, [td.seed_profile(st, cp, 1e-3)], ramp=RAMP,
                                record_every=100))
    return out


def test_one_mode_is_run():
    (st, cp), = td.setups_for(w7x_params(), [])
    A0 = td.seed_profile(st, cp, 1e-3)
    a = td.run(st, B, 20e-9, A0, ramp=RAMP, record_every=20)
    b = td.run_modes([st], B, 20e-9, [A0], ramp=RAMP, record_every=20)
    assert np.array_equal(a.power_rf_w, b.power_rf_w)
    assert np.array_equal(a.frequency_hz, b.frequency_hz[:, 0])
    assert np.array_equal(a.field_profile, b.field_profiles[0])


def test_one_mode_with_a_voltage_ramp_is_run():
    """A voltage ramp (the beam rebuilt as it moves) with one mode: ``run(gun=)``."""
    p = w7x_params()
    (st, cp), = td.setups_for(p, [], n_electrons=64)
    A0 = td.seed_profile(st, cp, 1e-2)
    ramp = td.Ramp(t=(0.0, 5e-9), voltage_v=(76e3, 81e3))
    gun1 = td.gun_for(p, n_electrons=64)
    st1 = gun1[1](gun1[0].beam(76e3, p.current_a))
    A1 = td._regrid(st.z, A0, st1.z)
    a = td.run(st1, B, 8e-9, A1, ramp=ramp, gun=gun1, record_every=10)
    gunm = td.modes_gun_for(p, [], n_electrons=64)
    b = td.run_modes([st1], B, 8e-9, [A1], ramp=ramp, gun=gunm, record_every=10)
    assert np.array_equal(a.voltage_v, b.voltage_v) and b.voltage_v[-1] == 81e3
    assert np.array_equal(a.power_rf_w, b.power_rf_w)
    assert np.array_equal(a.field_profile, b.field_profiles[0])


def test_beamlets_are_rotated_copies(pair):
    """One mode over several guiding-centre angles: the same run."""
    st, cp = pair[0]
    A0 = td.seed_profile(st, cp, 1e-2)
    one = td.run_modes([st], B, 10e-9, [A0], ramp=RAMP, n_angles=1)
    seven = td.run_modes([st], B, 10e-9, [A0], ramp=RAMP, n_angles=7)
    assert np.allclose(seven.field_profiles[0], one.field_profiles[0], rtol=1e-10, atol=1e-14)


def test_default_angles(pair):
    st0, st1 = (st for st, _ in pair)
    assert (td.azimuthal_index(st0), td.azimuthal_index(st1)) == (27, -26)
    assert td.default_angles([st0]) == 1
    assert td.default_angles([st0, st1]) == 7          # 53 is not a multiple of 7
    from dataclasses import replace
    # ℓ 27 and 6 (TE7,p co): 21 is a multiple of 7, so 11
    assert td.default_angles([st0, replace(st1, m=7, rotation="co")]) == 11
    # same ℓ (TE28,8 and TE28,7 co): no cross term to cancel between them
    same = replace(st1, m=28, rotation="co")
    assert td.default_angles([st0, same]) == 1
    assert td.default_angles([st0, same, st1]) == 7


def test_modes_with_the_same_ell_couple_at_any_angle_count():
    """TE28,8 and TE28,7 co share ℓ = 27: every beamlet sees them with the same
    e^{iℓψ}, so their beam coupling is that of one beamlet, whatever the angles."""
    pairs = td.setups_for(w7x_params(), [(28, 7, "co")], n_electrons=32)
    sts = [st for st, _ in pairs]
    A0s = [td.seed_profile(st, cp, 1e-2) for st, cp in pairs]
    one = td.run_modes(sts, B, 5e-9, A0s, ramp=RAMP, n_angles=1, record_every=50)
    seven = td.run_modes(sts, B, 5e-9, A0s, ramp=RAMP, n_angles=7, record_every=50)
    assert seven.n_angles == 7
    for a, b in zip(one.field_profiles, seven.field_profiles):
        assert np.allclose(b, a, rtol=1e-9, atol=1e-14)
    assert abs(one.field_profiles[1]).max() != pytest.approx(1e-2, rel=1e-3)   # coupled: it moved


def test_noise_floor_leaves_a_mode_that_radiates_nothing_for_a_moment():
    """A field with a node at the output has energy but no outgoing power. Before chain
    0.9.7 the floor lifted it by up to 67 in one step (W7-X SN6 at 83.9 kV)."""
    pairs = td.setups_for(w7x_params(), [(27, 8, "co")], n_electrons=32)
    sts = [st for st, _ in pairs]
    A0s = [td.seed_profile(*pairs[0], 1e-3), td.seed_profile(*pairs[1], 1e-3)]
    A0s[1] = A0s[1] * np.clip((A0s[1].size - 1 - np.arange(A0s[1].size)) / 120.0, 0, 1) ** 3
    ms = td.run_modes(sts, B, 0.5e-9, A0s, ramp=RAMP, record_every=1, floor_w=10.0)
    assert ms.field_peak[:, 1].max() < 1.01e-3      # 5.4e-3 before


def test_cold_loss_is_the_cold_modes():
    for st, cp in td.setups_for(w7x_params(), [(29, 8, "co"), (25, 9, "counter")], n_electrons=32):
        g, A = td._Grid(st, st.omega_cold), td.seed_profile(st, cp, 1.0)
        lost = float(np.trapezoid(abs(A) ** 2, dx=g.h)) * td._cold_loss(st) / g.s**2
        ohmic = float(np.trapezoid(g.kap2.imag * abs(A) ** 2, dx=g.h))
        ends = g.k_out.real * abs(A[-1]) ** 2 + g.k_in.real * abs(A[0]) ** 2
        assert lost == pytest.approx(ends + ohmic, rel=0.02)


def test_a_noise_floor_keeps_a_decaying_mode_at_the_floor():
    """TE29,8, which cannot start at 5.60 T, seeded far below 10 W: pinned at the
    10 W floor while TE28,8 grows; without the floor it decays."""
    pairs = td.setups_for(w7x_params(), [(29, 8, "co")], n_electrons=32)
    sts = [st for st, _ in pairs]
    A0s = [td.seed_profile(*pairs[0], 1e-3), td.seed_profile(*pairs[1], 1e-8)]
    ms = td.run_modes(sts, B, 20e-9, A0s, ramp=RAMP, record_every=20, floor_w=10.0)
    dif = ms.power_diffracted_w[ms.t > 5e-9, 1]
    assert dif.min() > 10.0 * 0.5 and dif.max() < 10.0 * 2     # held by its stored energy
    bare = td.run_modes(sts, B, 20e-9, A0s, ramp=RAMP, record_every=20)
    assert bare.power_diffracted_w[-1, 1] < 1e-3
    each = td.run_modes(sts, B, 20e-9, A0s, ramp=RAMP, record_every=20, floor_w=[0.0, 50.0])
    dif = each.power_diffracted_w[each.t > 5e-9, 1]
    assert dif.min() > 50.0 * 0.5 and dif.max() < 50.0 * 2     # a floor per mode
    with pytest.raises(ValueError):
        td.run_modes(sts, B, 1e-9, A0s, floor_w=[10.0, -1.0])


def test_a_mode_that_cannot_start_leaves_the_other_alone():
    """TE29,8 cannot start at 5.60 T: it decays, and TE28,8 runs as it does alone."""
    pairs = td.setups_for(w7x_params(), [(29, 8, "co")], n_electrons=64)
    (s0, c0), (s1, c1) = pairs
    A0 = td.seed_profile(s0, c0, 0.08)
    ref = td.run_modes([s0], B, 20e-9, [A0], record_every=50)
    two = td.run_modes([s0, s1], B, 20e-9, [A0, td.seed_profile(s1, c1, 1e-3)], record_every=50)
    assert two.power_w[:, 0] == pytest.approx(ref.power_w[:, 0], rel=2e-3)
    assert two.field_peak[-1, 1] < 1e-4


def test_the_faster_mode_wins_and_suppresses_the_other(pair, alone):
    """Equal seeds: TE28,8 (lower start current) takes over and TE25,9, which
    alone would give 0.55 MW, dies out; the beam's power is the sum of the modes'."""
    (s0, c0), (s1, c1) = pair
    r = td.run_modes([s0, s1], B, 150e-9, [td.seed_profile(s0, c0, 1e-3), td.seed_profile(s1, c1, 1e-3)],
                     ramp=RAMP, record_every=100)
    assert alone[1].power_w[-1, 0] > 0.5e6
    assert r.power_w[-1, 0] == pytest.approx(alone[0].power_w[-1, 0], rel=0.01)
    assert r.field_peak[-1, 1] < 1e-8
    assert r.power_w[-1].sum() == pytest.approx(r.power_rf_w[-1], rel=1e-3)
    # the step-to-step ripple of the single-mode push (P2) is larger at 64 electrons
    assert np.nanmax(r.energy_error[r.t > 100e-9]) < 5e-3
    assert r.frequency_hz[-1, 0] == pytest.approx(alone[0].frequency_hz[-1, 0], rel=1e-6)


def test_an_established_mode_holds_off_the_other(pair, alone):
    """Hysteresis: started from TE25,9's own steady state, with TE28,8 seeded,
    TE25,9 keeps the beam although TE28,8 would win from equal seeds."""
    (s0, c0), (s1, c1) = pair
    A1 = alone[1].field_profiles[0]
    w1 = 2 * np.pi * alone[1].frequency_hz[-1, 0]
    r = td.run_modes([s0, s1], B, 60e-9, [td.seed_profile(s0, c0, 1e-3), A1],
                     omega0s=[s0.omega_cold, w1], record_every=100)
    assert r.field_peak[-1, 0] < 1e-3
    # one sample each: the single-mode ripple is about 1 percent at 64 electrons
    assert r.power_w[-1, 1] == pytest.approx(alone[1].power_w[-1, 0], rel=0.02)


def test_run_file_with_modes(tmp_path):
    from mugs.results import read_record

    f = tmp_path / "m.toml"
    f.write_text('name = "m"\ntube = "w7x"\nb_t = 5.6\nt_end_ns = 1\nrecord_every = 5\n'
                 'n_electrons = 16\nmodes = [[25, 9, "counter"]]\ncompetitors = 2\n')
    spec = td.load_run(f)
    assert spec.modes[0] == (25, 9, "counter") and len(spec.modes) == 3   # + TE27,8, TE29,8 ...
    line = td.run_file_job((f, tmp_path / "out", False))
    rec = read_record(tmp_path / "out", line.split()[0])
    s = rec.scalars
    assert s["td_modes"] == 4 and s["td_angles"] == 7
    assert {"td_mode_TE28,8_power_w", "td_mode_TE-25,9_power_w"} <= set(s)
    bad = tmp_path / "b.toml"
    bad.write_text('name = "b"\nt_end_ns = 1\nmodes = [[25, 9, "sideways"]]\n')
    with pytest.raises(ValueError, match="counter"):
        td.load_run(bad)
    g = tmp_path / "g.toml"
    g.write_text('name = "g"\nt_end_ns = 1\nmodes = [[25, 9, "counter"]]\nperp_exponent = 1.267\n'
                 'rebuild_tol = 1e-3\nfloor_w = 10.0\n')
    spec = td.load_run(g)
    assert (spec.perp_exponent, spec.rebuild_tol, spec.floor_w) == (1.267, 1e-3, 10.0)
    assert spec.settings()["floor_w"] == 10.0
    one = tmp_path / "one.toml"
    one.write_text('name = "one"\nt_end_ns = 1\nfloor_w = 10.0\n')
    with pytest.raises(ValueError, match="several modes"):
        td.load_run(one)


def test_relativistic_electrons_with_several_modes():
    """The relativistic push takes a field per electron (one per guiding-centre
    angle): one mode is ``run`` exactly, two keep the energy sum."""
    from dataclasses import replace
    p = replace(w7x_params(), electron_model="relativistic")
    (s0, c0), (s1, c1) = td.setups_for(p, [(25, 9, "counter")], n_electrons=32)
    A0 = td.seed_profile(s0, c0, 1e-2)
    ramp = td.Ramp((0.0, 5e-9), (0.0, 40.0))
    a = td.run(s0, B, 10e-9, A0, ramp=ramp, record_every=10)
    b = td.run_modes([s0], B, 10e-9, [A0], ramp=ramp, record_every=10)
    assert np.array_equal(a.field_profile, b.field_profiles[0])
    r = td.run_modes([s0, s1], B, 10e-9, [A0, td.seed_profile(s1, c1, 1e-2)], ramp=ramp,
                     record_every=10)
    assert r.power_w[-1].sum() == pytest.approx(r.power_rf_w[-1], rel=1e-3)
