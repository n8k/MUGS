"""The numbers of mugs-web's /validation page: MUGS against published values.

    python -m mugs validate --write [--accept REASON] [--no-bump REASON] [--jobs N]
    python -m mugs validate --check [--jobs N]

--write computes every row with the current chain and writes ``validation.json`` next to
this module; mugs-web shows that file, with the chain version it was computed
with, and says so when the running chain is another version. Run it again when
the chain's results change (a few minutes).

Every compared row has a status, green, amber or red, from the thresholds of its
class (CLASSES). The status says how close MUGS is; it never fails CI by itself. What
fails is a change for the worse, or one nobody recorded:

* --check (CI) recomputes everything and fails if a row's status differs from the
  stored one, or its difference moved by more than its class's ``drift``;
* --write stores new numbers, and refuses if a row falls to a worse status, disappears
  or stops being compared, unless --accept gives a one-line reason, which is stored.

Both also guard the chain version. mugs-web opens the presets from result records
matched by inputs and chain version, so a solver change under the same version would
leave old results on its pages. A MUGS value that differs by more than SAME for the
same inputs and version fails --check, and --write refuses it unless --no-bump gives a
reason (the version is not deployed yet, or a benchmark's own inputs changed). A preset
whose inputs changed needs no bump. --check also wants the stored numbers to be the
running version's, or the comparison would stop working at the first bump. Only what the
rows hold is seen: a change to the magnet or beam stages alone is not.

A row's ``anchor`` is the difference at its last recorded change. Moves are measured
from there, not from the last --write, so small steps in one direction still add up to
a recorded ``change`` (from, when, chain version, reason).

Published numbers are not repeated here: they come from the catalogue
(``data/gyrotrons.toml``) and ``reference.py``. This module only says which of
them are compared, with which MUGS output, and what the comparison is worth:

* INDEPENDENT  every input that matters is published, and none was chosen by
               looking at this result;
* GEOMETRY     part of the cavity shape is MUGS's reading of the source;
* INFERRED     part of the beam or operating point is not published and is
               assumed, scaled from another point, or read from another paper;
* NOT_COMPARED the published number belongs to other conditions (a target, or
               another voltage or current): shown, no difference given.

Powers are compared at the same place in the tube: "cavity exit" (diffracted
power, before the converter) or "window" (after converter and window).
"""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import multiprocessing as mp

PATH = Path(__file__).resolve().parent / "validation.json"

INDEPENDENT = "independent check"
GEOMETRY = "depends on modelled geometry"
INFERRED = "inputs partly inferred"
NOT_COMPARED = "not comparable"

GROUPS = ("codes", "w7x", "cold", "power", "measured", "field", "rerun")
STAGES = ("cavity", "interaction", "selfconsistent", "output")

GREEN, AMBER, RED = "green", "amber", "red"
STATUSES = (GREEN, AMBER, RED)      # best first
SAME = 1e-4     # relative; results of one version agree far better than this between hosts


@dataclass(frozen=True)
class Class:
    """Thresholds on |difference| for one kind of comparison (agreed 2026-12-26).

    Set from how good the reference is, not from what MUGS scores."""

    label: str
    green: float
    amber: float
    why: str
    drift: float = 0.005        # a move larger than this has to be recorded

    def status(self, deviation: float) -> str:
        d = abs(deviation)
        return GREEN if d <= self.green else AMBER if d <= self.amber else RED


CLASSES = {
    "frequency": Class("Cold frequency", 0.0005, 0.001,
                       "set by the wall radius, published to about 10 μm in 20-30 mm", 0.0001),
    "q": Class("Cold Q", 0.05, 0.10, "corner rounding and digitised walls move Q by several percent"),
    "code-stated": Class("Codes, same beam and field", 0.025, 0.05,
                         "nothing left to choose in the beam; the codes differ by 1.5 percent "
                         "among themselves"),
    "code-inferred": Class("Codes, some inputs inferred", 0.05, 0.10,
                           "an unpublished input, or a value read off a graph"),
    "w7x-gun": Class("W7-X measured, α follows the gun", 0.05, 0.10,
                     "the measurement is good to about 5 percent"),
    "w7x-fixed": Class("W7-X measured, α fixed at 1.3", 0.10, 0.20,
                       "α is known to about 0.1, worth 13-20 percent in power"),
    "measured-max": Class("Highest measured power", 0.10, 0.20,
                          "power good to about 5 percent, and α rarely known better than 0.1"),
    "rerun": Class("Re-runs at the source's conditions", 0.05, 0.10,
                   "the power measurement's 5 percent"),
    "field": Class("Field of best power", 0.002, 0.005,
                   "about the reading error of the published fields; most sources give no error on the "
                   "absolute field, and 0.1 in α is worth 0.1 to 0.25 percent", 0.0005),
}

