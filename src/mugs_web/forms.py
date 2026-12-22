"""The run form: user-facing units, physical bounds, conversion to GyrotronParams.

Only numbers and a preset name are accepted (ARCHITECTURE.md, Security). The
bounds keep inputs physical and runs short; the run timeout is the backstop.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from mugs.chain import GyrotronParams, w7x_params

# name -> (label, unit, step) for the form, in display order and groups
GROUPS = [
    ("Beam", [
        ("voltage_kv", "Accelerating voltage", "kV", "0.1"),
        ("current_a", "Beam current", "A", "0.1"),
        ("depression_kv", "Space-charge depression in the cavity", "kV", "0.1"),
        ("alpha", "Pitch factor α in the cavity", "", "0.01"),
        ("beam_radius_mm", "Guiding-centre radius in the cavity", "mm", "0.01"),
    ]),
    ("Magnet (invented two-coil set, tuned to these fields)", [
        ("b_cavity_t", "Field in the cavity", "T", "0.001"),
        ("b_gun_t", "Field at the cathode", "T", "0.001"),
        ("cathode_cavity_distance_mm", "Cathode to cavity centre", "mm", "1"),
    ]),
    ("Operating mode TEm,p", [
        ("mode_m", "Azimuthal index m", "", "1"),
        ("mode_p", "Radial index p", "", "1"),
    ]),
    ("Cavity", [
        ("cavity_radius_mm", "Radius of the cylindrical part", "mm", "0.001"),
        ("cavity_length_mm", "Length of the cylindrical part", "mm", "0.1"),
        ("downtaper_deg", "Downtaper angle", "deg", "0.1"),
        ("downtaper_length_mm", "Downtaper length", "mm", "0.1"),
        ("uptaper_deg", "Uptaper angle", "deg", "0.1"),
        ("uptaper_length_mm", "Uptaper length", "mm", "0.1"),
        ("rounding_in_mm", "Input corner rounding", "mm", "0.1"),
        ("rounding_out_mm", "Output corner rounding", "mm", "0.1"),
    ]),
    ("Converter, window and collector (assumed values, see the notes on each)", [
        ("converter_loss_pct", "Converter loss, uptaper to window", "%", "0.01"),
        ("converter_stray_pct", "… of which stray radiation", "%", "0.01"),
        ("gaussian_content_pct", "Gaussian content of the output beam", "%", "0.1"),
        ("window_thickness_mm", "Window disc thickness", "mm", "0.001"),
        ("window_eps_r", "Window relative permittivity ε_r", "", "0.01"),
        ("window_tan_delta_e5", "Window loss tangent tan δ", "×10⁻⁵", "0.01"),
        ("collector_depression_kv", "Collector depression (body to collector)", "kV", "0.1"),
    ]),
]


class RunForm(BaseModel):
    model_config = ConfigDict(extra="forbid")

    voltage_kv: float = Field(ge=1, le=200)
    current_a: float = Field(ge=0.1, le=200)
    depression_kv: float = Field(ge=0, le=50)
    alpha: float = Field(gt=0, lt=3)
    beam_radius_mm: float = Field(ge=0.5, le=50)
    b_cavity_t: float = Field(ge=0.5, le=15)
    b_gun_t: float = Field(ge=0.01, le=2)
    cathode_cavity_distance_mm: float = Field(ge=100, le=1000)
    mode_m: int = Field(ge=0, le=60)
    mode_p: int = Field(ge=1, le=20)
    cavity_radius_mm: float = Field(ge=2, le=60)
    cavity_length_mm: float = Field(ge=2, le=60)
    downtaper_deg: float = Field(ge=0.5, le=10)
    downtaper_length_mm: float = Field(ge=2, le=60)
    uptaper_deg: float = Field(ge=0.5, le=10)
    uptaper_length_mm: float = Field(ge=2, le=60)
    rounding_in_mm: float = Field(ge=0, le=20)
    rounding_out_mm: float = Field(ge=0, le=20)
    converter_loss_pct: float = Field(ge=0, le=50)
    converter_stray_pct: float = Field(ge=0, le=50)
    gaussian_content_pct: float = Field(ge=0, le=100)
    window_thickness_mm: float = Field(ge=0.1, le=10)
    window_eps_r: float = Field(ge=1, le=20)
    window_tan_delta_e5: float = Field(ge=0, le=1000)
    collector_depression_kv: float = Field(ge=0, le=100)

    @model_validator(mode="after")
    def _consistent(self):
        if self.depression_kv >= self.voltage_kv / 2:
            raise ValueError("the depression must be less than half the accelerating voltage")
        if self.beam_radius_mm >= self.cavity_radius_mm:
            raise ValueError("the beam radius must be smaller than the cavity radius")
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
        return self

    def to_params(self, name="custom") -> GyrotronParams:
        def mm(x):  # mm -> m without round-off noise (350 mm -> 0.35 m, not 0.35000000000000003)
            return float(f"{x * 1e-3:.12g}")

        def pct(x):
            return float(f"{x / 100:.12g}")

        return GyrotronParams(
            name=name,
            voltage_v=float(f"{self.voltage_kv * 1e3:.12g}"),
            current_a=self.current_a,
            depression_v=float(f"{self.depression_kv * 1e3:.12g}"),
            alpha=self.alpha,
            beam_radius_m=mm(self.beam_radius_mm),
            b_cavity_t=self.b_cavity_t,
            b_gun_t=self.b_gun_t,
            cathode_cavity_distance_m=mm(self.cathode_cavity_distance_mm),
            mode_m=self.mode_m,
            mode_p=self.mode_p,
            cavity_radius_m=mm(self.cavity_radius_mm),
            cavity_length_m=mm(self.cavity_length_mm),
            downtaper_deg=self.downtaper_deg,
            downtaper_length_m=mm(self.downtaper_length_mm),
            uptaper_deg=self.uptaper_deg,
            uptaper_length_m=mm(self.uptaper_length_mm),
            rounding_in_m=mm(self.rounding_in_mm),
            rounding_out_m=mm(self.rounding_out_mm),
            converter_loss=pct(self.converter_loss_pct),
            converter_stray=pct(self.converter_stray_pct),
            gaussian_content=pct(self.gaussian_content_pct),
            window_thickness_m=mm(self.window_thickness_mm),
            window_eps_r=self.window_eps_r,
            window_tan_delta=float(f"{self.window_tan_delta_e5 * 1e-5:.12g}"),
            collector_depression_v=float(f"{self.collector_depression_kv * 1e3:.12g}"),
        )

    @classmethod
    def from_params(cls, p: GyrotronParams) -> "RunForm":
        mm = 1e3
        return cls(
            voltage_kv=round(p.voltage_v / 1e3, 6),
            current_a=p.current_a,
            depression_kv=round(p.depression_v / 1e3, 6),
            alpha=p.alpha,
            beam_radius_mm=round(p.beam_radius_m * mm, 6),
            b_cavity_t=p.b_cavity_t,
            b_gun_t=p.b_gun_t,
            cathode_cavity_distance_mm=round(p.cathode_cavity_distance_m * mm, 6),
            mode_m=p.mode_m,
            mode_p=p.mode_p,
            cavity_radius_mm=round(p.cavity_radius_m * mm, 6),
            cavity_length_mm=round(p.cavity_length_m * mm, 6),
            downtaper_deg=p.downtaper_deg,
            downtaper_length_mm=round(p.downtaper_length_m * mm, 6),
            uptaper_deg=p.uptaper_deg,
            uptaper_length_mm=round(p.uptaper_length_m * mm, 6),
            rounding_in_mm=round(p.rounding_in_m * mm, 6),
            rounding_out_mm=round(p.rounding_out_m * mm, 6),
            converter_loss_pct=round(p.converter_loss * 100, 6),
            converter_stray_pct=round(p.converter_stray * 100, 6),
            gaussian_content_pct=round(p.gaussian_content * 100, 6),
            window_thickness_mm=round(p.window_thickness_m * mm, 6),
            window_eps_r=p.window_eps_r,
            window_tan_delta_e5=round(p.window_tan_delta * 1e5, 6),
            collector_depression_kv=round(p.collector_depression_v / 1e3, 6),
        )


PRESETS = {"w7x": w7x_params}


def preset_form(name="w7x") -> RunForm:
    return RunForm.from_params(PRESETS[name]())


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


def params_for(form: RunForm) -> GyrotronParams:
    """Named after the preset when the numbers are the preset's, so the page can
    say whether the W7-X comparison applies."""
    for name, make in PRESETS.items():
        preset = make()
        if form == RunForm.from_params(preset):
            return preset
    return form.to_params()
