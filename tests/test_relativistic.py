"""MUGS-4 P1 (R24): relativistic gyro-averaged electrons, against the full orbit
and the slow-variable model. PROJECT.md M8 criterion (1); research/NOTES_MUGS4.md."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from mugs import cavity as cv
from mugs import fullorbit as fo
from mugs import interaction as it
from mugs import relativistic as rel
from mugs import selfconsistent as sc
from mugs.chain import GyrotronParams, run_chain, w7x_params
from mugs.constants import C, E_CHARGE, M_E, MC2_EV
from mugs.modes import chi_prime

TABLE = Path(__file__).resolve().parents[1] / "data" / "reference" / "fullorbit_gaussian.csv"
ALPHA, HALF_WIDTH, ELECTRONS = 1.4, 1.6, 511   # as tools/fullorbit_reference.py


def _table():
    lines = [ln for ln in TABLE.read_text().splitlines() if not ln.startswith("#")]
    return np.genfromtxt(lines, delimiter=",", names=True)


def _edge(d, e):
    """Detuning where η⊥ falls to half its peak, above the peak (interpolated)."""
    half, i = e.max() / 2, int(e.argmax())
    for j in range(i, len(d) - 1):
        if e[j] >= half > e[j + 1]:
            return d[j] + (e[j] - half) / (e[j] - e[j + 1]) * (d[j + 1] - d[j])
    raise AssertionError("no half-peak edge in the scan")


def _cases():
    t = _table()
    for mu, F in sorted(set(zip(t["mu"], t["F"]))):
        for bp in sorted(set(t["beta_perp"][(t["mu"] == mu) & (t["F"] == F)])):
            m = (t["mu"] == mu) & (t["F"] == F) & (t["beta_perp"] == bp)
            yield pytest.param(mu, F, bp, t["delta"][m], t["eta_perp"][m],
                               id=f"mu{mu:g}-F{F:g}-bp{bp:g}")


def test_slow_variable_limit():
    # β⊥ → 0: the relativistic push becomes Danly and Temkin's equations; the
    # difference shrinks as β⊥² (largest on the steep edge, where η⊥ falls
    # about 12 per unit Δ: 1.7e-4 at β⊥ 0.02 is a shift of 1.4e-5 in Δ)
    prof, d = it.gaussian(16.0), np.arange(0.30, 0.645, 0.04)
    slow = it.efficiency(0.08, d, 1, prof, n_electrons=63)
    gap = {bp: np.abs(rel.efficiency(0.08, d, 1, prof, bp, bp / ALPHA) - slow).max()
           for bp in (0.02, 0.05)}
    assert gap[0.02] < 3e-4 and gap[0.05] < 1.5e-3
    assert 3 < gap[0.05] / gap[0.02] < 10        # (0.05/0.02)² = 6.25


@pytest.mark.parametrize("mu, F, bp, d, eta_fo", list(_cases()))
def test_against_full_orbit(mu, F, bp, d, eta_fo):
    # M8 (1): η⊥ within 0.005 where it is above half its peak; edge within 0.002 in Δ.
    # The slow model misses both at β⊥ ≥ 0.3 (edge 0.003–0.007, plateau up to 0.077).
    prof = it.gaussian(mu, half_width=HALF_WIDTH)
    eta = rel.efficiency(F, d, 1, prof, bp, bp / ALPHA, n_electrons=ELECTRONS)
    plateau = eta_fo > eta_fo.max() / 2
    assert np.abs(eta - eta_fo)[plateau].max() < 0.005
    assert abs(_edge(d, eta) - _edge(d, eta_fo)) < 0.002


def test_full_orbit_table_matches_the_code():
    # one point recomputed, so the stored table cannot drift from fullorbit.py
    t = _table()
    m = (t["mu"] == 16) & (t["beta_perp"] == 0.43) & (t["delta"] == 0.44)
    e = fo.efficiency(0.08, 0.44, 1, it.gaussian(16.0, half_width=HALF_WIDTH), beta_perp=0.43,
                      beta_par=0.43 / ALPHA, steps_per_period=320, n_electrons=ELECTRONS).eta_perp
    assert e == pytest.approx(float(t["eta_perp"][m][0]), abs=1e-6)


# --------------------------------------------------------------------------- #
# Inside MUGS-3
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="module")
def w7x_ref():
    p = w7x_params()
    beam = it.Beam(p.voltage_v - p.depression_v, p.alpha, p.beam_radius_m, p.current_a)
    mode = cv.solve_mode(cv.w7x_cavity(), p.mode_m, p.mode_p)
    st, cp = sc.setup(beam, mode)
    ref = max((x for x in sc.solve_many(st, p.b_cavity_t, sc.fixed_field_guesses(st, cp, p.b_cavity_t))
               if x.converged), key=lambda x: x.eta_perp)
    return p, beam, mode, st, cp, ref


def _same_normalised_problem(w7x_ref, beta_perp, model, n_electrons=512):
    """W7-X's MUGS-3 problem at another β⊥ (alpha kept), with the field
    equation in ζ unchanged: the axial grid stretched by s_ref/s, the wall radius
    chosen so that k_z/s is W7-X's at the operating frequency, Q_ohm scaled by
    (s_ref/s)², the current so that K is unchanged, B so that Δ is. The slow
    model then sees exactly W7-X's problem; every relativistic correction
    (n∥β∥ of the travelling wave included) scales as β⊥²."""
    p, beam0, _, st0, cp0, ref = w7x_ref
    w = 2 * np.pi * ref.frequency_hz
    beta = beta_perp * np.hypot(1, p.alpha) / p.alpha
    b = it.Beam((1 / np.sqrt(1 - beta**2) - 1) * MC2_EV, p.alpha, p.beam_radius_m, 1.0)
    r = (b.beta_perp**2 / b.beta_par) / (beam0.beta_perp**2 / beam0.beta_par)
    k0, chi = w / C, chi_prime(p.mode_m, p.mode_p)
    radius = chi / np.sqrt(k0**2 - r**2 * (k0**2 - (chi / st0.radius) ** 2))
    k_const = it.normalised_current(1.0, 1.0, b.gamma, b.beta_perp, 1.0, 1.0, 1, cp0.coupling)
    b = it.Beam(b.voltage_v, p.alpha, p.beam_radius_m, beam0.current_a * st0.k_const / k_const * r)
    st = replace(st0, beam=b, z=st0.z[0] + (st0.z - st0.z[0]) / r, radius=radius, k_const=k_const,
                 q_ohmic=st0.q_ohmic / r**2, electron_model=model, n_electrons=n_electrons,
                 u0=np.ones(n_electrons), w=np.ones(n_electrons))
    B = (1 - ref.delta * beta_perp**2 / 2) * w * b.gamma * M_E / E_CHARGE
    x = sc.solve_many(st, B, [(ref.frequency_hz, ref.eps)])[0]
    assert x.converged
    return x


def test_mugs3_low_beta_limit_and_beta_squared_growth(w7x_ref):
    # M8 (1): at β⊥ 0.15 within 0.5 percent of the slow-variable power; the gap
    # grows as β⊥² (measured: gap/β⊥² = 0.140 ± 0.001 from β⊥ 0.02 to 0.45, the
    # full orbit's fixed-field peak gap goes the same way, research/NOTES_MUGS4.md).
    # 512 electrons: with MUGS-3's 128 the ensemble noise at η⊥ 0.54 is about 1 percent.
    slow = [_same_normalised_problem(w7x_ref, bp, "slow").eta_perp for bp in (0.15, 0.45)]
    assert slow[0] == pytest.approx(slow[1], rel=1e-7)        # the same problem (Newton tol)
    gaps = {bp: _same_normalised_problem(w7x_ref, bp, "relativistic").eta_perp / slow[0] - 1
            for bp in (0.15, 0.30, 0.45)}
    assert 0 < gaps[0.15] < 0.005
    ratio = [g / bp**2 for bp, g in gaps.items()]
    assert max(ratio) / min(ratio) < 1.1


def test_w7x_relativistic_operating_point(w7x_ref):
    p, beam, mode, *_ = w7x_ref
    s = sc.solve(beam, mode, p.b_cavity_t)
    r = sc.solve(beam, mode, p.b_cavity_t, electron_model="relativistic")
    assert r.converged and r.energy_error < 1e-6        # K<c> keeps the energy balance
    assert r.power_rf_w / s.power_rf_w - 1 == pytest.approx(0.027, abs=0.006)


def test_electron_model_is_checked():
    p = w7x_params()
    beam = it.Beam(p.voltage_v - p.depression_v, p.alpha, p.beam_radius_m, p.current_a)
    mode = cv.solve_mode(cv.w7x_cavity(), p.mode_m, p.mode_p)
    with pytest.raises(ValueError, match="electron model"):
        sc.setup(beam, mode, electron_model="exact")


def test_mit_branch_end_moves_towards_magy():
    # M8 (1), reported, not a pass criterion: the MIT 1.5 MW branch end, slow
    # 4.4034 T, relativistic 4.3946 T, MAGY about 4.37 T (anderson2004psfc).
    # Held as a regression of the reported value.
    from mugs.beam import space_charge_depression
    from mugs.reference import ANDERSON_2004_FIG2

    prof = tuple((z / 100, r / 100 * 19.80 / 19.806) for z, r in ANDERSON_2004_FIG2)
    dep = float(space_charge_depression(96e3, 40.0, 1.4, 10.24e-3, 19.8e-3))
    p = GyrotronParams(name="MIT", voltage_v=96e3, current_a=40.0, depression_v=dep, alpha=1.4,
                       beam_radius_m=10.24e-3, b_cavity_t=4.4, mode_m=22, mode_p=6,
                       cavity_profile_m=prof, electron_model="relativistic")
    s = run_chain(p, stages=("cavity", "interaction", "selfconsistent")).scalars
    assert s["sc_branch_b_min"] == pytest.approx(4.3946, abs=0.0015)
    assert s["sc_best_power_w"] / 1e6 == pytest.approx(1.745, abs=0.03)