# Cold cavity: tube -> (kind of the frequency row, kind of the Q row, note)
COLD = {
    "th1507": (None, GEOMETRY, "the corner rounding is one reading of the paper; Q moves by "
                               "more than 10 percent with another"),
    "eu170-1995": (None, GEOMETRY, "the paper's 4 mm smoothing convention is unclear: sharp "
                                   "corners give 1345 (+10 percent)"),
    "kit-demo-236": (None, INDEPENDENT, "every dimension published"),
    "mit-110-te22-6": (GEOMETRY, GEOMETRY, "wall digitised from a figure; its radius was set "
                                           "from the published frequencies"),
    "mit-110-te22-6-v2005": (GEOMETRY, GEOMETRY, "wall digitised from a figure; its radius was "
                                                 "set from the published frequencies"),
    "mit-170-te28-8": (GEOMETRY, GEOMETRY, "every dimension published, but the drawing and the text "
                                           "disagree on the iris depth; the drawing's was kept "
                                           "because it gives this Q (the text's gives 1738)"),
    "caep-140-te7-3": (GEOMETRY, GEOMETRY, "wall digitised from a figure; the published frequency has "
                                           "one decimal"),
    "mit-140-te2-3": (None, GEOMETRY, "the shape is the tube's first cavity's, which had a published Q "
                                      "of 1515; that the 1984 one is the same is assumed"),
    "fzk-coax-170": (GEOMETRY, GEOMETRY, "the axial position of the insert's quoted radius was "
                                         "chosen to match this source's frequencies and Q"),
    "fzk-coax-165": (INDEPENDENT, GEOMETRY, "every dimension published; the 4 mm smoothing is put at "
                                            "the input corner only, as the drawing labels it (both "
                                            "corners give Q 2811)"),
    "fzk-140-te22-6": (None, GEOMETRY, "taper lengths and the 4 mm roundings are the design paper's, "
                                       "assumed for the built cavity"),
    "bveri-140-te22-6": (None, INDEPENDENT, "every dimension published"),
    "kit-dband-140-te22-8": (None, GEOMETRY, "the tapers of this cavity are not published: inferred from the "
                                            "original cavity's drawing. Other ways of fitting the longer "
                                            "midsection give 1195 to 1276"),
}

# Power of each preset at the published field: tube -> (catalogue key, place, what the number is,
# kind, note)
POWER = {
    "th1507": ("output_power_w", "window", "rating", NOT_COMPARED,
               "a nominal rating; see the measured points above"),
    "eu170-1995": ("power_cavity_exit_w", "cavity exit", "design calculation", GEOMETRY,
                   "cold Q is 20 percent low (smoothing convention unclear)"),
    "kit-demo-236": ("output_power_w", "cavity exit", "design calculation with spreads", INFERRED,
                     "velocity spread as published; the beam's radial width is not modelled"),
    "kit-demo-238": ("output_power_w", "cavity exit", "multimode simulation", INFERRED,
                     "unexplained; MUGS runs one mode, and models the uptaper as linear"),
    "fzk-coax-140": ("power_cavity_exit_w", "cavity exit", "multimode simulation", INFERRED,
                     "the preset applies a 1.6 kV space-charge depression that the source's "
                     "comparison did not use; see the re-run below"),
    "fzk-coax-170": ("output_power_w", "window", "target", NOT_COMPARED,
                     "a project target. No steady state at the published field and voltage"),
    "fzk-coax-165": ("power_cavity_exit_w", "cavity exit", "design calculation", NOT_COMPARED,
                     "the design point, 74 kV, 50 A, α 1.07, 6.48 T; the preset is the highest "
                     "measured point, below. See the re-run at the design point"),
    "ted-coax-170-2mw": ("output_power_w", "window", "target", NOT_COMPARED,
                         "a specification. MUGS's value is very sensitive to the space-charge "
                         "depression, which is not published: 2.29 MW with none"),
    "mit-110-te22-6": ("output_power_w", "window", "target", NOT_COMPARED,
                       "no steady state at the design field of 4.3 T; the best measured point "
                       "is at 4.36 T and MUGS's branch starts near 4.40 T (open question)"),
    "mit-110-te22-6-v2005": ("output_power_w", "window", "target", NOT_COMPARED,
                             "no steady state at the design field of 4.3 T, as for the V-2003 "
                             "cavity"),
    "mit-170-te28-8": ("output_power_w", "window", "target", NOT_COMPARED,
                       "the design target; the preset is the highest measured point, 1.50 MW, below"),
    "caep-140-te7-3": ("output_power_w", "window", "target", NOT_COMPARED,
                       "the design target; 56 kW was measured, below"),
    "mit-140-te2-3": ("output_power_w", "window", "target", NOT_COMPARED,
                      "the design target at 5 A; the preset is at 4.1 A, where 97 kW was measured. "
                      "See the re-runs below"),
    "fzk-140-te22-6": ("output_power_w", "window", "target", NOT_COMPARED,
                       "a nominal rating at 40 A; about 1 MW was measured at 47 A, below"),
    "bveri-140-te22-6": ("output_power_w", "window", "target", NOT_COMPARED,
                         "what the tube was expected to exceed at 80 kV, 40 A; the preset is the "
                         "measured point, 68 kV and 28 A, below"),
    "kit-dband-140-te22-8": ("output_power_w", "cavity exit", "EURIDICE design simulation", INFERRED,
                             "low-α case of Table I, at the end of the uptaper. The source's field falls "
                             "along the cavity and the tapers are inferred; MUGS's field is uniform"),
}

