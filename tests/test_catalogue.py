"""catalogue.py (R20): chain presets from data/gyrotrons.toml."""

import re
import tomllib
from dataclasses import fields
from pathlib import Path

import pytest

from mugs import beam, catalogue, window
from mugs.chain import GyrotronParams, w7x_params

ROOT = Path(__file__).resolve().parents[1]

# PROJECT.md M7 (2): every complete catalogue entry today
PRESETS = {"th1507", "eu170-1995", "kit-demo-236", "mit-110-te22-6", "mit-110-te22-6-v2005",
           "fzk-coax-140", "fzk-coax-165", "fzk-coax-170", "ted-coax-170-2mw", "kit-demo-238",
           "mit-170-te28-8", "caep-140-te7-3", "mit-140-te2-3", "fzk-140-te22-6", "bveri-140-te22-6",
           "kit-dband-140-te22-8"}
PARAMS = {f.name for f in fields(GyrotronParams)} - {"name"}
TAPER = {"cavity_length_m", "downtaper_deg", "downtaper_length_m", "uptaper_deg",
         "uptaper_length_m", "rounding_in_m", "rounding_out_m"}
INSERT = {f for f in PARAMS if f.startswith("insert_")}


def test_complete_presets_are_the_m7_list():
    assert set(catalogue.complete_presets()) == PRESETS


def test_w7x_from_the_catalogue_is_the_reference_preset():
    # reference.W7X_140GHZ (validation code) and the catalogue entry agree
    assert catalogue.preset("th1507").params == w7x_params()


def test_incomplete_entry_names_what_is_missing():
    with pytest.raises(catalogue.Incomplete) as exc:
        catalogue.preset("th1507u")
    assert "cavity_length_m" in exc.value.missing
    with pytest.raises(KeyError):
        catalogue.preset("no-such-tube")


@pytest.mark.parametrize("tube", sorted(PRESETS))
def test_every_input_has_a_kind_and_a_source(tube):
    pr = catalogue.preset(tube)
    p = pr.params
    unused = ((INSERT if p.insert_radius_m is None else set())
              | (TAPER if p.cavity_profile_m is not None else {"cavity_profile_m"}))
    assert set(pr.inputs) == PARAMS - unused
    for i in pr.inputs.values():
        assert i.kind in (catalogue.PUBLISHED, catalogue.DERIVED, catalogue.ASSUMED)
        assert i.source and i.affects
        assert getattr(p, i.name) == i.value
    if pr.inputs["alpha"].kind == catalogue.ASSUMED:     # R20: the other reading too
        alt = pr.alternatives["alpha_before_depression"]
        assert alt.alpha > p.alpha


def test_published_inputs_cite_catalogue_sources():
    keys = set()
    for path in [ROOT / "docs" / "references.bib", *(ROOT / "docs" / "inbox").glob("*.bib")]:
        keys |= set(re.findall(r"@\w+\{([^,]+),", path.read_text(encoding="utf-8")))
    for tube in PRESETS:
        for i in catalogue.preset(tube).inputs.values():
            if i.kind == catalogue.PUBLISHED:
                cited = re.split(r"[;\s(]+", i.source)[0]
                assert cited in keys, (tube, i.name, i.source)


def test_axial_output_has_no_converter_loss():
    for tube in PRESETS:
        pr = catalogue.preset(tube)
        axial = catalogue.entries()[tube]["specs"].get("output_coupling") == "axial"
        assert axial == (tube in {"mit-110-te22-6", "mit-110-te22-6-v2005", "fzk-coax-140", "fzk-coax-165",
                                  "mit-170-te28-8", "mit-140-te2-3", "bveri-140-te22-6"})
        assert (pr.params.converter_loss == pr.params.converter_stray == 0.0) == axial, tube


def test_every_shown_result_says_how_it_is_compared():
    pytest.importorskip("fastapi")
    from mugs_web.app import PUBLISHED

    where = {key: scalars for key, _, scalars, *_ in PUBLISHED}
    for tube in PRESETS:
        spec = catalogue.entries()[tube]["specs"]
        refs = catalogue.references(tube)
        assert set(refs) == set(where) & set(spec), tube
        for key, ref in refs.items():
            assert ref.kind in (catalogue.MEASURED, catalogue.CALCULATED, catalogue.TARGET)
            if ref.kind == catalogue.TARGET:
                assert ref.at is None
            else:
                assert ref.at in where[key], (tube, key)


@pytest.mark.parametrize("tube", sorted(catalogue.OPEN_FIELD_T))
def test_presets_open_where_mugs_has_a_steady_state(tube):
    # the published field has none (research/NOTES_CATALOGUE.md); both readings of alpha
    from mugs.chain import run_chain

    pr = catalogue.preset(tube)
    assert pr.inputs["b_cavity_t"].kind == catalogue.ASSUMED
    assert f"{catalogue.entries()[tube]['specs']['b_cavity_t']:g} T" in pr.inputs["b_cavity_t"].source
    for p in (pr.params, *pr.alternatives.values()):
        s = run_chain(p, stages=("cavity", "interaction", "selfconsistent")).scalars
        assert s["sc_converged"] == 1 and s["sc_eta_el"] > 0.9 * s["sc_best_eta_el"]


def test_toml_holds_no_chain_default():
    # defaults live in catalogue.py, so the file never shows an invented number
    data = tomllib.loads(catalogue.PATH.read_text(encoding="utf-8"))
    for tube in PRESETS:
        spec = data[tube]["specs"]
        assert "converter_loss" not in spec and "window_eps_r" not in spec


