"""Validation against measured W7-X operating points (M6; reference.W7X_MEASURED).

Each measured point is run at its stated beam voltage, current and collector
depression, with the cavity space-charge depression from
``beam.space_charge_depression`` and everything else from the W7-X preset. The
cavity field of the measurements is not published, so MUGS is compared at its
branch maximum over B: the field an operator tunes to (``out_best_*``).

    python -m mugs validate [--jobs N]

``benchmark_kalaria`` is the code benchmark: KIT's 236 GHz design with every
input stated [@kalaria2017phd], MUGS-3 at the stated field (no tuning).
``benchmark_w7x_codes`` runs MUGS's reconstructed W7-X cavity against four
codes on the real one (same thesis, App. A.5). ``sensitivity_w7x`` and
``fit_alpha_w7x`` are the input-sensitivity sweep; ``diode_alpha`` is α from
the diode-gun scaling p⊥ ∝ V.

Deviations are given in percent and in units of the measurement uncertainty
(calorimetric power, ±5 % [@dammertz_w7x_kit]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
import multiprocessing as mp

from .beam import space_charge_depression
from .chain import run_chain, w7x_params
from .reference import (KALARIA_236GHZ, W7X_CALCULATED_POWER_VS_CURRENT, W7X_CODE_CASE,
                        W7X_MEASURED, W7X_PROTOTYPE_BUDGET)

STAGES = ("cavity", "interaction", "selfconsistent", "output")


def kit_curve_params(current_a):
    """W7-X parameters for a point of KIT's calculated P(I) curve.

    The curve's conditions are not stated. KIT's codes take the W7-X beam as
    80 keV in the cavity with no space-charge depression (W7X_CODE_CASE,
    [@kalaria2017phd] App. A.5); with that, MUGS follows the curve within
    2.5 % at every current (NOTES_VALIDATION.md).
    """
    e = W7X_CALCULATED_POWER_VS_CURRENT["energy_ev"]
    return replace(w7x_params(), voltage_v=e, current_a=current_a, depression_v=0.0)


@dataclass(frozen=True)
class Row:
    point: str
    quantity: str
    mugs: float
    reference: float
    uncertainty: float | None   # absolute, same unit
    unit: str
    b_t: float                  # MUGS's branch-maximum field

    @property
    def deviation(self) -> float:
        return self.mugs / self.reference - 1

    @property
    def sigma(self) -> float | None:
        return None if not self.uncertainty else (self.mugs - self.reference) / self.uncertainty


DIODE_REFERENCE = (81e3, 40.0, 1.3)   # V, I, α of the W7-X design point


def diode_alpha(voltage_v, current_a, reference=DIODE_REFERENCE):
    """α in the cavity of a diode gun with fixed coils, and the matching V_sc.

    The cathode field scales with the voltage, so p⊥ at the cathode, and by
    the adiabatic invariant in the cavity, scales with V. The parallel momentum
    follows from the energy after the space-charge depression, which itself
    depends on α (iterated). Pinned to α at the design point.
    """
    import numpy as np

    from .beam import momentum_from_kinetic, split_momentum

    p0 = w7x_params()
    v_ref, i_ref, a_ref = reference

    def vsc(v, i, a):
        return space_charge_depression(v, i, a, p0.beam_radius_m, p0.cavity_radius_m)

    pp_ref, _ = split_momentum(v_ref - vsc(v_ref, i_ref, a_ref), a_ref)
    pp, a = pp_ref * voltage_v / v_ref, a_ref
    for _ in range(30):
        vs = vsc(voltage_v, current_a, a)
        a = float(pp / np.sqrt(momentum_from_kinetic(voltage_v - vs) ** 2 - pp ** 2))
    return a, float(vsc(voltage_v, current_a, a))


def params_for(voltage_v, current_a, collector_depression_v=None, alpha_model="fixed"):
    """W7-X parameters at one operating point. alpha_model: "fixed" (preset α)
    or "diode" (``diode_alpha``)."""
    p = w7x_params()
    if alpha_model == "diode":
        a, vs = diode_alpha(voltage_v, current_a)
        p = replace(p, voltage_v=voltage_v, current_a=current_a, alpha=a, depression_v=vs)
    else:
        p = replace(p, voltage_v=voltage_v, current_a=current_a,
                    depression_v=space_charge_depression(voltage_v, current_a, p.alpha,
                                                         p.beam_radius_m, p.cavity_radius_m))
    if collector_depression_v is not None:
        p = replace(p, collector_depression_v=collector_depression_v)
    return p


def _run(p):
    res = run_chain(p, STAGES)
    return res.scalars, res.errors


def validate_w7x(jobs=1, alpha_model="fixed") -> list[Row]:
    """MUGS at its branch maximum against the measured points and KIT's curve.

    alpha_model "diode" runs the measured points only: KIT's curve is a
    calculation at a fixed α (its fitted α is 1.29-1.30 at 30-35 A, see
    NOTES_VALIDATION).
    """
    jobs_in = [params_for(m["voltage_v"], m["current_a"], m["collector_depression_v"],
                          alpha_model=alpha_model) for m in W7X_MEASURED]
    curve = W7X_CALCULATED_POWER_VS_CURRENT
    if alpha_model == "fixed":
        jobs_in += [kit_curve_params(i) for i in curve["current_a"]]
    if jobs > 1:
        with ProcessPoolExecutor(jobs, mp_context=mp.get_context("spawn")) as pool:
            out = list(pool.map(_run, jobs_in))
    else:
        out = [_run(p) for p in jobs_in]
    rows = []
    for m, (s, err) in zip(W7X_MEASURED, out):
        if err or "out_best_power_w" not in s:
            raise RuntimeError(f"{m['id']}: no self-consistent branch ({err})")
        u = m["uncertainty"]
        label = m["id"] + (" (diode α)" if alpha_model == "diode" else "")
        rows.append(Row(label, "output power", s["out_best_power_w"] / 1e6,
                        m["output_power_w"] / 1e6, u * m["output_power_w"] / 1e6, "MW",
                        s["out_best_b_t"]))
        rows.append(Row(label, "total efficiency", s["out_best_eta_total"],
                        m["efficiency_total"], u * m["efficiency_total"], "", s["out_best_b_t"]))
    for i, pw, (s, err) in zip(curve["current_a"] if alpha_model == "fixed" else (), curve["output_power_w"], out[len(W7X_MEASURED):]):
        if err or "out_best_power_w" not in s:
            raise RuntimeError(f"KIT curve {i} A: no self-consistent branch ({err})")
        rows.append(Row(f"KIT calculation {i:g} A", "output power", s["out_best_power_w"] / 1e6,
                        pw / 1e6, curve["read_error_w"] / 1e6, "MW", s["out_best_b_t"]))
    return rows


# --------------------------------------------------------------------------- #
# Input sensitivity (validation step 3)
# --------------------------------------------------------------------------- #
# One input at a time, at each reference point, MUGS at its branch maximum.
# The steps are the inputs' plausible uncertainty: α is published as "1.2-1.3";
# the cavity shape is MUGS's reconstruction (no published profile), so its
# taper angles, roundings and length get generous steps.
SENSITIVITY_STEPS = (
    ("alpha", 0.05, "α"),
    ("beam_radius_m", 0.1e-3, "beam radius [m]"),
    ("cavity_length_m", 0.5e-3, "midsection length [m]"),
    ("downtaper_deg", 0.5, "input taper [deg]"),
    ("uptaper_deg", 0.5, "output taper [deg]"),
    ("rounding_in_m", 2e-3, "input rounding [m]"),
    ("rounding_out_m", 2e-3, "output rounding [m]"),
)
NEUTRALISATION = (0.6, 1.0)   # fraction of V_sc removed by ions ([@kalaria2017phd] Sec. 4.2)


def neutralised(p, fraction):
    """Remove a fraction of the space-charge depression, keeping p⊥.

    Ions raise the electrons' energy in the cavity; the gun fixes their
    transverse momentum (adiabatic invariant), so α falls ([@kalaria2017phd]
    Sec. 4.2.1: β⊥ = γ0 β⊥0 / γ_eff).
    """
    from .beam import split_momentum, momentum_from_kinetic
    import numpy as np

    t_old = p.voltage_v - p.depression_v
    t_new = p.voltage_v - (1 - fraction) * p.depression_v
    p_perp, _ = split_momentum(t_old, p.alpha)
    p_par = np.sqrt(momentum_from_kinetic(t_new) ** 2 - p_perp ** 2)
    return replace(p, depression_v=(1 - fraction) * p.depression_v, alpha=float(p_perp / p_par))


def reference_points():
    """(label, params, reference output power [W]) for every W7-X reference."""
    pts = [(m["id"], params_for(m["voltage_v"], m["current_a"], m["collector_depression_v"]),
            m["output_power_w"]) for m in W7X_MEASURED]
    c = W7X_CALCULATED_POWER_VS_CURRENT
    pts += [(f"KIT {i:g} A", kit_curve_params(i), pw)
            for i, pw in zip(c["current_a"], c["output_power_w"])]
    return pts


def _power(p):
    s, err = _run(p)
    return s.get("out_best_power_w", float("nan")) if not err else float("nan")


def _map(fn, items, jobs):
    if jobs > 1:
        with ProcessPoolExecutor(jobs, mp_context=mp.get_context("spawn")) as pool:
            return list(pool.map(fn, items))
    return [fn(x) for x in items]


@dataclass(frozen=True)
class Sensitivity:
    point: str
    reference_w: float
    base_w: float
    # input -> (P at -step, P at +step) [W]
    steps: dict
    # neutralised fraction -> P [W]
    neutral: dict
    depressed: bool = True   # False: no space-charge depression to neutralise (KIT's curve)

    def slope(self, name):
        """Relative change in P_out per step: (P+ − P−) / (2 P0)."""
        lo, hi = self.steps[name]
        return (hi - lo) / (2 * self.base_w)


def sensitivity_w7x(jobs=1) -> list[Sensitivity]:
    pts = reference_points()
    cases = []
    for _, p, _ in pts:
        cases.append(p)
        for name, d, _ in SENSITIVITY_STEPS:
            v = getattr(p, name)
            cases += [replace(p, **{name: v - d}), replace(p, **{name: v + d})]
        cases += [neutralised(p, f) for f in NEUTRALISATION]
    out = iter(_map(_power, cases, jobs))
    res = []
    for label, p, ref in pts:
        base = next(out)
        steps = {name: (next(out), next(out)) for name, _, _ in SENSITIVITY_STEPS}
        neutral = {f: next(out) for f in NEUTRALISATION}
        res.append(Sensitivity(label, ref, base, steps, neutral, depressed=p.depression_v > 0))
    return res


def _fit_one(args):
    label, p, ref = args
    # Each point's α with its own depression: V_sc depends on α, so refit it
    # (KIT's curve points have none: kit_curve_params).
    def with_alpha(a):
        vs = 0.0 if p.depression_v == 0 else space_charge_depression(
            p.voltage_v, p.current_a, a, p.beam_radius_m, p.cavity_radius_m)
        return replace(p, alpha=a, depression_v=vs)
    lo, hi = 1.1, 1.6
    for _ in range(12):
        if hi - lo < 0.002:
            break
        mid = 0.5 * (lo + hi)
        if _power(with_alpha(mid)) < ref:
            lo = mid
        else:
            hi = mid
    return label, 0.5 * (lo + hi)


def fit_alpha_w7x(jobs=1) -> list[tuple[str, float]]:
    """α that reproduces each reference point's output power (V_sc follows α)."""
    return _map(_fit_one, reference_points(), jobs)


