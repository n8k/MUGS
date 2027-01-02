"""MUGS-4 with a beam displaced parallel to the cavity axis (``run_modes(shift_m=)``)."""

import numpy as np
import pytest
from scipy.special import jv

from mugs import timedep as td
from mugs.chain import w7x_params

B = 5.60
MODES = [(25, 9, "counter"), (27, 8, "co"), (27, 8, "counter")]


@pytest.fixture(scope="module")
def four():
    return td.setups_for(w7x_params(), MODES, n_electrons=64)


def _graf(st, d, q=np.arange(-60, 61)):
    """Σ J_q²(k d) J²_{ℓ−q}(k R_b) / J²_ℓ(k R_b) [@dumbrajs1994eccentricity, Eq. 1]."""
    k, ell = td.chi_prime(st.m, st.p) / st.coupling_radius, td.azimuthal_index(st)
    return np.sum(jv(q, k * d) ** 2 * jv(ell - q, k * st.beam.radius_m) ** 2) / jv(ell, k * st.beam.radius_m) ** 2


def test_mean_coupling_is_the_published_sum(four):
    psi = 2 * np.pi * np.arange(256) / 256
    for st, _ in four:
        for d in (0.0, 0.3e-3, 0.9e-3):
            got = np.mean(np.abs(td.shifted_factor(st, psi, d)) ** 2)
            assert got == pytest.approx(_graf(st, d), rel=1e-10)
        assert np.allclose(td.shifted_factor(st, psi, 0.0), np.exp(1j * td.azimuthal_index(st) * psi))


def _sources(four, d, n_angles, fields):
    sts = [st for st, _ in four]
    gs = [td._Grid(s, s.omega_cold) for s in sts]
    As = [td.seed_profile(st, cp, a) if a else np.zeros(st.z.size, complex)
          for (st, cp), a in zip(four, fields)]
    return (*td.electrons_multi(sts, gs, As, B, np.zeros(len(sts)), n_angles, d)[:2], gs, As)


def test_weak_field_source_falls_with_the_mean_coupling(four):
    """Linear regime: start current ∝ 1 / mean |coupling|²."""
    sts = [st for st, _ in four]
    for k in (0, 1):
        f = [0.0] * 4
        f[k] = 1e-5
        s0 = _sources(four, 0.0, 7, f)[0][k]
        for d in (0.3e-3, 0.9e-3):
            s = _sources(four, d, td.shifted_angles(sts, d), f)[0][k]
            i = np.argmax(abs(s0))
            assert s[i] / s0[i] == pytest.approx(_graf(sts[k], d), rel=2e-3)


def _gains(four, d, n_angles, fields):
    S, eta, gs, As = _sources(four, d, n_angles, fields)
    g = np.array([float(np.trapezoid((np.conj(A) * s).imag, dx=g.h)) for A, s, g in zip(As, S, gs)])
    return g, eta, [abs(s).max() for s in S]


@pytest.mark.parametrize("d", [0.3e-3, 0.9e-3])
def test_angles_are_enough_and_energy_is_conserved(four, d):
    """Each mode's gain within 2.5 percent of the total against 401 angles, and no false drive
    of the silent modes beyond 1 percent of the strong one's (24 or 47 angles give 8)."""
    n = td.shifted_angles([st for st, _ in four], d)
    g, eta, _ = _gains(four, d, n, (0.07, 0.01, 0.01, 0.01))
    ref, eta_ref, _ = _gains(four, d, 401, (0.07, 0.01, 0.01, 0.01))
    assert np.abs(g - ref).max() < 0.025 * np.abs(ref).sum()
    assert 2 * g.sum() == pytest.approx(eta, rel=1e-3)      # the electrons' loss is the fields' gain
    s, s_ref = (_gains(four, d, k, (0.07, 0, 0, 0))[2] for k in (n, 401))
    assert np.abs(np.subtract(s, s_ref)).max() < 0.01 * s_ref[0]


