# MUGS — Bibliography

How sources are recorded, cited and checked in MUGS.

## Files

| File | What it is | Who edits it |
|---|---|---|
| `docs/references.bib` | The master bibliography: one entry per source | **Zotero only** (Better BibTeX auto-export). Never by hand: hand edits are overwritten on the next export. |
| `docs/references-inbox.bib` | New sources waiting to be imported into Zotero | Anyone (you, Claude, other tools). Emptied as entries are imported. |
| `research/*.md` | Annotated reading lists and notes | By hand; cite entries by key |
| `tests/test_bibliography.py` | Checks every cited key exists, keys are unique, every entry has a `mugs_status` | — |
| `tools/bib_todo.py` | Checklist of what is still unverified | — |

## Citing

Cite by key everywhere, pandoc style:

- Markdown: `[@key]` or `[@key1; @key2]`
- Python comments and docstrings: `[@key]`

A key may be cited as soon as its entry is in the master file **or** the
inbox. The test fails on any cited key that is in neither.

## Custom fields

BibTeX/biber ignore these; MUGS uses them.

**`mugs_status`** — how far the source has actually been checked:

| Value | Meaning |
|---|---|
| `fulltext` | Read in full by a human |
| `summary` | Full text processed through a tool summary, not read line by line |
| `abstract` | Abstract, conference snippet or search excerpt only |
| `secondary` | Known only from another source or a reading list; not opened |
| `textbook` | Standard reference text, cited for general background |

Upgrade the status whenever a source is actually read. A number used as a
benchmark should come from a `fulltext` source eventually.

**`mugs_note`** — what MUGS uses the source for, and anything still to verify.

Fields containing `to verify`, and `year = {n.d.}`, mark incomplete entries.

## In Zotero

The fields above live in each item's **Extra** field, one per line:

```
Citation Key: dammertz2002tps
tex.mugs_status: abstract
tex.mugs_note: Efficiency ~30 % without, ~50 % with depression
```

Better BibTeX exports `Citation Key` as the entry key and `tex.<name>` lines
as `<name>` fields. **Check this on the first export** (unverified in this
setup): the bibliography test fails if keys or `mugs_status` are lost.

## Workflow

### One-time setup

1. Install Zotero and the Better BibTeX plugin.
2. File → Import → `docs/references.bib`, into a collection named **MUGS**.
   Spot-check a few items: the citation key and the `tex.mugs_*` lines should
   be in Extra.
3. Right-click the MUGS collection → Export Collection → format
   **Better BibTeX**, tick **Keep updated**, and save over
   `docs/references.bib` in your checkout.
4. Run the checks below and commit. The first export reorders entries and
   drops the old section comments; that is expected.

### Verifying an entry

1. `python3 tools/bib_todo.py` lists open items, least-checked first.
2. Find the source's DOI (journal page, ResearchGate, institutional
   repository).
3. Zotero: **Add Item by Identifier** (magic wand) with the DOI. Without
   Zotero: `curl -sLH "Accept: application/x-bibtex" https://doi.org/<DOI>`.
4. Zotero → **Duplicate Items** → merge the new item into the old one. Keep
   the new metadata; make sure Extra still has `Citation Key` and the
   `tex.mugs_*` lines. Remove `to verify` from the note once resolved.
5. If you read the full text, set `tex.mugs_status: fulltext`.

### Adding a new source

1. Add the entry to `docs/references-inbox.bib` with a key and
   `mugs_status` (it can be cited immediately).
2. Zotero: File → Import → `docs/references-inbox.bib` into the MUGS
   collection; check the key and `tex.mugs_*` lines.
3. Delete the imported entries from the inbox **in the same commit** that
   brings them into `docs/references.bib` (otherwise the test reports a
   duplicate key).

### Syncing to the repo

Auto-export has already rewritten `docs/references.bib`; review and commit:

```bash
git diff docs/references.bib docs/references-inbox.bib
nix develop .#ci -c pytest tests/test_bibliography.py
python3 tools/bib_todo.py --summary
git commit -m "Bibliography: <what changed>" docs/references.bib docs/references-inbox.bib
git push
```

### Changing a citation key

Avoid it. If you must, change it in Zotero **and** in every document that
cites it in the same commit; the test lists any key left behind.
