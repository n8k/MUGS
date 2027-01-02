"""Chain presets from the gyrotron catalogue, ``data/gyrotrons.toml`` (R20).

``preset(id)`` turns one catalogue entry into ``GyrotronParams`` and says, for
every chain input, where its value comes from:

* **published**: a catalogue field, with its citation key(s);
* **derived**: a stated formula applied to published fields (space-charge
  depression, cathode-side field from the compression, window thickness, ...);
* **assumed**: no source; a stated default (cathode-to-cavity distance, the
  converter's loss and stray fractions, the pitch-factor convention, ...).

The TOML holds only published numbers: every default and every formula lives
here, so the file never shows an invented number as published. An entry is
offered (``complete_presets``) only if everything at the cavity is published:
voltage, current, pitch factor, beam radius, cavity field, mode and the full
cavity profile (and, for a coaxial cavity, the insert). Anything else raises
``Incomplete`` with the missing fields.

Pitch-factor convention (R20, PROJECT.md 2026-12-24): a value quoted before
the space-charge depression is converted to the cavity value; one whose
convention is not stated is taken as the cavity value and marked assumed, and
``Preset.alternatives["alpha_before_depression"]`` holds the inputs for the
other reading, so a run page can show both powers.

Cavity field: a preset opens at the published field, unless MUGS has no steady
state there (``OPEN_FIELD_T``): then it opens on MUGS's own branch, marked assumed.
A cavity dimension no source gives comes from ``FILLED_IN``, marked derived or assumed.

Converter: a tube with axial output has no internal converter, so no converter
loss; the others take the TH1507 prototype's.

Comparison: ``[<tube>.compare]`` says of each published result whether it was
measured, calculated or only a target, and at which field MUGS is set against it
(``references``).

Collector: an unpublished depression is not invented. The run uses none, and
the chain's ``out_max_depression_v`` reports the highest depression with no
reflected electron.
"""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, field, replace
from functools import lru_cache
from math import pi
from pathlib import Path

from . import beam, converter, window
from . import reference as _reference

# The repository's file when running from a checkout; the copy the package build puts
# next to this module otherwise (flake.nix copies data/gyrotrons.toml into src/mugs/).
_REPO = Path(__file__).resolve().parents[2] / "data" / "gyrotrons.toml"
PATH = _REPO if _REPO.exists() else Path(__file__).resolve().parent / "gyrotrons.toml"

PUBLISHED, DERIVED, ASSUMED = "published", "derived", "assumed"

# Defaults (each one is reported as assumed or as a derivation's input)
CATHODE_CAVITY_DISTANCE_M = 0.350   # W7-X's [@dammertz_w7x_kit]
COMPRESSION = 24.0                  # B_cavity / B_gun when unpublished (R20)
WINDOW_REFERENCE_M = 1.80e-3        # disc thickness the resonant one is chosen near (W7-X's)

# Field a preset opens at [T] where MUGS-3 has no steady state at the published one:
# just above MUGS's branch maximum for both pitch-factor readings. MUGS's numbers,
# not the tubes', so they are here and not in the TOML.
OPEN_FIELD_T = {"mit-110-te22-6": 4.41, "mit-110-te22-6-v2005": 4.41, "fzk-coax-170": 6.70}