MEASURED_NOTE = {
    "th1507": "the W7-X points above give the voltage and current of each measurement",
    "mit-110-te22-6": "α 1.4 is the design value; the probe read about 1.33 at the best point. Mode "
                      "competition cost this cavity its most efficient region",
    "mit-110-te22-6-v2005": "measured at 97 kV and 41 A, MUGS at 96 kV and 40 A; see the re-run "
                            "below",
    "mit-170-te28-8": "the source puts 8 percent of the power in a copper guide and a silica window "
                      "that MUGS does not model, so agreement at the window flatters MUGS by that "
                      "much; the velocity spread is the source's upper limit",
    "caep-140-te7-3": "α 1.3 is the gun's design value, not measured; the authors expect 1.3 to 1.4 "
                      "and prefer 1.4. See the re-runs below",
    "fzk-coax-140": "at the measurement's field and, as the source compares it, without space-charge "
                    "depression: with the preset's 1.6 kV MUGS gives {preset:.2f} MW "
                    "({preset_dev:+.0%}). At MUGS's best field, {best_b:.3f} T, the preset gives "
                    "{best:.2f} MW ({best_dev:+.0%}), but there a voltage overshoot of 4 kV, "
                    "which the source reports, switches the tube to TE27,16 in a multimode run. "
                    "The source's own simulation is also far above the measurement (1.67 MW), "
                    "and its text gives 5.62 T where its table gives 5.63 T",
    "fzk-coax-165": "the preset is this point (6.63 T, 86 kV, 51 A, α 0.86, 3.5 percent spread, "
                    "second gun coil), 2.5 kV inside the hard-excitation region. The source assumes "
                    "7 percent ohmic, waveguide and window loss, which MUGS models only in part",
    "fzk-140-te22-6": "at the measurement's 5.49 T, 81.2 kV and 47 A. The source gives the power only as "
                      "about 1 MW, α 1.4 is the design value, and no spread is published, so MUGS has "
                      "none",
    "bveri-140-te22-6": "at the measurement's field. α 1.25 is the design value, not measured. At MUGS's "
                        "best field, {best_b:.3f} T, the preset gives {best:.2f} MW, but there the tube "
                        "runs in TE19,7",
    "kit-dband-140-te22-8": "measured at 76 kV and 45 A, not at the preset's design point, 94.5 kV and 40.2 A; "
                            "see the re-run below",
    "fzk-coax-170": "reached with a stronger beam than the preset's: about 93 kV and 80 A "
                    "(7.4 MW of beam power), against 80 kV and 75 A (6.0 MW); see the re-run "
                    "below",
}

# Tubes whose highest measured power is compared at the measurement's own field
# (catalogue ``b_t``) instead of MUGS's best one, with the source's conditions
MEASURED_AT = {"fzk-coax-140": dict(depression_v=0.0),
               # 81.2 kV, 47 A; its own space-charge depression (beam.space_charge_depression)
               "fzk-140-te22-6": dict(voltage_v=81.2e3, current_a=47.0, depression_v=6701.0),
               "bveri-140-te22-6": {}}


CAEP_RADIUS_SCALE = 1.00225


