# MUGS — Bibliography

How sources are recorded, cited and checked in MUGS.

## Files

| File | What it is | Who edits it |
|---|---|---|
| `docs/references.bib` | The master bibliography: one entry per source | **Zotero only** (Better BibTeX auto-export). Never by hand: hand edits are overwritten on the next export. |
| `docs/inbox/<key>.bib` | New sources waiting to be imported into Zotero, one file per entry, named by citation key | Anyone (you, Claude, other tools) adds files; a file is deleted once its entry is imported. |
| `research/*.md` | Annotated reading lists and notes | By hand; cite entries by key |
| `tests/test_bibliography.py` | Checks every cited key exists, keys are unique, every entry has a `mugs_status` | — |
| `docs/removed-keys.txt` | Keys deliberately removed from the bibliography, one `<key> <reason>` per line | By hand, in the commit that removes or renames a key |
| `tools/bib_todo.py` | Checklist of what is still unverified | — |
| `tools/bib_doctor.py` | What to fix in Zotero: repeated keys, entries without Extra, lost keys; can suggest a clean file | — |

## Citing

Cite by key everywhere, pandoc style:

- Markdown: `[@key]` or `[@key1; @key2]`
- Python comments and docstrings: `[@key]`

A key may be cited as soon as its entry is in the master file **or** the
inbox. The test fails on any cited key that is in neither.

Reading notes go in `research/NOTES_<AUTHOR>_<YEAR>.md`, titled "Notes on …",
with a `**Citation key:** `key`` line within the first 10 lines (several keys
allowed, comma-separated). A test checks the line exists and each key is in
the bibliography.

## Custom fields

BibTeX/biber ignore these; MUGS uses them.

**`mugs_status`** — how far the source has actually been checked:

| Value | Meaning |
|---|---|
| `fulltext` | Read in full by a human |
| `summary` | Full text processed through a tool summary, not read line by line |
| `abstract` | Abstract, conference snippet or search excerpt only |
| `secondary` | Known only from another source or a reading list; not opened |
| `new` | Just added (PDF in Guy's intake, metadata from the DOI); not read yet |
| `textbook` | Standard reference text, cited for general background |

Upgrade the status whenever a source is actually read. A number used as a
benchmark should come from a `fulltext` source eventually.

**`mugs_note`** — what MUGS uses the source for, and anything still to verify.
Keep the substance (numbers, tables, what was read when); add short markers
to it rather than replacing it.

Fields containing `to verify`, and `year = {n.d.}`, mark incomplete entries.

**No DOI.** When you have checked and a source has no DOI (older proceedings,
preprints, vendor papers), leave the `doi` field **empty** and add `No DOI.`
anywhere in `mugs_note`. Never put a placeholder in the `doi` field: styles
print it as a broken `https://doi.org/…` link. The test rejects any `doi`
value that is not a DOI (`10.<registrant>/<suffix>`).

**No `~` or `%` in notes.** In this setup they are swallowed on export and the
note is cut short or loses a word. Write "about 30 percent". `bib_todo.py`
flags notes with a double space, which is what a swallowed character leaves.

## In Zotero

- **Citation key:** set it in the item's **Citation Key** field (top of the
  item pane), by overwriting the generated key. Confirmed working in this
  setup (2026-12-16); a `Citation Key:` line in Extra was *not* picked up.
- **`mugs_status` / `mugs_note`:** lines in the item's **Extra** field, which
  Better BibTeX exports as fields of the same name:

  ```
  tex.mugs_status: abstract
  tex.mugs_note: Efficiency about 30 percent without, about 50 percent with depression
  ```

- **`mugs_gyrotron`** (optional): which tubes a source has specs for, as
  ids from `data/gyrotrons.toml`, separated by `; `:

  ```
  tex.mugs_gyrotron: th1507; th1507u
  ```

  Add the tube to the catalogue first (or in the same commit);
  `tests/test_gyrotrons.py` fails on an unknown id.

The bibliography test fails if a `mugs_status` is lost. CI's `bibliography` step
(`tools/ci_bib_check.sh`) also fails if a key disappears from `docs/references.bib` and
the inbox since the previous pipeline's commit, unless `docs/removed-keys.txt` lists it.
That is how a broken or partial export shows up. Check before pushing an export:

```bash
python3 tools/bib_doctor.py --check              # repeated keys, entries without Extra
python3 tools/bib_doctor.py --vanished origin/main
```

**Keep every item in the MUGS collection.** The auto-export covers that collection only:
an item added by **Add Item by Identifier** while another collection (or My Library) is
selected is not exported, and its Extra edits never reach `docs/references.bib`. Select
the MUGS collection first, or drag the new item into it.

**Never import a copy of the library back into Zotero** (for example a file exported for
another tool). Pinned citation keys make Better BibTeX give the imported items the same
keys, so every paper exists twice and edits go to whichever copy you happen to open.
This is what happened on 2027-01-02 (108 keys on two or three items);
`python3 tools/bib_doctor.py` lists such keys and `--suggest clean.bib` writes one entry
per key to rebuild from.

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
4. **Check it is the same work:** compare title, authors and year with the
   original entry. Papers print the DOIs of the papers they cite, and
   proceedings records can bring in the whole volume instead of one paper; if
   they don't match, delete the new item instead of merging.
5. Zotero → **Duplicate Items** → merge. Choose the **original** item as the
   master version and take the new metadata field by field. Afterwards check
   the Citation Key field and the `tex.mugs_*` lines in Extra; if the merge
   dropped them, re-enter them (key in the Citation Key field, the rest in
   Extra). Remove `to verify` from the note once resolved.
6. If you read the full text, set `tex.mugs_status: fulltext`.

### Adding a new source

1. Add the entry as its own file, `docs/inbox/<key>.bib`, with that key and
   a `mugs_status` (it can be cited immediately). One entry per file: the
   test checks that the file name and the key match.
2. Zotero: import the file into the MUGS collection (File → Import, or copy
   its text and File → Import from Clipboard); check the Citation Key field
   and the `tex.mugs_*` lines. If you replace the imported item with a
   DOI-confirmed one (Add by Identifier), copy the Citation Key and Extra
   across before deleting the imported item.
   Make sure the import does not create a second auto-export (Settings →
   Better BibTeX → Automatic export should list only the MUGS collection →
   `docs/references.bib`).
3. Delete the imported files from `docs/inbox/` **in the same commit** that
   brings them into `docs/references.bib` (otherwise the test reports a
   duplicate key).

One file per entry is deliberate: whoever adds sources only creates files
and whoever imports them only deletes files, so the two never edit the same
lines and git never reports a merge conflict, however long an import
session takes.

**From a PDF:** Guy, the private library of the papers, does step 1 by itself. Each night it drafts
an entry for every new PDF and opens one pull request, `guy/intake-YYYY-MM-DD`. Check the entries,
change a key if you like (the file name and the key in it), merge, and go on with step 2.

A push to main that changes `docs/references.bib` or `docs/inbox/` tells Guy to fetch them
(`.woodpecker/guy.yaml`).

### Syncing to the repo

Auto-export has already rewritten `docs/references.bib`; review and commit:

```bash
git status docs/inbox/
git diff docs/references.bib
nix develop .#ci -c pytest tests/test_bibliography.py
python3 tools/bib_todo.py --summary
git add docs/references.bib docs/inbox/
git commit -m "Bibliography: <what changed>"
git push
```

### Changing a citation key

Avoid it. If you must, change it in Zotero **and** in every document that
cites it in the same commit; the test lists any key left behind.
