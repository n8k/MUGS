"""The run form: user-facing units, physical bounds, conversion to GyrotronParams.

Only numbers and a preset name are accepted (ARCHITECTURE.md, Security). The
bounds keep inputs physical and runs short; the run timeout is the backstop.

Presets are the complete catalogue entries (``mugs.catalogue``, R20–R21). A
form carries its tube's id in ``tube``: the tube supplies what the form does
not show (a digitised cavity wall, for instance), and a coaxial tube adds the
insert fields. Changed numbers make a custom run "from" that tube.

With ``alpha_from=gun`` (M9; tubes in ``gun.VOLTAGE_RULES``) the form's pitch factor and
depression are those of a known point (``known_voltage_kv``, ``known_current_a``), and the
run's own come from the gun (``resolve``).
"""

from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from mugs import catalogue
from mugs.chain import GyrotronParams, w7x_params
from mugs.gun import VOLTAGE_RULES, carry

W7X_TUBE = "th1507"

# group key -> (title, fields); field = (form name, label, unit, step)
GROUPS = [
    ("beam", "Beam", [
        ("voltage_kv", "Accelerating voltage", "kV", "0.01"),
        ("current_a", "Beam current", "A", "0.1"),
        ("depression_kv", "Space-charge depression in the cavity", "kV", "0.01"),
        ("alpha", "Pitch factor α in the cavity", "", "0.01"),
        ("beam_radius_mm", "Guiding-centre radius in the cavity", "mm", "0.01"),
        ("velocity_spread_pct", "rms spread of v⊥, drawn as a Gaussian in α (MUGS-3; 0 = cold beam)", "%", "0.1"),
        ("neutralisation_pct", "Share of the depression neutralised by ions (long pulses; α falls)", "%", "1"),
    ]),
    ("magnet", "Magnet (invented two-coil set, tuned to these fields)", [
        ("b_cavity_t", "Field in the cavity", "T", "0.001"),
        ("b_gun_t", "Field at the cathode", "T", "0.001"),
        ("cathode_cavity_distance_mm", "Cathode to cavity centre", "mm", "1"),
    ]),
    ("mode", "Operating mode TEm,p", [
        ("mode_m", "Azimuthal index m", "", "1"),
        ("mode_p", "Radial index p", "", "1"),
    ]),
    ("cavity", "Cavity", [
        ("cavity_radius_mm", "Radius of the cylindrical part", "mm", "0.001"),
        ("cavity_length_mm", "Length of the cylindrical part", "mm", "0.1"),
        ("downtaper_deg", "Downtaper angle", "deg", "0.1"),
        ("downtaper_length_mm", "Downtaper length", "mm", "0.1"),
        ("uptaper_deg", "Uptaper angle", "deg", "0.1"),
        ("uptaper_length_mm", "Uptaper length", "mm", "0.1"),
        ("rounding_in_mm", "Input corner rounding", "mm", "0.1"),
        ("rounding_out_mm", "Output corner rounding", "mm", "0.1"),
    ]),
    ("insert", "Coaxial insert (z from the start of the cavity wall)", [
        ("insert_radius_mm", "Insert radius at the reference z", "mm", "0.001"),
        ("insert_ref_z_mm", "Reference z", "mm", "0.1"),
        ("insert_taper_start_mm", "Insert taper starts at z", "mm", "0.1"),
        ("insert_taper_deg", "Insert taper (radius falling downstream)", "deg", "0.01"),
        ("insert_rounding_mm", "Insert taper corner rounding", "mm", "0.1"),
        ("insert_groove_depth_mm", "Corrugation depth (0 = smooth)", "mm", "0.001"),
        ("insert_groove_fraction", "Groove share of the circumference", "", "0.001"),
    ]),
    ("wall", "Wall material", [
        ("wall_loss_factor", "Wall loss against ideal copper (1 = ideal; hot copper 1.6–1.8)", "×", "0.01"),
    ]),
    ("output", "Converter, window and collector (assumed values, see the notes on each)", [
        ("converter_loss_pct", "Converter loss, uptaper to window", "%", "0.01"),
        ("converter_stray_pct", "… of which stray radiation", "%", "0.01"),
        ("gaussian_content_pct", "Gaussian content of the output beam", "%", "0.1"),
        ("window_thickness_mm", "Window disc thickness", "mm", "0.001"),
        ("window_eps_r", "Window relative permittivity ε_r", "", "0.01"),
        ("window_tan_delta_e5", "Window loss tangent tan δ", "×10⁻⁵", "0.01"),
        ("collector_depression_kv", "Collector depression (body to collector)", "kV", "0.1"),
    ]),
]
TAPER_FIELDS = {name for name, *_ in GROUPS[3][2]} - {"cavity_radius_mm"}
INSERT_FIELDS = [name for name, *_ in GROUPS[4][2]]