def _rerun_cases():
    """Runs at a source's own conditions where they differ from the preset's."""
    from .beam import space_charge_depression
    from .catalogue import preset
    from .reference import KREISCHER_1984_TE23_KW, MA_2021_MEASURED as MA

    mit = preset("mit-140-te2-3").params
    # CAEP: alpha 1.4, and the wall scaled so that MUGS has the measured frequency at 5.34 T
    # and 1.9 A (research/NOTES_MA_2021.md): radius +0.013 mm, fields -12 mT
    caep, k = preset("caep-140-te7-3").params, CAEP_RADIUS_SCALE
    caep = replace(caep, alpha=1.4, cavity_radius_m=caep.cavity_radius_m * k,
                   cavity_profile_m=tuple((z, r * k) for z, r in caep.cavity_profile_m))
    how = ("α 1.4, and the cavity radius raised by 0.2 percent to match the measured frequency; "
           "power against field was not used")
    return [
        dict(tube="caep-140-te7-3", name="best", label="CAEP 140 GHz, highest power, α 1.4",
             params=caep, key="power_measured_max_w", place="window", at="best",
             note=how + ". Measured at 5.292 T; MUGS's best field is 5.283 T"),
        *(dict(tube="caep-140-te7-3", name=f"{b:g}T", label=f"CAEP 140 GHz at {b:g} T, α 1.4",
               params=replace(caep, b_cavity_t=b), key="power_measured_max_w", published=w,
               place="window", at="field", note=how) for b, w in MA["power"]),
        *(dict(tube="mit-140-te2-3", name=f"{i:g}A", label=f"MIT 140 GHz (TE2,3) at {i:g} A",
               params=replace(mit, current_a=i, depression_v=float(space_charge_depression(
                   mit.voltage_v, i, mit.alpha, mit.beam_radius_m, mit.cavity_radius_m))),
               key="output_power_w", published=kw * 1e3, place="window", at="best",
               note="each at its best field, measured and MUGS. α 1.5 is the design value, not "
                    "measured; no velocity spread, beam thickness, window or waveguide loss in MUGS")
          for i, kw in KREISCHER_1984_TE23_KW),
        dict(tube="fzk-coax-140", label="FZK 140 GHz coaxial, no space-charge depression",
             params=replace(preset("fzk-coax-140").params, depression_v=0.0),
             key="power_cavity_exit_w", place="cavity exit", at="field",
             note="against the source's multimode simulation at 5.62 T"),
        dict(tube="mit-110-te22-6-v2005",
             label="MIT V-2005 at the measured 97 kV, 41 A, α 1.35",
             params=replace(preset("mit-110-te22-6-v2005").params, voltage_v=97e3, current_a=41.0,
                            alpha=1.35),
             key="power_measured_max_w", place="window", at="best",
             note="MUGS at its best field, 4.41 T; measured near 4.37 T. α is a probe reading, "
                  "10-15 percent uncertain"),
        dict(tube="fzk-coax-165",
             label="FZK 165 GHz coaxial at the design point, 74 kV, 50 A, 6.48 T, α 1.07",
             params=replace(preset("fzk-coax-165").params, voltage_v=74e3, depression_v=1.9e3,
                            current_a=50.0, alpha=1.07, beam_radius_m=9.50e-3, b_cavity_t=6.48,
                            velocity_spread=0.0),
             key="power_cavity_exit_w", place="cavity exit", at="field",
             note="Table II: 1.46 MW RF before losses, of which 29 kW (2 percent) is cavity wall "
                  "loss. Beam radius 9.50 mm as in the source's design-field runs; Table II lists "
                  "no spread, so none here (with the 6 percent of its start-up run, in v⊥, MUGS "
                  "gives 1.44 MW RF)"),
        dict(tube="kit-dband-140-te22-8", label="KIT D-band tube in TE22,8 at the measured 76 kV, 45 A",
             params=replace(preset("kit-dband-140-te22-8").params, voltage_v=76e3, depression_v=6.9e3,
                            current_a=45.0, beam_radius_m=8.05e-3, b_cavity_t=5.46),
             key="power_measured_max_w", place="window", at="best",
             note="at MUGS's best field: the source gives none. Beam energy 69.1 keV and radius from its "
                  "Table II; α is not measured (1 to 1.5), so the design's 1.31"),
        dict(tube="fzk-coax-170",
             label="FZK 170 GHz coaxial at the 2.2 MW record's 93 kV, 80 A, 6.87 T",
             params=replace(preset("fzk-coax-170").params, voltage_v=93e3, current_a=80.0,
                            b_cavity_t=6.87),
             key="power_measured_max_w", place="window", at="field",
             note="cavity field 6.87 T as nusinovich2014gyrotron50 gives for the record (from "
                  "rzesnicki2010record); the magnet was set to 6.90 T, where MUGS has no steady "
                  "state. α 1.3 at every voltage (gun type not stated). Along the record's 80 A "
                  "sweep MUGS starts about 4 kV late and ends 14 percent high at its top point, "
                  "93.8 kV; at 92 kV, 75 A it gives 2.07 MW against 2.00 MW"),
    ]


