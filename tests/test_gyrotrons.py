"""data/gyrotrons.toml: the gyrotron catalogue is well formed, cites real
sources, and every tex.mugs_gyrotron value in the bibliography is a known id."""

import re
import tomllib
from pathlib import Path

from test_bibliography import BIB, INBOX, all_entries, bib_entries

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data" / "gyrotrons.toml"
ID = re.compile(r"^[a-z0-9][a-z0-9.-]*$")
REQUIRED = {"names", "facility", "status", "basis"}
BASES = {"measured", "design", "mixed"}
NOTE_EXTRA = {"status", "general"}  # note keys allowed besides spec fields
GYROTRON_FIELD = re.compile(r"mugs_gyrotron\s*=\s*[{\"]([^}\"]*)[}\"]")


def load():
    data = tomllib.loads(CATALOGUE.read_text(encoding="utf-8"))
    fields = data.pop("fields")
    return fields, data


def test_ids_and_required_keys():
    _, tubes = load()
    assert tubes, "catalogue is empty"
    for tid, tube in tubes.items():
        assert ID.match(tid), f"id {tid!r}: lowercase letters, digits, '.', '-' only"
        missing = REQUIRED - tube.keys()
        assert not missing, f"{tid}: missing {sorted(missing)}"
        assert tube["basis"] in BASES, f"{tid}: basis must be one of {sorted(BASES)}"
        assert tube["names"], f"{tid}: give at least one name"


def test_spec_fields_are_defined():
    fields, tubes = load()
    for tid, tube in tubes.items():
        unknown = set(tube.get("specs", {})) - set(fields)
        assert not unknown, f"{tid}: fields not in [fields]: {sorted(unknown)}"
        bad_notes = set(tube.get("notes", {})) - set(fields) - NOTE_EXTRA
        assert not bad_notes, f"{tid}: notes for unknown fields: {sorted(bad_notes)}"


def test_compare_entries_are_well_formed():
    _, tubes = load()
    for tid, tube in tubes.items():
        for key, ref in tube.get("compare", {}).items():
            assert key in tube["specs"], f"{tid}.compare.{key}: no such spec"
            assert set(ref) <= {"kind", "at", "bound", "place", "b_t"}, f"{tid}.compare.{key}: {ref}"
            if "b_t" in ref:        # a measurement's own field
                assert (ref["kind"], ref["at"]) == ("measured", "point") and 0.1 < ref["b_t"] < 20
            assert ref.get("place", "cavity") == "cavity"
            assert ref["kind"] in {"measured", "calculated", "target"}
            assert ref.get("bound", "lower") == "lower"
            # a target is not a result: it is compared nowhere; a result says where
            assert (ref["kind"] == "target") == ("at" not in ref), f"{tid}.compare.{key}"
            assert ref.get("at", "cold") in {"cold", "point", "best"}


def test_every_spec_has_a_source_in_the_bibliography():
    _, tubes = load()
    keys = all_entries()
    for tid, tube in tubes.items():
        specs, cite = tube.get("specs", {}), tube.get("cite", {})
        extra = set(cite) - set(specs) - {"*"}
        assert not extra, f"{tid}: cite entries for absent fields: {sorted(extra)}"
        if specs:
            uncited = [f for f in specs if f not in cite] if "*" not in cite else []
            assert not uncited, f"{tid}: no source for {uncited} (add a '*' default)"
        for field, key in cite.items():
            for k in key.split(";"):
                assert k.strip() in keys, f"{tid}.{field}: unknown citation key {k.strip()!r}"


def test_bibliography_gyrotron_tags_are_known_ids():
    _, tubes = load()
    for path in (BIB, INBOX):
        for key, text in bib_entries(path).items():
            for value in GYROTRON_FIELD.findall(text):
                for tid in (v.strip() for v in value.split(";") if v.strip()):
                    assert tid in tubes, (
                        f"{path.relative_to(path.parents[1]).as_posix()} {key}: mugs_gyrotron {tid!r} is not an id in "
                        f"data/gyrotrons.toml"
                    )