# form name -> (GyrotronParams field, form units per SI unit)
FIELD_MAP = {
    "voltage_kv": ("voltage_v", 1e-3), "current_a": ("current_a", 1),
    "depression_kv": ("depression_v", 1e-3), "alpha": ("alpha", 1),
    "beam_radius_mm": ("beam_radius_m", 1e3), "velocity_spread_pct": ("velocity_spread", 100),
    "neutralisation_pct": ("neutralisation", 100), "wall_loss_factor": ("wall_loss_factor", 1),
    "b_cavity_t": ("b_cavity_t", 1), "b_gun_t": ("b_gun_t", 1),
    "cathode_cavity_distance_mm": ("cathode_cavity_distance_m", 1e3),
    "mode_m": ("mode_m", 1), "mode_p": ("mode_p", 1),
    "cavity_radius_mm": ("cavity_radius_m", 1e3), "cavity_length_mm": ("cavity_length_m", 1e3),
    "downtaper_deg": ("downtaper_deg", 1), "downtaper_length_mm": ("downtaper_length_m", 1e3),
    "uptaper_deg": ("uptaper_deg", 1), "uptaper_length_mm": ("uptaper_length_m", 1e3),
    "rounding_in_mm": ("rounding_in_m", 1e3), "rounding_out_mm": ("rounding_out_m", 1e3),
    "insert_radius_mm": ("insert_radius_m", 1e3), "insert_ref_z_mm": ("insert_ref_z_m", 1e3),
    "insert_taper_start_mm": ("insert_taper_start_m", 1e3),
    "insert_taper_deg": ("insert_taper_deg", 1), "insert_rounding_mm": ("insert_rounding_m", 1e3),
    "insert_groove_depth_mm": ("insert_corrugation_depth_m", 1e3),
    "insert_groove_fraction": ("insert_groove_fraction", 1),
    "converter_loss_pct": ("converter_loss", 100), "converter_stray_pct": ("converter_stray", 100),
    "gaussian_content_pct": ("gaussian_content", 100),
    "window_thickness_mm": ("window_thickness_m", 1e3), "window_eps_r": ("window_eps_r", 1),
    "window_tan_delta_e5": ("window_tan_delta", 1e5),
    "collector_depression_kv": ("collector_depression_v", 1e-3),
}
LABELS = {name: (label, unit) for _, _, fields in GROUPS for name, label, unit, _ in fields}
PARAM_FORM = {param: name for name, (param, _) in FIELD_MAP.items()}


@lru_cache(maxsize=1)
def presets() -> dict:
    """Complete catalogue entries by id (R20): ``catalogue.Preset``."""
    return {t: catalogue.preset(t) for t in catalogue.complete_presets()}