# Cavity dimensions a preset needs that its sources do not give, by spec field: (value, kind,
# why). Here and not in the TOML, which holds published numbers only.
_KREISCHER = "research/NOTES_KREISCHER_1984.md"
FILLED_IN = {
    "mit-140-te2-3": {
        "cavity_radius_m": (3.4856e-3, "derived",
                            "set so that MUGS has the measured frequency, 136.715 GHz at the low-field "
                            f"end; the first cavity's published radius is 3.48 mm ({_KREISCHER})"),
        "cavity_downtaper_length_m": (20e-3, "assumed",
                                      "not published; 10 to 30 mm give the same field and Q "
                                      f"({_KREISCHER})"),
        "cavity_uptaper_length_m": (10e-3, "assumed",
                                    "not published; 6 to 25 mm change the best power by 0.3 percent "
                                    f"({_KREISCHER})"),
    },
    "fzk-140-te22-6": {
        "cavity_downtaper_length_m": (22e-3, "assumed",
                                      "not published for the built cavity: the design paper's Fig. 3; "
                                      "14 to 22 mm give the same Q (research/NOTES_GANTENBEIN_1995.md)"),
        "cavity_uptaper_length_m": (12e-3, "assumed",
                                    "not published for the built cavity: the design paper's Fig. 3; 12 to "
                                    "20 mm change Q by 1.5 percent (research/NOTES_GANTENBEIN_1995.md)"),
        "cavity_rounding_in_m": (4e-3, "assumed",
                                 "not published for the built cavity: the design paper's 4 mm, which gives "
                                 "Q 1042 against 1000 published; sharp corners give 1279 "
                                 "(research/NOTES_GANTENBEIN_1995.md)"),
        "cavity_rounding_out_m": (4e-3, "assumed", "as the input corner"),
    },
    "kit-dband-140-te22-8": {
        "cavity_downtaper_deg": (2.77, "assumed",
                                 "not published for the 17.5 mm cavity: the original's 2.52 degrees "
                                 "(Fig. 3, traced) with the same end radius and 1.5 mm less length "
                                 "(research/NOTES_SAMARTSEV_2015.md)"),
        "cavity_downtaper_length_m": (16.55e-3, "assumed",
                                      "the original's 18.05 mm (Fig. 3, traced) less half of the 3 mm "
                                      "added to the midsection"),
        "cavity_uptaper_deg": (3.11, "assumed",
                               "not published for the 17.5 mm cavity: the original's 2.96 degrees "
                               "(Fig. 3, traced), steepened for 1.5 mm less length "
                               "(research/NOTES_SAMARTSEV_2015.md)"),
        "cavity_uptaper_length_m": (16e-3, "assumed",
                                    "the straight part of the output taper in Fig. 3; the arc to 19.2 mm "
                                    "radius after it is left out"),
        "cavity_rounding_in_m": (4e-3, "assumed",
                                 "the tube's 2002 design (borie2002possibilities, Sec. III) and the "
                                 "original cavity's drawing; kept for the 17.5 mm one"),
        "cavity_rounding_out_m": (6e-3, "assumed", "as the input corner"),
    },
}

# Published results against MUGS (``[<tube>.compare]``)
MEASURED, CALCULATED, TARGET = "measured", "calculated", "target"
COLD, POINT, BEST = "cold", "point", "best"

# What each input changes, for the run page ("everything" = cavity onwards)
_MAGNET = "magnet, beam and orbit plots only"
AFFECTS = {
    "b_gun_t": _MAGNET,
    "cathode_cavity_distance_m": _MAGNET,
    "converter_loss": "output power and total efficiency",
    "converter_stray": "output power and total efficiency",
    "gaussian_content": "Gaussian power",
    "window_thickness_m": "output power (window reflection and absorption)",
    "window_eps_r": "output power (window reflection and absorption)",
    "window_tan_delta": "output power (window absorption)",
    "collector_depression_v": "total efficiency",
    "velocity_spread": "self-consistent results (MUGS-3)",
    "spread_distribution": "self-consistent results (MUGS-3)",
    "electron_model": "self-consistent results (MUGS-3)",
    "neutralisation": "everything from the cavity on (cavity energy and pitch factor)",
    "wall_loss_factor": "ohmic Q, wall loss and output power",
    "depression_v": "everything from the cavity on (beam energy in the cavity)",
}
EVERYTHING = "everything from the cavity on"


class Incomplete(ValueError):
    """The entry lacks published inputs at the cavity (``missing`` lists them)."""

    def __init__(self, tube_id, missing):
        self.tube_id, self.missing = tube_id, list(missing)
        super().__init__(f"{tube_id}: not a preset, missing {', '.join(self.missing)}")


@dataclass(frozen=True)
class Input:
    name: str        # GyrotronParams field
    value: object
    kind: str        # published, derived or assumed
    source: str      # citation key(s), the formula, or why it is assumed
    affects: str


@dataclass(frozen=True)
class Preset:
    id: str
    label: str
    basis: str                       # measured, design or mixed (the catalogue's)
    params: object                   # GyrotronParams
    inputs: dict = field(default_factory=dict)        # name -> Input
    alternatives: dict = field(default_factory=dict)  # reading -> GyrotronParams

    def published(self) -> list:
        return [i for i in self.inputs.values() if i.kind == PUBLISHED]

    def assumed(self) -> list:
        return [i for i in self.inputs.values() if i.kind == ASSUMED]

    def derived(self) -> list:
        return [i for i in self.inputs.values() if i.kind == DERIVED]


