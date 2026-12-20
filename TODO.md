# MUGS — Master to-do list

The single list of open actions for MUGS. Detailed or long-running items get a
GitHub issue and are linked from here. Milestone done-criteria live in
`docs/PROJECT.md`; this list is for the concrete next actions.

Status: `[ ]` open · `[~]` in progress · `[x]` done (move to *Done* with the date).

## Approvals and project admin

- [ ] Re-approve `docs/PROJECT.md` (R18, M4 and a decision added 2026-12-18). (Nate)
- [ ] Delete merged branches on GitHub (the session proxy cannot): `claude/`
      `antonione-g2`, `bib-todo-checks`, `danly-temkin-notes`, `marti-notes`,
      `model-avramidis-th1507u`, `model-koppenburg-confirmations`, `model-phaedra`,
      `mugs1-cavity`, `pagonakis-notes`, `pensive-knuth-b2gu1n`,
      `reference-verified-values`, `todo-longpulse`, `other-gyrotrons` (its
      approval commit is carried over in the M2 close-out PR).
- [ ] Re-approve `docs/ARCHITECTURE.md` (array-backed electron ensembles; EliteDesk GPU option and revisit triggers, 2026-12-18). (Nate)

## Milestones (next up)

- [ ] M1 leftovers (not blocking M2):
  - [ ] Clone the Gitea mirror to `/opt/cicd/mugs/repo`, if the pipeline-factory
        layout is still wanted for mugs.
  - [ ] Skeleton dry-run with `intake.json`; review; `--apply`. Blocked: the synced
        pipeline-factory plugin ships only SKILL.md, no renderer or templates.
- [ ] M3 follow-ups (not blocking M4):
  - [ ] Measure on the Pi: idle RAM per tier, W7-X run time (timeout is 90 s).
  - [ ] Slim the image (matplotlib pulls in Tk and X11 libraries, ~835 MB
        unpacked) without breaking cache hits.
- [ ] **M4 MUGS-2 target:** reproduce the Danly & Temkin 2nd-harmonic peak,
      η⊥ = 0.72 at F = 0.22, μ = 16.0 (Δ optimised, Gaussian profile, ±0.01),
      with harmonics 3–5 (0.57 / 0.45 / 0.36) as extra checks
      [@danly1986generalized]. Method and table: `research/NOTES_DANLY_TEMKIN.md`.
- [ ] **M4 start currents (PROJECT.md R18, should):** I_ST vs
      beam voltage or B for the operating and neighbouring modes, from C1's
      f(z) and C0's coupling (EURIDICE's "Istart"). Check: Danly & Temkin
      Eq. 17 and the universal curve Eq. 20 / Fig. 12. MODEL.md §3.9 E2.

## Research

