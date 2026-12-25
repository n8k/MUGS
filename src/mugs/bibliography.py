"""Reference list entries in IEEE style, from the project bibliography.

Reads ``docs/references.bib`` (Zotero's auto-export) and ``docs/inbox/*.bib``
when the repository is there; the installed package carries one concatenated
copy (flake.nix copies it to ``src/mugs/references.bib``), as it does for the
catalogue. Only what a reference list needs is parsed: entry type, key and the
plain fields; ``mugs_*`` notes are ignored.

``ieee(key)`` gives one entry as HTML (journal and book titles in ``<i>``,
text escaped). An unknown key comes back as the key itself, so a page never
fails on a citation the bibliography does not have yet.
"""

from __future__ import annotations

import html
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_PACKAGED = Path(__file__).resolve().parent / "references.bib"

_ENTRY = re.compile(r"^@(\w+)\s*\{\s*([^,\s]+)\s*,", re.M)
_FIELD = re.compile(r"\s*(\w+)\s*=\s*")
_MONTHS = dict(jan="Jan.", feb="Feb.", mar="Mar.", apr="Apr.", may="May", jun="Jun.",
               jul="Jul.", aug="Aug.", sep="Sep.", oct="Oct.", nov="Nov.", dec="Dec.")
_ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303",
            "c": "\u0327", "v": "\u030c", "u": "\u0306", "=": "\u0304", ".": "\u0307",
            "H": "\u030b", "k": "\u0328"}
_LETTERS = {"o": "ø", "O": "Ø", "l": "ł", "L": "Ł", "ss": "ß", "ae": "æ", "AE": "Æ",
            "aa": "å", "AA": "Å", "i": "ı"}


def _sources() -> list[Path]:
    bib = _ROOT / "docs" / "references.bib"
    if bib.exists():
        return [bib, *sorted((_ROOT / "docs" / "inbox").glob("*.bib"))]
    return [_PACKAGED] if _PACKAGED.exists() else []


def _value(text: str, i: int) -> tuple[str, int]:
    """The field value starting at text[i] ({...}, "..." or a bare word)."""
    if text[i] in "{\"":
        close = "}" if text[i] == "{" else '"'
        depth, j = 0, i
        while j < len(text):
            c = text[j]
            if c == "\\":
                j += 2
                continue
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            if (close == "}" and depth == 0) or (close == '"' and c == '"' and j > i and depth == 0):
                return text[i + 1:j], j + 1
            j += 1
        return text[i + 1:], len(text)
    m = re.match(r"[^,}\s]+", text[i:])
    return (m.group(0) if m else ""), i + (m.end() if m else 0)


def parse(text: str) -> dict[str, dict]:
    """``{key: {"type": ..., field: raw value}}`` for every entry in ``text``."""
    out = {}
    starts = list(_ENTRY.finditer(text))
    for n, m in enumerate(starts):
        end = starts[n + 1].start() if n + 1 < len(starts) else len(text)
        body, i = text[m.end():end], 0
        fields = {"type": m.group(1).lower()}
        while True:
            f = _FIELD.match(body, i)
            if not f:
                break
            value, i = _value(body, f.end())
            fields[f.group(1).lower()] = value
            c = re.match(r"\s*,?", body[i:])
            i += c.end()
        out[m.group(2)] = fields
    return out


@lru_cache(maxsize=1)
def entries() -> dict[str, dict]:
    found = {}
    for path in _sources():
        found.update(parse(path.read_text(encoding="utf-8")))
    return found


def plain(value: str) -> str:
    """BibTeX text to plain Unicode: accents, escapes and protecting braces removed."""
    s = re.sub(r"\{\\relax\s+([^{}]*)\}", r"\1", value)
    s = re.sub(r"\\(emph|textit|textbf|textrm|textsc|mathrm|mathit|text)\s*\{", "{", s)
    s = re.sub(r"\\([" + re.escape("'`^\"~=.") + r"])\s*\{?(\w)\}?",
               lambda m: m.group(2) + _ACCENTS[m.group(1)], s)
    s = re.sub(r"\\([cvuHk])\s*\{(\w)\}", lambda m: m.group(2) + _ACCENTS[m.group(1)], s)
    s = re.sub(r"\\(ss|ae|AE|aa|AA|o|O|l|L|i)\b\s*", lambda m: _LETTERS[m.group(1)], s)
    s = s.replace("\\&", "&").replace("\\%", "%").replace("\\_", "_").replace("--", "–")
    s = s.replace("~", "\u00a0").replace("$", "")
    s = re.sub(r"\\[A-Za-z]+\s*", "", s).replace("{", "").replace("}", "")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", s).strip())


def _initials(given: str) -> str:
    parts = []
    given = re.sub(r"\.(?=[A-Za-z])", ". ", given)  # "J.P." -> "J. P."
    for word in re.split(r"\s+", given.strip()):
        hy = [p for p in word.split("-") if p]
        parts.append("-".join(p[0] + "." if not p.endswith(".") or len(p) > 2 else p for p in hy))
    return " ".join(parts)


def _name(name: str) -> str:
    name = name.strip()
    if name.lower() == "others":
        return "others"
    if "," in name:
        last, given = (p.strip() for p in name.split(",", 1))
    else:
        bits = name.split()
        last, given = bits[-1], " ".join(bits[:-1])
    return f"{_initials(given)} {last}".strip() if given else last