@dataclass(frozen=True)
class Reference:
    """What a published result is, and where MUGS is compared with it."""

    key: str                  # the spec field
    kind: str                 # MEASURED, CALCULATED (a code) or TARGET (a nominal value)
    at: str | None = None     # COLD cavity, POINT (the published field) or BEST (branch
                              # maximum: the field an operator tunes to); None for a target
    lower_bound: bool = False # published as "above" this value
    cavity: bool = False      # an output power taken at the cavity exit, before any converter
    b_t: float | None = None  # POINT: its own field [T] where it is not the tube's (a
                              # measurement whose field is published)


def references(tube_id) -> dict:
    """The ``Reference`` of each published result listed in ``[<tube>.compare]``."""
    return {k: Reference(k, r["kind"], r.get("at"), r.get("bound") == "lower",
                         r.get("place") == "cavity", r.get("b_t"))
            for k, r in entries()[tube_id].get("compare", {}).items()}


@lru_cache(maxsize=1)
def entries() -> dict:
    """Every catalogue entry by id (the ``[fields]`` table removed)."""
    data = tomllib.loads(PATH.read_text(encoding="utf-8"))
    data.pop("fields")
    return data


@lru_cache(maxsize=1)
def field_descriptions() -> dict:
    return tomllib.loads(PATH.read_text(encoding="utf-8"))["fields"]


def profile_table(name):
    """A digitised (z, R) table of ``reference.py`` in cm, and its straight-section radius [m].

    The straight section is taken as the most frequent radius in the table.
    """
    pts = getattr(_reference, name)
    radii = [r for _, r in pts]
    flat = max(set(radii), key=radii.count)
    return pts, flat / 100


