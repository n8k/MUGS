#!/usr/bin/env python3
"""Find what to fix in Zotero when docs/references.bib has repeated keys or entries without Extra.

Usage (from the repo root):
    python3 tools/bib_doctor.py                 # report on docs/references.bib, as Markdown
    python3 tools/bib_doctor.py path/to/file.bib
    python3 tools/bib_doctor.py --suggest clean.bib [--before old.bib] [--keys renames.txt]
    python3 tools/bib_doctor.py --check         # the report; exit 1 if there is anything to fix
    python3 tools/bib_doctor.py --vanished REV  # exit 1 if a key at git revision REV is gone

--vanished compares the keys of docs/references.bib and docs/inbox/ at REV (e.g. origin/main,
HEAD~1) with the working tree. A key may move from the inbox to references.bib; a key that
disappears from both fails, unless docs/removed-keys.txt lists it ("<key> <reason>"). This is
what catches an export that silently dropped entries.

--suggest writes one entry per key, for importing into an emptied Zotero library: for each repeated
key, the copy that equals the --before file's entry (or the fullest copy) with any missing fields
filled from the others, and the Extra of the most advanced copy with gyrotron tags joined; bare
entries are dropped when they repeat a listed paper and get a key and an abstract-status Extra
otherwise. --keys holds "oldkey newkey" lines to override proposed keys, or "oldkey -" to drop one.
Conflicts (different values for the same field) are printed to stderr.

docs/references.bib is written by Zotero (Better BibTeX auto-export), so nothing here edits it.
The report says, for the Zotero library:

  1. Keys carried by two or more items (pinned citation keys on duplicate items). For each, which
     copy has the most advanced mugs_status, what the copies disagree on, and the Extra to keep
     on the merged item (status and note from the most advanced copy, mugs_gyrotron joined).
     Copies are told apart by whether they carry an ISSN (the ones Zotero fills in from a DOI).
  2. Entries with no mugs_status: either another item for a paper already in the bibliography
     (same DOI or title: merge into it), or a new paper that needs a Citation Key and an Extra.

Stdlib only. Exits 0 except with --check or --vanished; tests/test_bibliography.py also
enforces unique keys and a status on every entry.
"""

from __future__ import annotations

import re
import sys
import unicodedata
import subprocess
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs" / "references.bib"
INBOX = ROOT / "docs" / "inbox"
REMOVED = ROOT / "docs" / "removed-keys.txt"
ENTRY = re.compile(r"^@(\w+)\s*\{\s*([^,\s]+)\s*,", re.M)
FIELD = re.compile(r"^\s+(\w+)\s*=\s*(.*?),?\s*$", re.M)
RANK = {"fulltext": 5, "summary": 4, "abstract": 3, "secondary": 2, "textbook": 1, "new": 0.5}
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
            "```", "tex.mugs_status: new",
            f"tex.mugs_note: New. {date.today().isoformat()}. Not read yet for MUGS.", "```", ""]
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


def raw_entries(text):
    """Entries as (key, type, [(field, raw value)]), keeping Better BibTeX's one-field-per-line text."""
    starts = [(m.start(), m.group(1), m.group(2)) for m in ENTRY.finditer(text)]
    out = []
    for i, (pos, kind, key) in enumerate(starts):
        body = text[pos:starts[i + 1][0] if i + 1 < len(starts) else len(text)]
        fields = [(k.lower(), v) for k, v in FIELD.findall(body)]
        out.append((key, kind, fields))
    return out


def render(key, kind, fields):
    return "@%s{%s,\n%s\n}\n" % (kind, key, ",\n".join(f"  {k} = {v}" for k, v in fields))


