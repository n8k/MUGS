# MUGS — Brainstorm record

Source: chat session with Claude, 2026-11-24 (Nate's words are quoted; the rest
is a summary of the discussion). This is the record of where PROJECT.md and
ARCHITECTURE.md came from. It is not updated after the plan is approved.

## Origin

- Started from "Can I train a custom model on a Windows 11 ASUS Vivobook with an
  RTX 2050?" (4 GB VRAM: fine for small models; FP64 is slow on consumer GPUs).
- Then: "I want to build a unified gyrotron simulator."

## Nate's goal, in his words

> "This is for to prepare for my next major long-term project a Masters and PhD
> research in fusion. Megawatt capacity gyrotron is a key component of commercial
> viability for fusion power generation and as of today the only simulators are
> for specific sub-components … nothing unified. This is an unsolved problem, and
> I'd like to propose a 'Totally Unified Gyrotron Simulator' (TUGS) and test some
> simulations."

> "Realistically, admission to a masters or PhD program is still many years in the
> future for me. I don't have a physics background, so that means I have to learn
> a LOT. … I have TIME to read, follow the research, study, and PLAY with this idea
> of a simulator to learn more. It is by attempting and playing with the idea that
> I hope to humbly learn more, understand the physics, and eventually build enough
> background and credibility to eventually apply to a program. For now it's enough
> to rename the project 'Mostly Unified Gyrotron Simulator' (MUGS) and make an
> earnest start of it."

## Research found during the discussion

- Existing codes are per-subsystem: gun/collector (ESRAY, DAPHNE, ARIADNE, EGUN),
  cavity interaction (EURIDICE, CAVITY/SELFT, ROCK, TWANG/TWANG-PIC), plus
  launcher and thermal codes (e.g. MUCCA). Earlier integrated packages: GYROSIM
  (Fukui), GYREOSS (Bulgaria); status/openness unverified.
- Novarese, Cammi, Difonzo, Introini, Savoldi, "An integrated simulator towards a
  digital twin for MW-class Gyrotrons for fusion reactors", Fusion Eng. Des. 218
  (2025): states an overall simulator is missing; proposes state-space component
  models linked by inputs/outputs, built on existing codes; **no coupled results,
  no validation yet**. Future work: cavity modal analysis, stability, sensitivity,
  control, digital twin with sensor data + ML. => Evidence the problem matters;
  also the closest related effort (competitor or collaborator).
- Local gyrotron groups: University of Tsukuba Plasma Research Center (MW
  gyrotrons 14–300 GHz; T. Kariya, R. Minami) and QST (ITER/DEMO gyrotrons), both
  in Ibaraki.
- Benchmark tube: W7-X 140 GHz / 1 MW (TH1507), TE28,8, 81 kV, 40 A, α 1.3,
  B_cav 5.56 T, B_gun 0.237 T, beam radius 10.1 mm, cavity radius 20.48 mm,
  cavity length 14.5 mm, Q ≈ 1100, efficiency ≈ 45 % (KIT/EPFL papers).

## Advice discussed (Claude's suggestions, not decisions)

- "Totally unified" would draw pushback in a proposal; a defensible thesis is a
  coupling framework + reduced-order modules + one physics result only coupling
  shows (thermal drift loop; gun→cavity sensitivity; control-oriented model).
- Best early credibility: a small open-source chain that runs and reproduces a
  published benchmark. Supervisor fit matters more than the proposal.
- Run on CPU in double precision; possible ML surrogates later.

## What was built (MUGS-0)

- Repo github.com/n8k/MUGS (MIT), Python: magnet (loop fields/flux), beam
  (relativistic + adiabatic compression), orbit (relativistic Boris pusher),
  modes (TE cutoff/caustic/coupling). 13 tests. W7-X checks: TE28,8 cutoff
  140.02 GHz; first coupling maximum 10.04 mm vs beam 10.1 mm; tracked orbit
  reaches α 1.293 / radius 10.10 mm (self-consistency check). Magnet geometry
  is invented.

## Planning answers (Clarify round 1)

1. Project id `mugs` — yes.
2. A library plus scripts and tests — yes.
3. Python for the scientific libraries — yes. Footnote: "we might need to also
   consider R, as needed."
4. CI: "Woodpecker as usual." GitHub is canonical and "I always set GitHub to
   mirror to gitea."
5. Nix flake devShell + keep pyproject — yes.
6. v1 = MUGS-0..MUGS-3, done when a self-consistent single-mode run reproduces
   W7-X design output within an agreed tolerance — yes.

## Deployed demo (decided)

- Nate: "I might want to deploy the simulator as an integrated tool to
  demonstrate how the modules fit together."
- Agreed: a second app, **mugs-web** — a small web page to pick parameters
  (fields, voltage, α, mode), run the chain, and see plots plus the W7-X
  comparison. Built right after MUGS-1 and extended with each module, so it
  tests the pipeline early and tells the "how the modules fit together" story.
  Deployed via the usual testing → production tiers on the Pi with a health
  endpoint and nginx.
- Framework approved: **FastAPI + plain HTML + matplotlib SVG**.
- Heavy runs (later stages, e.g. time-dependent multimode) are not run live on
  the Pi; the demo shows precomputed results. Nate: "For the heavier demos I
  have some new hardware that an HP EliteDesk with 32GB RAM, if possible."

## Intent statement — approved 2026-11-24

See PROJECT.md Summary/Goals; approved as written in chat ("Summary looks good,
approved").
