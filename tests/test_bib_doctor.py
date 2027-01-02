"""tools/bib_doctor.py: the keys-must-not-vanish check and docs/removed-keys.txt."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("bib_doctor", ROOT / "tools" / "bib_doctor.py")
bib_doctor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bib_doctor)


def test_a_dropped_key_is_reported():
    assert bib_doctor.vanished({"a", "b", "c"}, {"a", "c"}, set()) == ["b"]


def test_a_listed_removal_and_a_move_from_the_inbox_are_allowed():
    # "c" moved from the inbox into references.bib: it is in the new set, so it is not lost.
    assert bib_doctor.vanished({"a", "b", "c"}, {"a", "c", "d"}, {"b"}) == []


def test_removed_keys_file_format():
    text = "# comment\n\nold2001key renamed to new2001key\n  other1999x duplicate of y\n"
    assert bib_doctor.removed_keys(text) == {"old2001key", "other1999x"}


def test_removed_keys_are_not_in_the_bibliography():
    """A key listed as removed but back in the bibliography is a stale line: delete it."""
    removed = bib_doctor.removed_keys((ROOT / "docs" / "removed-keys.txt").read_text(encoding="utf-8"))
    present = bib_doctor.keys_in((ROOT / "docs" / "references.bib").read_text(encoding="utf-8"))
    for f in (ROOT / "docs" / "inbox").glob("*.bib"):
        present |= bib_doctor.keys_in(f.read_text(encoding="utf-8"))
    assert not removed & present, sorted(removed & present)


def test_check_counts_repeated_keys_and_bare_entries(tmp_path):
    bib = tmp_path / "x.bib"
    bib.write_text("@article{a,\n  title = {T},\n  mugs_status = {new}\n}\n"
                   "@article{a,\n  title = {T},\n  mugs_status = {fulltext}\n}\n"
                   "@article{b,\n  title = {U}\n}\n", encoding="utf-8")
    assert bib_doctor.problems(bib) == 2
