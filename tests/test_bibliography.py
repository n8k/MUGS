"""Every cited key must exist in docs/references.bib, and every entry must
say how far it has been checked (mugs_status)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIB = ROOT / "docs" / "references.bib"
INBOX = ROOT / "docs" / "inbox"  # new sources not yet in Zotero, one <key>.bib per entry
STATUSES = {"fulltext", "summary", "abstract", "secondary", "textbook", "new"}

# Files that may cite sources by key, pandoc style: [@key] or [@a; @b]
CITING = [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md"), *ROOT.glob("research/*.md"),
          *ROOT.glob("src/mugs/*.py")]

ENTRY = re.compile(r"^@(\w+)\{([^,\s]+),", re.M)
CITE_GROUP = re.compile(r"\[(@[^\]]+)\]")
CITE_KEY = re.compile(r"@([A-Za-z0-9_:\-]+)")
INLINE_CODE = re.compile(r"`[^`\n]*`")


def inbox_files():
    return sorted(INBOX.glob("*.bib"))


def read_bib_text(path):
    """Text of a .bib file, or of every inbox file joined when path is INBOX."""
    if path == INBOX:
        return "\n".join(f.read_text(encoding="utf-8") for f in inbox_files())
    return path.read_text(encoding="utf-8") if path.exists() else ""


def bib_entries(path=BIB):
    text = read_bib_text(path)
    starts = [(m.start(), m.group(2)) for m in ENTRY.finditer(text)]
    entries = {}
    for i, (pos, key) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        entries[key] = text[pos:end]
    return entries


def cited_keys():
    found = {}
    for path in CITING:
        text = INLINE_CODE.sub("", path.read_text(encoding="utf-8"))  # `[@key]` examples
        for group in CITE_GROUP.findall(text):
            for key in CITE_KEY.findall(group):
                found.setdefault(key, set()).add(path.relative_to(ROOT).as_posix())
    return found


def all_entries():
    """Master + inbox: a key may be cited as soon as it is in either file."""
    return {**bib_entries(INBOX), **bib_entries(BIB)}


def test_bib_keys_unique():
    keys = []
    for path in (BIB, INBOX):
        keys += [m.group(2) for m in ENTRY.finditer(read_bib_text(path))]
    duplicates = {k for k in keys if keys.count(k) > 1}
    assert not duplicates, (
        f"duplicate bibliography keys (within or across master and inbox): {sorted(duplicates)}. "
        "Delete an inbox file once its entry has been imported into Zotero."
    )


def test_inbox_one_entry_per_file_named_by_key():
    bad = {}
    for f in inbox_files():
        keys = [m.group(2) for m in ENTRY.finditer(f.read_text(encoding="utf-8"))]
        if keys != [f.stem]:
            bad[f.name] = keys
    assert not bad, (
        f"each docs/inbox/<key>.bib must hold exactly one entry whose key is the file name: {bad}"
    )
    assert not (ROOT / "docs" / "references-inbox.bib").exists(), (
        "docs/references-inbox.bib was replaced by docs/inbox/<key>.bib files"
    )


def test_every_entry_has_a_check_status():
    bad = {}
    for key, body in all_entries().items():
        m = re.search(r"mugs_status\s*=\s*\{(\w+)\}", body)
        if not m or m.group(1) not in STATUSES:
            bad[key] = m.group(1) if m else None
    assert not bad, f"entries without a valid mugs_status: {bad}"


def test_every_cited_key_exists():
    known = set(all_entries())
    missing = {k: sorted(v) for k, v in cited_keys().items() if k not in known}
    assert not missing, (
        f"cited keys missing from docs/references.bib and docs/inbox/: {missing}"
    )


def test_something_is_cited():
    # Guards against the regex silently matching nothing.
    assert "novarese2025integrated" in cited_keys()


DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def test_doi_fields_are_dois():
    # A placeholder like "No-DOI" would print as a broken doi.org link in any
    # bibliography. Record "No DOI." in mugs_note instead (docs/BIBLIOGRAPHY.md).
    bad = {}
    for key, body in all_entries().items():
        m = re.search(r"^\s*doi\s*=\s*\{([^}]*)\}", body, re.M)
        if m and not DOI_RE.match(m.group(1).strip()):
            bad[key] = m.group(1)
    assert not bad, f"doi fields that are not DOIs: {bad}"


def test_reading_notes_name_their_citation_key():
    """Each research/NOTES_*.md states the source's citation key near the top,
    and that key exists in the bibliography."""
    keys = set(all_entries())
    notes = sorted(ROOT.glob("research/NOTES_*.md"))
    assert notes, "no reading notes found"
    for path in notes:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:10])
        found = re.findall(r"\*\*Citation keys?:\*\*\s*((?:`[^`]+`[,\s]*)+)", head)
        assert found, f"{path.name}: no '**Citation key:** `key`' line in the first 10 lines"
        for key in re.findall(r"`([^`]+)`", found[0]):
            assert key in keys, f"{path.name}: citation key {key!r} not in the bibliography"
