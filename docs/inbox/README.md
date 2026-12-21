# Bibliography inbox

New sources waiting to be imported into Zotero, **one file per entry**,
named after its citation key: `docs/inbox/<key>.bib`.
`docs/references.bib` is written by Zotero (Better BibTeX auto-export) and
must not be edited by hand, so new entries go here instead.

- Each file holds exactly one entry, with a citation key equal to the file
  name and a `mugs_status`. The tests check both.
- An entry can be cited (`[@key]`) as soon as its file is here.
- After importing it into Zotero and checking the key and `tex.mugs_*`
  lines, **delete the file** in the same commit that brings the entry into
  `docs/references.bib`. Otherwise the tests report a duplicate key.

One file per entry means adding new sources (Claude, other tools) and
importing old ones (Nate) never touch the same file, so they never
conflict in git. Workflow: [`../BIBLIOGRAPHY.md`](../BIBLIOGRAPHY.md).
