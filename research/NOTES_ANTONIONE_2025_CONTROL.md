# Notes on Antonione et al. 2025: beam-current control for the ITER European gyrotrons

**Citation key:** `antonione2025control`

A. Antonione, G. Carannante, K. Cindric, M. Ferrari, G. De Tommasi, "Control System Development and Testing for
the Electron Beam Current of ITER European Gyrotrons", *IFAC-PapersOnLine* 59(11), 210–215 (2025),
doi:10.1016/j.ifacol.2025.09.550.
- **Licence:** CC BY-NC-ND 4.0. Short quotes with attribution are allowed; no adapted figures. Paraphrased here.
- **Read in full 2027-01-01** through Guy (6 pages; the text layer repeats p. 210 on several pages, the rest was
  read from the unique lines).
- Follow-up to `antonione2025thermal` (the thermal lumped model of the MIG). Tube: the Thales EU 170 GHz, 1 MW
  gyrotron at FALCON (EPFL); no catalogue id assigned here.

## What it reports

- **Problem:** at switch-on the emitter cools by the Nottingham effect and the beam current drops (risking mode
  loss); after a pulse the emitter overheats and takes about 10 minutes to settle, so an early restart emits too
  much current. ITER needs on-demand pulses, not the present short test pulses.
- **Model:** the lumped thermal model takes filament power and accelerating voltage (about 70 kV), computes
  component temperatures and the emitted current (Richardson–Dushman with Schottky lowering); the Nottingham power
  (tens of watts) is added in the on-phase. Hyper-parameters (boundary conditions, gradients) are fitted by
  particle swarm to measured beam currents.
- **Code:** written in C++ and ported to the MARTe2 framework as a General Application Module (ModelGAM), with a
  ControlGAM for the logic. The paper cites only the MARTe2 documentation; **no repository or code-availability
  statement** (which answers the question in the bib note).
- **Controller:** per phase a 5 s transient rule (maximum or minimum filament current, or feed-forward, depending
  on a ±10 percent threshold), then feed-forward plus PI (on-phase, noisy measured current) or PID (off-phase,
  on the model's expected current), with bang-bang outside ±10 percent. Table 1 lists the gains (on: feed-forward
  20 A, KP 0.5, KI 0.003; off: 18 A, KP 3, KI 0.03, KD 30).
- **FALCON test (Fig. 4):** a model-derived three-step filament waveform at 73.5 kV, aimed at 43 A, in two
  sessions two weeks apart: similar shape but a 1–2 A offset unexplained by the waveform difference; 180 s too
  short to see convergence.
- **Simulation:** four 180 s pulses, first peak 49 A, target 47 A. Feed-forward alone lets later first peaks reach
  56 A (about 15 percent high); the controller holds the target in tens of seconds. A ±1.5 percent boundary
  temperature in the "plant" model reproduces the ±2 A (transient) and ±1 A (steady) offsets seen in experiment.

## Relevance to MUGS

- No MUGS check: MUGS has no emitter thermal model. It is context for the beam-current transient at the start of
  long pulses (the current drops a few amperes within seconds, as in the W7-X and TH1507U records), which MUGS
  treats only as a given current.
- MIG_REFERENCES.md asked where the model code lives: not stated in this paper either.

## Status

Read in full: `mugs_status` fulltext.
