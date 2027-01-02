"""Mode maps (M8 P3 step 3, R26): which mode a time-dependent start-up ends in,
over a grid of cavity and cathode fields, against a measured map.

The measured map is anderson2004psfc Fig. 3 (the MIT 110 GHz tube, V-2003
cavity, 96 kV, 40 A; ``data/reference/anderson2004_fig3_modemap.csv``). The
cathode field sets the beam's pitch factor and radius through the adiabatic
invariant (the report's Eq. 2): at fixed voltage

    p⊥ ∝ B_cav^{1/2} B_cath^{-3/2},     r_b ∝ (B_cath / B_cav)^{1/2},

anchored at the best TE22,6 point (4.3638 T, 0.1852 T) with EGUN's α 1.45 (the
report's text; decision 2026-12-26: EGUN, not the probe, which reads about 10
percent lower) and the preset's beam radius. The space-charge depression is
rescaled with α and r_b as in ``timedep.DiodeGun``.

Each point runs ``timedep.run_modes`` with the operating mode and its
competitors through a voltage rise at constant current (the diode gun's p⊥
follows the voltage, which reproduces Fig. 8's α against voltage), and the
point's mode is the strongest at the end. Every mode keeps a noise floor
(``StartUp.floor_w``): without one TE19,7 never started in the 2026-12-26 runs
(research/NOTES_MUGS4.md, "Three checks"). Near a boundary between two modes the
floor's value can decide which one wins.
"""

import csv
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

REF = Path(__file__).resolve().parents[2] / "data" / "reference"
MAP_CSV = REF / "anderson2004_fig3_modemap.csv"


@dataclass(frozen=True)
class Anchor:
    """A point of the map where the beam is known."""

    b_cavity_t: float = 4.3638      # best TE22,6 point, anderson2004psfc Fig. 3
    b_cathode_t: float = 0.1852
    alpha: float = 1.45             # EGUN at the best point (text, p. 11)
    beam_radius_m: float | None = None   # None: the preset's


ANDERSON = Anchor()


def params_at(p, b_cavity_t, b_cathode_t, anchor: Anchor = ANDERSON):
    """``p`` with the beam of the point (B_cav, B_cath): α, beam radius,
    depression and the cavity field. None if the electrons reflect (p⊥ ≥ p)."""
    from .beam import momentum_from_kinetic, space_charge_depression, split_momentum

    r0 = anchor.beam_radius_m or p.beam_radius_m
    vsc = lambda a, r: space_charge_depression(  # noqa: E731
        p.voltage_v, p.current_a, a, r, p.cavity_radius_m, inner_radius_m=p.insert_radius_m)
    scale = p.depression_v / vsc(p.alpha, p.beam_radius_m)
    dep0 = scale * vsc(anchor.alpha, r0)
    pp0 = split_momentum(p.voltage_v - dep0, anchor.alpha)[0]
    pp = pp0 * np.sqrt(b_cavity_t / anchor.b_cavity_t) * (anchor.b_cathode_t / b_cathode_t) ** 1.5
    r = r0 * np.sqrt((b_cathode_t / anchor.b_cathode_t) * (anchor.b_cavity_t / b_cavity_t))
    a = anchor.alpha
    for _ in range(50):
        dep = scale * vsc(a, r)
        ptot = momentum_from_kinetic(p.voltage_v - dep)
        if pp >= ptot:
            return None
        a = float(pp / np.sqrt(ptot**2 - pp**2))
    return replace(p, alpha=a, beam_radius_m=float(r), depression_v=float(scale * vsc(a, r)),
                   b_cavity_t=float(b_cavity_t))