def format_sensitivity(res) -> str:
    names = [n for n, _, _ in SENSITIVITY_STEPS]
    short = {"alpha": "α", "beam_radius_m": "r_beam", "cavity_length_m": "L", "downtaper_deg":
             "taper in", "uptaper_deg": "taper out", "rounding_in_m": "round in",
             "rounding_out_m": "round out"}
    head = f"{'point':18s} {'P ref':>6s} {'P MUGS':>6s} " + " ".join(
        f"{short.get(n, n)[:9]:>9s}" for n in names) + "  " + " ".join(
        f"{'neut ' + format(f, '.0%'):>9s}" for f in NEUTRALISATION)
    lines = [head, "(MW; then % change in P_out per step: " + ", ".join(
        f"{lab} ±{d:g}" for _, d, lab in SENSITIVITY_STEPS) + "; then P at neutralisation, % vs MUGS)"]
    for r in res:
        lines.append(f"{r.point:18s} {r.reference_w / 1e6:6.3f} {r.base_w / 1e6:6.3f} "
                     + " ".join(f"{r.slope(n):+9.1%}" for n in names) + "  "
                     + " ".join(f"{r.neutral[f] / r.base_w - 1:+9.1%}" if r.depressed else f"{'-':>9s}"
                                for f in NEUTRALISATION))
    return "\n".join(lines)


