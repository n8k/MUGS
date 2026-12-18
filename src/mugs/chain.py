"""Chain runner: one parameter set -> the available stages -> one result.

v1 stages are algebraic, steady-state maps run in sequence (ARCHITECTURE.md):

  magnet  coil set tuned to the cavity and gun fields -> B on axis
  beam    field line from the cavity back to the gun -> radius, adiabatic alpha
  orbit   Boris-tracked electron from the gun end -> alpha, radius at the cavity
  modes   TE_{m,p} cutoff, caustic, beam-wave coupling, cyclotron resonance
  cavity  tapered-profile cold eigenmode -> frequency, diffractive Q, f(z)

``run_chain`` returns a ``ChainResult`` of plain floats and NumPy arrays, so a
caller (mugs-web, a batch sweep) can render, cache or store it without knowing
the stages. The magnet is the invented two-coil set of
``magnet.illustrative_w7x_magnet``; everything else follows from the parameters.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field, fields

import numpy as np
from scipy.signal import argrelmax

from . import beam, cavity, magnet, modes, orbit

__version__ = "0.1.0"

STAGES = ("magnet", "beam", "orbit", "modes", "cavity")
MAX_POINTS = 1500  # arrays are thinned to this many points for plots and storage


@dataclass(frozen=True)
class GyrotronParams:
    """Inputs of the chain, SI units. Defaults are the W7-X TH1507 preset."""

    name: str = "W7-X 140 GHz / 1 MW (TH1507)"
    # beam
    voltage_v: float = 81e3
    current_a: float = 40.0
    alpha: float = 1.3
    beam_radius_m: float = 10.1e-3
    # magnet (invented geometry, tuned to these two fields)
    b_cavity_t: float = 5.56
    b_gun_t: float = 0.237
    cathode_cavity_distance_m: float = 0.350
    # operating mode
    mode_m: int = 28
    mode_p: int = 8
    # cavity
    cavity_radius_m: float = 20.48e-3
    cavity_length_m: float = 14.5e-3
    downtaper_deg: float = 2.5
    downtaper_length_m: float = 16.5e-3
    uptaper_deg: float = 3.0
    uptaper_length_m: float = 15.0e-3
    rounding_in_m: float = 4e-3
    rounding_out_m: float = 6e-3

    def digest(self) -> str:
        """Short hash of the physical inputs (not the name) and the chain version."""
        data = {k: v for k, v in asdict(self).items() if k != "name"}
        blob = json.dumps({"v": __version__, "p": data}, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()[:16]

    def physics(self) -> dict:
        return {k: v for k, v in asdict(self).items() if k != "name"}


def w7x_params() -> GyrotronParams:
    """The W7-X TH1507 preset, read from ``reference.W7X_140GHZ`` (R14, R17)."""
    from .reference import W7X_140GHZ as W

    m, p = W["mode"]
    return GyrotronParams(
        name=W["name"],
        voltage_v=W["voltage_v"],
        current_a=W["current_a"],
        alpha=W["alpha"],
        beam_radius_m=W["beam_radius_m"],
        b_cavity_t=W["b_cavity_t"],
        b_gun_t=W["b_gun_t"],
        cathode_cavity_distance_m=W["cathode_cavity_distance_m"],
        mode_m=m,
        mode_p=p,
        cavity_radius_m=W["cavity_radius_m"],
        cavity_length_m=W["cavity_length_m"],
        downtaper_deg=W["cavity_downtaper_deg"],
        downtaper_length_m=W["cavity_downtaper_length_m"],
        uptaper_deg=W["cavity_uptaper_deg"],
        uptaper_length_m=W["cavity_uptaper_length_m"],
        rounding_in_m=W["cavity_rounding_in_m"],
        rounding_out_m=W["cavity_rounding_out_m"],
    )


PARAM_NAMES = tuple(f.name for f in fields(GyrotronParams) if f.name != "name")


@dataclass
class ChainResult:
    params: GyrotronParams
    scalars: dict = field(default_factory=dict)
    arrays: dict = field(default_factory=dict)
    timings: dict = field(default_factory=dict)
    errors: dict = field(default_factory=dict)
    version: str = __version__

    @property
    def stages(self) -> list:
        return list(self.timings)


def _thin(*arrays, n=MAX_POINTS):
    """Every k-th point (and the last), so plots and records stay small."""
    size = len(arrays[0])
    if size <= n:
        return [np.asarray(a) for a in arrays]
    idx = np.unique(np.r_[np.arange(0, size, int(np.ceil(size / n))), size - 1])
    return [np.asarray(a)[idx] for a in arrays]


def run_chain(params: GyrotronParams, stages=STAGES) -> ChainResult:
    """Run the requested stages in order. A failing stage is recorded in
    ``errors`` and the stages that need its output are skipped."""
    p = params
    res = ChainResult(params=p)
    s, a = res.scalars, res.arrays
    z_gun = -p.cathode_cavity_distance_m

    def timed(name, fn):
        t0 = time.perf_counter()
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - reported to the user, never raised
            res.errors[name] = f"{type(exc).__name__}: {exc}"
        res.timings[name] = time.perf_counter() - t0

    state = {}

    def run_magnet():
        mag = magnet.illustrative_w7x_magnet(p.b_cavity_t, p.b_gun_t, z_gun)
        z = np.linspace(z_gun - 0.05, 0.25, 600)
        a["magnet_z"], a["magnet_b"] = z, mag.on_axis(z)
        for c in mag.coils:
            s[f"coil_{c.name}_kat"] = c.ampere_turns / 1e3
        state["mag"] = mag

    def run_beam():
        mag = state["mag"]
        z_line = np.linspace(z_gun, 0.0, 120)
        r_line = mag.field_line_radius(p.beam_radius_m, 0.0, z_line)
        b_line = np.linalg.norm(mag.field_xyz(np.c_[r_line, 0 * r_line, z_line]), axis=1)
        alpha_line = beam.adiabatic_alpha(p.alpha, b_line[-1], b_line)
        a["line_z"], a["line_r"], a["line_alpha"] = z_line, r_line, alpha_line
        s["gun_beam_radius_m"] = float(r_line[0])
        s["gun_alpha"] = float(alpha_line[0])
        s["mirror_field_t"] = float(beam.mirror_field(p.alpha, b_line[-1]))
        state["line"] = (r_line, alpha_line)

    def run_orbit():
        mag, (r_line, alpha_line) = state["mag"], state["line"]
        x0, u0 = orbit.electron_on_field_line(mag, r_line[0], z_gun, p.voltage_v, alpha_line[0])
        tr = orbit.track(mag, x0, u0, z_stop=0.0)
        s["orbit_alpha"] = float(tr["alpha"][-1])
        s["orbit_gc_radius_m"] = float(tr["gc_r"][-1])
        s["orbit_energy_drift"] = float(np.ptp(tr["gamma"]) / tr["gamma"][0])
        a["orbit_gc_z"], a["orbit_gc_r"] = _thin(tr["gc"][:, 2], tr["gc_r"])
        a["orbit_z"], a["orbit_alpha"] = _thin(tr["x"][:, 2], tr["alpha"])

    def run_modes():
        m, pp, r = p.mode_m, p.mode_p, p.cavity_radius_m
        rb = np.linspace(0.3 * r, 0.9 * r, 3000)
        coupling = modes.coupling_factor(m, pp, r, rb, rotation="co")
        peaks = argrelmax(coupling)[0]
        chk = modes.resonance_check(m, pp, r, p.cavity_length_m, p.voltage_v, p.alpha,
                                    p.b_cavity_t)
        s["cutoff_hz"] = float(chk["f_cutoff"])
        s["caustic_radius_m"] = float(modes.caustic_radius(m, pp, r))
        s["coupling_max_radius_m"] = float(rb[peaks[0]]) if len(peaks) else float("nan")
        s["cyclotron_hz"] = float(chk["f_cyclotron"])
        s["omega_over_omega_c"] = float(chk["omega_over_s_omega_c"])
        a["coupling_rb"], a["coupling"] = _thin(rb, coupling / coupling.max())

    def run_cavity():
        prof = cavity.tapered_cavity(
            radius=p.cavity_radius_m,
            length=p.cavity_length_m,
            downtaper_deg=p.downtaper_deg,
            downtaper_length=p.downtaper_length_m,
            uptaper_deg=p.uptaper_deg,
            uptaper_length=p.uptaper_length_m,
            rounding_in=p.rounding_in_m,
            rounding_out=p.rounding_out_m,
            name=p.name,
        )
        mode = cavity.solve_mode(prof, p.mode_m, p.mode_p)
        s["cavity_frequency_hz"] = float(mode.frequency)
        s["cavity_q_diffractive"] = float(mode.q_diffractive)
        s["cavity_q_energy"] = float(mode.q_energy())
        a["profile_z"], a["profile_r"] = prof.z, prof.r
        f = mode.f / np.max(np.abs(mode.f))
        a["field_z"], a["field_abs"], a["field_re"] = _thin(mode.z, np.abs(f), f.real)

    needs = {"beam": "magnet", "orbit": "beam"}
    runners = dict(magnet=run_magnet, beam=run_beam, orbit=run_orbit, modes=run_modes,
                   cavity=run_cavity)
    for name in STAGES:
        if name not in stages:
            continue
        dep = needs.get(name)
        if dep and (dep not in res.timings or dep in res.errors):
            res.errors[name] = f"skipped: needs stage '{dep}'"
            continue
        timed(name, runners[name])
    return res


# ---- Comparison with the published W7-X values (R13: say what each row checks) ----

INDEPENDENT = "independent check"
SELF_CONSISTENCY = "self-consistency"
MODELLED = "depends on modelled geometry"


def w7x_comparison(res: ChainResult) -> list:
    """Rows (quantity, MUGS value, published value, kind, note) for the W7-X benchmark.

    The published values describe the W7-X tube, so the rows only mean
    something when the parameters are the W7-X preset; callers should say so.
    """
    from .reference import W7X_140GHZ as W

    s, rows = res.scalars, []

    def row(key, quantity, fmt, published, kind, note=""):
        if key in s:
            rows.append(dict(quantity=quantity, mugs=fmt(s[key]), published=published,
                             kind=kind, note=note))

    m, p = W["mode"]
    row("cutoff_hz", f"TE{m},{p} cutoff for R = {W['cavity_radius_m'] * 1e3:.2f} mm",
        lambda v: f"{v / 1e9:.2f} GHz", f"{W['frequency_hz'] / 1e9:.0f} GHz (design)",
        INDEPENDENT)
    row("coupling_max_radius_m", "First co-rotating coupling maximum",
        lambda v: f"{v * 1e3:.2f} mm", f"beam radius {W['beam_radius_m'] * 1e3:.1f} mm",
        INDEPENDENT, "the published beam radius sits on the coupling maximum")
    row("orbit_alpha", "Pitch factor at the cavity (tracked orbit)", lambda v: f"{v:.3f}",
        f"{W['alpha']} (input)", SELF_CONSISTENCY, "orbit agrees with adiabatic theory")
    row("orbit_gc_radius_m", "Guiding-centre radius at the cavity (tracked)",
        lambda v: f"{v * 1e3:.2f} mm", f"{W['beam_radius_m'] * 1e3:.1f} mm (input)",
        SELF_CONSISTENCY, "magnet geometry is invented, tuned to the two fields")
    row("cavity_frequency_hz", "Cold-cavity frequency", lambda v: f"{v / 1e9:.3f} GHz",
        f"{W['frequency_short_pulse_hz'] / 1e9:.1f} GHz (short pulse)", MODELLED,
        "uptaper shape and corner rounding are not fully published")
    row("cavity_q_diffractive", "Diffractive Q (cold)", lambda v: f"{v:.0f}",
        f"{W['q_cold']} (cold-cavity calculation)", MODELLED,
        "Q depends strongly on how the corner rounding is drawn")
    return rows
