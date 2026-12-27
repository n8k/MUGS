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
    f.write_text('name = "t"\nt_end_ns = 1\n[ramp]\nt_ns = [0, 1]\nvoltage_kv = [80]\n')
    with pytest.raises(ValueError, match="one value per t_ns"):
        td.load_run(f)
    f.write_text('name = "t"\nt_end_ns = 1\nbogus = 1\n')
    with pytest.raises(ValueError, match="unknown run key"):
        td.load_run(f)


def _on_grid(st, profile):
    """A on the even nodes (MUGS-3) -> all nodes of the Setup grid."""
    z = st.z[::2]
    return (CubicSpline(z, profile.real)(st.z) + 1j * CubicSpline(z, profile.imag)(st.z))


def test_diode_gun_is_the_chain_beam_at_the_preset(w7x):
    p, st, cp = w7x
    bm = td.DiodeGun(p).beam(p.voltage_v, p.current_a)
    assert bm.voltage_v == pytest.approx(st.beam.voltage_v, rel=1e-9)
    assert bm.alpha == pytest.approx(st.beam.alpha, rel=1e-9)
    lower = td.DiodeGun(p).beam(70e3, p.current_a)           # p_perp ∝ V
    from mugs.beam import split_momentum
    assert (split_momentum(lower.voltage_v, lower.alpha)[0]
            / split_momentum(bm.voltage_v, bm.alpha)[0]) == pytest.approx(70 / 81, rel=1e-6)


def test_diode_gun_exponent_follows_esray_on_sn6():
    """p⊥ ∝ V^1.267 from W7-X SN6's ESRAY values (schlaich2015timedependent Fig. 3.1),
    anchored at 82.3 kV (77.0 kV in the cavity, alpha 1.343, 40.93 A): alpha 1.053 at
    71.7 kV and 1.563 at 87.69 kV; p⊥ ∝ V gives 1.146 and 1.464."""
    from dataclasses import replace
    from mugs.catalogue import preset
    p = replace(preset("th1507").params, voltage_v=82.3e3, current_a=40.93, alpha=1.343,
                depression_v=5.3e3, b_cavity_t=5.604)
    g = td.DiodeGun(p, perp_exponent=1.267)
    assert g.beam(82.3e3, 40.93).alpha == pytest.approx(1.343, rel=1e-9)
    assert g.beam(71.7e3, 38.93).alpha == pytest.approx(1.053, abs=0.005)
    assert g.beam(87.69e3, 41.93).alpha == pytest.approx(1.563, abs=0.01)
    assert td.DiodeGun(p).beam(71.7e3, 38.93).alpha == pytest.approx(1.146, abs=0.005)


def test_voltage_startup_reaches_the_efficient_state(w7x):
    """At W7-X's preset 5.56 T a small seed at fixed 81 kV settles on a weak state;
    raising the voltage from 70 kV over 50 ns reaches MUGS-3's 0.955 MW state."""
    p, st, cp = w7x
    b = p.b_cavity_t
    starts = sc.fixed_field_guesses(st, cp, b)
    best = max((x for x in sc.solve_many(st, [b] * len(starts), starts) if x.converged),
               key=lambda x: x.eta_el)
    T = td._field_time(st, td._Grid(st, st.omega_cold), td.seed_profile(st, cp, 1.0))
    seed = td.seed_profile(st, cp, 1e-3)
    fixed = td.run(st, b, 100e-9, seed, dt_s=T / 10, record_every=50)
    assert fixed.power_rf_w[-1] < 0.3 * best.power_rf_w
    gun, rebuild = td.gun_for(p)
    st70 = rebuild(gun.beam(70e3, p.current_a))
    ts = td.run(st70, b, 120e-9, td._regrid(st.z, seed, st70.z), dt_s=T / 10,
                ramp=td.Ramp(t=(0.0, 50e-9), voltage_v=(70e3, 81e3)), gun=(gun, rebuild),
                record_every=50)
    assert ts.voltage_v[-1] == 81e3
    assert ts.power_rf_w[-1] == pytest.approx(best.power_rf_w, rel=0.01)
    assert ts.frequency_hz[-1] == pytest.approx(best.frequency_hz, rel=1e-4)


def test_cli_runs_files_in_parallel(tmp_path):
    """--jobs > 1 spawns workers, which import the job function by name: it must
    not live in __main__ (CI pipeline 178 failed so)."""
    import subprocess
    import sys
    from pathlib import Path

    for k in (1, 2):
        (tmp_path / f"r{k}.toml").write_text(
            f'name = "r{k}"\ntube = "w7x"\nb_t = 5.6\nt_end_ns = 1\n')
    src = str(Path(td.__file__).resolve().parents[1])
    out = subprocess.run([sys.executable, "-m", "mugs", "timedep", str(tmp_path / "r1.toml"),
                          str(tmp_path / "r2.toml"), "--out", str(tmp_path / "res"),
                          "--jobs", "2"], capture_output=True, text=True, timeout=300,
                         env={**__import__("os").environ, "PYTHONPATH": src})
    assert out.returncode == 0, out.stderr[-2000:]
    assert out.stdout.count(" MW at ") == 2
