#!/usr/bin/env python3
"""Find what to fix in Zotero when docs/references.bib has repeated keys or entries without Extra.

Usage (from the repo root):
    python3 tools/bib_doctor.py                 # report on docs/references.bib, as Markdown
    python3 tools/bib_doctor.py path/to/file.bib

docs/references.bib is written by Zotero (Better BibTeX auto-export), so nothing here edits it.
The report says, for the Zotero library:

  1. Keys carried by two or more items (pinned citation keys on duplicate items). For each, which
     copy has the most advanced mugs_status, what the copies disagree on, and the Extra to keep
     on the merged item (status and note from the most advanced copy, mugs_gyrotron joined).
     Copies are told apart by whether they carry an ISSN (the ones Zotero fills in from a DOI).
  2. Entries with no mugs_status: either another item for a paper already in the bibliography
     (same DOI or title: merge into it), or a new paper that needs a Citation Key and an Extra.

Stdlib only; always exits 0. tests/test_bibliography.py is what enforces correctness.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs" / "references.bib"
ENTRY = re.compile(r"^@(\w+)\s*\{\s*([^,\s]+)\s*,", re.M)
FIELD = re.compile(r"^\s+(\w+)\s*=\s*(.*?),?\s*$", re.M)
RANK = {"fulltext": 5, "summary": 4, "abstract": 3, "secondary": 2, "textbook": 1}
STOP = {"a", "an", "the", "of", "on", "in", "for", "and", "with", "to", "at", "by", "from", "its",
        "using", "via", "new", "study", "studies", "investigation", "investigations", "development",
        "design", "theory", "results", "recent", "first", "high", "power", "gyrotron", "gyrotrons",
        "ghz", "thz", "band", "sub"}


def entries(text):
    starts = [(m.start(), m.group(1), m.group(2)) for m in ENTRY.finditer(text)]
    out = []
    for i, (pos, kind, key) in enumerate(starts):
        body = text[pos:starts[i + 1][0] if i + 1 < len(starts) else len(text)]
        fields = {k.lower(): v.strip() for k, v in FIELD.findall(body)}
        out.append({"key": key, "type": kind, "fields": fields})
    return out


def unbrace(value):
    return re.sub(r"[{}]", "", value or "").strip()


def norm_title(value):
    text = unicodedata.normalize("NFKD", unbrace(value)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", text)[:60]


def status(entry):
    return unbrace(entry["fields"].get("mugs_status"))


def tags(entry):
    return [t.strip() for t in unbrace(entry["fields"].get("mugs_gyrotron")).split(";") if t.strip()]


def extra_block(best, gyrotrons):
    f = best["fields"]
    lines = [f"tex.mugs_status: {status(best)}"]
    if gyrotrons:
        lines.append("tex.mugs_gyrotron: " + "; ".join(gyrotrons))
    note = unbrace(f.get("mugs_note")).replace("\\_", "_").replace("\\&", "&")
    if note:
        lines.append(f"tex.mugs_note: {note}")
    return "\n".join(lines)


def label(entry):
    return "copy with ISSN" if "issn" in entry["fields"] else "copy without ISSN"


def proposed_key(entry, taken):
    f = entry["fields"]
    first = unbrace(f.get("author")).split(" and ")[0]
    surname = first.split(",")[0] if "," in first else first.split(" ")[-1]
    surname = re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", surname).encode("ascii", "ignore")
                     .decode().lower()) or "anon"
    year = re.sub(r"\D", "", unbrace(f.get("year")))[:4] or "nd"
    words = [w for w in re.findall(r"[a-z]+", re.sub(r"\\\w+", " ", unbrace(f.get("title"))).lower())
             if w not in STOP and len(w) > 2]
    key = surname + year + (words[0] if words else "")
    base, n = key, 0
    while key in taken:
        n += 1
        key = f"{base}{'bcdefgh'[n - 1]}"
    taken.add(key)
    return key


def odd_authors(authors):
    """True when names look mangled: 'Given Family, Given Family' or several names split by commas."""
    names = authors.split(" and ")
    doubled = any(len(p := n.split(", ")) == 2 and p[0] == p[1] for n in names)
    return doubled or (len(names) == 1 and authors.count(",") > 1)


def report(path):
    items = entries(path.read_text(encoding="utf-8"))
    by_key = defaultdict(list)
    for e in items:
        by_key[e["key"]].append(e)
    keyed = [e for e in items if status(e) in RANK]
    by_doi, by_title = defaultdict(set), defaultdict(set)
    for e in keyed:
        doi = unbrace(e["fields"].get("doi")).lower()
        if doi:
            by_doi[doi].add(e["key"])
        by_title[norm_title(e["fields"].get("title"))].add(e["key"])

    out = [f"# Bibliography check: {path.name}", "",
           f"{len(items)} entries, {len(by_key)} keys."]

    repeated = {k: v for k, v in by_key.items() if len(v) > 1}
    out += ["", f"## 1. Keys on more than one item ({len(repeated)})", "",
            "Merge the items in Zotero (Duplicate Items). Keep the Extra shown (from the most advanced",
            "copy, gyrotron tags joined). Keep the Citation Key. Other fields: keep the fuller copy.", ""]
    for key in sorted(repeated):
        copies = repeated[key]
        best = max(copies, key=lambda e: (RANK.get(status(e), 0), len(unbrace(e["fields"].get("mugs_note")))))
        gyro = []
        for c in [best] + [c for c in copies if c is not best]:
            gyro += [t for t in tags(c) if t not in gyro]
        differ = sorted({f for c in copies for f in c["fields"] if f.startswith("mugs_")
                         and len({unbrace(x["fields"].get(f)) for x in copies}) > 1})
        states = ", ".join(f"{label(c)}: {status(c) or 'none'}" for c in copies)
        out.append(f"### `{key}` ({len(copies)} items: {states})")
        if differ:
            out.append(f"Extra differs in: {', '.join(differ)}. Best: the {label(best)}.")
        else:
            out.append("Extra is the same on every copy.")
        out += ["```", extra_block(best, gyro), "```", ""]

    bare = [e for e in items if status(e) not in RANK]
    taken = set(by_key)
    dupes, new = [], []
    for e in bare:
        doi = unbrace(e["fields"].get("doi")).lower()
        hit = (by_doi.get(doi) if doi else None) or by_title.get(norm_title(e["fields"].get("title")))
        (dupes if hit else new).append((e, sorted(hit or [])))
    out += ["", f"## 2. Entries with no mugs_status ({len(bare)})", "",
            f"### Another item for a paper already listed ({len(dupes)}): merge into the existing key", ""]
    for e, hit in dupes:
        out.append(f"- `{e['key']}` → `{', '.join(hit)}` (doi {unbrace(e['fields'].get('doi')) or 'none'})")
    out += ["", f"### New papers ({len(new)}): set the Citation Key and Extra", "",
            "Proposed keys are first author, year and a title word: change any you like. Extra for each:",
            "```", "tex.mugs_status: abstract",
            "tex.mugs_note: Added by DOI (registered data). Not read for MUGS.", "```", ""]
    seen_doi = {}
    for e, _ in new:
        doi = unbrace(e["fields"].get("doi")).lower()
        if doi and doi in seen_doi:
            out.append(f"- `{e['key']}`: a second item for the same DOI as `{seen_doi[doi]}`; merge them.")
            continue
        seen_doi[doi] = e["key"]
        key = proposed_key(e, taken)
        title = unbrace(e["fields"].get("title"))
        out += [f"- `{e['key']}` → **`{key}`**: {title} ({unbrace(e['fields'].get('year'))}, "
                f"doi {unbrace(e['fields'].get('doi')) or 'none'})"]
        if odd_authors(unbrace(e["fields"].get("author"))):
            out.append("  - check the authors in Zotero: names repeated or joined by commas")
    return "\n".join(out) + "\n"


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else MASTER
    sys.stdout.write(report(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