class RunForm(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tube: str | None = None
    alpha_from: Literal["typed", "gun"] | None = None
    known_voltage_kv: float | None = Field(None, ge=1, le=200)
    known_current_a: float | None = Field(None, ge=0.1, le=200)
    voltage_kv: float = Field(ge=1, le=200)
    current_a: float = Field(ge=0.1, le=200)
    depression_kv: float = Field(ge=0, le=50)
    alpha: float = Field(gt=0, lt=3)
    beam_radius_mm: float = Field(ge=0.5, le=50)
    velocity_spread_pct: float = Field(0.0, ge=0, le=30)
    neutralisation_pct: float = Field(0.0, ge=0, le=100)
    b_cavity_t: float = Field(ge=0.5, le=15)
    b_gun_t: float = Field(ge=0.01, le=2)
    cathode_cavity_distance_mm: float = Field(ge=100, le=1000)
    mode_m: int = Field(ge=0, le=60)
    mode_p: int = Field(ge=1, le=40)
    cavity_radius_mm: float = Field(ge=2, le=60)
    cavity_length_mm: float = Field(ge=2, le=60)
    downtaper_deg: float = Field(ge=0.1, le=10)
    downtaper_length_mm: float = Field(ge=2, le=60)
    uptaper_deg: float = Field(ge=0.5, le=10)
    uptaper_length_mm: float = Field(ge=2, le=60)
    rounding_in_mm: float = Field(ge=0, le=20)
    rounding_out_mm: float = Field(ge=0, le=20)
    wall_loss_factor: float = Field(1.0, ge=1, le=5)
    insert_radius_mm: float | None = Field(None, ge=0.5, le=40)
    insert_ref_z_mm: float | None = Field(None, ge=0, le=200)
    insert_taper_start_mm: float | None = Field(None, ge=0, le=200)
    insert_taper_deg: float | None = Field(None, ge=-5, le=5)
    insert_rounding_mm: float | None = Field(None, ge=0, le=20)
    insert_groove_depth_mm: float | None = Field(None, ge=0, le=5)
    insert_groove_fraction: float | None = Field(None, ge=0, le=1)
    converter_loss_pct: float = Field(ge=0, le=50)
    converter_stray_pct: float = Field(ge=0, le=50)
    gaussian_content_pct: float = Field(ge=0, le=100)
    window_thickness_mm: float = Field(ge=0.1, le=10)
    window_eps_r: float = Field(ge=1, le=20)
    window_tan_delta_e5: float = Field(ge=0, le=1000)
    collector_depression_kv: float = Field(ge=0, le=100)

    @model_validator(mode="after")
    def _consistent(self):
        if self.tube is not None and self.tube not in presets():
            raise ValueError(f"unknown tube {self.tube!r}")
        coaxial = self.tube is not None and presets()[self.tube].params.insert_radius_m is not None
        given = [getattr(self, f) is not None for f in INSERT_FIELDS]
        if coaxial and not all(given):
            raise ValueError("a coaxial tube needs every insert field")
        if not coaxial and any(given):
            raise ValueError("insert fields apply to a coaxial tube only")
        if self.depression_kv >= self.voltage_kv / 2:
            raise ValueError("the depression must be less than half the accelerating voltage")
        if self.beam_radius_mm >= self.cavity_radius_mm:
            raise ValueError("the beam radius must be smaller than the cavity radius")
        if coaxial and self.insert_radius_mm >= self.beam_radius_mm:
            raise ValueError("the insert radius must be smaller than the beam radius")
        if self.b_gun_t >= self.b_cavity_t:
            raise ValueError("the cathode field must be lower than the cavity field")
        if self.rounding_in_mm > min(self.downtaper_length_mm, self.cavity_length_mm):
            raise ValueError("the input rounding must fit in the downtaper and the cylinder")
        if self.rounding_out_mm > min(self.uptaper_length_mm, self.cavity_length_mm):
            raise ValueError("the output rounding must fit in the cylinder and the uptaper")
        if self.rounding_in_mm / 2 + self.rounding_out_mm / 2 > self.cavity_length_mm:
            raise ValueError("the two roundings overlap in the cylindrical part")
        if self.converter_stray_pct > self.converter_loss_pct:
            raise ValueError("the stray radiation is part of the converter loss: it cannot exceed it")
        if self.collector_depression_kv >= self.voltage_kv:
            raise ValueError("the collector depression must be below the accelerating voltage")
        if self.alpha_from != "gun":        # the known point plays no part: one form, one run
            self.alpha_from = self.known_voltage_kv = self.known_current_a = None
            return self
        if self.tube not in VOLTAGE_RULES:
            raise ValueError("α from the gun: there is no gun model for this tube")
        p = presets()[self.tube].params
        if self.known_voltage_kv is None:
            self.known_voltage_kv = _form_value(p, "voltage_kv")
        if self.known_current_a is None:
            self.known_current_a = _form_value(p, "current_a")
        self._at_known_point()              # raises where the gun model does not reach
        resolve(self)
        return self

    def _at_known_point(self) -> "RunForm":
        """The known point as a form of its own, with the pitch factor typed."""
        return RunForm.model_validate({**self.model_dump(), "alpha_from": None,
                                       "voltage_kv": self.known_voltage_kv, "current_a": self.known_current_a})

    def to_params(self, name="custom") -> GyrotronParams:
        """The chain inputs: the tube's (or the hollow default) with the form's numbers."""
        base = presets()[self.tube].params if self.tube else GyrotronParams()
        values = {}
        for f, (param, scale) in FIELD_MAP.items():
            x = getattr(self, f)
            if x is None:
                continue
            # 350 mm -> 0.35 m, not 0.35000000000000003
            values[param] = x if scale == 1 else float(f"{x / scale:.12g}")
        return replace(base, name=name, **values)

    @classmethod
    def from_params(cls, p: GyrotronParams, tube: str | None = None) -> "RunForm":
        values = {}
        for f, (param, scale) in FIELD_MAP.items():
            x = getattr(p, param)
            if f in INSERT_FIELDS and p.insert_radius_m is None:
                continue
            values[f] = x if scale == 1 else round(x * scale, 6)
        return cls(tube=tube, **values)


PRESETS = {"w7x": W7X_TUBE}     # older URLs: /?preset=w7x


def preset_form(name=W7X_TUBE) -> RunForm:
    tube = PRESETS.get(name, name)
    return RunForm.from_params(presets()[tube].params, tube)


def parse(query: dict) -> tuple[RunForm | None, list]:
    """Validate a query dict. Returns (form, []) or (None, [(field, message), ...])."""
    try:
        return RunForm.model_validate(query), []
    except ValidationError as exc:
        errors = []
        for e in exc.errors(include_url=False, include_input=False):
            loc = ".".join(str(x) for x in e["loc"]) or "form"
            msg = e["msg"].removeprefix("Value error, ")
            errors.append((loc, msg))
        return None, errors


def resolve(form: RunForm) -> GyrotronParams | None:
    """The chain inputs with alpha and depression from the gun; None where they are typed."""
    if form.alpha_from != "gun":
        return None
    known = params_for(form._at_known_point())
    volts = float(f"{form.voltage_kv * 1e3:.12g}")
    p = carry(known, volts, form.current_a, VOLTAGE_RULES[form.tube])
    return p if p is known else replace(p, name=f"custom, from {presets()[form.tube].label}")


def gun_rows(form: RunForm, p: GyrotronParams) -> dict | None:
    """What the pages say about an alpha from the gun: the known point, the run's values, the basis."""
    if form.alpha_from != "gun":
        return None
    rule = VOLTAGE_RULES[form.tube]
    pr = presets()[form.tube].params
    of_preset = {f: _form_value(pr, f) for f in ("voltage_kv", "current_a", "alpha", "depression_kv")}
    # the preset's alpha, but said to be known somewhere else: most likely the two voltages mixed up
    moved = form.alpha == of_preset["alpha"] and (form.known_voltage_kv, form.known_current_a) != (
        of_preset["voltage_kv"], of_preset["current_a"])
    return dict(preset_point=of_preset if moved else None, known=dict(voltage_kv=form.known_voltage_kv, current_a=form.known_current_a, alpha=form.alpha,
                           depression_kv=form.depression_kv),
                run=dict(voltage_kv=form.voltage_kv, current_a=form.current_a, alpha=p.alpha,
                         depression_kv=round(p.depression_v / 1e3, 4)),
                perp_exponent=rule.perp_exponent, basis=rule.basis, current_note=rule.current_note,
                current_changed=form.current_a != form.known_current_a)


def params_for(form: RunForm) -> GyrotronParams:
    """The preset's own inputs when the numbers are the preset's (or its other
    pitch-factor reading), so the page can name the tube; otherwise a custom run."""
    if (carried := resolve(form)) is not None:
        return carried
    if form.tube is None:
        w7x = w7x_params()
        return w7x if form == RunForm.from_params(w7x) else form.to_params()
    pr = presets()[form.tube]
    for p in (pr.params, *pr.alternatives.values()):
        if form == RunForm.from_params(p, form.tube):
            return p
    return form.to_params(name=f"custom, from {pr.label}")


# Inputs that decide the cold cavity, that act only behind it, and that a comparison
# judges by itself (the cavity field) or that do not reach the interaction.
CAVITY_FIELDS = {"mode_m", "mode_p", "cavity_radius_mm", *TAPER_FIELDS, *INSERT_FIELDS}
OUTPUT_FIELDS = {name for key, _, fields in GROUPS if key == "output" for name, *_ in fields}
FIELD_ONLY = {"b_cavity_t", "b_gun_t", "cathode_cavity_distance_mm"}


def changed_inputs(p: GyrotronParams, tube: str) -> list[str]:
    """Form fields in which ``p`` differs from the tube's preset, or from its other
    pitch-factor reading where that is nearer, magnetic field aside."""
    pr = presets()[tube]
    run = {f: _form_value(p, f) for f in FIELD_MAP if f not in FIELD_ONLY}
    return min(([f for f, x in run.items() if x != _form_value(q, f)]
                for q in (pr.params, *pr.alternatives.values())), key=len)


def _form_value(p: GyrotronParams, f: str):
    param, scale = FIELD_MAP[f]
    x = getattr(p, param)
    return x if x is None else round(x * scale, 6)


def tube_of(p: GyrotronParams) -> tuple[str | None, str | None]:
    """(tube id, reading) of a preset's inputs (``catalogue.tube_of``)."""
    return catalogue.tube_of(p)


SPREAD_SHAPES = {"alpha": "Gaussian in α", "perp": "Gaussian in v⊥"}
ELECTRON_MODELS = {"slow": "slow-variable (Danly and Temkin)",
                   "relativistic": "relativistic, gyro-averaged (M8 P1)"}


def input_rows(pr: catalogue.Preset, cites) -> tuple[list[dict], list[dict]]:
    """The preset's inputs for the page, in form order, in form units, with the
    citation keys in each source replaced by numbers from ``cites``
    (a ``mugs.bibliography.Citations``); and the sources they cite."""
    rows = []
    for inp in pr.inputs.values():
        f = PARAM_FORM.get(inp.name)
        order = list(LABELS).index(f) if f else 10
        if inp.name == "cavity_profile_m":   # the digitised wall
            label, value = "Cavity wall", f"digitised, {len(inp.value)} points"
        elif inp.name == "spread_distribution":
            label = "Shape of the spread"
            value = SPREAD_SHAPES.get(inp.value, str(inp.value))
            order = list(LABELS).index("velocity_spread_pct") + 0.5
        elif inp.name == "electron_model":
            label = "Electron model (MUGS-3)"
            value = ELECTRON_MODELS.get(inp.value, str(inp.value))
            order = list(LABELS).index("velocity_spread_pct") + 0.6
        elif f is None:
            label, value = inp.name, str(inp.value)
        else:
            label, unit = LABELS[f]
            scale = FIELD_MAP[f][1]
            x = inp.value * scale
            value = f"{x:.6g} {unit}".strip()
        rows.append(dict(order=order, label=label, value=value,
                         kind=inp.kind, source=inp.source, affects=inp.affects))
    rows.sort(key=lambda r: r["order"])
    for r in rows:      # numbered in table order
        r["source_html"] = cites.link(r["source"], anchor="input-ref")
    return rows, cites.sources(_keys_in(rows))


def _keys_in(rows) -> set:
    from mugs.bibliography import _TOKEN, entries

    known = entries()
    return {t for r in rows for t in _TOKEN.findall(r["source"]) if t in known}


def tube_choices() -> list[tuple[str, list]]:
    """Drop-down groups (basis, [(id, label)]): measured, mixed, design."""
    order = {"measured": 0, "mixed": 1, "design": 2}
    groups: dict = {}
    for t, pr in presets().items():
        groups.setdefault(pr.basis, []).append((t, pr.label))
    return sorted(groups.items(), key=lambda g: order.get(g[0], 9))