def _field_cases(reruns):
    """Measured fields of best power or efficiency, against MUGS's branch maximum.

    Only where the source varied the field to find it. Left out: the 1984 MIT tube's TE0,3 and
    the MIT 170 GHz tube's TE28,8 (their sources say another mode kept them from their best
    field), and tubes measured at a set or unstated field (both FZK tubes, W7-X)."""
    from .beam import space_charge_depression
    from .catalogue import preset
    from .reference import BEST_FIELD_T, KIMURA_1997_BEST

    def at(tube, b_t, **change):
        # MUGS starts just above the measured field: from below its branch it can miss it
        p = replace(preset(tube).params, b_cavity_t=1.007 * b_t, **change)
        return replace(p, depression_v=float(space_charge_depression(
            p.voltage_v, p.current_a, p.alpha, p.beam_radius_m, p.cavity_radius_m)))

    def rerun(tube, name=None):
        return next(c["params"] for c in reruns if c["tube"] == tube and c.get("name") == name)

    offset = ("MUGS is high by about 25 mT or more at any α from 1.2 to 1.8 (cavity V-2003); not explained "
              "(research/NOTES_KREISCHER_1984.md)")
    # as the preset row runs it, so the same result serves both
    v2003 = replace(preset("mit-110-te22-6").params, b_cavity_t=4.3)
    out = [dict(tube="mit-110-te22-6", label="MIT 110 GHz, V-2003 (TE22,6)", params=v2003,
                b_t=BEST_FIELD_T["mit-110-te22-6"], cite=["anderson2004psfc"], note=offset),
           dict(tube="mit-110-te22-6-v2005", label="MIT 110 GHz, V-2005 (TE22,6)",
                params=rerun("mit-110-te22-6-v2005"), b_t=BEST_FIELD_T["mit-110-te22-6-v2005"],
                cite=["choi2006v2005"], note="published as about 4.37 T. " + offset)]
    for m, kv, amp, alpha, rb, b in KIMURA_1997_BEST:
        out.append(dict(
            tube="mit-170-te28-8", name=f"te{m}-8/{amp:g}A", label=f"MIT 170 GHz in TE{m},8, {amp:g} A",
            params=at("mit-170-te28-8", mode_m=m, voltage_v=kv * 1e3, current_a=amp, alpha=alpha,
                      beam_radius_m=rb * 1e-3, b_t=b, velocity_spread=0.0),
            b_t=b, cite=["kimura1997phd"],
            note="tuned for efficiency, α from the probe (within about 0.13); cold beam, a spread moves it by "
                 "4 to 14 mT" + (". α 1.54, inside that error, closes most of the gap" if m == 29 else "")))
    out.append(dict(tube="caep-140-te7-3", label="CAEP 140 GHz (TE7,3), α 1.4",
                    params=rerun("caep-140-te7-3", "best"), b_t=BEST_FIELD_T["caep-140-te7-3"],
                    cite=["ma2021caep140"],
                    note="the lowest field at which the tube started; MUGS's branch goes on slightly below it"))
    for m, p, points in (("TE2,3", (2, 3), BEST_FIELD_T["mit-140-te2-3"]),
                         ("TE4,2", (4, 2), BEST_FIELD_T["mit-140-te2-3/te4-2"])):
        for amp, b in points:
            out.append(dict(
                tube="mit-140-te2-3", name=f"te{p[0]}-{p[1]}/{amp:g}A", label=f"MIT 140 GHz in {m}, {amp:g} A",
                params=at("mit-140-te2-3", mode_m=p[0], mode_p=p[1], current_a=amp, b_t=b),
                b_t=b, cite=["kreischer1984efficiency"],
                note="α 1.5 is the design value, not measured" + (
                    "; the authors report frequency jumps in this mode and a window mismatch"
                    if m == "TE4,2" else "")))
    return out


def _fig12_cases():
    """W7-X Maquette power against voltage [@dammertz2002tps] Fig. 12: the ``th1507`` preset
    (α 1.3, 5.56 T, 40 A) with only the voltage changed, at the stated field."""
    from .catalogue import preset
    from .reference import (DAMMERTZ_2002_FIG12_DEPRESSED as DEP, DAMMERTZ_2002_FIG12_LOST as LOST,
                            DAMMERTZ_2002_FIG12_MW as POINTS)

    p = preset("th1507").params
    at = lambda kv: replace(p, voltage_v=kv * 1e3)  # noqa: E731
    fixed = "α 1.3 at every voltage; a diode gun's α rises with the voltage"
    out = [dict(name=f"{kv:g}kV", kv=kv, published=mw, params=at(kv), kind=INFERRED, note=fixed)
           for kv, mw in POINTS]
    out.append(dict(name=f"{LOST[0]:g}kV", kv=LOST[0], published=LOST[1], params=at(LOST[0]),
                    kind=NOT_COMPARED, note="the tube lost its mode here and ran in another at low "
                    "power; MUGS is single-mode"))
    out.append(dict(name=f"{DEP[0]:g}kV-depressed", kv=DEP[0], published=DEP[2], params=at(DEP[0]),
                    kind=NOT_COMPARED, label_extra=f", {DEP[1]:g} kV depression",
                    note=f"with {DEP[1]:g} kV collector depression, which lets the tube run above "
                    "82 kV (the source calls this not understood); MUGS has no such limit"))
    return out


def _run(p):
    from .chain import run_chain

    r = run_chain(p, STAGES)
    if r.errors:
        raise RuntimeError(f"{p.name}: {r.errors}")
    return r.scalars


def _power(s, place, at="field"):
    """MUGS's power [W] at the field entered or at the branch maximum; None: no state."""
    out = s.get("out_power_w" if at == "field" else "out_best_power_w")
    if not out:
        return None
    if place == "window":
        return out
    if at == "field":
        return s["out_qo_in_w"]
    # converter and window take the same fraction at both fields (to about 1e-3)
    return out * s["out_qo_in_w"] / s["out_power_w"] if s.get("out_power_w") else None


def _inputs(p) -> str:
    """A hash of a run's physical inputs, without the chain version."""
    return sha256(json.dumps(p.physics(), sort_keys=True).encode()).hexdigest()[:16]