def authors(value: str) -> str:
    """IEEE author list: up to six names, otherwise the first and "et al." """
    names = [_name(plain(n)) for n in re.split(r"\s+and\s+", value) if n.strip()]
    etal = "others" in names
    names = [n for n in names if n != "others"]
    if etal or len(names) > 6:
        return f"{names[0]} et al."
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _pages(value: str) -> str:
    p = plain(value)
    return ("pp. " if "–" in p or "-" in p or "," in p else "p. ") + p.replace("-", "–")


def ieee(key: str) -> str:
    """One reference-list entry for ``key`` as HTML, IEEE style."""
    e = entries().get(key)
    if e is None:
        return html.escape(key)

    def f(name):
        return plain(e[name]) if e.get(name) else ""

    esc = html.escape
    kind = e["type"]
    who = authors(e["author"]) if e.get("author") else ""
    title = f("title")
    year = f("year")
    year = "" if year in ("n.d.", "") else year
    month = _MONTHS.get(f("month").lower()[:3], f("month"))
    date = " ".join(x for x in (month, year) if x)
    parts: list[str] = []
    where = ", ".join(x for x in (f("address"),) if x)

    if kind in ("book",):
        head = f"{esc(who)}, <i>{esc(title)}</i>" if who else f"<i>{esc(title)}</i>"
        if f("edition"):
            head += f", {esc(f('edition'))} ed"
        pub = ": ".join(x for x in (where, f("publisher")) if x)
        text = head + ". " + esc(", ".join(x for x in (pub, year) if x))
    else:
        head = f"{esc(who)}, “{esc(title)},”" if who else f"“{esc(title)},”"
        if kind == "article":
            parts = [f"<i>{esc(f('journal'))}</i>" if f("journal") else esc(f("publisher")),
                     f"vol. {esc(f('volume'))}" if f("volume") else "",
                     f"no. {esc(f('number'))}" if f("number") else "",
                     esc(_pages(e["pages"])) if e.get("pages") else "", esc(date)]
        elif kind in ("inproceedings", "incollection", "conference"):
            book = f"in <i>{esc(f('booktitle'))}</i>" if f("booktitle") else ""
            if kind == "incollection" and f("editor"):
                book += f", {esc(authors(e['editor']))}, Ed."
            pub = ": ".join(x for x in (where, f("publisher")) if x) if kind == "incollection" \
                else where
            parts = [book, esc(pub), esc(date),
                     f"ch. {esc(f('chapter'))}" if f("chapter") else "",
                     esc(_pages(e["pages"])) if e.get("pages") else ""]
        elif kind in ("phdthesis", "mastersthesis"):
            parts = ["Ph.D. dissertation" if kind == "phdthesis" else "M.S. thesis",
                     esc(f("school")), esc(where), esc(date)]
        elif kind in ("techreport", "report"):
            num = f"Tech. Rep. {f('number')}" if f("number") else "Tech. Rep."
            parts = [esc(f("institution")), esc(where), esc(num), esc(date)]
        else:  # misc, online and anything else
            parts = [esc(f("howpublished")), esc(f("publisher")), esc(date)]
        text = head + " " + ", ".join(x for x in parts if x)
    text = text.rstrip(",. ") + "."
    if e.get("doi"):
        doi = plain(e["doi"])
        text += f' doi: <a href="https://doi.org/{esc(doi)}">{esc(doi)}</a>.'
    elif e.get("url"):
        url = plain(e["url"])
        text += f' [Online]. Available: <a href="{esc(url)}">{esc(url)}</a>'
    elif e.get("eprinttype", "").lower() == "hdl" and e.get("eprint"):
        url = "https://hdl.handle.net/" + plain(e["eprint"])
        text += f' [Online]. Available: <a href="{esc(url)}">{esc(url)}</a>'
    return text


def split_keys(value: str) -> list[str]:
    """Citation keys in a catalogue ``cite`` value ("a; b" or "a, b")."""
    return [k for k in re.split(r"[;,\s]+", value or "") if k]


_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_:\-]*[A-Za-z0-9]")


class Citations:
    """Numbers sources in order of first use, so one page cites each source by one
    number: ``number(key)``, ``link(text)`` for free text that names keys, and
    ``sources()`` for the reference list."""

    def __init__(self, anchor: str = "ref"):
        self.anchor = anchor
        self.numbers: dict[str, int] = {}

    def number(self, key: str) -> int:
        return self.numbers.setdefault(key, len(self.numbers) + 1)

    def ref(self, key: str, anchor: str | None = None) -> str:
        n = self.number(key)
        return f'<a class="ref" href="#{anchor or self.anchor}-{n}">[{n}]</a>'

    def link(self, text: str, anchor: str | None = None) -> str:
        """``text`` escaped, with every citation key in it replaced by its number."""
        known = entries()
        out = _TOKEN.sub(lambda m: self.ref(m.group(0), anchor) if m.group(0) in known
                         else m.group(0), html.escape(text))
        return re.sub(r"(</a>);\s*(?=<a class=\"ref\")", r"\1, ", out)

    def sources(self, keys=None) -> list[dict]:
        """``[{"n", "key", "html"}]`` in number order, for all keys or only ``keys``."""
        wanted = self.numbers if keys is None else {k: self.numbers[k] for k in keys}
        return [dict(n=n, key=k, html=ieee(k)) for k, n in sorted(wanted.items(), key=lambda x: x[1])]