def measured_points(path=MAP_CSV):
    """[(mode, B_cav, B_cath)]: the middle of each mode's measured cathode-field
    range at each cavity field (the scoring grid)."""
    rows = [r for r in csv.DictReader(ln for ln in Path(path).read_text().splitlines()
                                      if ln and not ln.startswith("#")) if r["mode"] != "best"]
    groups = {}
    for r in rows:
        groups.setdefault((r["mode"], round(float(r["b_cavity_t"]), 4)), []).append(
            float(r["b_cathode_t"]))
    out = []
    for (mode, b), g in sorted(groups.items(), key=lambda x: (x[0][1], x[0][0])):
        if len(g) == 2:
            out.append((mode, b, round(sum(g) / 2, 4)))
    return out


def same_mode(measured: str, label: str) -> bool:
    """Anderson labels modes without rotation ("TE19,7"); MUGS's labels carry it
    ("TE-19,7")."""
    return measured.replace("TE", "") == label.replace("TE", "").lstrip("-")


@dataclass(frozen=True)
class StartUp:
    """The voltage rise of a map point (constant current, then held)."""

    v_start_v: float = 60e3     # below every mode's start (Fig. 8: none below 66 kV)
    rise_s: float = 300e-9      # about 220 field times of the MIT cavity
    hold_s: float = 150e-9
    seed: complex | tuple = 1e-3        # start field's peak; a tuple: one per mode
    floor_w: float | tuple = 10.0       # noise floor per mode (a tuple: each its own); 0: none, and a mode that decays early
                                # in the rise can never start (timedep.run_modes)


def run_point(p, b_cavity_t, b_cathode_t, modes, startup: StartUp = StartUp(),
              anchor: Anchor = ANDERSON, spread_phases=8, n_electrons=None, dt_fraction=0.1,
              shift_m=0.0):
    """One map point: a dict with α, r_b, the strongest mode and each mode's final
    power. ``modes``: the other modes, (m, p, rotation) each. ``shift_m``: the beam's
    parallel displacement (``timedep.run_modes``)."""
    import time

    from . import timedep as td

    t0 = time.perf_counter()
    q = params_at(p, b_cavity_t, b_cathode_t, anchor)
    out = dict(b_cavity_t=b_cavity_t, b_cathode_t=b_cathode_t, floor_w=startup.floor_w)
    if q is None:
        return {**out, "mode": "reflected"}
    kw = dict(spread_phases=spread_phases, **({"n_electrons": n_electrons} if n_electrons else {}))
    gun = td.modes_gun_for(q, modes, **kw)
    pairs = td.setups_for(q, modes, **kw)
    sts0 = [st for st, _ in pairs]
    eps = np.broadcast_to(startup.seed, (len(pairs),))
    A0s = [td.seed_profile(st, cp, e) for (st, cp), e in zip(pairs, eps)]
    dt = min(td._field_time(st, td._Grid(st, st.omega_cold), A) for st, A in zip(sts0, A0s)) \
        * dt_fraction
    sts = gun[1](gun[0].beam(startup.v_start_v, q.current_a))
    A0s = [td._regrid(a.z, A, b.z) for a, b, A in zip(sts0, sts, A0s)]
    ramp = td.Ramp(t=(0.0, startup.rise_s), voltage_v=(startup.v_start_v, q.voltage_v))
    ms = td.run_modes(sts, b_cavity_t, startup.rise_s + startup.hold_s, A0s, dt_s=dt, ramp=ramp,
                      gun=gun, record_every=50, floor_w=startup.floor_w, shift_m=shift_m)
    k = int(np.argmax(ms.power_w[-1]))
    out.update(alpha=q.alpha, beam_radius_m=q.beam_radius_m, mode=ms.labels[k],
               power_w=float(ms.power_w[-1, k]), seconds=time.perf_counter() - t0,
               energy_error=float(np.nanmax(ms.energy_error[-20:])))
    for lab, pw in zip(ms.labels, ms.power_w[-1]):
        out[f"power_{lab}_w"] = float(pw)
    out["series"] = ms
    return out


def score(results) -> float:
    """Fraction of points whose strongest mode is the measured one."""
    hits = [same_mode(r["measured"], r["mode"]) for r in results]
    return sum(hits) / len(hits) if hits else 0.0
