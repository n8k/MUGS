"""Validation against measured W7-X operating points (M6; reference.W7X_MEASURED).

Each measured point is run at its stated beam voltage, current and collector
depression, with the cavity space-charge depression from
``beam.space_charge_depression`` and everything else from the W7-X preset. The
cavity field of the measurements is not published, so MUGS is compared at its
branch maximum over B: the field an operator tunes to (``out_best_*``).

    python -m mugs validate [--jobs N]

``benchmark_kalaria`` is the code benchmark: KIT's 236 GHz design with every
input stated [@kalaria2017phd], MUGS-3 at the stated field (no tuning).

Deviations are given in percent and in units of the measurement uncertainty
(calorimetric power, ±5 % [@dammertz_w7x_kit]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
import multiprocessing as mp

from .beam import space_charge_depression
from .chain import run_chain, w7x_params
from .reference import (KALARIA_236GHZ, W7X_CALCULATED_POWER_VS_CURRENT, W7X_MEASURED,
                        W7X_PROTOTYPE_BUDGET)

STAGES = ("cavity", "interaction", "selfconsistent", "output")
KIT_CURVE_VOLTAGE_V = 80e3   # assumed for KIT's calculated curve (design voltage; not stated)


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


def params_for(voltage_v, current_a, collector_depression_v=None):
    p = w7x_params()
    p = replace(p, voltage_v=voltage_v, current_a=current_a,
                depression_v=space_charge_depression(voltage_v, current_a, p.alpha,
                                                     p.beam_radius_m, p.cavity_radius_m))
    if collector_depression_v is not None:
        p = replace(p, collector_depression_v=collector_depression_v)
    return p


def _run(p):
    res = run_chain(p, STAGES)
    return res.scalars, res.errors


def validate_w7x(jobs=1) -> list[Row]:
    jobs_in = [params_for(m["voltage_v"], m["current_a"], m["collector_depression_v"])
               for m in W7X_MEASURED]
    curve = W7X_CALCULATED_POWER_VS_CURRENT
    jobs_in += [params_for(KIT_CURVE_VOLTAGE_V, i) for i in curve["current_a"]]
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
        rows.append(Row(m["id"], "output power", s["out_best_power_w"] / 1e6,
                        m["output_power_w"] / 1e6, u * m["output_power_w"] / 1e6, "MW",
                        s["out_best_b_t"]))
        rows.append(Row(m["id"], "total efficiency", s["out_best_eta_total"],
                        m["efficiency_total"], u * m["efficiency_total"], "", s["out_best_b_t"]))
    for i, pw, (s, err) in zip(curve["current_a"], curve["output_power_w"], out[len(W7X_MEASURED):]):
        if err or "out_best_power_w" not in s:
            raise RuntimeError(f"KIT curve {i} A: no self-consistent branch ({err})")
        rows.append(Row(f"KIT calculation {i:g} A", "output power", s["out_best_power_w"] / 1e6,
                        pw / 1e6, curve["read_error_w"] / 1e6, "MW", s["out_best_b_t"]))
    return rows


def budget_ratio() -> tuple[float, float]:
    """Measured output / generated power and its uncertainty, from the losses
    (Table 3 of [@dammertz_w7x_kit], 922 kW pulse)."""
    b = W7X_PROTOTYPE_BUDGET["922kw-55s"]
    loss = b["ohmic"][0] + b["stray_internal"][0] + b["window"][0]
    err = (b["ohmic"][1] ** 2 + b["stray_internal"][1] ** 2) ** 0.5
    return 1 - loss / b["generated"][0], err / b["generated"][0]


def format_rows(rows) -> str:
    lines = [f"{'point':24s} {'quantity':17s} {'MUGS':>7s} {'ref':>7s} {'±':>6s} {'dev':>7s} "
             f"{'σ':>5s}  {'at B [T]':>8s}"]
    for r in rows:
        unc = f"{r.uncertainty:6.3f}" if r.uncertainty else "     -"
        sig = f"{r.sigma:5.1f}" if r.sigma is not None else "    -"
        lines.append(f"{r.point:24s} {r.quantity:17s} {r.mugs:7.3f} {r.reference:7.3f} {unc} "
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
    from . import selfconsistent as sc
    from .interaction import Beam

    k = KALARIA_236GHZ
    prof = cv.tapered_cavity(k["cavity_radius_m"], k["cavity_length_m"], k["downtaper_deg"],
                             k["downtaper_length_m"], k["uptaper_deg"], k["uptaper_length_m"],
                             k["rounding_in_m"], k["rounding_out_m"])
    mode = cv.solve_mode(prof, *k["mode"])
    f0, window = mode.frequency, 3 * mode.frequency / mode.q_diffractive
    rows = []
    for pt in k["points"]:
        beam = Beam(pt["energy_ev"], k["alpha"], k["beam_radius_m"], pt["current_a"])
        st, _ = sc.setup(beam, mode, rotation=k["rotation"], conductivity=pt["conductivity_s_per_m"],
                         n_electrons=n_electrons, steps_per_unit=steps_per_unit)
        b = pt["b_cavity_t"]
        starts = [(f0 + df, F * st.eps_per_F) for F in (0.06, 0.1, 0.15, 0.2) for df in (0.0, 0.1e9)]
        got = [x for x in sc.solve_many(st, [b] * len(starts), starts)
               if x.converged and abs(x.frequency_hz - f0) < window]
        if not got:
            raise RuntimeError(f"Kalaria {pt['id']}: no steady state")
        x = max(got, key=lambda s: s.eta_el)
        p_ref, e_ref = pt["output_power_w"] / 1e3, pt["efficiency_interaction"]
        e_round = 0.0005 if pt["id"] == "fig-2.6" else 0.005
        rows.append(Row(f"Kalaria {pt['id']}", "output power", x.power_diffracted_w / 1e3, p_ref,
                        p_ref * (0.005 ** 2 + 0.002 ** 2) ** 0.5, "kW", b))
        rows.append(Row(f"Kalaria {pt['id']}", "interaction eff.", x.eta_el, e_ref, e_round, "", b))
    return rows
