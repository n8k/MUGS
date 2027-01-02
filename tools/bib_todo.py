#!/usr/bin/env python3
"""List what is still unverified in the MUGS bibliography.

Usage (from the repo root):
    python3 tools/bib_todo.py            # checklist of open items
    python3 tools/bib_todo.py --summary  # counts only

Reads docs/references.bib and docs/inbox/*.bib (stdlib only) and
reports, per entry:
  - fields containing "to verify", and a missing/"n.d." year;
  - no DOI (the easiest way to complete an entry is Zotero's
    "Add Item by Identifier" with the DOI), unless the note says "No DOI"
    (checked: the source has none);
  - a DOI field that is not a DOI (e.g. "No-DOI");
  - notes with a double space: the sign of a "~" or "%" that Zotero/Better
    BibTeX swallowed, truncating the note;
  - its mugs_status, so unread sources stand out;
  - entries still waiting in the inbox to be imported into Zotero.

Always exits 0: this is a to-do list, not a test. The bibliography test
(tests/test_bibliography.py) is what enforces correctness.
"""

from __future__ import annotations

import argparse
import re
import signal
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs" / "references.bib"
INBOX = ROOT / "docs" / "inbox"  # one <key>.bib per entry

ENTRY_START = re.compile(r"^@(\w+)\s*\{\s*([^,\s]+)\s*,", re.MULTILINE)
STATUS_ORDER = ["fulltext", "summary", "abstract", "secondary", "new", "textbook", "missing"]
# Checklist order: least-checked sources first, textbooks last.
CHECK_RANK = {"missing": 0, "new": 0.5, "secondary": 1, "abstract": 2, "summary": 3, "fulltext": 4, "textbook": 5}
NO_DOI_NEEDED = {"book"}  # textbooks are cited by edition, not DOI
# A DOI always starts with "10." followed by a registrant code and a slash.
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def parse_fields(body: str, raw: bool = False) -> dict[str, str]:
    """Parse `name = {value}` / `name = "value"` / `name = 123` pairs, brace-aware.

    Values are whitespace-normalised unless raw=True (raw keeps double spaces,
    which the truncation check needs).
    """
    fields: dict[str, str] = {}
    i, n = 0, len(body)
    name_re = re.compile(r"\s*,?\s*([A-Za-z_][\w\-]*)\s*=\s*")
    while i < n:
        m = name_re.match(body, i)
        if not m:
            i += 1
            continue
        name, i = m.group(1).lower(), m.end()
        if i < n and body[i] == "{":
            depth, j = 0, i
            while j < n:
                if body[j] == "{":
                    depth += 1
                elif body[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            value, i = body[i + 1:j], j + 1
        elif i < n and body[i] == '"':
            j = body.find('"', i + 1)
            j = n if j < 0 else j
            value, i = body[i + 1:j], j + 1
        else:
            j = i
            while j < n and body[j] not in ",\n}":
                j += 1
            value, i = body[i:j].strip(), j
        fields[name] = value if raw else " ".join(value.split())
    return fields


def read_entries(path: Path) -> list[dict]:
    if path.is_dir():  # the inbox: one <key>.bib per entry
        return [e for f in sorted(path.glob("*.bib")) for e in read_entries(f)]
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    starts = list(ENTRY_START.finditer(text))
    entries = []
    for k, m in enumerate(starts):
        end = starts[k + 1].start() if k + 1 < len(starts) else len(text)
        body = text[m.end():end]
        body = body[: body.rfind("}")] if "}" in body else body
        entries.append({"type": m.group(1).lower(), "key": m.group(2),
                        "fields": parse_fields(body), "raw": parse_fields(body, raw=True),
                        "file": path.name})
    return entries


def issues(entry: dict) -> list[str]:
    f = entry["fields"]
    out = []
    unverified = sorted(name for name, v in f.items()
                        if "to verify" in v.lower() and name != "mugs_note")
    if unverified:
        out.append("to verify: " + ", ".join(unverified))
    if "to verify" in f.get("mugs_note", "").lower():
        out.append("note says: " + f["mugs_note"])
    if f.get("year", "n.d.").lower() in ("", "n.d."):
        out.append("year missing (n.d.)")
    note = f.get("mugs_note", "")
    if "doi" in f:
        if not DOI_RE.match(f["doi"]):
            out.append(f"DOI field is not a DOI: {f['doi']!r} "
                       "(clear it; record 'No DOI.' in the note instead)")
    elif entry["type"] not in NO_DOI_NEEDED and "no doi" not in note.lower():
        out.append("no DOI (add 'No DOI.' to the note once checked)")
    raw_note = entry.get("raw", {}).get("mugs_note", "")
    if "  " in raw_note.replace("\n", " "):
        i = raw_note.index("  ")
        out.append("note looks truncated (double space; a '~' or '%' was probably "
                   f"swallowed): ...{' '.join(raw_note[max(0, i - 30):i].split())}  "
                   f"{' '.join(raw_note[i:i + 20].split())}...")
    return out


def title(entry: dict) -> str:
    return entry["fields"].get("title", "?").replace("{", "").replace("}", "")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--summary", action="store_true", help="print counts only")
    args = ap.parse_args(argv)

    master, inbox = read_entries(MASTER), read_entries(INBOX)
    status = Counter(e["fields"].get("mugs_status", "missing") for e in master)
    open_items = [(e, issues(e)) for e in master]
    open_items = [(e, i) for e, i in open_items if i]

    print(f"{MASTER.relative_to(ROOT)}: {len(master)} entries; "
          f"{len(open_items)} with open items; {len(inbox)} waiting in the inbox")
    print("mugs_status: " + ", ".join(f"{s} {status[s]}" for s in STATUS_ORDER if status[s]))
    if args.summary:
        return 0

    if inbox:
        print(f"\nTo import into Zotero (File > Import a file from {INBOX.relative_to(ROOT)}/,"
              " then delete it):")
        for e in inbox:
            print(f"  [ ] {e['key']}: {title(e)}")

    print("\nTo verify (least-checked first):")
    open_items.sort(key=lambda ei: (CHECK_RANK.get(ei[0]["fields"].get("mugs_status",
                                                                        "missing"), 0),
                                    ei[0]["key"]))
    for e, problems in open_items:
        st = e["fields"].get("mugs_status", "missing")
        print(f"  [ ] {e['key']} ({st}) — {title(e)}")
        for p in problems:
            print(f"        - {p}")
    return 0


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):  # allow `| head` without a traceback
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