def test_zero_shift_is_the_concentric_run(four):
    sts = [st for st, _ in four[:2]]
    A0s = [td.seed_profile(st, cp, 1e-2) for st, cp in four[:2]]
    kw = dict(ramp=td.Ramp((0.0, 2e-9), (0.0, 40.0)), record_every=20)
    a = td.run_modes(sts, B, 4e-9, A0s, **kw)
    b = td.run_modes(sts, B, 4e-9, A0s, shift_m=0.0, **kw)
    c = td.run_modes(sts, B, 4e-9, A0s, shift_m=1e-9, **kw)
    assert np.array_equal(a.power_w, b.power_w)
    assert np.allclose(c.power_w, a.power_w, rtol=2e-3, atol=1.0)


# Gantenbein et al. 1995 [@gantenbein1995order] Fig. 13: lowest start currents [A] read by eye (+-0.15 A)
# for the beam shifted by 0, 5, 10 and 15 percent of the 15.54 mm cavity radius, beam radius 7.93 mm.
GANTENBEIN_FIG13 = {(22, 6, "co"): (1.0, 1.6, 2.9, 3.1), (19, 7, "counter"): (1.2, 1.9, 2.3, 3.6),
                    (17, 8, "co"): (1.8, 4.9, 2.7, 2.4)}


@pytest.mark.parametrize("mode", GANTENBEIN_FIG13)
def test_start_currents_of_a_published_shifted_beam(mode):
    from types import SimpleNamespace

    m, p, rotation = mode
    st = SimpleNamespace(m=m, p=p, n=1, rotation=rotation, coupling_radius=15.54e-3,
                         beam=SimpleNamespace(radius_m=7.93e-3))
    psi = 2 * np.pi * np.arange(256) / 256
    read = GANTENBEIN_FIG13[mode]
    for share, i in zip((0.05, 0.10, 0.15), read[1:]):
        rise = 1 / np.mean(np.abs(td.shifted_factor(st, psi, share * 15.54e-3)) ** 2)
        assert rise == pytest.approx(i / read[0], rel=0.15)


def test_scan_noise_sets_and_trace(tmp_path, monkeypatch):
    from types import SimpleNamespace

    monkeypatch.syspath_prepend("tools")
    import beam_shift as bs

    a, b = bs.noise_set(1, 5), bs.noise_set(2, 5)
    assert a == bs.noise_set(1, 5) != b
    assert len(a) == 5 and all(3 <= x <= 100 for x in a + b)
    t = np.linspace(0, 140e-9, 1001)
    kv = np.interp(t, [0, 40e-9, 140e-9], [82, 82, 83])
    ms = SimpleNamespace(t=t, labels=["A", "B"], power_diffracted_w=np.full((t.size, 2), 1e3),
                         frequency_hz=np.full((t.size, 2), 1.4e11))
    bs.save_trace(tmp_path / "x.csv", ms, kv)
    rows = (tmp_path / "x.csv").read_text().splitlines()
    assert rows[0] == "t_ns,v_cathode_kv,A kW,B kW,A GHz,B GHz"
    assert 10 <= len(rows) - 1 <= 12 and rows[-1].startswith("140.00,83.000,1.00,")


def test_steady_state_by_another_method(monkeypatch):
    # W7-X SN6 at 82 kV: MUGS-4's slow sweep (EliteDesk, 2027-01-02, tools/beam_shift.py --traces) against a
    # steady state that shares neither the angular factors nor the time stepping
    monkeypatch.syspath_prepend("tools")
    import beam_shift_steady as bs

    o = bs.steady(bs.sn6_setup(82.0), [0.0, 0.9])
    for d, f_ghz, kw in ((0.0, 140.2889, 768.0), (0.9, 140.2272, 618.6)):
        assert o[d][0] / 1e9 == pytest.approx(f_ghz, abs=1e-3)
        assert o[d][1] / 1e3 == pytest.approx(kw, rel=0.01)
