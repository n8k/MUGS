# Anderson 2005 — PhD thesis, MIT 1.5 MW 110 GHz gyrotron

**Citation key:** `anderson2005phd` (also `choi2004magy`, read 2026-12-31: research/NOTES_CHOI_2004.md)

Source: J. P. Anderson, *Experimental Study of a 1.5-MW, 110-GHz Gyrotron
Oscillator*, PhD thesis, MIT EECS, 2005, https://hdl.handle.net/1721.1/30158.
MIT thesis, all rights reserved: paraphrased; figures described, not copied.
Chapters 3–4 contain `anderson2002gun` and `anderson2004psfc` almost word
for word; only what is new is listed here. Catalogue: `mit-110-te22-6`.

## What the thesis adds

### Read from the thesis (2026-12-28, PDF from Nate; Secs. 2.4, 4.1–4.4, 6.3)

- **Fig. 4-5 (MAGY start currents) at 300 dpi:** minima at 4.410, 4.529 and 4.651 T, 6.4, 5.9
  and 6.1 A (TE21,6, TE22,6, TE23,6; about ±5 mT, ±0.5 A). The earlier reading by eye had TE23,6
  at 4.62 T. MUGS with a fixed cold field and no depression gives 4.415, 4.533 and 4.651 T, 7.5,
  5.7 and 5.0 A: **within 5 mT for all three modes.** Every other MUGS curve is off by 4 to
  106 mT, so the figure is most likely a fixed-field calculation without depression. The
  thesis does not say; Sec. 2.4 only says the user may give MAGY initial cold-cavity profiles.
- **Withdrawn: "the mode spacing differs"** (2026-12-27, below). It came from the 4.62 T reading.
- **Fig. 4-19 (MAGY power over voltage, TE22,6, 4.4 T, 40 A), digitised**
  (`data/reference/anderson2005_fig4-19_voltage.csv`, `tools/magy_voltage_scan.py`). MUGS-3 with
  its 5.3 kV depression and p⊥ ∝ V (α 1.4 at 96 kV) follows the curve: 265 against 203 kW at
  75 kV, 1.02 against 0.90 MW at 87, 1.61 against 1.60 MW at 95, and **both lose the mode
  between 95 and 97 kV.** MAGY's α during the scan is not given.
- **Fig. 4-16 (power over field, 96 kV) does not fit Fig. 4-19.** Its MAGY curve ends at
  4.364 T, but at 4.4 T the voltage scan is already at its end at 95–97 kV. Scaled by B ∝ γ
  that end is at about 4.40 T at 96 kV, where MUGS has it (4.400 T). So MAGY's field scan is
  about 36 mT (0.8 percent) below MAGY's own voltage scan and MUGS. The thesis does not
  explain it; an adjusted field axis or other beam inputs are possible.
- **The measured low-field ends have nearly the same offset in all three modes** (Fig. 4-16,
  MUGS at α 1.4): TE21,6 4.231 against 4.284 T (53 mT), TE22,6 4.363 against 4.400 T (37 mT),
  TE23,6 4.477 against 4.519 T (42 mT). That looks like a field scale 0.8–1.3 percent
  apart, not an error that grows with the mode. α at the TE21,6 and TE23,6 points is not given.
- **The map's modes are flat-top modes.** Voltage and current were held at 96 kV and 40 A
  (p. 73), and TE23,6 gave 1.1 MW at 4.487 T by calorimeter over pulses of about 2.6 µs (pp.
  75–76). A mode read during the voltage rise does not explain the map.
- TE19,7 and TE20,7 are counter-rotating (p. 135), as MUGS assumes. The internal-converter
  tube, same gun and cavity, has TE21,6, TE22,6 and TE23,6 limits "about the same" (p. 135).
- α probe error: ±10 percent on p. 70, around 20 percent on p. 78. The text gives α 1.4 and
  10.24 mm for Figs. 4-4 and 4-5, the caption of 4-4 α 1.435 and 10.5 mm; for TE22,6 the
  difference is 4 mT in MUGS.
- The voltage rise takes about 1 µs (Fig. 4-15); the MUGS map runs use 300 ns.

### Start-oscillation currents against magnetic field (Figs. 4-4, 4-5)

