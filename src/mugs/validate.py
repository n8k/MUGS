"""Validation against measured W7-X operating points (M6; reference.W7X_MEASURED).

Each measured point is run at its stated beam voltage, current and collector
depression, with the cavity space-charge depression from
``beam.space_charge_depression`` and everything else from the W7-X preset. The
cavity field of the measurements is not published, so MUGS is compared at its
branch maximum over B: the field an operator tunes to (``out_best_*``).

    python -m mugs validate [--jobs N]

Deviations are given in percent and in units of the measurement uncertainty
(calorimetric power, ±5 % [@dammertz_w7x_kit]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
import multiprocessing as mp

from .beam import space_charge_depression
from .chain import run_chain, w7x_params
from .reference import (W7X_CALCULATED_POWER_VS_CURRENT, W7X_MEASURED, W7X_PROTOTYPE_BUDGET)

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