def test_pitch_factor_conventions():
    # stated after depression: as published
    eu = catalogue.preset("eu170-1995")
    assert eu.inputs["alpha"].kind == catalogue.PUBLISHED and eu.params.alpha == 1.5
    assert not eu.alternatives
    # unstated: assumed after depression; MIT read before depression gives 1.55
    # (research/NOTES_ANDERSON_2004.md: 5.5 kV, 1.82 against 1.64 MW)
    mit = catalogue.preset("mit-110-te22-6")
    assert mit.inputs["alpha"].kind == catalogue.ASSUMED and mit.params.alpha == 1.4
    alt = mit.alternatives["alpha_before_depression"]
    assert alt.alpha == pytest.approx(1.55, abs=0.01)
    assert alt.depression_v > mit.params.depression_v      # slower beam, more space charge
    assert beam.alpha_after_depression(1.4, 96e3, 0.0) == pytest.approx(1.4)


def test_derived_inputs():
    kit = catalogue.preset("kit-demo-238")       # cathode 87.43 kV, 85.6 keV in the cavity
    assert kit.params.depression_v == pytest.approx(1830.0)
    assert kit.inputs["depression_v"].kind == catalogue.DERIVED
    fzk = catalogue.preset("fzk-coax-170")       # 75 grooves, 0.35 mm, at 7.86 mm
    assert fzk.params.insert_groove_fraction == pytest.approx(0.5315, abs=1e-4)
    assert fzk.params.b_gun_t == pytest.approx(6.67 / 34.8)      # published compression (piosczyk2006cmig)
    assert catalogue.preset("fzk-coax-140").params.b_gun_t == pytest.approx(catalogue.preset("fzk-coax-140").params.b_cavity_t / 24)
    # window: resonant at the operating frequency, near 1.80 mm
    order, f = window.nearest_resonance(170e9, fzk.params.window_thickness_m)
    assert (order, f) == (5, pytest.approx(170e9))
    # only the energy published (Kalaria): V = E + V_sc(V)
    k236 = catalogue.preset("kit-demo-236")
    assert k236.params.voltage_v - k236.params.depression_v == pytest.approx(61e3)
    assert k236.inputs["depression_v"].kind == catalogue.DERIVED
    # an unpublished collector depression is not invented
    assert fzk.params.collector_depression_v == 0.0
    assert catalogue.preset("th1507").params.collector_depression_v == 26.3e3


def test_own_converter_and_window_where_published():
    from mugs.window import slab

    pr = catalogue.preset("caep-140-te7-3")
    p = pr.params
    assert p.converter_loss == pytest.approx(0.086) and pr.inputs["converter_loss"].kind == catalogue.DERIVED
    assert (p.window_eps_r, p.window_tan_delta) == (4.7, 1.15e-3)
    # the paper's window: resonant at 140 GHz (5 half waves), 97.7 percent through
    assert slab(140e9, p.window_thickness_m, p.window_eps_r, p.window_tan_delta).transmitted == \
        pytest.approx(0.977, abs=0.003)
    # every other tube keeps diamond, whatever its window
    assert all(catalogue.preset(t).params.window_eps_r == window.DIAMOND_EPS_R
               for t in PRESETS - {"caep-140-te7-3"})


def test_filled_in_dimensions_are_not_called_published():
    pr = catalogue.preset("mit-140-te2-3")
    spec = catalogue.entries()["mit-140-te2-3"]["specs"]
    assert pr.inputs["cavity_radius_m"].kind == catalogue.DERIVED
    assert pr.inputs["downtaper_length_m"].kind == pr.inputs["uptaper_length_m"].kind == catalogue.ASSUMED
    assert spec["cavity_radius_m"] == 3.48e-3 and "cavity_downtaper_length_m" not in spec


def test_digitised_profiles_scale_to_the_published_radius():
    for tube, read in (("mit-110-te22-6", 19.806e-3), ("mit-110-te22-6-v2005", 19.794e-3)):
        pr = catalogue.preset(tube)
        table = pr.inputs["cavity_profile_m"].source.split("reference.")[1].split(",")[0]
        assert catalogue.profile_table(table)[1] == pytest.approx(read)
        radii = [r for _, r in pr.params.cavity_profile_m]
        assert max(set(radii), key=radii.count) == pytest.approx(19.80e-3)


def test_coaxial_space_charge_depression_against_kern():
    # Kern 1996: 1.6 kV with the insert, "over 10 kV" without (87 kV, 50 A, alpha 1.27)
    co = beam.space_charge_depression(87e3, 50.0, 1.27, 10e-3, 29.81e-3, inner_radius_m=8.13e-3)
    hollow = beam.space_charge_depression(87e3, 50.0, 1.27, 10e-3, 29.81e-3)
    assert co == pytest.approx(1.6e3, rel=0.05)
    assert hollow > 10e3


def test_versions_agree():
    from mugs import chain
    from mugs_web import __version__ as web

    py = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    nix = re.search(r'version = "([^"]+)";', (ROOT / "flake.nix").read_text()).group(1)
    assert py == nix == web == chain.__version__


def test_cold_frequency_of_every_preset():
    # cavity stage only (about 3 s a tube); cold value where published, else the
    # operating frequency (hot, within about 0.1 percent of the cold one)
    from mugs.chain import run_chain

    for tube in sorted(PRESETS):
        spec = catalogue.entries()[tube]["specs"]
        f_pub = spec.get("frequency_cold_hz", spec.get("frequency_hz"))
        s = run_chain(catalogue.preset(tube).params, stages=("cavity",)).scalars
        assert s["cavity_frequency_hz"] == pytest.approx(f_pub, rel=1e-3), tube