Both plots: 96 kV, alpha 1.435, beam radius 10.5 mm, starting currents of
the TE22,6 neighbours versus cavity field. Fig. 4-4 from the single-mode
linear theory (their Eq. 2.19, Gaussian profile); Fig. 4-5 from MAGY
(courtesy of S. Cauffman, CPI). Minima read by eye from the plots (about
±0.01 T, ±1 A):

| Mode | Single-mode theory (Fig. 4-4) | MAGY (Fig. 4-5) | MUGS-2, no depression | MUGS-2, depression 5.0 kV |
|---|---|---|---|---|
| TE21,6 (co) | about 4.49 T, 6 A | about 4.41 T, 6 A | at or below 4.415 T (edge of scan), 7.5 A | at or below 4.40 T |
| TE22,6 (co) | about 4.62 T, 5 A | about 4.52 T, 6 A | **4.533 T, 5.7 A** | 4.498 T, 5.6 A |
| TE23,6 (co) | about 4.74 T, 4 A | about 4.62 T, 6 A | 4.651 T, 5.0 A | 4.616 T, 4.9 A |

MUGS-2 here: the digitised Anderson cavity (R 19.80 mm), the same inputs,
`interaction.start_current_amps`, B from 4.40 to 4.80 T.

- **Corrected 2026-12-26: the comparison below has to be redone** (done, next item). These MUGS-2
  start currents keep the cold field shape, which is unreliable in an open
  cavity (research/NOTES_LINEAR_START.md). Self-consistently (`linear.py`,
  same inputs) the minimum nearest MAGY's is, for TE22,6, 4.553 T and 8.2 A
  without depression and 4.518 T and 8.0 A with 5.0 kV (MAGY about 4.52 T,
  6 A), and for TE23,6 4.683 T and 6.4 A or 4.648 T and 6.2 A (MAGY about
  4.62 T, 6 A). Each curve has several minima, and TE21,6's was not scanned
  far enough to match one, so agreement on the field scale is not
  established.
- **Redone 2026-12-27, with MAGY read by eye (replaced by "Read from the thesis" above)**, all three modes, minima as field
  and current; in brackets MUGS minus MAGY:

  | MUGS curve | TE21,6 | TE22,6 | TE23,6 | Mean |
  |---|---|---|---|---|
  | MAGY | 4.41 T, 6 A | 4.52 T, 6 A | 4.62 T, 6 A | |
  | fixed field, no depression | 4.415 T, 7.5 A (+5 mT) | 4.533 T, 5.7 A (+13) | 4.651 T, 5.0 A (+31) | +16 mT |
  | fixed field, 5 kV | 4.381 T, 7.3 A (−29) | 4.499 T, 5.6 A (−21) | 4.616 T, 4.9 A (−4) | −18 mT |
  | self-consistent, first, no depression | 4.421 T, 11.6 A (+11) | 4.553 T, 8.2 A (+32) | 4.684 T, 6.4 A (+64) | +36 mT |
  | self-consistent, first, 5 kV | 4.387 T, 11.3 A (−23) | 4.517 T, 8.0 A (−3) | 4.647 T, 6.2 A (+27) | +1 mT |
  | self-consistent, second, 5 kV | 4.459 T, 5.5 A (+49) | 4.589 T, 4.1 A (+69) | 4.719 T, 3.4 A (+99) | +72 mT |

  - **The field scale agrees** on average within 0.8 percent (0.4 percent for the three
    closest curves). The field alone cannot tell them apart: fixed field with or without depression
    and self-consistent with depression fit equally well (rms about 20 mT).
  - **The currents favour the fixed field** (5–7.5 A against MAGY's 6 A; self-consistent
    6–11 A). Choi 2006, the same group, computed start currents from MAGY's cold fields.
    So Fig. 4-5 is probably a fixed-field curve, but the source was not checked: MIT's
    repository could not be read on 2026-12-27.
  - **The mode spacing differs.** From TE21,6 to TE23,6 MUGS has 235–263 mT and the thesis's
    own linear theory 250 mT, but MAGY 210 mT, with about ±14 mT of reading error. So MUGS
    puts TE23,6 26–53 mT too high relative to TE21,6. This has the sign of TE23,6's larger
    fold gap (research/NOTES_MUGS4.md), but rests on values read by eye.
  - **Needed:** Fig. 4-5 digitised, and the thesis's sentence on how MAGY's start currents
    were computed.