def _row(cls, name, point, quantity, mugs, published, unit, kind, cite, note=""):
    """``name`` identifies the row within its class from one computation to the next."""
    dev = None
    if mugs is not None and published and kind != NOT_COMPARED:
        dev = float(f"{mugs / published - 1:.4g}")
    return dict(id=f"{cls}/{name}", cls=cls, status=dev if dev is None else CLASSES[cls].status(dev),
                point=point, quantity=quantity, unit=unit, kind=kind, note=note, cite=list(cite),
                mugs=None if mugs is None else float(f"{mugs:.6g}"),
                published=float(f"{published:.6g}"), deviation=dev)


def compute(jobs=1) -> dict:
    """Every table of the page, computed with the current chain."""
    from . import bibliography, validate
    from .catalogue import TARGET, complete_presets, entries, preset, references
    from .chain import __version__

    tubes = complete_presets()
    missing = set(tubes) ^ set(POWER)
    if missing:
        raise RuntimeError(f"validation.POWER does not match the presets: {sorted(missing)}")
    reruns = _rerun_cases()
    for t, (key, place, _, kind, _) in POWER.items():       # as the catalogue has it
        ref = references(t)[key]
        cavity = ref.cavity or key == "power_cavity_exit_w"
        if cavity != (place == "cavity exit") or (ref.kind == TARGET and kind != NOT_COMPARED):
            raise RuntimeError(f"validation.POWER[{t!r}] disagrees with the catalogue")
    # the published field, also where the preset opens at another (catalogue.OPEN_FIELD_T)
    params = [replace(preset(t).params, b_cavity_t=entries()[t]["specs"]["b_cavity_t"])
              for t in tubes] + [c["params"] for c in reruns]
    fields = _field_cases(reruns)
    own_field = {t: references(t)["power_measured_max_w"].b_t for t in tubes
                 if "power_measured_max_w" in references(t)}
    if {t for t, b in own_field.items() if b} != set(MEASURED_AT):
        raise RuntimeError("validation.MEASURED_AT does not match the catalogue's b_t")
    at_own = {}                         # tube -> (at the source's conditions, as the preset)
    for t, change in MEASURED_AT.items():
        p = replace(preset(t).params, b_cavity_t=own_field[t])
        at_own[t] = (replace(p, **change), p)
        params += at_own[t]
    params += [c["params"] for c in fields if c["params"] not in params]
    fig12 = _fig12_cases()
    n_before_fig12 = len(params)
    params += [c["params"] for c in fig12]
    if jobs > 1:
        with ProcessPoolExecutor(jobs, mp_context=mp.get_context("spawn")) as pool:
            out = list(pool.map(_run, params))
    else:
        out = [_run(p) for p in params]
    scalars = dict(zip(tubes, out))
    own_out = iter(out[len(tubes) + len(reruns):])
    own = {t: (next(own_out), next(own_out)) for t in at_own}

    def cite(tube, key):
        c = entries()[tube]["cite"]
        return bibliography.split_keys(c.get(key, c.get("*", "")))

    kal, wcite = ["kalaria2017phd"], ["dammertz_w7x_kit"]
    codes = [_row("code-stated", f"{r.point}/{r.quantity}",
                  r.point.replace("Kalaria table-2.8", "KIT 236 GHz design, Table 2.8")
                  .replace("Kalaria fig-2.6", "KIT 236 GHz design, Fig. 2.6"),
                  "power at the cavity exit" if r.quantity == "output power" else
                  "interaction efficiency", r.mugs, r.reference, r.unit, INDEPENDENT, kal,
                  "read from the end of a 99-mode start-up run" if "2.6" in r.point else "")
             for r in validate.benchmark_kalaria()]
    codes += [_row("code-stated", r.point, r.point, "power at the cavity exit", r.mugs, r.reference, r.unit, GEOMETRY, kal,
                   "same beam and field; the codes used the real cavity, MUGS its reconstruction")
              for r in validate.benchmark_w7x_codes()]

    w7x = []
    fixed = validate.validate_w7x(jobs=jobs)
    for r in validate.validate_w7x(jobs=jobs, alpha_model="diode") + fixed:
        kit = r.point.startswith("KIT")
        name = {"maquette-record": "Maquette, 84 kV, 40 A", "prototype-970kw":
                "Prototype, 80.1 kV, 41 A"}.get(r.point.split(" (")[0], r.point)
        note = ("80 keV in the cavity, read from another KIT calculation" if kit else
                "α scaled from the design point with the gun voltage" if "diode" in r.point else
                "α 1.3 for every point; the source does not give it")
        cls = "code-inferred" if kit else "w7x-gun" if "diode" in r.point else "w7x-fixed"
        w7x.append(_row(cls, f"{r.point.split(' (')[0]}/{r.quantity}", name, r.quantity, r.mugs, r.reference, r.unit, INFERRED, wcite, note))
    for c, s in zip(fig12, out[n_before_fig12:]):
        r = _row("w7x-fixed", f"fig12/{c['name']}", f"Maquette, {c['kv']:g} kV, 40 A, 5.56 T"
                 + c.get("label_extra", ""), "output power", _power(s, "window") / 1e6 if
                 _power(s, "window") else None, c["published"], "MW", c["kind"],
                 ["dammertz2002tps"], c["note"])
        w7x.append({**r, "inputs": _inputs(c["params"])})

    cold = []
    for t, (kf, kq, note) in COLD.items():
        spec, label = entries()[t]["specs"], preset(t).label
        if kf and "frequency_cold_hz" in spec:
            cold.append(_row("frequency", t, label, "frequency", scalars[t]["cavity_frequency_hz"] / 1e9,
                             spec["frequency_cold_hz"] / 1e9, "GHz", kf,
                             cite(t, "frequency_cold_hz"), note))
        cold.append(_row("q", t, label, "diffractive Q", scalars[t]["cavity_q_diffractive"],
                         spec["q_diffractive"], "", kq, cite(t, "q_diffractive"), note))

    power = []
    for t in tubes:
        key, place, origin, kind, note = POWER[t]
        spec, s, p = entries()[t]["specs"], scalars[t], params[tubes.index(t)]
        row = _row("code-inferred", f"{t}/power", preset(t).label, f"{origin}, {place}",
                   (_power(s, place) or 0) / 1e6 or None,
                   spec[key] / 1e6, "MW", kind, cite(t, key), note)
        best = _power(s, place, "best")
        row.update(tube=t, b_t=p.b_cavity_t, best=None if best is None else round(best / 1e6, 4),
                   best_b_t=round(s["out_best_b_t"], 4))
        power.append(row)

    # the highest measured output against MUGS's best field, as the run page has it,
    # or against MUGS at the measurement's field (MEASURED_AT)
    measured = []
    for t in tubes:
        spec, s = entries()[t]["specs"], scalars[t]
        if "power_measured_max_w" in spec and s.get("out_best_power_w"):
            pub, w, what, note = (spec["power_measured_max_w"], s["out_best_power_w"],
                                  "highest measured output", MEASURED_NOTE[t])
            name = t
            if t in own:
                here, as_preset = (x["out_power_w"] for x in own[t])
                note = note.format(preset=as_preset / 1e6, preset_dev=as_preset / pub - 1,
                                   best=w / 1e6, best_dev=w / pub - 1, best_b=s["out_best_b_t"])
                # its own id: a change of comparison is not a change of the solver
                w, what, name = here, f"{what}, {own_field[t]:g} T", f"{t}/own-field"
            measured.append(_row("measured-max", name, preset(t).label, what, w / 1e6, pub / 1e6, "MW",
                                 INFERRED, cite(t, "power_measured_max_w"), note))

    rerun = []
    for c, s in zip(reruns, out[len(tubes):]):
        rerun.append(_row("rerun", "/".join(filter(None, (c["tube"], c.get("name")))), c["label"], f"power, {c['place']}",
                          _power(s, c["place"], c["at"]) / 1e6,
                          c.get("published", entries()[c["tube"]]["specs"][c["key"]]) / 1e6,
                          "MW", INFERRED,
                          cite(c["tube"], c["key"]), c["note"]))

    field = []
    for c in fields:
        r = _row("field", "/".join(filter(None, (c["tube"], c.get("name")))), c["label"],
                 "cavity field of best power", out[params.index(c["params"])].get("out_best_b_t") or None,
                 c["b_t"], "T", INFERRED, c["cite"], c["note"])
        field.append({**r, "inputs": _inputs(c["params"])})

    of = dict(zip(tubes, params))
    for r in [*cold, *power, *measured]:            # ids are <class>/<tube>[/...]
        t = r["id"].split("/")[1]
        r["inputs"] = _inputs(at_own[t][0] if r in measured and t in at_own else of[t])
    for c, r in zip(reruns, rerun):
        r["inputs"] = _inputs(c["params"])

    return dict(chain_version=__version__,
                computed=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                codes=codes, w7x=w7x, cold=cold, power=power, measured=measured,
                field=field, rerun=rerun)


