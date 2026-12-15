# MUGS — Master to-do list

The single list of open actions for MUGS. Detailed or long-running items get a
GitHub issue and are linked from here. Milestone done-criteria live in
`docs/PROJECT.md`; this list is for the concrete next actions.

Status: `[ ]` open · `[~]` in progress · `[x]` done (move to *Done* with the date).

## Approvals and project admin

- [ ] Delete the merged branch `claude/pensive-knuth-b2gu1n` on GitHub.

## Milestones (next up)

- [~] **M1 Foundations.** Done in the repo: `src/` layout, `flake.nix`
      (devShells `default`/`ci`, `packages.mugs`, `checks`), ruff config,
      `intake.json`. To do on the Pi (needs the skill's renderer and Nix):
  - [ ] Clone the Gitea mirror to `/opt/cicd/mugs/repo`.
  - [x] Align `flake.nix`'s nixpkgs with the host, `nix flake lock`, commit `flake.lock`
        (`nixos-26.11` at the NixOS flake's revision `8ffbc60b`).
  - [ ] `nix flake check` and `nix develop .#ci -c pytest` pass on the Pi.
  - [ ] Skeleton dry-run with `intake.json`; review; `--apply`. Blocked: the synced
        pipeline-factory plugin ships only SKILL.md, no renderer or templates.
  - [x] `PIPELINE.md`, `.woodpecker/ci.yaml`, `mugs-pipeline.nix` (CI only, no tiers
        yet), written by hand to the skill's spec; module merged in n8k/NixOS#174;
        Pi rebuilt.
  - [x] Activate the repo in Woodpecker, mark it Trusted (Network + Volumes).
  - [ ] First pipeline green on `main`.
- [~] **M2 MUGS-1 cold cavity:** unblocked. The TH1507 wall profile is published
      (issue #1); the solver on `claude/mugs1-cavity` gives 140.201 GHz, Q = 854 vs
      the published cold-cavity 140.3 GHz, Q = 855. To do: review, then PR.

## Research

- [~] Published TH1507 (W7-X) design values — gun, tunnel, cavity profile,
      launcher, window, collector, magnet
      ([issue #1](https://github.com/n8k/MUGS/issues/1)). Cavity wall profile
      found 2026-12-15 (all but the uptaper's exact shape) and in `reference.py`.
- [ ] Read Marti et al. 2024 in full (open access) [@marti2024overall];
      upgrade its `mugs_status` to `fulltext`.
- [ ] Read Badodi et al. 2021 in full (open access) [@badodi2021lumped]; find
      the parameter table for G2.
- [ ] Check the TH1507 α note in `research/MIG_REFERENCES.md` ("average
      α ≈ 1.3, with a spread of about 1.2") against the full text.
- [ ] Confirm the source of the TH1507U simulated spreads (2 % / 0.03 % / 3.6 %)
      [@mpg_th1507u_gun_report].

## Outreach

- [ ] **Contact the Badodi et al. authors about permission to use the F4E data.**
      The paper's validation data (F4E FALCON facility at EPFL, 42 shots) are
      available "from the authors only with F4E's permission"
      [@badodi2021lumped]. Corresponding author: A. Cammi (Politecnico di
      Milano); co-authors include L. Savoldi (Politecnico di Torino, also on
      Novarese et al.). Ask: whether F4E would grant use of the MIG
      shot data for an open, non-commercial learning project, and on what
      terms (attribution, no redistribution, etc.). Tip: the request is easier
      to grant once MUGS has a working G2 model to show; keep the data out of
      the public repo unless the terms allow it.
- [ ] Decide whether and when to contact the PoliTo group (Novarese / Savoldi),
      Tsukuba PRC and QST (open question in `docs/PROJECT.md`).

## Bibliography hygiene

- [ ] Set up Zotero + Better BibTeX with auto-export to `docs/references.bib`.
- [ ] Fill the `to verify` fields (authors, years, volumes) — importing by DOI
      in Zotero does most of this.
- [ ] Upgrade `mugs_status` as sources are actually read.

## Done

- [x] 2026-12-14 — Revised PROJECT.md and ARCHITECTURE.md approved (positioning vs
      Marti et al. 2024).
- [x] 2026-12-14 — MODEL.md walk-through of all six components; corrections
      applied to PROJECT.md, ARCHITECTURE.md and `reference.py`.
- [x] 2026-12-14 — Master bibliography `docs/references.bib` + citation test.
- [x] 2026-12-14 — Q0 / W1 added to v1; MIG geometry interface designed.