- **As first read (2026-12-23), MUGS agrees with MAGY on the field scale**: TE22,6 within 0.01–0.02 T
  (0.3 percent) and the minimum start current within 0.3 A; TE23,6 within
  0.03 T. The authors' own single-mode theory sits about 0.1 T (2 percent)
  above MAGY.
- Which depression MAGY used is not stated; MUGS brackets MAGY with and
  without it.
- **Consequence for the 0.9 percent offset** (TODO; rests on the fixed-field
  match, so open again): the linear (start-up)
  physics puts MUGS and MAGY at the same field. The offset seen in the power
  curve is therefore at the **lower end of the high-efficiency branch**: MAGY
  (time-dependent) carries the oscillation down to about 4.37 T, MUGS-3's
  steady-state branch ends higher (4.40 T with depression, 4.44 T without).
  Candidates: where a steady state stops existing versus where the
  continuation gives up, or physics left out of the slow-variable equations
  (RF magnetic force, axial momentum change) that matters at large
  amplitude, not in the linear limit.
- **Checked 2026-12-23**: alpha 1.4, depression 5.15 kV, 64 electrons.
  Continuing from 4.41 T downwards in 2.5 mT steps: efficiency 0.451, 0.456,
  0.452 at 4.41, 4.405, 4.4025 T, then no solution at 4.400 T. Brute-force
  starts (7 frequencies × 5 amplitudes) at 4.395, 4.385, 4.375 T find only
  near-zero states. So the MUGS-3 steady branch really ends at about
  4.401 T (a fold, efficiency peaking just above it): not a continuation
  failure. MAGY's curve goes on to about 4.37 T.
- That leaves the physics of the equations. The likeliest suspect is the
  weakly relativistic slow-variable model: at 45 percent efficiency the
  electrons lose about 10 percent of their energy (gamma 1.18), where the
  expansion in beta-perp squared and the neglect of axial-momentum change and
  the RF magnetic force are least accurate. MAGY solves the full equations.
  A fully relativistic electron pusher (orbit-level, like MUGS's own
  `orbit` module) for the steady state would test this; a post-v1 item.

### Other new points

- **Alpha probe accuracy**: the thesis gives a measurement error of about
  20 percent (citing Guss et al. 1991), against ±10 percent in the 2004
  paper. Either way the alpha of about 1.24 that reproduces 1.4 MW in MUGS
  lies inside it.
- **Best point** given at 4.35 T (4.36 T in the paper).
- **Coupling coefficient against beam radius** (Fig. 4-3, Eq. 4.1), beam at
  10.24 mm for maximum TE22,6 coupling; TE21,6 and TE23,6 couple almost
  equally there, so start-up order decides. Matches MUGS's flat power near
  10.1–10.24 mm.
- **Start-up scenario** (Figs. 4-6 to 4-9): start-current maps in
  (energy, alpha) for TE22,6 with Gaussian and cold-cavity profiles (nearly
  the same), neighbours' 20 A contours for B 4.50–4.56 T and beam radius
  10.1–10.9 mm, and a MAGY start-up run. Candidate data for MUGS's future
  start-up / mode-competition model.
- **Alpha probe method** (Eqs. 4.5–4.9): alpha from the probe's induced
  voltage, using the space-charge depression of Eq. 4.8 (same form as MUGS).
- **Window reflections** in the axial tube shift frequencies (Table 4.3,
  Eq. 4.11); the axial output waveguide radius at the window is 22.23 mm.
- **Cathodes**: work function 1.76 eV (spread 0.04 eV) for the first
  cathode and 1.88 eV (0.03 eV) for the second; global spreads 0.03 and
  0.02 eV. These differ from the 2002 paper's 1.6 / 0.07 eV (later analysis).
- **Internal-converter tube, first results (ch. 6)**: same gun and cavity,
  mode map like the axial tube but counter-rotating TE19,7 and TE20,7 nearly
  absent (the helical launcher radiates co-rotating modes only); only 460 kW
  (12 percent) in TE22,6 and 530 kW in TE21,6, because mirrors 1 and 2 were
  out of position. Fixed by 2010 (`tax2010imc`).
- **Emission nonuniformity**: see research/NOTES_NUSINOVICH_2001.md (MAGY: 2–3 points of efficiency). The MAGY study with measured beam parameters,
  spreads and nonuniform emission is Choi et al., IVEC 2004 (`choi2004magy`),
  not in the thesis.