def rows(data) -> list[dict]:
    """Every row of every table."""
    return [r for g in GROUPS for r in data.get(g, [])]     # a stored file may predate a table


def counts(items) -> dict:
    """How many of ``items`` have each status."""
    found = [r["status"] for r in items]
    return {s: found.count(s) for s in STATUSES}


def percent(dev: float | None) -> str:
    return "none" if dev is None else f"{dev:+.2%}"


def _worse(new: str | None, old: str | None) -> bool:
    """A worse status, or none where there was one (no steady state, or relabelled)."""
    if old is None or new is None:
        return old is not None
    return STATUSES.index(new) > STATUSES.index(old)


def _moved(row, deviation) -> bool:
    if None in (row["deviation"], deviation):
        return row["deviation"] is not deviation
    return abs(row["deviation"] - deviation) > CLASSES[row["cls"]].drift


def _line(row, dev, status) -> str:
    return (f"{row['id']}: {percent(dev)} {status} -> {percent(row['deviation'])} {row['status']}")


def unversioned(stored, fresh) -> list[str]:
    """Rows whose MUGS value changed for the same inputs under the same chain version."""
    if stored["chain_version"] != fresh["chain_version"]:
        return []
    old, out = {r["id"]: r for r in rows(stored)}, []
    for r in rows(fresh):
        o = old.get(r["id"])
        if o is None or o.get("inputs") != r.get("inputs"):
            continue
        for key in ("mugs", "best"):        # "best": the branch maximum, in the power table
            a, b = o.get(key), r.get(key)
            if a != b and (a is None or b is None or abs(b - a) > SAME * abs(a)):
                out.append(f"{r['id']}: {key} {a} -> {b}")
    return out


