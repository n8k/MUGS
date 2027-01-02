# MUGS — Mostly Unified Gyrotron Simulator

Status: Approved 2026-12-20; M5 transport decision (2026-12-21) approved 2026-12-22; M7 (R19–R23, 2026-12-22) approved 2026-12-22; M8 (R24–R27, 2026-12-23) approved 2026-12-24; M8 tolerance revision (2026-12-24) approved 2026-12-25; R20 pitch-factor convention and four more presets (2026-12-24) approved 2026-12-24; velocity spread as a Gaussian in alpha (2026-12-25) approved 2026-12-25; loss inputs (2026-12-25) approved 2026-12-25; public production at mugs.n8k.org (2026-12-26) approved 2026-12-27; validation status classes (2026-12-26) draft, awaiting approval; M9 (2026-12-30) approved 2026-12-31; M10 and M11 (2026-12-30) draft, awaiting approval

## Summary

MUGS is an open-source, learning-first Python library that chains simplified but
validated models of gyrotron subsystems (magnet, electron beam, cavity, beam–wave
interaction) so that each stage feeds the next. It is Nate's vehicle for learning
gyrotron and fusion physics over several years, and a public, benchmarked body of
work, checked against the W7-X 140 GHz / 1 MW tube, to support a future
Masters/PhD application. A small web demo (mugs-web) deployed on the Pi shows how
the modules fit together. Why now: a 2025 paper (Novarese et al., *Fusion Eng.
Des.* 218) states that no overall gyrotron simulator exists and only lays out
the interfaces for one [@novarese2025integrated]. The closest existing work
couples the electron optics along the whole beam path (gun → cavity →
collector) with a prescribed cavity field, but is electrostatic and not
multiphysics [@marti2024overall]. MUGS's niche is therefore an **open,
multiphysics, system-level** coupling of all components, not the first coupled
simulation of any kind. Nate has years before applying and wants to learn by
building.

## Goals

- G1. A coupled chain magnet → beam → cavity → single-mode interaction →
  ideal Q.O. converter → lossy-slab window, with collector energy bookkeeping,
  that runs end to end from one parameter set and ends at the transmitted
  output beam. The
  physics of each stage is described in `docs/MODEL.md`.
- G2. Each module is checked against analytic limits and/or published values, by
  automated tests.
- G3. A self-consistent single-mode run reproduces the W7-X operating point
  within an agreed tolerance, and the remaining gap is explained in writing:
  self-consistent Q ≈ 1100; generated RF power slightly above the ≈ 1 MW output,
  i.e. cavity (electronic) efficiency in the low-to-mid 30 %s; output power
  after the Q.O. converter and window ≈ 1 MW; and — with K0 collector
  bookkeeping — total efficiency ≈ 45–50 % at the published depression voltages
  (26.3–33 kV), computed by MUGS from its own output power. Efficiency definitions as in MODEL.md §0.7.
- G6. The chain closes a whole-tube energy balance (MODEL.md §0.7): every stage
  — cavity, Q.O. (ohmic + stray), window (absorbed + reflected), collector —
  reports its losses, and the total accounts for the beam power.
- G4. mugs-web runs on the Pi (testing and production) and demonstrates the chain
  interactively, growing with each module.
- G5. LEARNING.md maps each physics topic to the module it unlocks, so the code
  doubles as a study record.
- G7 (post-v1). MUGS works as a framework for **other gyrotrons**: a new tube is
  a new parameter set, not new module code. Candidate second benchmarks: the
  792 GHz, TE15,6 DNP gyrotron [@pagonakis2025phaedra] and the TCV
  dual-frequency gyrotron at 126 GHz, TE26,7 [@marti2024overall]. v1 prepares
  for this through R17.

## Non-goals

- Time-dependent multimode simulation and mode competition in v1 and v1.1 (MUGS-4 is M8, after M7).
- Collector trajectories, heat-flux footprint, sweeping and thermal load
  (MUGS-5, K1–K3; post-v1). Only K0 energy bookkeeping is in v1.
- Electron-gun physics beyond adiabatic theory; launcher and mirror optics
  beyond the ideal converter (Q1–Q4); window heat and stress (W2–W3);
  reflected-wave feedback into the cavity; thermal–mechanical feedback.
- Machine-learning surrogates; GPU acceleration; R components.
- Design-grade accuracy or use for designing real tubes.
- Fixed dates: milestones have done-criteria, not deadlines.
- Tube types that need new physics or modules: coaxial cavities, triode
  (modulation-anode) guns, multi-stage depressed collectors, multi-mode or
  multi-frequency operation. v1 covers the conventional cylindrical cavity,
  diode gun, single-stage collector and single mode of the W7-X tube. These
  are tracked in `TODO.md` ("Future capabilities") and added to the design
  when the literature covers them.

## Users and use cases

- **Nate (learner/developer):** implements a module after studying its physics,
  checks it against a benchmark, explores "what if" parameter changes.
- **Visitors (future supervisors, admissions, other learners):** read the README
  and benchmark tables, open mugs-web, run the chain with their own parameters,
  see how the modules connect and how close MUGS gets to W7-X.
- **Nate on the EliteDesk:** runs heavier parameter sweeps in batch and publishes
  the results for mugs-web to display.

## Requirements