def budget_ratio() -> tuple[float, float]:
    """Measured output / generated power and its uncertainty, from the losses
    (Table 3 of [@dammertz_w7x_kit], 922 kW pulse)."""
    b = W7X_PROTOTYPE_BUDGET["922kw-55s"]
    loss = b["ohmic"][0] + b["stray_internal"][0] + b["window"][0]
    err = (b["ohmic"][1] ** 2 + b["stray_internal"][1] ** 2) ** 0.5
    return 1 - loss / b["generated"][0], err / b["generated"][0]


def format_rows(rows) -> str:
    lines = [f"{'point':26s} {'quantity':17s} {'MUGS':>7s} {'ref':>7s} {'±':>6s} {'dev':>7s} "
             f"{'σ':>5s}  {'at B [T]':>8s}"]
    for r in rows:
        unc = f"{r.uncertainty:6.3f}" if r.uncertainty else "     -"
        sig = f"{r.sigma:5.1f}" if r.sigma is not None else "    -"
        lines.append(f"{r.point:26s} {r.quantity:17s} {r.mugs:7.3f} {r.reference:7.3f} {unc} "
                     f"{r.deviation:+7.1%} {sig}  {r.b_t:8.4f}")
    return "\n".join(lines)


def benchmark_kalaria(n_electrons=128, steps_per_unit=3.0) -> list[Row]:
    """MUGS-3 against KIT's self-consistent results for its 236 GHz design.

    The most efficient steady state at the stated field (several exist; a batch
    of start values as in the chain). Output power = power leaving the cavity;
    interaction efficiency = (diffracted + ohmic) / (beam energy · current).
    Uncertainty: the published rounding (power 0.5 %, efficiency half the last
    digit) and the field's (±0.5 mT, about 0.2 % in power).
    """
    from . import cavity as cv

    k = KALARIA_236GHZ
    prof = cv.tapered_cavity(k["cavity_radius_m"], k["cavity_length_m"], k["downtaper_deg"],
                             k["downtaper_length_m"], k["uptaper_deg"], k["uptaper_length_m"],
                             k["rounding_in_m"], k["rounding_out_m"])
    mode = cv.solve_mode(prof, *k["mode"])
    rows = []
    for pt in k["points"]:
        b = pt["b_cavity_t"]
        x = best_steady_state(mode, pt["energy_ev"], k["alpha"], k["beam_radius_m"],
                              pt["current_a"], b, pt["conductivity_s_per_m"], k["rotation"],
                              n_electrons, steps_per_unit, label=f"Kalaria {pt['id']}")
        p_ref, e_ref = pt["output_power_w"] / 1e3, pt["efficiency_interaction"]
        e_round = 0.0005 if pt["id"] == "fig-2.6" else 0.005
        rows.append(Row(f"Kalaria {pt['id']}", "output power", x.power_diffracted_w / 1e3, p_ref,
                        p_ref * (0.005 ** 2 + 0.002 ** 2) ** 0.5, "kW", b))
        rows.append(Row(f"Kalaria {pt['id']}", "interaction eff.", x.eta_el, e_ref, e_round, "", b))
    return rows