def check(stored, fresh) -> list[str]:
    """What CI objects to: fresh results that the stored ones do not describe."""
    old, new = ({r["id"]: r for r in rows(d)} for d in (stored, fresh))
    out = [f"{k}: stored but no longer computed" for k in old if k not in new]
    out += [f"{k}: computed but not stored" for k in new if k not in old]
    for k, r in new.items():
        o = old.get(k)
        if o and (r["status"] != o["status"] or _moved(r, o["deviation"])):
            out.append(("worse: " if _worse(r["status"], o["status"]) else "moved: ")
                       + _line(r, o["deviation"], o["status"]))
    a, b = stored["chain_version"], fresh["chain_version"]
    if a != b:
        out.append(f"outdated: the stored numbers are chain {a}'s, this is {b}")
    out += [f"chain version {b} not bumped: {line}" for line in unversioned(stored, fresh)]
    return out


class Fell(ValueError):
    """Rows got a worse status and no reason was given."""


class NotBumped(ValueError):
    """Results changed under the same chain version and no reason was given."""


def record(stored, fresh, reason=None, no_bump=None) -> list[str]:
    """Carry anchors and changes from ``stored`` into ``fresh`` (in place).

    Returns one line per recorded change; raises ``Fell`` if a row fell (or went)
    without a ``reason``, and ``NotBumped`` if results changed for the same inputs and
    chain version without a ``no_bump`` reason."""
    changed = unversioned(stored, fresh) if stored else []
    if changed and not (no_bump or "").strip():
        raise NotBumped("\n  ".join([
            f"results changed but the chain version is still {fresh['chain_version']}: bump "
            "__version__ in src/mugs/chain.py, or say why not (--no-bump REASON):", *changed]))
    if changed:
        fresh["no_bump"] = no_bump.strip()
    elif stored and stored["chain_version"] == fresh["chain_version"] and "no_bump" in stored:
        fresh["no_bump"] = stored["no_bump"]
    old = {r["id"]: r for r in rows(stored)} if stored else {}
    said, fell = [], []
    for r in rows(fresh):
        r["anchor"], r["change"] = r["deviation"], None
        o = old.pop(r["id"], None)
        if o is None or "anchor" not in o:
            continue
        if r["status"] == o["status"] and not _moved(r, o["anchor"]):
            r["anchor"], r["change"] = o["anchor"], o["change"]
            continue
        line = _line(r, o["anchor"], o["status"])
        said.append(line)
        worse = _worse(r["status"], o["status"])
        if worse:
            fell.append(line)
        r["change"] = dict(deviation=o["anchor"], status=o["status"],
                           chain_version=fresh["chain_version"], date=fresh["computed"],
                           reason=reason if worse else None)
    gone = [f"{k}: no longer computed" for k, o in old.items() if o.get("status")]
    if (fell or gone) and not (reason or "").strip():
        raise Fell("\n  ".join(["worse status and no reason given (--accept REASON):", *fell, *gone]))
    return said + gone


def _dump(data, path):
    Path(path).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def write(path=PATH, jobs=1, reason=None, no_bump=None) -> list[str]:
    """Recompute and store; returns the recorded changes (``record``)."""
    fresh = compute(jobs)
    said = record(load(path) if Path(path).exists() else None, fresh, reason,
                  no_bump)
    _dump(fresh, path)
    return said


def load(path=PATH) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def attention(data) -> list[dict]:
    """The amber and red rows: red first, then by how far past green they are."""
    found = [r for r in rows(data) if r["status"] in (AMBER, RED)]
    return sorted(found, key=lambda r: (r["status"] == AMBER,
                                        -abs(r["deviation"]) / CLASSES[r["cls"]].green))


def summary(data) -> str:
    """The status table as text, for the CLI and the CI log."""
    lines = [f"{'class':36s} {'green':>7s} {'amber':>7s}   G  A  R"]
    for k, c in CLASSES.items():
        n = counts(r for r in rows(data) if r["cls"] == k)
        lines.append(f"{c.label:36s} {c.green:7.2%} {c.amber:7.2%} " + " ".join(
            f"{n[s]:2d}" for s in STATUSES))
    n = counts(rows(data))
    lines.append(f"{'all':52s} " + " ".join(f"{n[s]:2d}" for s in STATUSES))
    lines += [f"  {r['status']:5s} {percent(r['deviation']):>8s}  {r['id']}" for r in attention(data)]
    return "\n".join(lines)