def suggest(path, out_path, before_path=None, renames=None):
    renames = renames or {}
    text = path.read_text(encoding="utf-8")
    raw = raw_entries(text)
    before = {k: dict(f) for k, _, f in raw_entries(before_path.read_text(encoding="utf-8"))} if before_path else {}
    parsed = entries(text)
    groups = defaultdict(list)
    for (key, kind, fields), e in zip(raw, parsed):
        groups[key].append((kind, fields, e))
    keyed_doi, keyed_title = {}, {}
    for key, copies in groups.items():
        if any(status(e) in RANK for _, _, e in copies):
            for _, _, e in copies:
                if unbrace(e["fields"].get("doi")):
                    keyed_doi.setdefault(unbrace(e["fields"]["doi"]).lower(), key)
                keyed_title.setdefault(norm_title(e["fields"].get("title")), key)
    result, conflicts, dropped, taken, seen_doi = {}, [], [], set(groups), {}
    for key, copies in groups.items():
        ranked = [c for c in copies if status(c[2]) in RANK]
        if ranked:
            base = next((c for c in copies if before.get(key) == dict(c[1])), None)
            base = base or max(copies, key=lambda c: len(c[1]))
            kind, fields = base[0], list(base[1])
            have = {k for k, _ in fields}
            for c in copies:
                if c is base or c[0] != kind:      # a report and its journal version: do not mix fields
                    continue
                for k, v in c[1]:
                    if k.startswith("mugs_"):
                        continue
                    if k not in have:
                        fields.append((k, v))
                        have.add(k)
                    elif dict(fields)[k] != v and k not in ("urldate", "langid", "month", "issn", "shorttitle"):
                        conflicts.append(f"{key}: {k} kept {dict(fields)[k][:60]!r}, other {v[:60]!r}")
            was = before.get(key, {})
            best = max(ranked, key=lambda c: (RANK[status(c[2])], dict(c[1]).get("mugs_note") == was.get("mugs_note"),
                                              len(unbrace(c[2]["fields"].get("mugs_note")))))
            gyro = []
            for c in [best] + [c for c in ranked if c is not best]:
                gyro += [t for t in tags(c[2]) if t not in gyro]
            fields = [(k, v) for k, v in fields if not k.startswith("mugs_")]
            if gyro:
                fields.append(("mugs_gyrotron", "{" + "; ".join(gyro) + "}"))
            for k in ("mugs_note", "mugs_status"):
                v = dict(best[1]).get(k)
                if v:
                    fields.append((k, v))
            result[key] = (kind, fields)
            continue
        for kind, fields, e in copies:
            doi = unbrace(e["fields"].get("doi")).lower()
            hit = (keyed_doi.get(doi) if doi else None) or keyed_title.get(norm_title(e["fields"].get("title")))
            if renames.get(key) == "-":
                dropped.append(f"{key}: dropped (--keys)")
                continue
            if hit:
                dropped.append(f"{key}: same paper as {hit}")
                continue
            if doi and doi in seen_doi:
                dropped.append(f"{key}: same DOI as {seen_doi[doi]}")
                continue
            new_key = renames.get(key) or proposed_key(e, taken)
            taken.add(new_key)
            seen_doi[doi] = key
            fields = [(k, v) for k, v in fields if k != "author"] if odd_authors(unbrace(e["fields"].get("author"))) else list(fields)
            if len(fields) != len(e["fields"]) and "author" not in dict(fields):
                names = [n.split(", ")[0] for n in unbrace(e["fields"]["author"]).split(" and ")]
                fields.insert(1, ("author", "{" + " and ".join(fix_name(n) for n in names) + "}"))
            fields += [("mugs_note", "{New. %s. Not read yet for MUGS.}" % date.today().isoformat()),
                       ("mugs_status", "{new}")]
            result[new_key] = (kind, fields)
    out_path.write_text("\n".join(render(k, *result[k]) for k in sorted(result)), encoding="utf-8")
    for line in conflicts + dropped:
        print(line, file=sys.stderr)
    print(f"{len(result)} entries written to {out_path}; {len(conflicts)} conflicts, {len(dropped)} dropped",
          file=sys.stderr)


def fix_name(name):
    """'Given Family' to 'Family, Given'."""
    parts = name.strip().split(" ")
    return name if len(parts) < 2 else f"{parts[-1]}, {' '.join(parts[:-1])}"


def keys_in(text):
    return {m.group(2) for m in ENTRY.finditer(text)}


def removed_keys(text):
    """Keys listed in docs/removed-keys.txt: the first word of each non-comment line."""
    return {line.split()[0] for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")}


def vanished(old_keys, new_keys, removed):
    """Keys that were in the bibliography (master or inbox) and are in neither now, unexplained."""
    return sorted(set(old_keys) - set(new_keys) - set(removed))


def git_text(rev, path):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True,
                          text=True, check=True).stdout


def git_inbox_keys(rev):
    names = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", rev, "docs/inbox/"],
                           capture_output=True, text=True, check=True).stdout.split()
    return set().union(*[keys_in(git_text(rev, n)) for n in names if n.endswith(".bib")])


def check_vanished(rev):
    old = keys_in(git_text(rev, "docs/references.bib")) | git_inbox_keys(rev)
    new = keys_in(MASTER.read_text(encoding="utf-8"))
    for f in sorted(INBOX.glob("*.bib")):
        new |= keys_in(f.read_text(encoding="utf-8"))
    removed = removed_keys(REMOVED.read_text(encoding="utf-8")) if REMOVED.exists() else set()
    lost = vanished(old, new, removed)
    if lost:
        print(f"{len(lost)} keys at {rev} are gone from docs/references.bib and docs/inbox/ "
              f"(a partial or broken Zotero export?): {', '.join(lost)}. If that was intended, list "
              "them in docs/removed-keys.txt.")
        return 1
    print(f"no keys lost since {rev} ({len(old)} then, {len(new)} now)")
    return 0


def problems(path):
    items = entries(path.read_text(encoding="utf-8"))
    counts = defaultdict(int)
    for e in items:
        counts[e["key"]] += 1
    return sum(1 for n in counts.values() if n > 1) + sum(1 for e in items if status(e) not in RANK)


def main(argv):
    args = argv[1:]
    if "--suggest" in args:
        i = args.index("--suggest")
        out = Path(args[i + 1])
        before = Path(args[args.index("--before") + 1]) if "--before" in args else None
        renames = {}
        if "--keys" in args:
            for line in Path(args[args.index("--keys") + 1]).read_text().splitlines():
                if line.strip() and not line.startswith("#"):
                    old, new = line.split()
                    renames[old] = new
        used = {i, i + 1} | {args.index(o) + d for o in ("--before", "--keys") if o in args for d in (0, 1)}
        rest = [a for j, a in enumerate(args) if j not in used]
        suggest(Path(rest[0]) if rest else MASTER, out, before, renames)
        return 0
    if "--vanished" in args:
        return check_vanished(args[args.index("--vanished") + 1])
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    path = Path(args[0]) if args else MASTER
    if check:
        n = problems(path)
        if n:
            sys.stdout.write(report(path))
        print(f"{n} problems in {path.name}" if n else f"{path.name}: no repeated keys, every entry has a status")
        return 1 if n else 0
    sys.stdout.write(report(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