def best_steady_state(mode, energy_ev, alpha, beam_radius_m, current_a, b_t, conductivity,
                      rotation="co", n_electrons=128, steps_per_unit=3.0, label=""):
    """The most efficient MUGS-3 steady state at one field, from a batch of starts."""
    from . import selfconsistent as sc
    from .interaction import Beam

    f0, window = mode.frequency, 3 * mode.frequency / mode.q_diffractive
    st, _ = sc.setup(Beam(energy_ev, alpha, beam_radius_m, current_a), mode, rotation=rotation,
                     conductivity=conductivity, n_electrons=n_electrons,
                     steps_per_unit=steps_per_unit)
    starts = [(f0 + df, F * st.eps_per_F) for F in (0.06, 0.1, 0.15, 0.2) for df in (0.0, 0.1e9)]
    got = [x for x in sc.solve_many(st, [b_t] * len(starts), starts)
           if x.converged and abs(x.frequency_hz - f0) < window]
    if not got:
        raise RuntimeError(f"{label}: no steady state")
    return max(got, key=lambda s: s.eta_el)


def benchmark_w7x_codes(n_electrons=128, steps_per_unit=3.0) -> list[Row]:
    """MUGS's reconstructed W7-X cavity against four codes on KIT's real one.

    Same beam, field and wall conductivity as the codes (W7X_CODE_CASE); the
    cavity shape is the only input that differs. Uncertainty: the figure
    reading. One row per code.
    """
    from . import cavity as cv

    c, p = W7X_CODE_CASE, w7x_params()
    prof = cv.tapered_cavity(p.cavity_radius_m, p.cavity_length_m, p.downtaper_deg,
                             p.downtaper_length_m, p.uptaper_deg, p.uptaper_length_m,
                             p.rounding_in_m, p.rounding_out_m)
    mode = cv.solve_mode(prof, *c["mode"])
    x = best_steady_state(mode, c["energy_ev"], c["alpha"], c["beam_radius_m"], c["current_a"],
                          c["b_cavity_t"], c["conductivity_s_per_m"], c["rotation"],
                          n_electrons, steps_per_unit, label="W7-X code case")
    return [Row(f"W7-X vs {code}", "output power", x.power_diffracted_w / 1e3, pw / 1e3,
                c["read_error_w"] / 1e3, "kW", c["b_cavity_t"])
            for code, pw in c["output_power_w"].items()]
