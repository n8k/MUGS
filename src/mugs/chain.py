"""Chain runner: one parameter set -> the available stages -> one result.

v1 stages are algebraic, steady-state maps run in sequence (ARCHITECTURE.md):

  magnet  coil set tuned to the cavity and gun fields -> B on axis
  beam    field line from the cavity back to the gun -> radius, adiabatic alpha
  orbit   Boris-tracked electron from the gun end -> alpha, radius at the cavity
  modes   TE_{m,p} cutoff, caustic, beam-wave coupling, cyclotron resonance
  cavity  tapered-profile cold eigenmode -> frequency, diffractive Q, f(z)
  interaction  the beam in that fixed cold field (MUGS-2, fundamental): steady
          state F² = η⊥ I at the entered field and current, efficiency and
          power against B, start currents of the mode (both rotations)
  competitors  start currents against B of the modes that could compete: within
          3 percent in cut-off eigenvalue, either rotation, coupling at least half
          the operating mode's (at most 8, ``competitor_candidates``; M8 P3)
  selfconsistent  the beam shapes the field (MUGS-3): steady state at the entered
          field (frequency, η_el, power, self-consistent Q, field profile) and
          the branch through it over B
  output  converter (Q0, stated losses), window (W1, lossy slab) and depressed
          collector (K0, bookkeeping of the spent ensemble) after the
          self-consistent state: output power, efficiencies with and without
          depression, and the whole-tube energy balance (MODEL.md §0.7)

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

from . import (beam, cavity, coax, collector, converter, interaction, linear, magnet, modes,
               orbit, selfconsistent, window)

__version__ = "0.9.7"

STAGES = ("magnet", "beam", "orbit", "modes", "cavity", "interaction", "competitors",
          "selfconsistent", "output")
MAX_POINTS = 1500  # arrays are thinned to this many points for plots and storage
# Interaction stage: B scanned over this detuning range. 64 electrons and 10 RK4
# steps per unit ζ keep the W7-X curve within 0.004 of 128 electrons / 20 steps
# at a tenth of the cost; an 8-electron screen skips detunings with no steady
# state, and 5 Illinois steps refine F to ~1e-6.
DELTA_RANGE = (-0.6, 1.0)
N_FIELD = 49
N_FIELD_START = 241
CURVE_KW = dict(n_F=12, n_refine=5, screen_electrons=8, n_electrons=64, steps_per_unit=10.0)
# Competitors stage (M8 P3 step 1): modes within COMP_BAND of the operating
# mode's cut-off eigenvalue (their resonances then lie inside the scanned field
# range: DELTA_RANGE spans about −5 to +8 percent in B), coupling at least
# COMP_MIN_COUPLING of its co-rotating coupling (start current goes as 1/(C Q)),
# at most COMP_MAX of them, strongest first (research/NOTES_MUGS4.md, P3).
COMP_BAND = 0.03
COMP_MIN_COUPLING = 0.5
COMP_MAX = 8
COMP_M_MARGIN = 3.0
# Their start currents (and the operating mode's, for comparison: lin_ist_co) are
# the self-consistent linear ones (linear.py, chain 0.9.0), solved on every
# COMP_STRIDE-th field of the start-current grid: ~3 mT at W7-X, a tenth of a
# start-current window.
COMP_STRIDE = 4
# Self-consistent stage (research/NOTES_MUGS3.md). Its cost is the number of
# sequential shots (each a ~100-step RK4 sweep of small-array NumPy calls), not
# their batch size or the electron count. 3 RK4 steps per unit ζ put η_el within
# 3e-4 and Q within 5 of 10 steps (energy balance 1.5e-4); 128 electrons η_el within 0.002 of 512. The
# branch over B gets a looser tolerance and is cut where η_el drops below
# SC_MIN_ETA: above about 5.7 T at W7-X it carries on with almost no power, at
# frequencies far above the cold mode, and following it would double the time.
# max_phase splits the steps where the wave turns fast (long open output taper);
# the catalogue's tubes stay at 0.40 rad or less, so their grids are the even ones.
SC_KW = dict(n_electrons=128, steps_per_unit=3.0, max_phase=0.45)
# A state whose powers do not balance to this is not reported. The relative error grows
# as the power falls: 2 to 3 percent is normal at the weak end of a branch.
SC_MAX_ENERGY_ERROR = 0.05
SC_MIN_ETA = 0.02
SC_EVERY = 2    # continuation on every 2nd point of the interaction grid, the rest batched
SC_START_F = (0.03, 0.06, 0.1)      # start amplitudes (MUGS-2's F) besides MUGS-2's own
SC_START_DF = (0.0, 0.1e9)          # start frequencies: cold mode, and 100 MHz above
SC_START_F_HIGH = 0.15  # extra amplitude at the grid seeds: high-current efficient states
SC_START_ELECTRONS = 32  # start values only need the right basin; refined with 128
SC_START_ITER = 12  # converged start values need 5-9 Newton steps to 1e-6
SC_SEED_REFINE = 4  # distinct start states refined with the full electron count
SC_SEED_EPS = (1.5, 2.0)  # amplitude factors of the seed polish (see run_selfconsistent)
SC_START_STEPS = (-2, -1, 0, 1, 2, 3, 4)  # interaction-grid steps from MUGS-2's best B with start values
# A second, wider start batch where the branch found is much less efficient than MUGS-2's best
SC_WIDE_BELOW = 0.85      # ... below this share of it
SC_WIDE_STEPS = (-2, 4)   # interaction-grid steps from MUGS-2's best B, in half steps
SC_WIDE_DF = (-0.4, 0.0, 0.4, 0.8)      # cold bandwidths from the cold mode
SC_WIDE_F = (0.03, 0.06, 0.1, 0.15, 0.2)
SC_WIDE_ITER = 25
SC_WIDE_REFINE = 10       # fields of it whose best state is refined
SC_WIDE_SEEDS = 4         # seeds of it whose branches are compared
SC_DEAD_DF = tuple(np.arange(-1.5, 1.51, 0.25))   # ... and, when there is only a dead end, at its
SC_DEAD_F = (0.03, 0.06, 0.1, 0.15)               # ... field and one step up, full electron count
SC_SEED_TRIES = 4   # seeds tried in turn while the branch from one is a dead end
SC_MIN_BRANCH = 3   # states a followed branch needs not to count as a dead end
# Self-consistent start current (linear limit) along B: the root is followed by
# continuation on every 8th point of the start-current grid (~0.012 T at W7-X;
# every 16th jumps to another root), the rest batched. In the linear limit only
# the phase average counts: 8 electrons agree with 128 to 1e-8.
SC_IST_ELECTRONS = 8
SC_IST_EVERY = 8
SC_END_ELECTRONS = 256  # phases on the way to the branch's lower end (selfconsistent.trace)
SC_END_POINTS = 8       # states filled in just above it, where the efficiency peaks
SC_END_STEP = 3e-4      # ... and their relative field step (1.3 mT at 4.4 T)
# Start values for the other sheet at the fold: this far above it (relative field),
# frequency offsets in cold bandwidths f/Q, amplitude factors
SC_SHEET_STEP = 4e-4
SC_SHEET_DF = (0.0, 0.15, 0.3)
SC_SHEET_EPS = (0.8, 1.0, 1.2, 1.5)
SC_SPREAD_STEPS = 3      # continuation steps from the cold beam to the entered spread
SC_SPREAD_RETRY = 2     # tries at states lost near the fold (spread_low_end)
SC_SPREAD_ELECTRONS = 16  # phases per spread class in the intermediate steps
SC_SPREAD_CLASSES = 25    # equal-probability spread classes (more than 9 for the tails)
SC_SPREAD_PHASES = 64     # phases per spread class at the entered spread (25 x 64: within 0.1 points of 25 x 128)
SC_WINDOW = 3.0  # accepted states lie within 3 cold bandwidths f/Q of the cold mode:
                 # further away is another axial mode (e.g. 141.04 GHz at 5.64 T, 60 A)


@dataclass(frozen=True)
class GyrotronParams:
    """Inputs of the chain, SI units. Defaults are the W7-X TH1507 preset."""

    name: str = "W7-X 140 GHz / 1 MW (TH1507)"
    # beam
    voltage_v: float = 81e3
    current_a: float = 40.0
    depression_v: float = 5.7e3   # space-charge depression in the cavity
    # fraction of that depression removed by ions in long pulses (0 = none, a short
    # pulse); depression_v and alpha describe the unneutralised beam, and the
    # cavity's alpha falls at constant p_perp (beam.neutralise)
    neutralisation: float = 0.0
    alpha: float = 1.3
    beam_radius_m: float = 10.1e-3
    velocity_spread: float = 0.0  # rms perpendicular velocity spread δv⊥/v⊥ (MUGS-3 only)
    spread_distribution: str = "alpha"  # Gaussian in "alpha" (EURIDICE, TWANG) or "perp" (v⊥)
    electron_model: str = "slow"  # MUGS-3 electrons: "slow" (Danly-Temkin) or "relativistic" (M8 P1)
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
    # wall loss: surface resistance relative to ideal room-temperature copper
    # (1 = ideal; real hot copper 1.6-1.8); the ohmic Q falls by this factor
    wall_loss_factor: float = 1.0
    # cavity wall from points ((z, R) pairs in metres, z increasing); when set it
    # replaces the tapered profile above, which is then not used
    cavity_profile_m: tuple | None = None
    # coaxial insert (M7 R19, coax.py); insert_radius_m None = hollow cavity.
    # z is measured from the start of the cavity profile. The insert has
    # insert_radius_m at insert_ref_z_m, is straight up to insert_taper_start_m
    # and then narrows towards the collector at insert_taper_deg; the corner is
    # rounded over insert_rounding_m. Longitudinal corrugations in the surface
    # impedance model: depth, and the fraction of the circumference that is groove.
    insert_radius_m: float | None = None
    insert_ref_z_m: float = 0.0
    insert_taper_start_m: float = 0.0
    insert_taper_deg: float = 0.0
    insert_rounding_m: float = 0.0
    insert_corrugation_depth_m: float = 0.0
    insert_groove_fraction: float = 0.5
    # output: converter fractions from the TH1507 prototype's measured power
    # budget (converter.py); window material values are assumed CVD diamond (window.py)
    converter_loss: float = converter.LOSS
    converter_stray: float = converter.STRAY
    gaussian_content: float = converter.GAUSSIAN_CONTENT
    window_thickness_m: float = 1.80e-3
    window_eps_r: float = window.DIAMOND_EPS_R
    window_tan_delta: float = window.DIAMOND_TAN_DELTA
    collector_depression_v: float = 26.3e3  # body-collector voltage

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
        depression_v=W["space_charge_depression_v"],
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
        window_thickness_m=W["window_thickness_m"],
        # 26.3 kV: the prototype's depression at 970 kW, 41 A [@dammertz_w7x_kit]
        collector_depression_v=W["prototype_depression_v"],
    )


def preset_params(tube_id) -> GyrotronParams:
    """Chain inputs of a catalogue entry (``catalogue.preset``; R20)."""
    from .catalogue import preset

    return preset(tube_id).params


def fzk_coax_170_params() -> GyrotronParams:
    """FZK 170 GHz coaxial pre-prototype, TE34,19 (catalogue ``fzk-coax-170``)."""
    return preset_params("fzk-coax-170")


def fzk_coax_140_params() -> GyrotronParams:
    """FZK 140 GHz coaxial experiment, TE28,16 (catalogue ``fzk-coax-140``)."""
    return preset_params("fzk-coax-140")


def kit_demo_238_params() -> GyrotronParams:
    """KIT 238 GHz coaxial DEMO design, TE49,29 (catalogue ``kit-demo-238``)."""
    return preset_params("kit-demo-238")


PARAM_NAMES = tuple(f.name for f in fields(GyrotronParams) if f.name != "name")


@dataclass
class ChainResult:
    params: GyrotronParams
    scalars: dict = field(default_factory=dict)
    arrays: dict = field(default_factory=dict)
    timings: dict = field(default_factory=dict)
    errors: dict = field(default_factory=dict)
    version: str = __version__
    # objects later solvers build on (not saved in records): the solved cold
    # ``mode``, the cavity ``beam`` (interaction.Beam) and the wall ``conductivity``
    context: dict = field(default_factory=dict, repr=False)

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


def cavity_mode(profile, mode, m, p, scale=None):
    """TE_{m,p} in the same cavity as the solved ``mode``.

    Modes near the solved one have nearly its axial shape, so the secant starts
    from its frequency scaled by the cut-off eigenvalue (χ'_{m,p}/χ'_{m0,p0};
    in a coaxial cavity the local χ at the midsection, on the mode's equivalent
    hollow profile) and from its Q: one refinement, a fraction of
    ``solve_mode``'s scan. Falls back to the full search if that lands on another
    axial mode. ``scale``, if known (``competitor_candidates``), is that ratio.
    """
    cav = getattr(mode, "coax", None)
    if cav is not None:
        if scale is None:
            zc = cav.midsection()[0]
            scale = cav.section(m, p, zc)[0] / cav.section(mode.m, mode.p, zc)[0]
        prof = coax.equivalent_profile(cav, m, p)[0]
    else:
        scale = scale or cavity.chi_prime(m, p) / cavity.chi_prime(mode.m, mode.p)
        prof = profile
    guess = mode.frequency * scale
    try:
        nb = cavity.refine_mode(prof, m, p, guess, mode.q_diffractive)
        if abs(nb.frequency / guess - 1) < 2e-3 and 0.5 < nb.q_diffractive / mode.q_diffractive < 2:
            if cav is not None:
                nb.coax = cav
            return nb
    except RuntimeError:
        pass
    return coax.solve_mode(cav, m, p).mode if cav is not None else cavity.solve_mode(profile, m, p)


def neighbour_mode(profile, mode, m):
    """TE_{m,p} in the same cavity as the solved ``mode``, same p (``cavity_mode``)."""
    return cavity_mode(profile, mode, m, mode.p)


def competitor_candidates(mode, beam_radius_m, band=COMP_BAND, min_coupling=COMP_MIN_COUPLING,
                          limit=COMP_MAX):
    """The modes that could compete with the solved ``mode``: every TE_{m,p}, either
    rotation, whose cut-off eigenvalue is within ``band`` of the operating mode's
    (so its resonance lies in the scanned field range) and whose coupling to the
    beam is at least ``min_coupling`` of the operating mode's co-rotating one.
    The operating mode itself is left out (the interaction stage gives both its
    rotations). Returns at most ``limit`` of them, strongest coupling first, as
    (m, p, rotation, χ/χ0 − 1, C/C0).

    The eigenvalues and couplings are those of the cross section where the
    operating mode peaks (hollow) or of the midsection (coaxial); the start
    currents then come from each mode's own cold profile.
    """
    cav = getattr(mode, "coax", None)
    if cav is not None:
        zc = cav.midsection()[0]
        chi0, ratio, ro = cav.section(mode.m, mode.p, zc)
        d, fl = cav.corrugation_depth, cav.fill

        def roots(m):
            return coax.eigenvalues(m, ratio, d, fl, chi_max=chi0 * (1 + band), r_outer=ro,
                                    exact_above=chi0 * (1 - band) - 2 * coax.SCAN_STEP).modes

        def coupling(m, p, chi, rot):
            return float(coax.coupling_factor(m, chi, ratio, beam_radius_m, d, fl, ro, rotation=rot))
    else:
        z_peak = mode.z[int(np.argmax(np.abs(mode.f)))]
        ro = float(np.interp(z_peak, mode.profile.z, mode.profile.r))
        chi0 = cavity.chi_prime(mode.m, mode.p)

        def roots(m):
            out = []
            for p in range(1, 400):
                x = cavity.chi_prime(m, p)
                if x > chi0 * (1 + band):
                    return out
                out.append(x)
            return out

        def coupling(m, p, chi, rot):
            return float(modes.coupling_factor(m, p, ro, beam_radius_m, rotation=rot))
    c0 = coupling(mode.m, mode.p, chi0, "co")
    found = []
    # J_{m∓1}(k⊥ r_b) is evanescent at the beam once m − 1 exceeds x_b = k⊥ r_b by a
    # few m^{1/3} (Bessel transition region), so such modes cannot couple; the
    # cut keeps M_MARGIN of those widths (checked against the uncut search)
    x_b = chi0 * (1 + band) * beam_radius_m / ro
    m_max = min(chi0 * (1 + band), x_b + 1 + COMP_M_MARGIN * max(x_b, 1) ** (1 / 3))
    m = 0
    while m <= m_max:                      # and χ_{m,1} > m: no higher m in the band
        for p, chi in enumerate(roots(m), start=1):
            if abs(chi / chi0 - 1) > band or (m, p) == (mode.m, mode.p):
                continue
            for rot in ("co", "counter") if m else ("co",):
                c = coupling(m, p, chi, rot) / c0
                if c >= min_coupling:
                    found.append((m, p, rot, float(chi / chi0 - 1), c))
        m += 1
    found.sort(key=lambda x: -x[4])
    return found[:limit]


def competitor_key(m, p, rotation):
    """Record key of a competitor: TE27,8 co-rotating, TE-26,9 counter-rotating."""
    return f"TE{'-' if rotation == 'counter' else ''}{m},{p}"


def run_chain(params: GyrotronParams, stages=STAGES) -> ChainResult:
    """Run the requested stages in order. A failing stage is recorded in
    ``errors`` and the stages that need its output are skipped."""
    p = params
    res = ChainResult(params=p)
    s, a = res.scalars, res.arrays
    z_gun = -p.cathode_cavity_distance_m
    # long-pulse neutralisation (beam.neutralise) and the wall's surface resistance;
    # both default to the M6 inputs (none, ideal copper)
    dep_cavity, alpha_cavity = beam.neutralise(p.voltage_v, p.depression_v, p.alpha,
                                               p.neutralisation)
    if not p.wall_loss_factor > 0:
        raise ValueError(f"wall_loss_factor {p.wall_loss_factor} must be positive")
    conductivity = cavity.COPPER_CONDUCTIVITY / p.wall_loss_factor**2
    if p.neutralisation:
        s["cavity_depression_v"], s["cavity_alpha"] = dep_cavity, alpha_cavity

    def timed(name, fn):
        t0 = time.perf_counter()
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - reported to the user, never raised
            res.errors[name] = f"{type(exc).__name__}: {exc}"
        res.timings[name] = time.perf_counter() - t0

    state = {}

    def run_magnet():
        mag, (length, gun_r) = magnet.magnet_for_beam(p.b_cavity_t, p.b_gun_t, z_gun,
                                                      p.beam_radius_m)
        s["magnet_main_coil_length_m"], s["magnet_gun_coil_radius_m"] = length, gun_r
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
        if p.insert_radius_m is None:
            r_eq, r_in = r, 0.0
            rb = np.linspace(0.3 * r, 0.9 * r, 3000)
            coupling = modes.coupling_factor(m, pp, r, rb, rotation="co")
            s["caustic_radius_m"] = float(modes.caustic_radius(m, pp, r))
        else:   # coaxial: the cross section in the middle of the cylinder
            cav = coax_cavity(outer_profile())
            zc = cav.midsection()[0]
            chi, ratio, ro = cav.section(m, pp, zc)
            r_in = ro / ratio
            r_eq = ro * cavity.chi_prime(m, pp) / chi   # same k⊥ for the hollow formulas
            rb = np.linspace(r_in + 0.05 * (ro - r_in), 0.9 * ro, 3000)
            coupling = coax.coupling_factor(m, chi, ratio, rb, cav.corrugation_depth, cav.fill,
                                            ro, rotation="co")
            s["caustic_radius_m"] = float(m * ro / chi)
            s["coax_eigenvalue"] = float(chi)
            s["coax_insert_radius_mid_m"] = float(r_in)
        peaks = argrelmax(coupling)[0]
        chk = modes.resonance_check(m, pp, r_eq, p.cavity_length_m, p.voltage_v, p.alpha,
                                    p.b_cavity_t)
        s["cutoff_hz"] = float(chk["f_cutoff"])
        s["coupling_max_radius_m"] = float(rb[peaks[0]]) if len(peaks) else float("nan")
        s["cyclotron_hz"] = float(chk["f_cyclotron"])
        s["omega_over_omega_c"] = float(chk["omega_over_s_omega_c"])
        a["coupling_rb"], a["coupling"] = _thin(rb, coupling / coupling.max())

    def outer_profile():
        if p.cavity_profile_m is not None:
            z, r = np.asarray(p.cavity_profile_m, dtype=float).T
            return cavity.CavityProfile(z, r, name=p.name)
        return tapered()

    def coax_cavity(outer):
        z0, z1 = float(outer.z[0]), float(outer.z[-1])
        ins = coax.insert_profile(z0, z1, p.insert_radius_m, z0 + p.insert_taper_start_m,
                                  p.insert_taper_deg, p.insert_rounding_m,
                                  z_ref=z0 + p.insert_ref_z_m)
        return coax.CoaxCavity(outer, ins, p.insert_corrugation_depth_m,
                               p.insert_groove_fraction, p.name)

    def run_cavity():
        prof = outer_profile()
        if p.insert_radius_m is None:
            mode = cavity.solve_mode(prof, p.mode_m, p.mode_p)
        else:
            cav = coax_cavity(prof)
            cm = coax.solve_mode(cav, p.mode_m, p.mode_p)
            mode = cm.mode
            s["coax_eigenvalue_mid"] = float(cm.chi_mid)
            a["insert_z"], a["insert_r"] = cav.insert.z, cav.insert.r
        s["cavity_frequency_hz"] = float(mode.frequency)
        s["cavity_q_diffractive"] = float(mode.q_diffractive)
        s["cavity_q_energy"] = float(mode.q_energy())
        a["profile_z"], a["profile_r"] = prof.z, prof.r
        f = mode.f / np.max(np.abs(mode.f))
        a["field_z"], a["field_abs"], a["field_re"] = _thin(mode.z, np.abs(f), f.real)
        state["profile"], state["mode"] = prof, mode

    def tapered():
        return cavity.tapered_cavity(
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

    def interaction_beam():
        return interaction.Beam(p.voltage_v - dep_cavity, alpha_cavity, p.beam_radius_m,
                                p.current_a)

    def run_interaction():
        bm = interaction_beam()
        co = interaction.couple(bm, state["mode"], rotation="co", conductivity=conductivity)
        counter = interaction.couple(bm, state["mode"], rotation="counter",
                                     conductivity=conductivity)
        b = np.linspace(co.b_field(DELTA_RANGE[1]), co.b_field(DELTA_RANGE[0]), N_FIELD)
        b_ist = np.linspace(b[0], b[-1], N_FIELD_START)   # start currents are cheap
        # One integrator call per quantity: each call costs ~1400 RK4 stages of
        # Python overhead whatever its size, and that dominates on the Pi.
        curve = interaction.operating_curve(co, np.r_[b, p.b_cavity_t], **CURVE_KW)
        ist_all = interaction.start_current_amps(co, np.r_[b_ist, b, p.b_cavity_t])
        ist_co, ist_co_on_b = ist_all[:N_FIELD_START], ist_all[N_FIELD_START:-1]
        ist_here = float(ist_all[-1])
        ist_counter = interaction.start_current_amps(counter, b_ist)
        op = interaction.OperatingCurve(*(np.asarray(x)[-1:] for x in (
            curve.b_t, curve.delta, curve.F, curve.eta_perp, curve.eta_el, curve.power_w)))
        curve = interaction.OperatingCurve(*(np.asarray(x)[:-1] for x in (
            curve.b_t, curve.delta, curve.F, curve.eta_perp, curve.eta_el, curve.power_w)))
        s["beam_energy_cavity_ev"] = bm.voltage_v
        s["beta_perp"] = bm.beta_perp
        s["q_ohmic"] = co.q_ohmic
        s["q_total"] = co.q_total
        s["mu_eff"] = co.mu_eff
        s["normalised_current"] = co.current
        s["delta"] = float(op.delta[0])
        s["field_amplitude_F"] = float(op.F[0])
        s["eta_perp"] = float(op.eta_perp[0])
        s["eta_el"] = float(op.eta_el[0])
        s["rf_power_w"] = float(op.power_w[0])
        s["start_current_a"] = ist_here
        s["self_excited"] = float(op.F[0] > 0 and ist_here < p.current_a)
        k = int(np.argmax(curve.eta_el))
        s["best_eta_el"] = float(curve.eta_el[k])
        s["best_eta_el_b_t"] = float(b[k])
        s["best_power_w"] = float(curve.power_w[k])
        j = int(np.argmin(ist_co))
        s["min_start_current_a"] = float(ist_co[j])
        s["min_start_current_b_t"] = float(b_ist[j])
        a["int_b"], a["int_eta_el"], a["int_power_w"] = b, curve.eta_el, curve.power_w
        a["int_ist_co_on_b"] = ist_co_on_b
        a["ist_b"], a["int_ist_co"], a["int_ist_counter"] = b_ist, ist_co, ist_counter
        state["b_grid"], state["beam"], state["co"] = b_ist, bm, co
        state["int_b"], state["int_F"] = b, curve.F
        state["F_here"] = float(op.F[0])
        state["best_b"], state["best_F"] = float(b[k]), float(curve.F[k])

    def run_competitors():
        b, bm = state["b_grid"], state["beam"]
        op = state["mode"]
        pairs = [(state["co"], op)]
        keys, ratios = [], []
        for m, mp, rot, dchi, ratio in competitor_candidates(op, p.beam_radius_m):
            mode = cavity_mode(state["profile"], op, m, mp, scale=1 + dchi)
            pairs.append((interaction.couple(bm, mode, rotation=rot, conductivity=conductivity),
                          mode))
            keys.append(competitor_key(m, mp, rot))
            ratios.append(ratio)
        # Self-consistent linear start currents (linear.py) for the operating mode
        # and all competitors in one solve, on every COMP_STRIDE-th field of the
        # start-current grid plus the entered field; interpolated in ln I between.
        bc = np.unique(np.r_[b[::COMP_STRIDE], b[-1], p.b_cavity_t])
        ist = np.atleast_2d(linear.start_current(linear.setup_many(pairs, b_range=bc), bc)[0])
        here = int(np.searchsorted(bc, p.b_cavity_t))

        def on_grid(row):
            ok = np.isfinite(row)
            out = np.full(b.size, np.inf)
            if ok.sum() >= 2:
                y = np.interp(b, bc[ok], np.log(row[ok]), left=np.nan, right=np.nan)
                # only between found points that are neighbours on the coarse grid
                k = np.searchsorted(bc, b).clip(1, bc.size - 1)
                inside = ok[k] & ok[k - 1] & np.isfinite(y)
                out[inside] = np.exp(y[inside])
            out[np.isin(b, bc[ok])] = row[ok][np.searchsorted(bc[ok], b[np.isin(b, bc[ok])])]
            return out

        a["lin_ist_co"] = on_grid(ist[0])
        s["lin_start_current_a"] = float(ist[0, here])
        lowest = (np.inf, "")
        for k, (key, ratio, (_, mode)) in enumerate(zip(keys, ratios, pairs[1:]), 1):
            a[f"comp_ist_{key}"] = on_grid(ist[k])
            s[f"comp_{key}_frequency_hz"] = float(mode.frequency)
            s[f"comp_{key}_start_current_a"] = float(ist[k, here])
            s[f"comp_{key}_coupling_ratio"] = ratio
            lowest = min(lowest, (float(ist[k, here]), key))
        s["comp_count"] = float(len(keys))
        # the lowest competitor start current at the entered field, and how many
        # competitors the beam current exceeds there (each could start alone)
        s["comp_min_start_current_a"] = lowest[0]
        s["comp_above_start"] = float(sum(
            v < p.current_a for k, v in s.items()
            if k.startswith("comp_TE") and k.endswith("_start_current_a")))

    def run_selfconsistent():
        bm, mode = state["beam"], state["mode"]
        sc_kw = {**SC_KW, "electron_model": p.electron_model, "conductivity": conductivity}
        spread = dict(velocity_spread=p.velocity_spread, n_spread=SC_SPREAD_CLASSES,
                      distribution=p.spread_distribution)
        st, _ = selfconsistent.setup(bm, mode, **{**sc_kw, "n_electrons": SC_SPREAD_PHASES}, **spread) \
            if p.velocity_spread > 0 else selfconsistent.setup(bm, mode, **sc_kw)
        # With a velocity spread the branch is found for the cold beam first and
        # then carried to the spread in SC_SPREAD_STEPS batched solves
        # (continuation in the spread): followed directly, the branch loses its
        # efficient lower end (research/NOTES_ANDERSON_2004.md).
        st_b = selfconsistent.setup(bm, mode, **sc_kw)[0] if p.velocity_spread > 0 else st
        st_start, _ = selfconsistent.setup(bm, mode, **{**sc_kw, "n_electrons": SC_START_ELECTRONS})
        f0 = st.omega_cold / (2 * np.pi)
        window = SC_WINDOW * f0 / mode.q_diffractive
        grid = state["int_b"]
        step = float(grid[1] - grid[0])

        unbalanced = []     # energy errors of the states at the entered B refused for it

        def valid(x):
            if not (x.converged and abs(x.frequency_hz - f0) < window):
                return False
            if x.energy_error <= SC_MAX_ENERGY_ERROR:
                return True
            if x.b_t == p.b_cavity_t and x.eta_el >= SC_MIN_ETA:
                unbalanced.append(x.energy_error)
            return False

        def to_spread(states):
            """Carry cold-beam states to the entered spread (None where lost)."""
            out = list(states)
            for sigma in np.linspace(0, p.velocity_spread, SC_SPREAD_STEPS + 1)[1:]:
                k = [i for i, x in enumerate(out) if x is not None and x.converged]
                if not k:
                    break
                st_k = st if sigma == p.velocity_spread else selfconsistent.setup(
                    bm, mode, **{**sc_kw, "n_electrons": SC_SPREAD_ELECTRONS},
                    **{**spread, "velocity_spread": float(sigma)})[0]
                new = selfconsistent.solve_many(st_k, [out[i].b_t for i in k],
                                                [(out[i].frequency_hz, out[i].eps) for i in k],
                                                max_iter=SC_START_ITER, tol=1e-6)
                for i, x in zip(k, new):
                    out[i] = x if x.converged else None
            return [x for x in out if x is not None]

        # One batch of start values (a solve's cost is its sequential shots, not
        # its width): several amplitudes and frequencies at the entered B, and at
        # MUGS-2's best B and every grid step from 2 below it to 4 above it (every
        # other step missed the efficient sheet of MIT's V-2005 cavity; the best B
        # can lie just below where the self-consistent branch starts, and the
        # branch can lie between the entered B and MUGS-2's best). A single start value
        # misses states that exist and lands on other axial modes or side
        # solutions (research/NOTES_MUGS3.md).
        F_here = [state["F_here"]] if state["F_here"] > 0 else []
        starts = [(p.b_cavity_t, f0 + df, F) for F in F_here + list(SC_START_F)
                  for df in SC_START_DF]
        k_best = int(np.argmin(abs(grid - state["best_b"])))
        for k in sorted({min(max(k_best + j, 0), grid.size - 1) for j in SC_START_STEPS}):
            F_k = [float(state["int_F"][k])] if state["int_F"][k] > 0 else []
            starts += [(float(grid[k]), f0 + df, F) for F in F_k + [SC_START_F[1], SC_START_F_HIGH]
                       for df in SC_START_DF]
        cands = selfconsistent.solve_many(
            st_start, [x[0] for x in starts], [(x[1], x[2] * st.eps_per_F) for x in starts],
            max_iter=SC_START_ITER, tol=1e-6)
        at_here = [x for x in cands if valid(x) and x.b_t == p.b_cavity_t]
        # Several steady states can exist at one B. The stage follows the main
        # branch, through the most efficient start value at either field, and
        # takes the entered B's state from it; a state found only at the entered
        # B (a side solution, or beyond the branch's ends) counts if it has
        # η_el >= SC_MIN_ETA, the cut the branch uses too.
        # A seed below the branch's own efficiency cut is a side root (e.g. a
        # near-zero state two bandwidths off): follow nothing rather than that.
        # The best few distinct candidates are refined with the full electron
        # count in one batch: the most efficient often sits at the branch's
        # lower end, where the refined state may not converge.
        def refine(cands, max_iter=SC_START_ITER, per_field=False):
            """The best few start states with the full electron count; ``per_field``: the best
            at each field, since the most efficient crowd at the fold, where refining fails."""
            good = sorted((x for x in cands if valid(x) and x.eta_el >= SC_MIN_ETA),
                          key=lambda x: -x.eta_el)
            top, seen = [], set()
            for x in good:
                key = (x.b_t, round(x.frequency_hz / 1e6))
                if key not in seen:
                    seen.add(key)
                    top.append(x)
            if per_field:
                top = list({x.b_t: x for x in reversed(top)}.values())[::-1]
            top = top[:SC_WIDE_REFINE if per_field else SC_SEED_REFINE]
            cand = []
            if top:
                refined = selfconsistent.solve_many(st_b, [x.b_t for x in top],
                                                    [(x.frequency_hz, x.eps) for x in top],
                                                    max_iter=max_iter, tol=1e-6)
                cand = [x for x in refined if valid(x) and x.eta_el >= SC_MIN_ETA]
                # Near the branch's lower end (a fold) several roots lie at one B within
                # a few tens of MHz, and which one a start value reaches is luck: the
                # basins interleave. The 32-electron batch can miss the efficient root and
                # seed an isolated side root the branch cannot leave (MIT 110 GHz at
                # alpha 1.455422: 1.59 MW instead of 1.72 MW). One more batch with the
                # full electron count, from the cold frequency and the state's own at
                # SC_SEED_EPS times its amplitude, keeps the most efficient root at each
                # refined state's B.
                if cand:
                    gs = [(x.b_t, f, x.eps * m) for x in cand for f in (x.frequency_hz, f0)
                          for m in SC_SEED_EPS]
                    cand += [x for x in selfconsistent.solve_many(
                                 st_b, [g[0] for g in gs], [(g[1], g[2]) for g in gs],
                                 max_iter=SC_START_ITER, tol=1e-6)
                             if valid(x) and x.eta_el >= SC_MIN_ETA]
            return cand

        cand = refine(cands)

        st_end, _ = selfconsistent.setup(bm, mode, **{**sc_kw, "n_electrons": SC_END_ELECTRONS})

        def spread_low_end(cold, warm):
            """States near the fold often get lost on the way to the entered spread:
            retry them from the shift their lowest surviving neighbour made."""
            by_b = {x.b_t: x for x in cold}
            for _ in range(SC_SPREAD_RETRY if warm else 0):
                x = min(warm, key=lambda y: y.b_t)
                c = by_b[x.b_t]
                lost = [y for y in cold if y.b_t < x.b_t]
                new = [y for y in selfconsistent.solve_many(
                           st, [y.b_t for y in lost],
                           [(y.frequency_hz + x.frequency_hz - c.frequency_hz, y.eps * x.eps / c.eps)
                            for y in lost], max_iter=SC_START_ITER, tol=1e-6)
                       if on_branch(y) and abs(y.eta_el / x.eta_el - 1) < 0.1] if lost else []
                if not new:
                    break
                warm = sorted(new + warm, key=lambda y: y.b_t)
            return warm

        def on_branch(x):
            return valid(x) and x.eta_el >= SC_MIN_ETA

        def lower_end(br):
            """The branch followed to its lower end (a fold) from its second-lowest
            grid state: the efficiency peaks just above the fold."""
            for x0 in br[:2][::-1] + br[2:3]:
                x = selfconsistent.solve_many(st_end, [x0.b_t], [(x0.frequency_hz, x0.eps)],
                                              max_iter=SC_START_ITER, tol=1e-6)[0]
                if on_branch(x) and abs(x.eta_el - x0.eta_el) < 0.05 * x0.eta_el:
                    new, ended = selfconsistent.trace(st_end, x, -1, b_stop=grid[0], accept=on_branch)
                    if not new or new[-1].b_t > br[0].b_t:
                        continue
                    way = [x, *new][::-1]
                    # evenly spaced states between fold and x0, in one batch: they
                    # resolve the efficiency peak, and some survive the spread steps
                    kb = np.array([y.b_t for y in way])
                    bs = kb[0] * (1 + SC_END_STEP * np.arange(1, SC_END_POINTS + 1))
                    bs = bs[bs < kb[-1]]
                    eta = np.interp(bs, kb, [y.eta_el for y in way])
                    gs = np.stack([np.interp(bs, kb, [y.frequency_hz for y in way]),
                                   np.exp(np.interp(bs, kb, np.log([y.eps for y in way])))], -1)
                    fill = selfconsistent.solve_many(st_end, bs, gs, max_iter=SC_START_ITER,
                                                     tol=1e-6) if bs.size else []
                    new += [y for y, e in zip(fill, eta) if on_branch(y) and abs(y.eta_el / e - 1) < 0.02]
                    new = sorted([*new, *(y for y in br if y.b_t >= x0.b_t)], key=lambda y: y.b_t)
                    thin = new[:1]      # the trace crowds at the fold
                    for y in new[1:]:
                        if y.b_t - thin[-1].b_t > 0.4 * SC_END_STEP * kb[0]:
                            thin.append(y)
                    return thin, ended
            return br, True

        def upper_sheet(br):
            """The more efficient of the two sheets that meet at the fold, as a state
            just above it; None if ``br`` is already on it. A start value can land on
            either (MIT 110 GHz at alpha 1.375: 1.53 MW against 1.62 MW)."""
            x0 = next((y for y in br if y.b_t > br[0].b_t + SC_SHEET_STEP * br[0].b_t), None)
            if x0 is None:
                return None
            gs = [(x0.frequency_hz + df * f0 / mode.q_diffractive, x0.eps * m)
                  for df in SC_SHEET_DF for m in SC_SHEET_EPS]
            up = [y for y in selfconsistent.solve_many(st_end, [x0.b_t] * len(gs), gs,
                                                       max_iter=SC_START_ITER, tol=1e-6)
                  if on_branch(y) and 1.01 < y.eta_el / x0.eta_el < 1.25]
            return max(up, key=lambda y: y.eta_el, default=None)

        def follow(x):
            br, eb = selfconsistent.branch(
                st_b, x, step, grid[0], grid[-1], every=SC_EVERY,
                stop=lambda y: y.eta_el < SC_MIN_ETA, max_iter=8, tol=1e-6)
            br = [y for y in br if valid(y)]
            # The branch ends at its first state above the seed below the
            # efficiency cut (continuation stops there; a batched fill point can
            # land beyond it).
            k = next((i for i, y in enumerate(br) if y.b_t > x.b_t and y.eta_el < SC_MIN_ETA), None)
            br = br if k is None else br[:k + 1]
            return br, eb

        def rescue(x, br, eb):
            """A seed that is a dead end for continuation in B: trace two grid steps up
            along the branch and follow from there (MIT 110 GHz at alpha 1.60)."""
            up, _ = selfconsistent.trace(st_end, x, +1, b_stop=x.b_t + 2 * step, accept=on_branch)
            if not up:
                return br, eb
            more, _ = follow(up[-1])
            more = [y for y in more if y.b_t > up[-1].b_t]
            return [x, *up, *more], True

        # Seeds in order of efficiency, one per (B, MHz). A seed whose branch is a
        # dead end (an isolated side root: fewer than SC_MIN_BRANCH states, and
        # traced along itself it covers less than a grid step) gives way to the
        # next. A real branch can be that short on the grid: MIT 110 GHz at 70 A
        # has its efficient one between two folds, 4.37 and 4.403 T. (MIT V-2005 cavity at 96 kV, alpha 1.4: a root 100 MHz
        # below the cold mode at 4.431 T, 1.34 MW, hid the main branch found at
        # 4.459 T.) If every seed is a dead end, the first one is kept.
        def main_branch(cand):
            """(seed, branch, whether it ends below) from the start states: see above."""
            order, seen = [], set()
            for x in sorted(cand, key=lambda x: -x.eta_el):
                key = (round(x.b_t, 6), round(x.frequency_hz / 1e6))
                if key not in seen:
                    seen.add(key)
                    order.append(x)
            seed, branch, ends_below = None, [], False
            for x in order[:SC_SEED_TRIES]:
                br, eb = follow(x)
                if len(br) < SC_MIN_BRANCH:
                    br, eb = rescue(x, br, eb)
                long = len(br) >= SC_MIN_BRANCH and br[-1].b_t - br[0].b_t > step
                if seed is None or long:
                    seed, branch, ends_below = x, br, eb
                if long:
                    break
            if branch and ends_below:
                branch, ends_below = lower_end(branch)
                other = upper_sheet(branch)
                if other is not None:
                    br, eb = follow(other)
                    if len(br) < SC_MIN_BRANCH:
                        br, eb = rescue(other, br, eb)
                    br, eb = lower_end(br) if eb else (br, eb)
                    if max(y.eta_el for y in br) > max(y.eta_el for y in branch):
                        seed, branch, ends_below = other, br, eb
            return seed, branch, ends_below

        bw = f0 / mode.q_diffractive

        def mended(br, known):
            """The branch through the start states that show it left its sheet, without holes."""
            br = selfconsistent.back_to_sheet(br, known, bw)
            return selfconsistent.mend(st_b, br, step, grid[-1], bw, SC_MIN_ETA,
                                       accept=valid) if br else br

        def best(br):
            return max((y.eta_el for y in br), default=0.0)

        seed, branch, ends_below = main_branch(cand)
        here = None
        # The start batch can miss the main branch altogether, or reach only a side
        # sheet, and which of the two hangs on the last digits of the entered field
        # (MIT V-2005 at 90 kV, 56 A, alpha 1.54: 0.30 or 0.55 at best). MUGS-2's best
        # efficiency tells: far below it, search once more with a wide batch.
        # A branch of fewer than SC_MIN_BRANCH states is a dead end: an isolated root,
        # not the branch, however efficient (minimum-Q cavity at 5.375 T: on some
        # platforms the one start state is a 46.5 percent root that leads nowhere, the
        # branch through 60 percent lies beside it; research/NOTES_MUGS4.md).
        def dead(br):
            return len(br) < SC_MIN_BRANCH

        widened = dead_end_batch = False
        if best(branch) < SC_WIDE_BELOW * s["best_eta_el"] or dead(branch):
            lo, hi = (min(max(k_best + k, 0), grid.size - 1) for k in SC_WIDE_STEPS)
            wide = [(b, f0 + df * bw, F * st.eps_per_F)
                    for b in np.arange(grid[lo], grid[hi] + step / 4, step / 2)
                    for df in SC_WIDE_DF for F in SC_WIDE_F]
            got = selfconsistent.solve_many(st_start, [x[0] for x in wide], [x[1:] for x in wide],
                                            max_iter=SC_WIDE_ITER, tol=1e-6)
            # every seed gets its own branch: the first long one can be the side sheet, and
            # the main one can look short until it is mended
            wide_seeds = sorted(refine(got, SC_WIDE_ITER, per_field=True), key=lambda x: -x.eta_el)
            centre = seed if seed is not None else next(iter(wide_seeds), None)
            if dead(branch) and centre is not None:
                # No branch yet, only a dead end: the branch can lie beside it at a
                # frequency the wide batch does not reach, and as a root that 32 electrons
                # do not resolve (minimum-Q cavity at 5.386 T: 52 percent 0.9 bandwidths
                # below the cold mode, with 128 electrons only). Start values around it,
                # solved with the full electron count.
                near = [(b, f0 + df * bw, F * st.eps_per_F)
                        for b in centre.b_t + step * np.array([0.0, 1.0])
                        for df in SC_DEAD_DF for F in SC_DEAD_F]
                got = selfconsistent.solve_many(st_b, [x[0] for x in near], [x[1:] for x in near],
                                                max_iter=SC_WIDE_ITER, tol=1e-6)
                wide_seeds = sorted(wide_seeds + refine(got, SC_WIDE_ITER, per_field=True),
                                    key=lambda x: -x.eta_el)
                dead_end_batch = True
            for x in wide_seeds[:SC_WIDE_SEEDS]:
                if x.eta_el <= best(branch) and not dead(branch):
                    break
                sd, br, eb = main_branch([x])
                br = mended(br, wide_seeds)
                if not dead(br) and (best(br) > best(branch) or dead(branch)):
                    seed, branch, ends_below, widened = sd, br, eb, True
        if not widened:
            branch = mended(branch, cand)
        if p.velocity_spread > 0:
            seed = next(iter(to_spread([seed])), None) if seed is not None else None
            seed = seed if seed is not None and valid(seed) else None
            branch = spread_low_end(branch, [x for x in to_spread(branch) if on_branch(x)])
            at_here = [x for x in to_spread(at_here) if valid(x)]
        kb = np.array([x.b_t for x in branch])
        covered = len(branch) >= 2 and kb[0] <= p.b_cavity_t <= kb[-1]
        def on_sheet(y):
            return not covered or selfconsistent.off_sheet(y, branch, bw) <= 1

        # the seed's own state, unless the branch has left its sheet (``mended``)
        if seed is not None and seed.b_t == p.b_cavity_t and on_sheet(seed):
            here = seed
        elif covered:
            f = np.interp(p.b_cavity_t, kb, [x.frequency_hz for x in branch])
            le = np.interp(p.b_cavity_t, kb, np.log([x.eps for x in branch]))
            x = selfconsistent.solve_many(st, [p.b_cavity_t], [(f, np.exp(le))])[0]
            here = x if valid(x) and on_sheet(x) else None
            # stalled next to the root, or jumped to another solution there: more start
            # values, then more electrons, then a field 0.002 percent off
            near = dict(known=branch, bandwidth_hz=bw, accept=valid)
            b, wide = p.b_cavity_t, dict(near, wide=True, tol=1e-6)
            tries = [(st, b, near), (st, b, wide)]
            tries += [(st_end, b, wide)] if p.velocity_spread == 0 else []
            tries += [(st, b * (1 + d), wide) for d in (2e-5, -2e-5)]
            for setup, b_try, kw in tries:
                if here is not None:
                    break
                here = selfconsistent.solve_near(setup, b_try, **kw)
        if here is None:
            here = max((x for x in at_here if x.eta_el >= SC_MIN_ETA and on_sheet(x)),
                       key=lambda x: x.eta_el, default=None)
        if here is not None and here.residual > 1e-10:      # polish a start-batch state
            x = selfconsistent.solve_many(st, [here.b_t], [(here.frequency_hz, here.eps)])[0]
            here = x if valid(x) and on_sheet(x) else here
        state["sc_here"] = here
        state["sc_best"] = max(branch, key=lambda x: x.eta_el, default=None)
        s["sc_converged"] = float(here is not None)
        if here is not None:
            s["sc_frequency_hz"] = here.frequency_hz
            s["sc_eta_perp"] = here.eta_perp
            s["sc_eta_el"] = here.eta_el
            s["sc_power_rf_w"] = here.power_rf_w
            s["sc_power_diffracted_w"] = here.power_diffracted_w
            s["sc_power_ohmic_w"] = here.power_ohmic_w
            s["sc_q_diffractive"] = here.q_diffractive
            s["sc_q_total"] = here.q_total
            s["sc_field_peak"] = here.field_peak
            s["sc_energy_error"] = here.energy_error
            prof = np.abs(here.field_profile)
            a["sc_field_z"], a["sc_field_abs"] = _thin(here.z, prof / prof.max())
        else:
            s["sc_eta_el"] = 0.0
            s["sc_power_rf_w"] = 0.0
            if unbalanced:
                s["sc_unbalanced_error"] = min(unbalanced)
        # Start current with the beam shaping the field (research/NOTES_MUGS3.md)
        st_ist, _ = selfconsistent.setup(bm, mode, **{**sc_kw, "n_electrons": SC_IST_ELECTRONS},
                                         **spread)
        b_ist = state["b_grid"]
        ist, ist_f, ist_x, ist_fx = selfconsistent.start_current_curve(
            st_ist, b_ist, a["int_ist_co"], f0 / mode.q_diffractive, every=SC_IST_EVERY,
            i_max=30 * p.current_a, window=SC_WINDOW, b_extra=[p.b_cavity_t])
        if np.isfinite(ist).any():
            a["sc_ist"] = ist
            j = int(np.nanargmin(ist))
            s["sc_min_start_current_a"] = float(ist[j])
            s["sc_min_start_current_b_t"] = float(b_ist[j])
        if np.isfinite(ist_x[0]):
            s["sc_start_current_a"] = float(ist_x[0])
            s["sc_start_frequency_hz"] = float(ist_fx[0])
            s["sc_self_excited"] = float(ist_x[0] < p.current_a)
        if not branch:
            return
        a["sc_b"] = np.array([x.b_t for x in branch])
        a["sc_eta_el"] = np.array([x.eta_el for x in branch])
        a["sc_power_w"] = np.array([x.power_rf_w for x in branch])
        a["sc_q_diffractive"] = np.array([x.q_diffractive for x in branch])
        a["sc_frequency_hz"] = np.array([x.frequency_hz for x in branch])
        k = int(np.argmax(a["sc_eta_el"]))
        s["sc_best_eta_el"] = float(a["sc_eta_el"][k])
        s["sc_best_eta_el_b_t"] = float(a["sc_b"][k])
        s["sc_best_power_w"] = float(a["sc_power_w"][k])
        s["sc_branch_b_min"] = float(a["sc_b"][0])
        s["sc_branch_ends_below"] = float(ends_below)
        if dead_end_batch:      # the branch needed the dead-end batch (SC_DEAD_DF)
            s["sc_dead_end_batch"] = float(widened)

    def book(x):
        """Converter, window and collector after the steady state x."""
        qo = converter.convert(x.power_diffracted_w, p.converter_loss, p.converter_stray,
                               p.gaussian_content)
        w = window.slab(x.frequency_hz, p.window_thickness_m, p.window_eps_r, p.window_tan_delta)
        bm = state["beam"]                          # cavity kinetic energy e(V − V_sc)
        loss_ev = bm.electronic_efficiency(x.eta_perp_electrons) * bm.voltage_v
        col = collector.collect(p.voltage_v, p.current_a, loss_ev, p.collector_depression_v)
        return x, qo, float(w.reflected), float(w.transmitted), float(w.absorbed), col

    def run_output():
        here = state.get("sc_here")
        p_beam = p.voltage_v * p.current_a
        s["out_power_beam_w"] = p_beam
        wres = window.nearest_resonance(here.frequency_hz if here else s["cavity_frequency_hz"],
                                        p.window_thickness_m, p.window_eps_r)
        s["out_window_order"], s["out_window_resonance_hz"] = float(wres[0]), float(wres[1])
        f = np.linspace(wres[1] - 3e9, wres[1] + 3e9, 241)
        sl = window.slab(f, p.window_thickness_m, p.window_eps_r, p.window_tan_delta)
        a["win_f"], a["win_r"], a["win_a"] = f, sl.reflected, sl.absorbed
        best = state.get("sc_best")
        if best is not None:     # at the branch maximum: the field an operator would tune to
            _, qo, R, T, A, col = book(best)
            p_out = T * qo.to_window_w
            s["out_best_b_t"] = best.b_t
            s["out_best_power_w"] = p_out
            s["out_best_eta_out"] = p_out / p_beam
            s["out_best_eta_total"] = p_out / (p_beam - col.power_recovered_w)
            s["out_best_max_depression_v"] = col.max_depression_v
        if here is None:              # no self-consistent state: nothing leaves the tube
            s["out_power_w"] = 0.0
            return
        _, qo, R, T, A, col = book(here)
        p_out = T * qo.to_window_w
        terms = {
            "out_power_w": p_out,
            "out_cavity_ohmic_w": here.power_ohmic_w,
            "out_qo_stray_w": qo.stray_w,
            "out_qo_ohmic_w": qo.ohmic_w,
            "out_window_absorbed_w": A * qo.to_window_w,
            "out_window_reflected_w": R * qo.to_window_w,
            "out_collector_heat_w": col.power_heat_w,
            "out_collector_reflected_w": col.power_reflected_w,
            "out_collector_recovered_w": col.power_recovered_w,
        }
        s.update(terms)
        s["out_balance_error"] = abs(sum(terms.values()) - p_beam) / p_beam
        # Kinetic-only booking at the cavity misses the beam's space-charge
        # potential energy, V_sc I (MODEL.md §0.7): reported, not a loss.
        s["out_cavity_potential_w"] = dep_cavity * p.current_a
        s["out_power_rf_w"] = here.power_rf_w
        s["out_qo_in_w"] = here.power_diffracted_w
        s["out_gaussian_w"] = p.gaussian_content * p_out
        s["out_window_reflectance"], s["out_window_absorptance"] = R, A
        s["out_eta_out"] = p_out / p_beam
        s["out_eta_total"] = p_out / (p_beam - col.power_recovered_w)
        s["out_reflected_fraction"] = col.reflected_fraction
        s["out_max_depression_v"] = col.max_depression_v
        s["out_spent_min_ev"], s["out_spent_max_ev"] = col.spent_min_ev, col.spent_max_ev
        a["out_spent_ev"] = np.sort(col.spent_energy_ev)

    needs = {"beam": "magnet", "orbit": "beam", "interaction": "cavity",
             "competitors": "interaction", "selfconsistent": "interaction",
             "output": "selfconsistent"}
    runners = dict(magnet=run_magnet, beam=run_beam, orbit=run_orbit, modes=run_modes,
                   cavity=run_cavity, interaction=run_interaction, competitors=run_competitors,
                   selfconsistent=run_selfconsistent, output=run_output)
    for name in STAGES:
        if name not in stages:
            continue
        dep = needs.get(name)
        if dep and (dep not in res.timings or dep in res.errors):
            res.errors[name] = f"skipped: needs stage '{dep}'"
            continue
        timed(name, runners[name])
    res.context.update(mode=state.get("mode"), beam=interaction_beam(),
                       conductivity=conductivity, profile=state.get("profile"))
    return res


# ---- Comparison with the published W7-X values (R13: say what each row checks) ----

INDEPENDENT = "independent check"
SELF_CONSISTENCY = "self-consistency"
MODELLED = "depends on modelled geometry"


def w7x_comparison(res: ChainResult) -> list:
    """Rows (quantity, MUGS value, published value, kind, note) for the W7-X benchmark.

    The published values describe the W7-X tube: show the rows for runs of that
    tube only. The other tubes have their own published values in the catalogue.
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
        f"{res.params.alpha:g} (input)", SELF_CONSISTENCY, "orbit agrees with adiabatic theory")
    row("orbit_gc_radius_m", "Guiding-centre radius at the cavity (tracked)",
        lambda v: f"{v * 1e3:.2f} mm", f"{res.params.beam_radius_m * 1e3:g} mm (input)",
        SELF_CONSISTENCY, "magnet geometry is invented, tuned to the two fields")
    row("cavity_frequency_hz", "Cold-cavity frequency", lambda v: f"{v / 1e9:.3f} GHz",
        f"{W['frequency_short_pulse_hz'] / 1e9:.1f} GHz (short pulse)", MODELLED,
        "uptaper shape and corner rounding are not fully published")
    row("cavity_q_diffractive", "Diffractive Q (cold)", lambda v: f"{v:.0f}",
        f"{W['q_cold']} (cold-cavity calculation)", MODELLED,
        "Q depends strongly on how the corner rounding is drawn")
    rp = res.params
    row("best_eta_el", f"Best electronic efficiency over B (fixed cold field, {rp.current_a:g} A)",
        lambda v: f"{v:.2f} at {s['best_eta_el_b_t']:.3f} T",
        f"{W['efficiency_electronic_design']} (design)", MODELLED,
        "fixed cold-cavity field (MUGS-2); the self-consistent rows below let the beam shape it")
    ist = s.get("start_current_a")
    row("start_current_a", f"TE{rp.mode_m},{rp.mode_p} start current at {rp.b_cavity_t:g} T",
        lambda v: f"{v:.0f} A", f"beam {rp.current_a:g} A", MODELLED,
        "below the beam current: the mode starts by itself (soft excitation)"
        if ist is not None and ist < rp.current_a else
        "above the beam current means hard excitation: the mode needs a start-up path")
    if "sc_start_current_a" in s:
        row("sc_start_current_a",
            f"TE{rp.mode_m},{rp.mode_p} start current at {rp.b_cavity_t:g} T, self-consistent",
            lambda v: f"{v:.0f} A", f"beam {rp.current_a:g} A", MODELLED,
            "the beam shapes the field even at threshold: "
            f"{s['sc_start_current_a'] / s['start_current_a']:.2f}× the fixed-field value"
            if ist is not None and np.isfinite(ist) else
            "in the fixed cold field the mode does not start here")
    if s.get("sc_converged") == 1:
        row("sc_q_diffractive", f"Diffractive Q, self-consistent at {rp.b_cavity_t:g} T",
            lambda v: f"{v:.0f}", f"{W['q_self_consistent']} (with beam)", MODELLED,
            "the beam raises Q above the cold value, as published")
        row("sc_frequency_hz", f"Frequency, self-consistent at {rp.b_cavity_t:g} T",
            lambda v: f"{v / 1e9:.3f} GHz",
            f"{W['frequency_short_pulse_hz'] / 1e9:.1f} GHz (short pulse)", MODELLED)
        row("sc_eta_el", f"Electronic efficiency, self-consistent at {rp.b_cavity_t:g} T, "
            f"{rp.current_a:g} A", lambda v: f"{v:.3f}",
            f"{W['efficiency_electronic_design']} (design)", MODELLED)
        row("sc_power_rf_w", "RF power generated in the cavity, self-consistent",
            lambda v: f"{v / 1e6:.2f} MW",
            f"output {W['output_power_w'] / 1e6:.0f} MW after converter and window", MODELLED,
            "converter, stray and window losses are booked in the output rows below")
    if "out_window_resonance_hz" in s:
        row("out_window_resonance_hz",
            f"Window: transparent resonance of the {rp.window_thickness_m * 1e3:.2f} mm disc "
            f"(ε_r = {rp.window_eps_r:g})",
            lambda v: f"N = {s['out_window_order']:.0f} at {v / 1e9:.2f} GHz",
            "four half wavelengths at 140 GHz", INDEPENDENT,
            "ε_r is the textbook value for CVD diamond, not a TH1507 measurement")
    if s.get("out_power_w", 0) > 0:
        row("out_power_w", f"Output power after the window at {rp.b_cavity_t:g} T",
            lambda v: f"{v / 1e6:.2f} MW",
            f"{W['output_power_w'] / 1e6:.0f} MW (nominal CW)", MODELLED,
            f"converter loss {rp.converter_loss:.1%} (TH1507 prototype's measured power budget)")
        row("out_eta_out", "Output efficiency without depression (P_out / V I)",
            lambda v: f"{v:.1%}", f"about {W['efficiency_output_no_depression']:.0%}", MODELLED)
        row("out_eta_total",
            f"Total efficiency with {rp.collector_depression_v / 1e3:g} kV depression",
            lambda v: f"{v:.1%}", "45-50 %", MODELLED,
            "P_out / (V I − V_dep I_collected)")
    if "out_best_power_w" in s:
        at = f"at the branch maximum ({s['out_best_b_t']:.3f} T)"
        row("out_best_power_w", f"Output power {at}", lambda v: f"{v / 1e6:.2f} MW",
            f"{W['output_power_w'] / 1e6:.0f} MW (nominal CW)", MODELLED,
            "the field an operator tunes to; measured points: python -m mugs validate")
        row("out_best_eta_out", f"Output efficiency without depression {at}",
            lambda v: f"{v:.1%}", f"about {W['efficiency_output_no_depression']:.0%}", MODELLED)
        row("out_best_eta_total", f"Total efficiency with depression {at}",
            lambda v: f"{v:.1%}", "45-50 %", MODELLED)
    if s.get("out_power_w", 0) > 0:
        row("out_max_depression_v", "Highest depression with no reflected electron",
            lambda v: f"{v / 1e3:.1f} kV", f"{W['depression_max_no_power_loss_v'] / 1e3:.0f} kV "
            "without power loss", MODELLED,
            "upper bound: all kinetic energy counted, no velocity spreads")
    return rows