def preset(tube_id) -> Preset:
    """The chain inputs of one catalogue entry, each with its kind and source."""
    from .chain import GyrotronParams

    try:
        entry = entries()[tube_id]
    except KeyError:
        raise KeyError(f"no catalogue entry {tube_id!r}") from None
    spec, cites = entry.get("specs", {}), entry.get("cite", {})
    filled = FILLED_IN.get(tube_id, {})
    spec = {**spec, **{k: value for k, (value, _, _) in filled.items()}}
    inputs, v = {}, {}

    def cite(*keys):
        got = [cites.get(k, cites.get("*", "")) for k in keys]
        return "; ".join(dict.fromkeys(k for g in got for k in g.split("; ") if k))

    def put(name, value, kind, source, affects=None):
        v[name] = value
        inputs[name] = Input(name, value, kind, source, affects or AFFECTS.get(name, EVERYTHING))

    def pub(name, key):
        if key in filled:
            put(name, *filled[key])
        else:
            put(name, spec[key], PUBLISHED, cite(key))

    # --- completeness at the cavity ---------------------------------------------
    missing = [k for k in ("current_a", "alpha", "beam_radius_m", "b_cavity_t", "mode_m",
                           "mode_p", "cavity_radius_m") if k not in spec]
    if not {"accelerating_voltage_v", "cathode_voltage_v", "beam_energy_ev"} & spec.keys():
        missing.append("accelerating_voltage_v (or cathode_voltage_v, beam_energy_ev)")
    table = spec.get("cavity_profile_table")
    if table is None:
        missing += [k for k in ("cavity_length_m", "cavity_downtaper_deg",
                                "cavity_downtaper_length_m", "cavity_uptaper_deg",
                                "cavity_uptaper_length_m") if k not in spec]
    coaxial = spec.get("cavity_type") == "coaxial"
    if coaxial:
        missing += [k for k in ("cavity_inner_radius_m", "insert_taper_deg",
                                "insert_groove_depth_m") if k not in spec]
        if "insert_groove_fraction" not in spec and not (
                {"insert_corrugations", "insert_groove_width_m"} <= spec.keys()):
            missing.append("insert_groove_fraction (or insert_corrugations and width)")
    if spec.get("harmonic", 1) != 1:
        missing.append("harmonic 1 (MUGS models the fundamental only)")
    if spec.get("rotation", "co") != "co":
        missing.append("co-rotating mode (MUGS models co-rotation only)")
    if missing:
        raise Incomplete(tube_id, missing)

    # --- mode, cavity --------------------------------------------------------
    pub("mode_m", "mode_m")
    pub("mode_p", "mode_p")
    pub("cavity_radius_m", "cavity_radius_m")
    if table is not None:
        pts, r_read = profile_table(table)
        scale = spec["cavity_radius_m"] / r_read
        prof = tuple((z / 100, r / 100 * scale) for z, r in pts)
        put("cavity_profile_m", prof, PUBLISHED,
            f"{cite('cavity_profile_table')} (digitised, reference.{table}, radius scaled "
            f"by {scale:.6f} to the published straight section)")
    else:
        for name, key in (("cavity_length_m", "cavity_length_m"),
                          ("downtaper_deg", "cavity_downtaper_deg"),
                          ("downtaper_length_m", "cavity_downtaper_length_m"),
                          ("uptaper_deg", "cavity_uptaper_deg"),
                          ("uptaper_length_m", "cavity_uptaper_length_m")):
            pub(name, key)
        if spec.get("cavity_uptaper_nonlinear"):
            inputs["uptaper_deg"] = replace(
                inputs["uptaper_deg"], source=inputs["uptaper_deg"].source
                + " (initial angle of a non-linear uptaper, modelled as linear)")
        for name, key in (("rounding_in_m", "cavity_rounding_in_m"),
                          ("rounding_out_m", "cavity_rounding_out_m")):
            if key in spec:
                pub(name, key)
            else:
                put(name, 0.0, ASSUMED, "not published: a sharp corner")
    if coaxial:
        pub("insert_radius_m", "cavity_inner_radius_m")
        pub("insert_taper_deg", "insert_taper_deg")
        pub("insert_corrugation_depth_m", "insert_groove_depth_m")
        for name, key in (("insert_ref_z_m", "insert_radius_ref_z_m"),
                          ("insert_taper_start_m", "insert_taper_start_m"),
                          ("insert_rounding_m", "insert_rounding_m")):
            if key in spec:
                pub(name, key)
            else:
                put(name, 0.0, ASSUMED, "not published: 0 (from the cavity input, no rounding)")
        if "insert_groove_fraction" in spec:
            pub("insert_groove_fraction", "insert_groove_fraction")
        else:
            n, w = spec["insert_corrugations"], spec["insert_groove_width_m"]
            put("insert_groove_fraction", n * w / (2 * pi * spec["cavity_inner_radius_m"]),
                DERIVED, f"N w / (2 pi R_i) = {n} x {w * 1e3:g} mm / (2 pi x "
                f"{spec['cavity_inner_radius_m'] * 1e3:g} mm) ({cite('insert_corrugations')})")

    # --- beam ----------------------------------------------------------------
    pub("current_a", "current_a")
    pub("beam_radius_m", "beam_radius_m")
    if tube_id in OPEN_FIELD_T:
        put("b_cavity_t", OPEN_FIELD_T[tube_id], ASSUMED,
            f"MUGS has no steady state at the published {spec['b_cavity_t']:g} T "
            f"({cite('b_cavity_t')}), so the preset opens on MUGS's own branch")
    else:
        pub("b_cavity_t", "b_cavity_t")
    inner = v.get("insert_radius_m")   # the published insert radius, as it stands
    form = "coaxial form, Rzesnicki Sec. 3.2.2" if inner else "beam.space_charge_depression"

    def depression(volts, alpha):
        return beam.space_charge_depression(volts, spec["current_a"], alpha, spec["beam_radius_m"],
                                            spec["cavity_radius_m"], inner_radius_m=inner)

    convention = spec.get("alpha_convention", "unknown")
    alpha_pub = spec["alpha"]
    if "accelerating_voltage_v" in spec:
        pub("voltage_v", "accelerating_voltage_v")
    elif "cathode_voltage_v" in spec:
        body = spec.get("body_voltage_v", 0.0)
        if body:
            put("voltage_v", spec["cathode_voltage_v"] + body, DERIVED,
                f"cathode voltage + body voltage ({cite('cathode_voltage_v', 'body_voltage_v')})")
        else:
            put("voltage_v", spec["cathode_voltage_v"], PUBLISHED,
                f"{cite('cathode_voltage_v')} (cathode voltage; body at ground)")

    def cavity_alpha(volts, dep):
        if convention == "undepressed":
            return beam.alpha_after_depression(alpha_pub, volts, dep)
        return alpha_pub

    if "voltage_depression_v" in spec:
        pub("depression_v", "voltage_depression_v")
        if "voltage_v" not in v:
            put("voltage_v", spec["beam_energy_ev"] + spec["voltage_depression_v"], DERIVED,
                f"beam energy + depression ({cite('beam_energy_ev', 'voltage_depression_v')})")
    elif "beam_energy_ev" in spec and "voltage_v" in v:
        put("depression_v", v["voltage_v"] - spec["beam_energy_ev"], DERIVED,
            f"voltage - beam energy in the cavity ({cite('beam_energy_ev')})")
    else:
        known = "voltage_v" in v
        volts = v["voltage_v"] if known else spec["beam_energy_ev"]
        dep = 0.0
        for _ in range(30):     # with only the energy published: V - V_sc(V) = energy
            dep = depression(volts, cavity_alpha(volts, dep))
            if not known:
                volts = spec["beam_energy_ev"] + dep
        if not known:
            put("voltage_v", volts, DERIVED,
                f"beam energy + space-charge depression ({cite('beam_energy_ev')}; {form})")
        put("depression_v", dep, DERIVED, f"{form}, from the published beam inputs")

    if convention == "cavity, after depression":
        put("alpha", alpha_pub, PUBLISHED, cite("alpha", "alpha_convention"))
    elif convention == "undepressed":
        put("alpha", cavity_alpha(v["voltage_v"], v["depression_v"]), DERIVED,
            f"{alpha_pub:g} quoted before the depression, converted at constant p_perp "
            f"({cite('alpha', 'alpha_convention')})")
    else:
        put("alpha", alpha_pub, ASSUMED,
            f"{alpha_pub:g} ({cite('alpha')}): convention not stated, taken as the cavity "
            "value after depression (R20); see the alternative reading")

    if "beta_perp_spread_rms" in spec:
        pub("velocity_spread", "beta_perp_spread_rms")
    elif "alpha_spread" in spec:
        a = v["alpha"]
        put("velocity_spread", spec["alpha_spread"] / (1 + a * a), DERIVED,
            f"alpha spread {spec['alpha_spread']:g} / (1 + alpha^2) ({cite('alpha_spread')})")
    else:
        put("velocity_spread", 0.0, ASSUMED, "not published: a cold beam")
    if v["velocity_spread"] > 0:
        put("spread_distribution", "alpha", ASSUMED,
            "shape of the spread not published: a Gaussian in the pitch factor, as some "
            "interaction codes draw it; a Gaussian in v_perp of the same "
            "rms costs about half as much efficiency (research/NOTES_SPREAD.md)")
    else:
        put("spread_distribution", "alpha", ASSUMED, "cold beam: not used")
    put("electron_model", "slow", ASSUMED,
        "a model choice, not tube data: MUGS-3's slow-variable electrons as validated in M6 "
        "(\"relativistic\": gyro-averaged electrons, M8 P1, research/NOTES_MUGS4.md)")
    put("neutralisation", 0.0, ASSUMED,
        "not published: none (a short pulse); long pulses are partly neutralised, about "
        "70 percent in some published designs (research/NOTES_M6_RELATIVISTIC.md)")
    if "wall_loss_factor" in spec:
        pub("wall_loss_factor", "wall_loss_factor")
    else:
        put("wall_loss_factor", 1.0, ASSUMED,
            "not published: ideal room-temperature copper; hot real copper is about 1.6-1.8 "
            "times (research/NOTES_M6_RELATIVISTIC.md)")

    # --- magnet --------------------------------------------------------------
    if "b_gun_t" in spec:
        pub("b_gun_t", "b_gun_t")
    elif "compression" in spec:
        put("b_gun_t", spec["b_cavity_t"] / spec["compression"], DERIVED,
            f"B_cavity / compression {spec['compression']:g} ({cite('compression')})")
    else:
        put("b_gun_t", spec["b_cavity_t"] / COMPRESSION, DERIVED,
            f"B_cavity / {COMPRESSION:g} (compression not published; R20)")
    if "cathode_cavity_distance_m" in spec:
        pub("cathode_cavity_distance_m", "cathode_cavity_distance_m")
    else:
        put("cathode_cavity_distance_m", CATHODE_CAVITY_DISTANCE_M, ASSUMED,
            "not published for this tube: a stand-in value from another tube (see About)")

    # --- output --------------------------------------------------------------
    # The figures are the TH1507 prototype's (converter.py, About page). On another
    # tube's page they are named as an assumption, not as W7-X data.
    borrowed = ("the TH1507 prototype's (converter.py)" if tube_id == "th1507" else
                "not published for this tube: a stand-in value from another tube (see About)")
    if spec.get("output_coupling") == "axial":
        why = f"axial output: no internal converter ({cite('output_coupling')})"
        put("converter_loss", 0.0, DERIVED, why)
        put("converter_stray", 0.0, DERIVED, why)
    elif "converter_efficiency" in spec:
        eff = spec["converter_efficiency"]
        loss = round(1 - eff, 9)
        put("converter_loss", loss, DERIVED,
            f"1 - converter efficiency {eff:g} ({cite('converter_efficiency')})")
        put("converter_stray", loss, ASSUMED,
            "split not published: all of the loss taken as stray radiation")
    else:
        put("converter_loss", converter.LOSS, ASSUMED, borrowed)
        put("converter_stray", converter.STRAY, ASSUMED, borrowed)
    if "gaussian_content" in spec:
        pub("gaussian_content", "gaussian_content")
    else:
        put("gaussian_content", converter.GAUSSIAN_CONTENT, ASSUMED,
            borrowed)
    material = spec.get("window_material", "CVD diamond")
    diamond = "diamond" in material.lower()
    freq = next((spec[k] for k in ("frequency_hz", "frequency_cold_hz", "frequency_measured_hz")
                 if k in spec), None)
    # the tube's own window, where its thickness and material constants are all published
    own = {"window_thickness_m", "window_permittivity", "window_loss_tangent"} <= spec.keys()
    if own or diamond and "window_thickness_m" in spec:
        pub("window_thickness_m", "window_thickness_m")
    else:
        if freq is None:
            raise Incomplete(tube_id, ["frequency_hz (for the window)"])
        half = window.resonance_hz(1.0, window.DIAMOND_EPS_R) / freq   # λ/2 in diamond [m]
        order = max(1, round(WINDOW_REFERENCE_M / half))
        why = ("" if diamond else
               f"; the tube's {material} window"
               + (f" ({spec['window_thickness_m'] * 1e3:g} mm)" if "window_thickness_m" in spec
                  else "") + " is not modelled")
        put("window_thickness_m", float(order * half), DERIVED,
            f"{order} half-wavelengths of diamond at {freq / 1e9:g} GHz, the multiple nearest "
            f"{WINDOW_REFERENCE_M * 1e3:g} mm{why}")
    if own:
        pub("window_eps_r", "window_permittivity")
        pub("window_tan_delta", "window_loss_tangent")
    else:
        src = "CVD diamond (window.py)" + ("" if diamond else f", assumed for a {material} window")
        put("window_eps_r", window.DIAMOND_EPS_R, ASSUMED, src)
        put("window_tan_delta", window.DIAMOND_TAN_DELTA, ASSUMED, src)
    if "body_voltage_v" in spec:
        pub("collector_depression_v", "body_voltage_v")
    else:
        put("collector_depression_v", 0.0, ASSUMED,
            "not published: no depression; the run reports the highest depression "
            "without reflected electrons")

    label = entry.get("label", entry["names"][0])
    params = GyrotronParams(name=label, **v)
    alternatives = {}
    if inputs["alpha"].kind == ASSUMED:
        # the other reading: alpha quoted at the full energy e*V, before the depression;
        # a derived depression (and a voltage derived from the energy) follow it
        dep_derived = inputs["depression_v"].source.startswith(form)
        volts_derived = inputs["voltage_v"].source.startswith("beam energy + space-charge")
        a_alt, dep, volts = alpha_pub, v["depression_v"], v["voltage_v"]
        for _ in range(30):
            a_alt = beam.alpha_after_depression(alpha_pub, volts, dep)
            if dep_derived:
                dep = depression(volts, a_alt)
            if volts_derived:
                volts = spec["beam_energy_ev"] + dep
        alternatives["alpha_before_depression"] = replace(
            params, name=f"{label}, alpha read before depression", alpha=float(a_alt),
            depression_v=float(dep), voltage_v=float(volts))
    return Preset(tube_id, label, entry["basis"], params, inputs, alternatives)


def complete_presets() -> list:
    """Ids of every catalogue entry that ``preset`` accepts, in catalogue order."""
    out = []
    for tube_id in entries():
        try:
            preset(tube_id)
        except Incomplete:
            continue
        out.append(tube_id)
    return out


@lru_cache(maxsize=1)
def _digests() -> dict:
    out = {}
    for t in complete_presets():
        pr = preset(t)
        out.setdefault(pr.params.digest(), (t, None))
        for k, alt in pr.alternatives.items():
            out.setdefault(alt.digest(), (t, k))
    return out


def tube_of(params) -> tuple:
    """(tube id, reading) when ``params`` are a preset's inputs: reading None for
    the preset itself, else the key of ``Preset.alternatives``; (None, None)
    for any other inputs. Compared by digest (all inputs but the name)."""
    return _digests().get(params.digest(), (None, None))