| ID | Requirement | Priority | Source |
|---|---|---|---|
| R1 | Python library `mugs` with one module per subsystem and a shared parameter set | must | Chat: "earnest start"; Clarify Q2–Q3 |
| R2 | Every module has tests against analytic limits and/or published values; CI fails on regressions | must | MUGS-0 practice; intent statement |
| R3 | MUGS-1 cold cavity: tapered-profile eigenmode → frequency and diffractive Q (target ≈ 140.3 GHz short-pulse frequency, cold Q ≈ 855) | must | Intent statement; corrected per MODEL.md §3.6 |
| R4 | MUGS-2 single-mode interaction in a fixed field → efficiency vs detuning and field amplitude, at the fundamental and cyclotron harmonics; reproduces the Danly & Temkin peak transverse efficiency for the 2nd harmonic (η⊥ = 0.72 at F = 0.22, μ = 16.0) [@danly1986generalized] | must | Intent statement; Danly & Temkin read 2026-12-17 |
| R5 | MUGS-3 self-consistent single mode reproduces the W7-X operating point (self-consistent Q ≈ 1100, P_rf ≳ 1 MW, η_el low-to-mid 30 %s) within tolerance, gap explained | must | Clarify Q6; corrected per MODEL.md §3.6 |
| R5a | K0 collector bookkeeping: spent-beam energy distribution + depression voltage → recovered power, collector heat, reflected fraction, total efficiency | must | MODEL.md §6.5; decision 2026-12-14 |
| R5b | Whole-tube energy-balance test: stage losses sum to the beam power within numerical tolerance | must | MODEL.md §0.7 |
| R5c | Q0 ideal Q.O. converter: WaveState → Gaussian WaveState with stated conversion-efficiency and stray-fraction parameters (labelled as assumptions); spent beam passed through to the collector | must | MODEL.md §4.5; decision 2026-12-14 |
| R5d | W1 lossy-slab window: frequency, power, thickness, ε_r, tan δ → transmitted / reflected / absorbed power; tested against the analytic slab resonance | must | MODEL.md §5.5; decision 2026-12-14 |
| R6 | A chain runner that takes one parameter set, runs all available stages, and writes a result record (parameters, outputs, plots, versions) | must | Deployed-demo decision ("how the modules fit together") |
| R7 | mugs-web: FastAPI + HTML + matplotlib SVG; pick parameters, run the chain, see plots and W7-X comparison | must | Demo decision; framework approved |
| R8 | mugs-web shows precomputed results for runs too heavy to compute live on the Pi | should | Demo decision |
| R9 | Heavy runs can be executed in batch on the HP EliteDesk (32 GB RAM) and their results published to mugs-web | should | "For the heavier demos … HP EliteDesk with 32GB RAM, if possible" |
| R10 | Nix flake devShells (`default`, `ci`); `pyproject.toml` kept so others can `pip install` | must | Clarify Q5 |
| R11 | CI on Woodpecker via the GitHub → Gitea mirror | must | Clarify Q4 |
| R12 | LEARNING.md kept current: physics topics → modules, sources | should | Intent statement |
| R13 | The benchmark tables (docs/EARLY_CHECKS.md, /validation) state plainly which rows are independent checks and which are self-consistency checks | must | MUGS-0 README; "honest scope" |
| R14 | Every published number used as a benchmark cites its source in code (`reference.py`) | must | MUGS-0 practice |
| R15 | `docs/MODEL.md` describes the physics of every implemented stage (role, physics, interface, time scales, fidelity level, sources) and is updated with each module | must | MODEL.md walk-through 2026-12-14 |
| R16 | Every cited source is an entry in `docs/references.bib` with a `mugs_status`; documents and code cite by key; a test fails on unknown keys | must | Decision 2026-12-14 |
| R17 | Module code holds no tube-specific numbers: a tube is a parameter set in `reference.py` plus clearly named builder functions (e.g. the W7-X cavity builder); modules take geometry, mode, field and beam values as inputs | must | Decision 2026-12-17 (G7: other gyrotrons) |
| R19 | M7 coaxial cold cavity (C1-coax): TE modes of a coaxial cavity with a tapered, optionally corrugated insert (surface-impedance model) → eigenvalue, frequency, diffractive and ohmic Q, coupling; coaxial limiting current and voltage depression. Checked against Rześnicki 2007 App. A.1 (insert-sensitive modes) and Franck 2017 Table 3.1 [@rzesnicki2007fzka7299; @franck2017coaxdemo] | must (M7) | Chat 2026-12-22 |
| R20 | Catalogue presets: tube parameter sets are read from `data/gyrotrons.toml`. A tube is offered only if everything at the cavity is published (voltage, current, pitch factor, beam radius, cavity field, mode, full cavity profile). Every input is shown as **published** (cited), **derived** (stated formula from published inputs: space-charge depression from the voltage-depression formula, coaxial form for coaxial tubes; window thickness as the nearest half-wavelength multiple for diamond at the operating frequency; gun field from a magnetic compression of 24 when unpublished) or **assumed** (cathode-to-cavity distance 350 mm, converter loss and stray fractions; the pitch-factor convention when the source does not state it), with the outputs each one affects. A pitch factor with a stated convention is converted to MUGS's (cavity value after space-charge depression); one without is taken as the cavity value after depression, and the run page gives the output power if it were read as the value before depression. An unpublished collector depression is not invented: the run uses no depression and reports the highest depression without reflected electrons | must (M7) | Chat 2026-12-22, decisions 2026-12-23 |
| R21 | mugs-web: a drop-down of the catalogue presets replaces "Reset to W7-X", labelled measured / design / mixed, with the assumed inputs and sources shown | must (M7) | Chat 2026-12-22 |
| R22 | mugs-web: every run shows a schematic of the tube drawn from its parameters: gun type (diode/triode), magnet field profile, beam, cavity profile with tapers and smoothing to scale, asymmetric tapers included (hollow or coaxial insert; insert offset or tilt and beam offset drawn when a source gives them [@dumbrajs1997insert; @mondal2023insert]), output coupling (radial with internal mirrors, or axial), window, collector (number of depressed stages), annotated with the run's key values and stage losses. Drawn generically from numbers, never traced from or styled after published figures | should (M7) | Chat 2026-12-22 |
| R23 | Run-time statements on mugs-web are measured on the serving host (median of recent runs), not fixed text | must | Chat 2026-12-22 |
| R24 | MUGS-4 P1: a relativistic, gyro-averaged electron model (perpendicular and axial momentum and phase, RF magnetic force kept, no expansion in β⊥²) as an option in MUGS-3 next to the slow-variable equations; checked against the full-orbit pusher (`fullorbit`) | must (M8) | Chat 2026-12-23 |
| R25 | MUGS-4 P2: time-dependent single-mode solver: the field profile evolves in time, electrons cross a frozen field each step; voltage, current and field ramps; settles on the MUGS-3 steady state | must (M8) | Chat 2026-12-23 |
| R26 | MUGS-4 P3: time-dependent multimode: several modes at once (operating mode and neighbours, co- and counter-rotating), mode competition and start-up scenarios | must (M8) | Chat 2026-12-23 |
| R27 | MUGS-4 runs as batch jobs on the EliteDesk and is shown on mugs-web through result records (M5 path), not live | must (M8) | Chat 2026-12-23 |
| R18 | Start currents: I_ST vs beam voltage or magnetic field for the operating mode and its neighbours, from the C1 field profile and C0 coupling (as EURIDICE's Istart) [@avramides2012euridice]; checked against Danly & Temkin Eq. 17 and the universal curve Eq. 20 / Fig. 12 [@danly1986generalized] | should | Decision 2026-12-18 |

## Apps

mugs | python | no | needs SciPy special functions and numerical stack; existing codebase
mugs-web | python | yes | imports the mugs library directly

## Milestones

| # | Milestone | Done when |
|---|---|---|
| M0 | MUGS-0: magnet, adiabatic beam, Boris orbit, TE modes | Done 2026-11-24: 13 tests pass; W7-X checks in docs/EARLY_CHECKS.md |
| M1 | Foundations | Done 2026-12-15: flake devShells (`default`, `ci`) work; Woodpecker CI runs `pytest` green from the Gitea mirror (PR #2); docs/ and research/ in repo |
| M2 | MUGS-1 cold cavity | Done 2026-12-15: tapered-profile eigenmode solver (PR #4), 12 tests incl. uniform-waveguide and closed-cavity limits; published TH1507 profile gives 140.201 GHz, Q = 854 vs published 140.3 GHz, 855; sensitivity to uptaper shape, corner rounding and radius in docs/EARLY_CHECKS.md |
| M3 | mugs-web v0 | Done 2026-12-19: deployed to testing and production on the Pi; runs MUGS-0 + MUGS-1 live from a form; health endpoint probed by Prometheus; inputs validated with bounds |
| M4 | MUGS-2 fixed-field interaction | Done 2026-12-21 (PRs #31–#33, #45): n = 2 peak η⊥ 0.714 vs 0.72, n = 3–5 within 0.01; numeric I_ST matches Eq. 17 to 1e-3; interaction and competitors stages in the chain and on mugs-web. Criteria: Efficiency vs detuning/field amplitude for a Gaussian field profile reproduces the Danly & Temkin 2nd-harmonic peak: η⊥ = 0.72 at F = 0.22, μ = 16.0 after optimising over Δ, within ±0.01 (tolerance an assumption) [@danly1986generalized]; their 3rd–5th-harmonic peaks pass as extra checks; W7-X field profile from M2 gives a plausible efficiency; start-current curves (R18) for the W7-X mode and neighbours reproduce Danly & Temkin's Eq. 20 curve for a Gaussian profile; added to mugs-web |
| M5 | Result records + EliteDesk batch | Done 2026-12-22 (MUGS #50, NixOS #194): `python -m mugs sweep` writes result records; a 65-point field × current sweep ran on the EliteDesk in 25 s (6 jobs); rsync-published and listed on mugs-web `/results` in testing and production |
| M6 | MUGS-3 self-consistent single mode + Q0 converter + W1 window + K0 collector bookkeeping (v1 done) | Done 2026-12-23 (MUGS #58–#71): W7-X at the branch maximum Q 1110 (1100), P_rf 1.059 MW, η_el 0.352, P_out 1.006 MW, η_total 46.0 % at 26.3 kV; energy balance closes; on mugs-web. Code benchmarks within 0.0–2.5 % (`research/NOTES_VALIDATION.md`). Tolerance agreed 2026-12-23 (Decisions). Criteria: W7-X run within the agreed tolerance (Decisions, 2026-12-23) on self-consistent Q (1100), RF power and electronic efficiency; output power after Q0 + W1 ≈ 1 MW; K0 gives total efficiency ≈ 45–50 % at 26.3–33 kV depression from MUGS's own output power; energy balance closes; gap explained in docs; added to mugs-web |
| M7 | v1.1: coaxial cavity, catalogue presets, tube schematic (after M6) | Done 2026-12-24 (MUGS #78–#94, chain 0.6.4): coaxial eigenvalues within 2e-4 (A.1) and 6e-7 (Franck SIM), operating-mode Q within 1.5 %; nine catalogue presets on mugs-web with their assumed inputs; every run shows the tube schematic (tests: hollow, coaxial, axial, custom); run time measured. Insert and beam offsets are not drawn: no preset's source gives them. Criteria: (1) R19: the coaxial solver reproduces the eigenvalues of Rześnicki App. A.1 for modes whose caustic lies within about 2 mm of the insert to 0.1 %, and Franck Table 3.1 (SIM column) to 0.1 % (tolerances agreed 2026-12-22). Diffractive Q (amended 2026-12-23, Decisions): required within 5 % for the operating mode TE34,19 and its design competitors (TE33,19, TE35,19, TE31,20, TE32,20); reported for the 33 App. A.1 modes with caustic within 2 mm of the insert as median Q error (base 2.5 %) and share within 5 % (base 24/33); recorded as known: Q runs 6–17 % high for several modes whose caustic lies near or inside the insert (likely the equivalent-hollow-profile approximation, made worse by the schematic insert drawing), and TE25,22 and TE25,23 are mode-mixed. The two published coaxial operating points (`fzk-coax-170`, `kit-demo-238`) run through the chain. (2) R20–R21: mugs-web lists every complete catalogue entry (today W7-X TH1507, Iatrou EU 170 GHz, Kalaria 236 GHz, MIT 110 GHz with the V-2003 (Anderson 2004) and V-2005 (Choi 2006) cavities; plus the four coaxial tubes FZK 140 GHz, FZK 170 GHz, the EU 2 MW 170 GHz industrial prototype and KIT 238 GHz with R19), each run page names its assumed inputs. (3) R22: every run page shows the schematic, and tests check it for one hollow and one coaxial tube. (4) R23: the run-time sentence is measured (done in the M7-draft PR) |
| M8 | MUGS-4: relativistic electrons, time-dependent single mode, multimode (after M7; built in phases P1 → P2 → P3) | (1) P1 (R24), on detuning scans of Gaussian profiles for β⊥ from 0.15 to 0.45 against the full-orbit pusher: η⊥ within 0.005 where η⊥ is above half its peak, and the efficiency edge (the detuning where η⊥ falls to half its peak) within 0.002; at β⊥ 0.15 the relativistic MUGS-3 is within 0.5 percent of the slow-variable power, and the gap between the two grows about as β⊥² up to 0.45, as the full orbit's does (research/NOTES_MUGS4.md); MIT 1.5 MW steady branch end reported against MAGY's 4.37 T (anderson2004psfc; outcome open, not a pass criterion). (2) P2 (R25): from a start-up ramp to a soft-excitation operating point (beam current above the MUGS-2 start current), away from the branch's lower fold, the single-mode run settles on the MUGS-3 steady state (power within 1 percent, frequency within 1e-4) for W7-X and the MIT tube; a slow downward field sweep on the MIT tube gives where oscillation stops, compared with MUGS-3's branch end (4.401 T) and MAGY's 4.37 T; which MUGS-3 states are stable is reported (not a pass criterion). (3) P3 (R26): with MIT's V-2003 cavity the counter-rotating TE19,7 takes the high-efficiency region at low gun field and with the V-2005 cavity it does not (choi2006v2005 Figs. 5–6, 10); the measured mode reproduced at 70 percent or more of the points of a digitised mode map (Choi Figs. 5–6, or anderson2004psfc Fig. 3); and one published start-up scenario (EURIDICE for the TH1507 or TH1507U, or the MAGY start-up in anderson2005phd) is reproduced. (4) R27: at least one MUGS-4 run per phase published as a result record **Closed 2026-12-31: (1), (2), (4) and the start-up of (3) met; the mode map and the cavity difference of (3) not met (decision log)** |
| M9 | (approved 2026-12-31) From the gun to the cavity: a magnetron injection gun model (MODEL.md G1), so that pitch factor and beam radius come from the gun instead of being typed in | (1) G1 for diode and triode guns by adiabatic theory: alpha and beam radius from emitter radius, angle, cathode field or gap, gun field and voltage. (2) Checked on published guns with stated dimensions (EU 170 GHz 1995, MIT 170 GHz, CAEP 140 GHz): beam radius within 3 percent; alpha reported with the cathode field it needs, and that field within 10 percent of the published one. (3) Along W7-X SN6's voltage sweep, G1's alpha against ESRAY's (p_perp grows as V^1.27, adiabatic theory says V^1): outcome open; if G1 cannot do it, that decides whether a trajectory code (G3) is needed. (4) What alpha and spread errors do to power, best field and mode, for three tubes. (5) On mugs-web |
| M10 | (draft 2026-12-30) A window reflection in MUGS-4, with the wave delayed by the line, so that the start-up picks the solution | Muggli's Table 6.4.1.1 (EPFL 8 GHz): frequency range within 3 MHz at all four reflections with no rule for choosing a solution; MIT 140 GHz TE2,3's slow tuning run again with it |
| M11 | (draft 2026-12-30) Choosing the operating mode of a new tube (MODEL.md 3.9 E2) | For the frequency, power and limits of three published designs, the published mode is in MUGS's short list, with the limits that ruled out the others |

Post-v1 candidates (not committed), with MODEL.md levels: thermal drift loop (C5); gun models (G1–G2); beam-tunnel
spreads and space charge (T1); collector footprint and thermal (K1–K3);
Q.O. optics (Q1–Q2) and window thermal (W2); gun-geometry testing via the
`mig` module (G1–G3, sweeps); ML surrogates; effects of beam and insert
misalignment on frequency, losses and voltage depression [@dumbrajs1994eccentricity;
@dumbrajs1997insert; @mondal2023insert; @franck2017coaxdemo]; non-circular
cavities (azimuthally asymmetric or rippled walls, coupled azimuthal harmonics),
after M7.

## Delivery

- Tiers: **mugs** — CI only (tests, lint, benchmark script); **mugs-web** —
  testing and production on the Pi; production only with human approval.
- Triggers: push to `main` on GitHub → mirrored to Gitea → Woodpecker. Testing
  deploys on every green `main`; production on manual approval.
- Health endpoint per tier: `GET /healthz` (port assigned in ARCHITECTURE.md by
  pipeline-factory).
- Secrets (names only): none needed for v1.

## Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Physics learning curve stalls progress at MUGS-2/3 | high | high | Small milestones; LEARNING.md stages; reproduce textbook cases before W7-X |
| Code "agrees" with W7-X for the wrong reasons (tuned inputs) | medium | high | Label self-consistency vs independent checks (R13); test against analytic cases first |
| Published parameters inconsistent between papers (80 vs 81 kV, α 1.2 vs 1.3) | high | low | One cited parameter set in `reference.py`; sensitivity shown, not hidden |
| Comparing against a published number with a different definition (e.g. total vs cavity efficiency, cold vs self-consistent Q) | high | high | Definitions fixed in MODEL.md §0.7; `reference.py` stores each quantity with its definition; caught twice already (MODEL.md §3.6) |
| Live runs overload the Pi | medium | medium | One run at a time, timeouts, cache by parameter hash, heavy runs precomputed |
| Related groups (e.g. PoliTo) publish an integrated simulator first | medium | medium | MUGS is a learning project first; differentiate by being open, coupled and validated |
| Magnet geometry is invented, limiting realism | certain | low | Stated in docs; replace if real coil data is found |

## Assumptions

- Runs on CPU in double precision; no GPU needed in v1.
- Pace is set by learning; milestones carry done-criteria, not dates.
- Magnet geometry stays illustrative unless real coil data is found.
- W7-X published design values are the v1 benchmark; geometry not yet in hand
  (cavity wall profile, beam tunnel, launcher, collector) is tracked in the
  TH1507 research issue ([#1](https://github.com/n8k/MUGS/issues/1)).
- Space-charge voltage depression in the cavity (≈ 5.5 kV estimated for W7-X,
  MODEL.md §2.2c) is applied to the BeamState before the interaction in MUGS-3.
- mugs-web production is public at https://mugs.n8k.org (Cloudflare Tunnel, no sign-in;
  decision 2026-12-26); testing stays on the home network.
- The EliteDesk runs NixOS and can use the same flake (x86_64); it is a batch
  host, not a deploy target, in v1.

## Open questions

- Should the EliteDesk become a second Woodpecker agent (x86_64) for heavy CI
  jobs? (Post-M5.)
- Whether to contact the PoliTo group and/or Tsukuba PRC / QST, and when. (Nate)

## Decisions

| Date | Decision | Reason | Alternatives considered |
|---|---|---|---|
| 2026-11-24 | Name MUGS ("Mostly"), id `mugs` | Honest scope for a learning project | TUGS ("Totally") |
| 2026-11-24 | Python for both apps | SciPy special functions, numerical stack, existing code | Rust/Go (Tier 1): no comparable scientific stack for this work |
| 2026-11-24 | R allowed only as Tier 3 when a specific R package is needed, with reason recorded | Nate's footnote "consider R, as needed" | Exclude R |
| 2026-11-24 | GitHub canonical, mirrored to Gitea; CI on Woodpecker | Nate's standard setup | GitHub Actions |
| 2026-11-24 | Deployed demo mugs-web, built after MUGS-1 | Show how modules fit together; exercise pipeline early | Build at end of v1; no demo |
| 2026-11-24 | FastAPI + HTML + matplotlib SVG | Light, in nixpkgs, trivial health endpoint | Streamlit, Panel |
| 2026-11-24 | Heavy runs precomputed (EliteDesk), not live on the Pi | Pi CPU/memory limits | Live runs with queue |
| 2026-11-24 | MIT licence | Nate's choice | — |
| 2026-12-14 | Physics described in a separate `docs/MODEL.md`, following Novarese et al.'s six-component decomposition plus auxiliary systems | Separate physics (MODEL.md) from software (ARCHITECTURE.md) | Physics inside ARCHITECTURE.md |
| 2026-12-14 | Efficiency targets corrected: 45–50 % is total with depressed collector; ≈ 30 % without; cavity-only η_el low-to-mid 30 %s | Sources checked during MODEL.md §3 (Dammertz et al. 2002) | Keep 45 % (wrong definition) |
| 2026-12-14 | Cold-cavity Q target 855, self-consistent Q 1100 | Dammertz et al. (KIT) gives both | Single Q ≈ 1100 |
| 2026-12-14 | K0 collector energy bookkeeping added to v1 | Small; needed to compare with W7-X's published total efficiency | Leave all collector work post-v1 |
| 2026-12-14 | Gun geometries testable later: `MagnetronInjectionGeometry` → solver level → `MagnetronInjectionReport`, interface fixed in ARCHITECTURE.md now, `mig` module post-v1 | TH1507 electrode geometry not public; design synthetic geometries and score them against published figures | Hard-code one gun model |
| 2026-12-14 | Positioning: MUGS is an open, multiphysics, system-level coupling — not "the first integrated gyrotron simulation" | Marti et al. (2024) already simulate the beam path gun → collector in one electron-optics model | Keep the "nothing unified exists" claim |
| 2026-12-14 | Master bibliography `docs/references.bib`, cited by key (`[@key]`) everywhere, with a check-status field and a test that every key exists | Avoid duplicate/inconsistent citations; BibTeX feeds a future proposal/thesis; record how well each source was checked | Cite in full within each document |
| 2026-12-21 | Result records reach the Pi by rsync over SSH into `/opt/cicd/mugs/<tier>/results/`, mounted read-only into mugs-web; a restricted `mugs-results` user may only run rrsync there | Keeps git small (a record is ~130 kB, sweeps are tens to hundreds of records); records appear without a deploy; the directory is already backed up by Borg | Commit curated records to the repo (baked into the image); both; Syncthing |
| 2026-12-22 | CI runs the sweeps in `sweeps/` into each tier's results after its deploy or promotion (`sweep` step, `tools/ci_sweep.sh`), pruning each sweep's stale records | Records follow the deployed chain version without a manual run and publish; recorded points are skipped, so a deploy that keeps the chain costs seconds | Manual sweep and `publish_results.sh` (kept for other sweeps); a scheduled job |
| 2026-12-22 | mugs-web (both tiers) moves from the Pi to the EliteDesk; names stay on the Pi's nginx; image becomes x86_64; results publish to `mugs-results@elitedesk` | Pi offload (NixOS repo plan); live runs get faster; results are produced on the EliteDesk anyway | Stay on the Pi |
| 2026-12-22 | M7 after v1: coaxial cold cavity, catalogue-driven presets and a generated tube schematic; the run-time sentence becomes a measured value now | The literature read 2026-12-21 gives the coaxial theory (Franck Annex B, open licence) and check data (Rześnicki App. A.1, Franck Table 3.1), and five catalogue entries with complete cavity data; mugs-web moved to the EliteDesk, so the fixed "10–30 s on the Pi" became wrong | Coaxial interaction (self-consistent) in M7 too: only if MUGS-3 extends cheaply; drawings traced from papers: copyright, and not generic |
| 2026-12-23 | Preset inputs: published / derived / assumed, as in R20; only tubes with everything at the cavity published are presets | Gun field and cathode distance only feed the illustrative magnet and the gun-to-cavity beam plots, not the cavity, interaction or output results; space-charge depression does affect results, so it is computed, not defaulted; published compressions cluster at 23.5-25.7 (W7-X, QST at four frequencies) | Defaulting depression; inventing collector voltages; offering tubes with guessed cavity data |
| 2026-12-22 | M7 coaxial-solver tolerances: eigenvalue 0.1 %, diffractive Q 5 % | Proposed with the M7 draft; accepted by Nate | – |
| 2026-12-22 | "Asymmetric" in M7 means misalignment (offset or tilted insert, offset beam), drawn when a source gives it; asymmetric tapers are already drawn to scale; non-circular cavities come after M7 | A literature check found misalignment is the practical, well-studied case and applies to catalogue tubes (Dumbrajs & Pavelyev 1997 treat `fzk-coax-140`); non-circular cavities need a coupled-azimuthal-harmonics solver and no catalogue tube uses one | Non-circular cavities in M7 |
| 2026-12-18 | Start currents added to M4 as a should requirement (R18); operating-mode selection stays post-v1 | Small linear calculation on C0 + C1; shows I_MIN, the soft/hard-excitation boundary and which neighbouring modes could start first, before C4; published check available. Mode selection only matters for new tubes (G7) | Leave both gaps; add both to v1 |
| 2026-12-17 | M4's published target is the Danly & Temkin 2nd-harmonic peak (η⊥ = 0.72 at F = 0.22, μ = 16.0), harmonics 3–5 as extra checks | An exact, published, solver-only check independent of the W7-X data; the paper fully specifies the method (RK4, ±√3·μ/2 limits, 32 phases, Δ optimised) | An unnamed "published curve"; W7-X data only |
| 2026-12-17 | Other gyrotrons as a post-v1 goal (G7); no tube-specific numbers in module code (R17); coaxial cavities, triode guns, multi-stage collectors and multi-mode operation tracked as future capabilities, designed when the literature covers them | The modules are already general (W7-X appears only in `reference.py` and two builder functions); cheap to keep it that way now, costly to undo later | Keep MUGS W7-X-only; design all tube types up front |
| 2026-12-14 | Q0 ideal Q.O. converter and W1 lossy-slab window added to v1 | Total efficiency and the energy balance need the power after the window; MUGS-3 alone stops at the cavity | Assumed loss factors without modules; keep both post-v1 |
| 2026-12-23 | MUGS-4 is M8, after M7, built P1 (relativistic electrons, inside MUGS-3) → P2 (time-dependent single mode) → P3 (multimode) | The MIT branch end (MUGS-3 4.40 T, MAGY 4.37 T) points at the electron equations; time dependence is needed for start-up and mode competition anyway. A full-orbit check suggests the relativistic correction alone moves the edge only about 0.15 percent in field, so the MIT target is a test with an open outcome (research/NOTES_MUGS4.md) | Start M8 before M7; steady-state relativistic model only |
| 2026-12-23 | MUGS-4 starts as a second solver and check; it replaces MUGS-3 only if it matches MUGS-3 within tolerance at low β⊥ and is closer to the published data on every benchmark (W7-X, MIT, Tax, Kalaria) | Keep the fast, validated model until the new one is proven better everywhere | Replace MUGS-3 at once; never replace |
| 2026-12-23 | M6 (MUGS-3) tolerance: (1) code benchmarks within ±2.5 % in power and efficiency where the other code's inputs and outputs are stated numerically; benchmarks read off a figure or with inputs missing are reported with their reading uncertainty, not held to ±2.5 % (2.5 % taken as typical code-to-code agreement for the same simplified physics, a first-draft bar); (2) W7-X design point at the branch maximum (the operator tunes B; self-consistent Q depends strongly on the point on the branch: 1110 at the maximum, 1238 at the nominal 5.56 T): self-consistent Q within ±5 % of KIT's computed 1100 (model against model), output power within ±5 % of the nominal 1 MW, total efficiency in the published 45–50 %; (3) the measured W7-X points within the ±5 % calorimetric–electric agreement band with the diode-gun α, within twice the band with the chain's fixed α. The band is an agreement range, not a stated standard deviation; it counts only the power measurement, not the unpublished field and α of each point (wording revised 2026-12-23, same limits). M6 closed as a first draft; the gaps may close further later | Achieved 0.0–2.5 % on the code benchmarks, Q 1110, 1.006 MW, 46.0 %, measured −2.9 / +4.6 % (diode α). The gaps left are input uncertainties (α, cavity shape, neutralisation), documented in `research/NOTES_VALIDATION.md` | ±20 % (rejected 2026-12-22: too loose) |
| 2026-12-23 | M7 R19 diffractive-Q criterion amended: required within 5 % only for the operating mode TE34,19 and its design competitors TE33,19, TE35,19, TE31,20, TE32,20 (achieved: within 1.5 %); for the 33 App. A.1 modes with caustic within 2 mm of the insert, the median Q error (base 2.5 %) and the share within 5 % (base 24/33) are reported and held by a regression test; known: Q 6–17 % high for several modes with the caustic near or inside the insert, TE25,22 / TE25,23 mode-mixed | Eigenvalues (2e-4) and Franck's SIM frequencies (6e-7) match; the Q gaps sit where the single-mode equivalent-hollow-profile model is weakest (no insert-induced mode conversion) and the insert drawing is schematic (0.1° of taper moves those Q values 10–20 %; no single geometry variant fixes the band). Modes that matter for mode competition pass (`research/NOTES_COAX.md`) | Q within 5 % for all band modes (not met: 24/33); refitting the insert geometry to the table (rejected: hides model error) |
| 2026-12-24 | R20: a pitch factor whose convention is unpublished is taken as the cavity value after depression and shown as assumed, with the other reading's output power on the run page; MIT 110 GHz (`mit-110-te22-6`) becomes a preset | The two readings differ by 10–11 percent in MUGS-3 power for MIT (1.64 against 1.82 MW at alpha 1.4, research/NOTES_ANDERSON_2004.md); "after" is 12 percent above the measured power, "before" 23 percent; MAGY lies between | Leaving the tube out until the convention is found |
| 2026-12-24 | FZK 140 GHz coaxial (`fzk-coax-140`) becomes a preset with beam radius 10.0 mm | Kern 1996 gives "about 10 mm", Re/Ro about 1/3 (p. 177) and draws the beam at Re/Ro 0.325–0.345 (Fig. 2.8); the TE28,16 coupling maximum is at 10.05 mm | Searching Piosczyk et al. (1996–97) for an exact value first |
| 2026-12-24 | MIT 110 GHz with Choi's V-2005 cavity (`mit-110-te22-6-v2005`) becomes a preset (Nate, chat) | Everything at the cavity published or digitised (Fig. 2), alpha's convention assumed as R20 says; MUGS-1 matches Choi's five cold frequencies within 2 MHz and Q 837; MUGS-3 within 5 percent of MAGY (1.62 MW) and the measurement (1.67 MW) | Keeping it as a validation case only |
| 2026-12-24 | The EU 2 MW 170 GHz coaxial industrial prototype (`ted-coax-170-2mw`, Piosczyk 2006) becomes the ninth preset, by R20 | Table I: same cavity, launcher and mirrors as `fzk-coax-170`, at 90 kV, 75 A, alpha 1.3, 10 mm, 6.87 T, so everything at the cavity is published; MUGS gives 1.76 MW out and 42.6 percent total at the design field against 2 MW and above 45 percent | Keeping the entry incomplete by leaving out the shared cavity (it is published for this tube) |
| 2027-01-01 | The FZK 165 GHz axial-output coaxial tube (`fzk-coax-165`, Iatrou et al. 1997) becomes a preset (Nate, chat), at its highest measured point (6.63 T, 86 kV, 51 A, α 0.86, 9.63 mm, 1.7 kV depression, 3.5 percent spread) | The full cavity and insert are published; MUGS gives 164.976 GHz and Q 3061 against 164.976 GHz and 3010, 1.21 MW out against 1.17 MW measured, and 1.454 MW at the cavity exit against 1.46 MW RF at the design point (validation re-run). Separate from `kit-coax-165`, the later lateral-output version of the tube | The design point (Table II) as the preset: its highest measured power would then be compared at other conditions |
| 2027-01-02 | Two TE22,6 tubes at 140 GHz become presets (Nate, chat): `bveri-140-te22-6` at its measured point (68 kV, 28 A, 5.5 T) and `fzk-140-te22-6` at its design point, with the design paper's 4 mm roundings and taper lengths assumed | BVERI publishes its whole cavity and which mode runs at which field, with the mode pair of the MIT 110 GHz tube (TE22,6, TE-19,7): a second test of mode competition. FZK: the assumed corners give Q 1042 against 1000. Both are compared with their measured power at the measured field, because another mode or the gun keeps them from MUGS's best one: −15 percent (amber) and +42 percent (red) | Leaving FZK an entry without a preset until its drawing is found |
| 2027-01-02 | The KIT D-band tube (`kit-dband-140-te22-8`) becomes a preset at its design point, with inferred tapers (Nate, chat) | The original cavity's drawing and the 2002 design study give the shape; sharing the longer midsection's 3 mm between both tapers gives Q 1235 against 1240, and the design point agrees with EURIDICE (42.2 against 41.2 percent). Nine modes were measured in this one cavity | Opening it at the measured point: the source gives no field or α there |
| 2026-12-24 | M8 tolerances revised: P1 η⊥ within 0.005 on the plateau and the efficiency edge within 0.002 in detuning (was 0.01 everywhere); low-β⊥ check within 0.5 percent at β⊥ 0.15 plus β⊥² scaling (was M6 tolerances at β⊥ ≤ 0.2); P2 compared at a soft-excitation point away from the fold, sweep end against MUGS-3 as well as MAGY; P3 adds Choi's V-2003 against V-2005 TE19,7 outcome and a 70 percent map-point agreement | Slow-variable against full orbit (Gaussian, μ 16, F 0.08, alpha 1.4): plateau gap 0.0006 / 0.0016 / 0.0049 / 0.011 at β⊥ 0.15 / 0.2 / 0.3 / 0.43, up to 0.083 at the edge where η⊥ falls about 12 per unit detuning; so 0.01 is too loose on the plateau (the old model nearly passes) and too tight at the edge; M6's 5 percent is ten times the 0.45 percent gap at β⊥ 0.2. MUGS-3 has several roots at one field and fold-edge noise of 1–3 percent (TODO). "Qualitative" alone could not fail | The 2026-12-23 proposal |
| 2026-12-25 | MUGS-3 draws the velocity spread as a Gaussian in the pitch factor (25 equal-probability classes of 64 phases), as EURIDICE and TWANG do; a Gaussian in v⊥ stays as `spread_distribution = "perp"` (chain 0.7.0) | MUGS-3 lost about half the power other codes lose to a spread; not numerics and not the equations but the distribution (kalaria2017phd App. A.3). On Kalaria's W7-X benchmark (App. A.5) the alpha form loses 4.5 / 7.3 percent at 15 / 20 percent alpha spread against TWANG 4.3 / 7.1 and EURIDICE 6.1 / 10.4 (Gaussian in v⊥: 2.8 / 5.1; research/NOTES_SPREAD.md). Which shape is physical is not settled | Keeping the Gaussian in v⊥ and 9 classes |
| 2026-12-25 | Two chain inputs: `neutralisation` (fraction of the space-charge depression removed in long pulses; α falls at constant p⊥) and `wall_loss_factor` (surface resistance against ideal copper). Defaults keep the M6 inputs (0, 1); presets keep them, marked assumed, until a source gives a value (chain 0.8.1) | The M6 re-read with relativistic electrons (research/NOTES_M6_RELATIVISTIC.md) needed both, applied by monkeypatch; as inputs the runs are reproducible and visible on the run page | Leave them as validation-only patches; set presets to KIT's 1.8 and 70 percent by default |
| 2026-12-26 | mugs-web production public at `mugs.n8k.org` through the existing cv-mcp Cloudflare Tunnel, open to anyone; testing stays LAN only | Show the work (outreach to authors, applications) without asking people to sign in; the app is read-only with validated numeric inputs, one run slot and a timeout | Cloudflare Access (sign-in for every visitor); a public tier with presets and records only (no live runs); stay LAN only |
| 2026-12-26 | Every published value MUGS is compared with has a status: green, amber (up to twice the green limit) or red. Green limits: cold frequency 0.05 %, cold Q 5 %, codes with the same beam and field 2.5 %, codes with inferred inputs or read off a graph 5 %, W7-X measured 5 % with the diode-gun α and 10 % with α fixed, highest measured power 10 %, re-runs at the source's conditions 5 % (`validation.CLASSES`). CI fails on a change, not on a colour: a worse status, or a move of more than 0.5 points (0.01 for frequency) that `src/mugs/validation.json` does not record. A worse status is accepted by committing the new numbers with a one-line reason | See whether changes make MUGS better or worse without blocking on known misses; limits follow the quality of the reference, not MUGS's score. Start: 31 green, 6 amber, 3 red | One pass/fail tolerance with a known-miss list; a results history database (git history is enough) |
| 2026-12-26 | M8 P3 start-up scenario: Schlaich's EURIDICE start-up of W7-X SN6 (schlaich2015timedependent Figs. 3.5–3.6). "Reproduced" means: the same end mode, alone; end power inside the measured corridor and within 10 percent of both KIT codes (EVRIDIKI, SELFT); end frequency within 20 MHz of both codes and of the measurement; the operating mode's 10, 100 and 600 kW times inside the band of the two codes. Transients are reported, not scored. Tax 2013 (MIT V-2005) is an extra test with an open outcome | The criterion named EURIDICE for the TH1507 without a tolerance; KIT's own two codes disagree on the transients, so only what they agree on is scored | Scoring the transients against EVRIDIKI alone; Tax 2013's measured start-up as the criterion (no criterion change needed with EURIDICE) |
| 2026-12-30 | A status for the field of best power on `/validation`: green within 0.2 %, amber within 0.5 % (`validation.CLASSES["field"]`, approved by Nate). A row needs a source that varied the field to find its best power or efficiency; modes held off their best field by another mode, by the source's own account, are left out | Shows the open MIT 110 GHz offset and the tubes without one side by side | Notes and tests only |
| 2026-12-30 | M8 closes with its two MIT criteria recorded as they come out, not lowered (Nate, chat): the mode map (12 of 42 points, 70 percent asked) is not met; the V-2003 against V-2005 difference was not reproduced, and is run again first, because a noise-floor bug (fixed in chain 0.9.7) touched those runs | The map cannot pass 19 of 42 whatever the competition does, so the miss does not depend on the bug; the cavity difference and the start-up scenario do | Lowering the 70 percent; leaving M8 open until the 0.9 percent field offset is explained |
| 2026-12-31 | **M8 closed.** Met: P1, P2, the W7-X start-up (records 598e260aff49757e and b8afc3c810e7faa3) and R27. Not met: the MIT mode map (13 of 42) and the V-2003 against V-2005 difference (TE19,7 in 0 of 30 against 2 of 30 runs) | The reruns with the fixed noise floor confirm all three P3 verdicts (research/NOTES_MUGS4.md) | |
| 2026-12-31 | **α from the gun** on mugs-web and in sweeps (M9 item 5), from one known point: p⊥ ∝ V^1.267 for W7-X, V^1.03 for MIT 110 GHz, inside the voltages the evidence covers; other tubes keep typed α (Nate, chat). Replaces the decision of 2026-12-23 not to add a voltage rule for α | That decision held until a gun model existed. The step sits in front of the chain, so results, record ids and the chain version are unchanged. 1.267 comes from a simulation of a W7-X tube and brings both measured W7-X powers closer (+1.7 and +2.5 percent against −3.3 and +4.2). The M9 acceptance values 1.359 and 1.287 were for p⊥ ∝ V; with 1.267 they are 1.401 and 1.276. `/validation` is left as it is. MIT 170 GHz needs a table and comes second |

## Sources

Master bibliography: [`docs/references.bib`](references.bib). Key sources for
this plan: [@novarese2025integrated; @dammertz_w7x_kit; @dammertz2002tps;
@gantenbein_w7x_iaea; @avramides2012euridice]. Planning record:
`research/BRAINSTORM.md`; physics and per-component sources: `docs/MODEL.md`.