- [~] Published TH1507 (W7-X) design values — gun, tunnel, cavity profile,
      launcher, window, collector, magnet
      ([issue #1](https://github.com/n8k/MUGS/issues/1)). Cavity wall profile
      found 2026-12-15 (all but the uptaper's exact shape) and in `reference.py`.
- [ ] Get the full text of Koppenburg et al. 2003 (W7-X long-pulse results, EC-12)
      [@w7x_longpulse_osti]: not found online 2026-12-18. Contact the
      corresponding author or request it via interlibrary loan. Cited in MODEL.md
      for the cavity type, Q.O. converter, window, grounded collector and the
      Maquette depression; the full text may settle 25 vs 26.3 kV and the
      uptaper shape (issue #1). (Nate)
- [ ] Avramides et al. 2012 (EURIDICE) read in full 2026-12-18
      (`research/NOTES_AVRAMIDES_2012.md`); set its `mugs_status` to
      `fulltext` in Zotero [@avramides2012euridice]. (Nate)
- [ ] Pagonakis & Barnes 2025 read in full 2026-12-18
      (`research/NOTES_PAGONAKIS_2025.md`); set its `mugs_status` to `fulltext`
      in Zotero [@pagonakis2025phaedra]. (Nate)
- [ ] Marti et al. 2024 read in full 2026-12-17 (`research/NOTES_MARTI_2024.md`);
      set its `mugs_status` to `fulltext` in Zotero [@marti2024overall]. (Nate)
- [ ] M4 (cheap add-on): energy-balance closure F² = η⊥ I₀ in MUGS-2, giving the
      operating point for a given current (MODEL.md §3.2b); check against a
      Danly & Temkin I–μ map [@danly1986generalized].
- [ ] M6 / R5b: book total energy (kinetic + space-charge potential) at the
      cavity entrance and exit and in K0; add a test that the kinetic-only and
      total-energy losses differ by the potential change (MODEL.md §0.7).
- [ ] Read Badodi et al. 2021 in full (open access) [@badodi2021lumped]; find
      the parameter table for G2.
- [ ] Danly & Temkin follow-ups (`research/NOTES_DANLY_TEMKIN.md`): set
      `mugs_status` to `fulltext` in Zotero; re-derive Eqs. (6)–(9) for the
      sign in Eq. (7); work the 241 GHz example by hand.
- [ ] Check the TH1507 α note in `research/MIG_REFERENCES.md` ("average
      α ≈ 1.3, with a spread of about 1.2") against the full text.

- [ ] Wu et al. 2025 (ROCK) read 2026-12-18 (`research/NOTES_WU_2025.md`); set
      its `mugs_status` to `fulltext` in Zotero [@wu2025rock]; import
      `kern1996coaxial` and `borie1991review` from the inbox. (Nate)
- [ ] M4 test idea from ROCK: check the slow-variable electron equations against
      MUGS-0's Boris pusher (Cartesian) in a fixed field, probe beam of ~63
      electrons around one guiding centre [@wu2025rock].
- [ ] Compute the cold resonance of ROCK's 2nd-harmonic TE₀₂ test cavity with
      MUGS-1 (≈ 96.5 GHz expected; geometry in `research/NOTES_WU_2025.md`).
- [ ] Find literature that describes the basics of waveguide modes (TE, TM,
      TE_mp indices, TE_0n vs whispering-gallery vs volume modes, cutoff,
      co- and counter-rotating modes) for a beginner. (Nate, 2026-12-18)
- [ ] Borie 1991 (KfK 4898) being read (`research/NOTES_BORIE_1991.md`);
      import `borie1991review` from the inbox and update its `mugs_status`
      when finished [@borie1991review]. (Nate)
- [ ] Kern 1996 first pass (Chapters 1–3, 8) done 2026-12-20
      (`research/NOTES_KERN_1996.md`) [@kern1996coaxial]. Next: import the
      11 new inbox entries from its reading list (Nate); confirm which
      Iatrou et al. 1995 Kern cites for the 65–70 % collector figure; find
      DOIs for `iatrou1995iterfeasibility` and `correa1993spacecharge`;
      Chapters 4–7 and appendices (English translation round 2, optional).
- [ ] Fetch the free NRL memorandum reports by Fliflet et al. (DTIC was down
      for maintenance on 2026-12-20; retry later) (Nate):
      NRL MR-5881 (1987), self-consistent field model for the complex-cavity
      gyrotron, https://apps.dtic.mil/sti/pdfs/ADA184983.pdf, and NRL MR-6746
      (1990), time-dependent multimode simulation of gyrotron oscillators,
      https://apps.dtic.mil/sti/pdfs/ADA229861.pdf. Free stand-ins for the
      paywalled Fliflet et al. 1982 (Int. J. Electronics 53(6) 505–521,
      doi 10.1080/00207218108901545), the theory behind Borie's and Kern's
      Ch. 3; MR-6746 is for C4 (multimode). Public release; a contractor
      co-author, so paraphrase in repo notes until the terms are checked.
- [ ] State the pitch-factor convention in MODEL.md §2.6 (BeamState) and
      `reference.py`: is W7-X's α = 1.3 the cavity value after voltage
      depression or the undepressed value? It moves the W7-X limiting
      current between about 79 A and 99 A. Iatrou et al. 1995 use the
      depressed (cavity) value, which resolved Kern's 77 A example
      (`research/NOTES_KERN_1996.md`, Q4).
- [ ] Iatrou et al. 1995 (EU 170 GHz ITER design) read 2026-12-20
      (`research/NOTES_IATROU_1995.md`): complete cavity, beam and gun data;
      MUGS-1 reproduces its frequency (170.002 vs 170.004 GHz) and coupling
      peak (8.28 vs 8.29 mm) but gives Q = 1345 vs 1220 (+10 %, probably the
      4 mm parabolic smoothing MUGS does not model). Candidate second
      benchmark alongside the TH1511; it also has a self-consistent
      start-current plot (Fig. 11) and a start-up simulation (Fig. 12) for
      R18 and C4. Follow-up: model the parabolic smoothing in
      `CavityProfile` and recheck Q.
- [ ] Gyrotron catalogue `data/gyrotrons.toml` (started 2026-12-20): make
      `src/mugs/reference.py` read it so W7-X values live in one place; add
      `tex.mugs_gyrotron` tags in Zotero for sources with specs; fill entries
      as sources are read (TH1511 from leggieri2026th1511, FZK coaxial from
      Kern Ch. 7, TCV, MIT 330 GHz). Possible later: a generated Markdown or
      web table, and mugs-web presets from the catalogue.
- [ ] C1 / mugs-web add-ons from Kern Ch. 2 (cheap, no new physics): Fresnel
      parameter C_F (2.13), Q_min (2.16), mean and peak wall loading (2.18)
      at a given power, limiting current (2.25) with the I_B ≤ I_lim/2 check,
      first-order and self-consistent voltage depression (2.24). W7-X values
      in `research/NOTES_KERN_1996.md` (Q4) become test targets.
- [ ] Optional MUGS-1 check: Borie's Table 1 TE0,3,q cavities (pp. 13-14);
      row 1 gave 140.224 GHz / Q 831 vs 140.23 / 851 (inputs only approximate
      in the report).

## Future capabilities (post-v1, PROJECT.md G7)

Tube types MUGS cannot yet simulate. When a source covering one of these turns
up, review it and add the physics to `docs/MODEL.md` (and the source to the
bibliography), then update the item here.

- [ ] **Coaxial cavities** (e.g. the 170 GHz, 2 MW EU ITER gyrotron): needs a
      coaxial-insert mode solver (modes and cold cavity), and the insert's
      ohmic losses. First source: EURIDICE treats coaxial cavities using
      KIT's CHIMP eigenvalue code and a surface-impedance model for corrugated
      inserts (its refs. 6–7) [@avramides2012euridice].
- [ ] **Triode guns** (modulation anode): the `MagnetronInjectionGeometry`
      interface already has V_mod (MODEL.md §1); needs the electrode and
      supply model. Sources so far: a 140 GHz triode MIG design
      [@mig140ghz_jfe2010]; a 2 MW TE28,12 study comparing diode and triode
      guns [@w7x_2mw_te28_12_fed2025].
- [ ] **Multi-stage depressed collectors:** K0 bookkeeping per stage, then
      trajectory-level sorting (K2). No source reviewed yet.
- [ ] **Multi-mode / multi-frequency operation:** C4 (MUGS-4); Phaedra's
      per-mode energy-conservation system e_c,n(f₀, f₁, …) = 0 is a candidate
      method [@pagonakis2025phaedra] (MODEL.md §3.8).
- [ ] **Low-power, very-high-frequency tubes** (e.g. 792 GHz DNP): no new
      module, but wall roughness and ohmic losses dominate; revisit the
      C1 ohmic model and fidelity choices.
- [ ] **Operating-mode selection ("Design", as in EURIDICE):** list candidate
      TE modes for a target frequency and power under constraints (wall
      loading, space charge, gun), from Danly and Temkin's normalised
      variables. Needed for new tubes, not for W7-X (MODEL.md §3.9 E2).
- [ ] **Second benchmark tube:** choose between the 792 GHz DNP gyrotron
      (operating point, frequency and start-up curve published; cavity profile
      only as a plot) [@pagonakis2025phaedra] and the TCV dual-frequency
      gyrotron [@marti2024overall]. New lead candidate (2026-12-20): the
      WEST TH1511, a 105 GHz TE-20,8 sister of the W7-X tube with a
      published design point (counter-rotating mode, reversed field)
      [@delpech2023west105]; cavity profile, beam radius and alpha still
      needed, possibly in [@leggieri2026th1511] (Nate searching).
- [ ] Coaxial sources found 2026-12-18: Kern 1996 thesis (SELFT, coaxial
      geometry; German) [@kern1996coaxial]; ROCK's TE₂₈,₁₆ coaxial benchmark
      (Table 1) [@wu2025rock].
      English: the IEEE MTT 1996 paper on corrugated inner conductors
      [@iatrou1996corrugated] and the FZKA 5813 ITER coaxial final report
      [@thumm1996itercoaxial] (2026-12-18). Kern thesis: Chapters 1–3 and 8
      read in English (private translation, 2026-12-20); coaxial depression
      and limiting current (Eqs. 2.26, 2.27) and the coaxial power bound
      (2.31) noted in `research/NOTES_KERN_1996.md`; more coaxial sources in
      the inbox (`nusinovich1994coaxial`, `barroso1992te427`,
      `correa1993spacecharge`).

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
- [ ] **Find C++ code open source code.**
      Paper: Antonione et al. 2025, "Development and benchmarking of a thermal
      lumped model for the magnetron injection gun of the MW-power ITER
      European gyrotron", Nucl. Fusion 65, 036034 (doi:10.1088/1741-4326/ada8be)
      [@antonione2025thermal]. The paper says its C++ port of the model (a
      500 s pulse in ~3 s) is open source, but gives no link, and on
      2026-12-15 it was not on GitHub, GitLab, Zenodo or the authors' pages.
      Steps: (1) check the IFAC follow-up [@antonione2025control] for a link;
      (2) if still missing, contact the authors. Corresponding author:
      A. Antonione (Università di Napoli Federico II / CREATE); co-author
      G. De Tommasi. Ask: where the code lives, under what licence, and
      whether the G2 parameter set can be reused in MUGS with attribution.
- [ ] Decide whether and when to contact the PoliTo group (Novarese / Savoldi),
      Tsukuba PRC and QST (open question in `docs/PROJECT.md`).

## Bibliography hygiene

Workflow: `docs/BIBLIOGRAPHY.md`. Current checklist: `python3 tools/bib_todo.py`.

- [ ] One-time: Zotero + Better BibTeX; import `docs/references.bib`; check that
      citation keys and `tex.mugs_*` fields survive; auto-export ("Keep updated")
      over `docs/references.bib`; tests green; commit.
- [ ] Work through `tools/bib_todo.py` (to-verify fields, `n.d.` years, DOIs).
- [ ] Upgrade `mugs_status` as sources are actually read.
- [ ] Import anything waiting in `docs/references-inbox.bib`.

## Done

- [x] 2026-12-19 — **M3 mugs-web v0** (PRs #18, #24; n8k/NixOS #178, #179, #181,
      #184, #188). Testing and production deployed on the Pi and probed; both
      `/healthz` return `ok` on `0.1.0`. Form and `/api/run` run the chain to
      the cavity: W7-X 140.201 GHz, Q = 854.
- [x] 2026-12-18 — `docs/PROJECT.md` re-approved (R4/M4 Danly & Temkin target; G7 other
      gyrotrons; R17; future-capabilities non-goal; two decisions).
- [x] 2026-12-15 — **M2 MUGS-1 cold cavity** (PR #4). Published TH1507 profile:
      140.201 GHz, Q = 854 vs published cold-cavity 140.3 GHz, Q = 855.
- [x] 2026-12-17 — TH1507U spreads confirmed: Table 1 of Avramidis et al.
      [@avramidis_towards15mw] (2 percent rms, 0.03 percent rms, 3.6 percent uniform).
- [x] 2026-12-15 — **M1 Foundations.** Woodpecker CI green from the Gitea mirror
      (lint, pytest, `nix build .#mugs`, benchmark smoke test) on PR #2;
      flake locked to the host's nixpkgs; `mugs-pipeline.nix` merged in
      n8k/NixOS#174; repo Trusted in Woodpecker.
- [x] 2026-12-14 — Revised PROJECT.md and ARCHITECTURE.md approved (positioning vs
      Marti et al. 2024).
- [x] 2026-12-14 — MODEL.md walk-through of all six components; corrections
      applied to PROJECT.md, ARCHITECTURE.md and `reference.py`.
- [x] 2026-12-14 — Master bibliography `docs/references.bib` + citation test.
- [x] 2026-12-14 — Q0 / W1 added to v1; MIG geometry interface designed.
