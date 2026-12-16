"""Checks of tools/bib_todo.py on small synthetic entries."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import bib_todo  # noqa: E402


def entries(tmp_path, text):
    path = tmp_path / "t.bib"
    path.write_text(text, encoding="utf-8")
    return {e["key"]: bib_todo.issues(e) for e in bib_todo.read_entries(path)}


def test_no_doi_note_silences_missing_doi(tmp_path):
    got = entries(tmp_path, """
@misc{a, title = {A}, year = 2001, mugs_note = {Proceedings. No DOI.}, mugs_status = {abstract}}
@misc{b, title = {B}, year = 2001, mugs_note = {Proceedings.}, mugs_status = {abstract}}
""")
    assert got["a"] == []
    assert any("no DOI" in i for i in got["b"])


def test_placeholder_doi_is_flagged(tmp_path):
    got = entries(tmp_path, """
@misc{a, title = {A}, year = 2001, doi = {No-DOI}, mugs_status = {abstract}}
@misc{b, title = {B}, year = 2001, doi = {10.1063/5.0228801}, mugs_status = {abstract}}
""")
    assert any("not a DOI" in i for i in got["a"])
    assert got["b"] == []


def test_double_space_in_note_is_flagged(tmp_path):
    got = entries(tmp_path, """
@misc{a, title = {A}, year = 2001, doi = {10.1063/x}, mugs_note = {power  200 kW}, mugs_status = {abstract}}
@misc{b, title = {B}, year = 2001, doi = {10.1063/x}, mugs_note = {power about 200 kW}, mugs_status = {abstract}}
""")
    assert any("truncated" in i for i in got["a"])
    assert got["b"] == []
