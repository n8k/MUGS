"""MUGS-4 P2: time-dependent single mode (``timedep``, R25)."""

from dataclasses import replace

import numpy as np
import pytest
from scipy.interpolate import CubicSpline

from mugs import selfconsistent as sc
from mugs import timedep as td
from mugs.chain import run_chain, w7x_params

SOFT_B = 5.60      # W7-X: MUGS-2 start current about 21 A < 40 A, above the fold (5.533 T)


@pytest.fixture(scope="module")
def w7x():
    p = w7x_params()
    st, cp = td.setup_for(p)
    return p, st, cp


@pytest.fixture(scope="module")
def mugs3(w7x):
    p, st, cp = w7x
    starts = sc.fixed_field_guesses(st, cp, SOFT_B)
    return max((x for x in sc.solve_many(st, [SOFT_B] * len(starts), starts) if x.converged),
               key=lambda x: x.eta_el)


def test_cold_ringdown_gives_the_cold_mode(w7x):
    """Beam off: the field decays at the cold mode's frequency and total Q."""
    p, st, cp = w7x
    mode = run_chain(p, ("cavity",)).context["mode"]
    q_total = 1 / (1 / mode.q_diffractive + 1 / st.q_ohmic)
    A0 = td.seed_profile(st, cp, 1.0)
    T = td._field_time(st, td._Grid(st, st.omega_cold), A0)
    ts = td.run(st, p.b_cavity_t, 15e-9, A0, beam_on=False, dt_s=T / 40)
    late = ts.t > 5e-9
    rate = -np.polyfit(ts.t[late], np.log(ts.field_peak[late]), 1)[0]
    assert np.pi * mode.frequency / rate == pytest.approx(q_total, rel=0.01)
    assert ts.frequency_hz[late].mean() == pytest.approx(mode.frequency, rel=1e-4)


def test_electrons_are_phase_symmetric(w7x, mugs3):
    """Entry phases follow the field's (as MUGS-3's real A): rotating the field
    rotates the source and leaves η unchanged."""
    p, st, cp = w7x
    A = _on_grid(st, mugs3.field_profile)
    g = td._Grid(st, 2 * np.pi * mugs3.frequency_hz)
    S0, e0, _ = td.electrons(st, g, A, SOFT_B, st.beam.current_a)
    S1, e1, _ = td.electrons(st, g, A * np.exp(0.0123j), SOFT_B, st.beam.current_a)
    assert e1 == pytest.approx(e0, rel=1e-12)
    assert np.allclose(S1, S0 * np.exp(0.0123j), rtol=1e-10, atol=1e-14)
    assert e0 * st.beam.electronic_efficiency(1.0) == pytest.approx(mugs3.eta_el, rel=1e-4)


def test_mugs3_state_is_a_stable_steady_state(w7x, mugs3):
    """Started from MUGS-3's steady state the field stays there, with the power
    balance (stored energy included) closing."""
    p, st, cp = w7x
    ts = td.run(st, SOFT_B, 30e-9, _on_grid(st, mugs3.field_profile),
                omega0=2 * np.pi * mugs3.frequency_hz, record_every=10)
    assert ts.power_rf_w[-1] == pytest.approx(mugs3.power_rf_w, rel=0.005)
    assert ts.frequency_hz[-1] == pytest.approx(mugs3.frequency_hz, rel=1e-5)
    assert np.nanmax(ts.energy_error[1:]) < 1e-3


def test_startup_settles_on_mugs3(w7x, mugs3):
    """M8 P2 criterion (2), W7-X: from a small seed and a current ramp to a
    soft-excitation point, the run settles on MUGS-3 (power 1 percent,
    frequency 1e-4)."""
    p, st, cp = w7x
    A0 = td.seed_profile(st, cp, 1e-3)
    ts = td.run(st, SOFT_B, 150e-9, A0, ramp=td.Ramp((0.0, 30e-9), (0.0, 40.0)),
                record_every=50)
    assert ts.power_rf_w[-1] == pytest.approx(mugs3.power_rf_w, rel=0.01)
    assert ts.frequency_hz[-1] == pytest.approx(mugs3.frequency_hz, rel=1e-4)
    assert ts.current_a[-1] == 40.0


def test_run_file_and_record(tmp_path, w7x):
    from mugs.results import read_record, write_record

    f = tmp_path / "run.toml"
    f.write_text('name = "t"\ntube = "w7x"\nb_t = 5.6\nt_end_ns = 2\nrecord_every = 5\n'
                 '[ramp]\nt_ns = [0, 1]\ncurrent_a = [0, 40]\n')
    spec = td.load_run(f)
    assert spec.ramp_current_a == (0.0, 40.0) and spec.t_end_s == pytest.approx(2e-9)
    assert spec.digest() != spec.params.digest()
    assert td.load_run(f).digest() == spec.digest()
    assert replace(spec, b_t=5.61).digest() != spec.digest()
    res = run_spec_short = td.run_spec(spec)
    path = write_record(res, tmp_path / "out", td.svgs(res), sweep={"name": "t", "axes": []},
                        rid=spec.digest())
    rec = read_record(tmp_path / "out", path.name)
    assert rec.id == spec.digest() and "td_power" in rec.svgs()
    assert rec.scalars["td_steps"] == run_spec_short.scalars["td_steps"]
    f.write_text('name = "t"\nt_end_ns = 1\nbogus = 1\n')
    with pytest.raises(ValueError, match="unknown run key"):
        td.load_run(f)


def _on_grid(st, profile):
    """A on the even nodes (MUGS-3) -> all nodes of the Setup grid."""
    z = st.z[::2]
    return (CubicSpline(z, profile.real)(st.z) + 1j * CubicSpline(z, profile.imag)(st.z))
