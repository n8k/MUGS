# Notes on Kreischer et al. 1990: MIT report PFC/JA-90-37

**Citation key:** `kreischer1990pfcja9037`

K. E. Kreischer, T. L. Grimm, W. C. Guss, R. J. Temkin, K. Y. Xu (MIT Plasma Fusion
Center), "Research at MIT on high frequency gyrotrons for ECRH", report PFC/JA-90-37,
October 1990. Submitted to the proceedings of the Suzdal meeting on strong microwaves in
plasmas. DOE-funded report; treated as all rights reserved, so these notes paraphrase and
use the values as data.
- **Read in full:** 14 pages, 2026-12-31. All pages have a text layer; Figs. 2–5 were also
  read as images. Values read off figures are approximate.
- **Companion paper:** `kreischer1990megawatt` (Phys. Fluids B, same tube, long and short
  cavities). See NOTES_KREISCHER_1990.md. Catalogue entry `mit-148-te16-2`.

## What is new against the Phys. Fluids B paper

- **The two-section cavity**, the third cavity of the megawatt experiment:
  - two straight sections of slightly different radius, then a linear uptaper, no input
    taper;
  - the field has a long tail at the input, which pre-bunches the beam;
  - calculated: a second axial mode with Q about 600, near the operating mode, but weak
    with the beam present;
  - no dimensions are given, so it cannot be a preset.
- **Results with it (Fig. 2, TE16,2,1, about 148 GHz, 74–78 kV, cavity and gun fields
  optimised at each current):**
  - 1.2 MW at 48 A, 32 percent, the best power of the experiment;
  - 39 percent at 26 A; 30–40 percent from about 6 A up;
  - single-mode TE16,2,1 emission at every point.
- **Theory against measurement (Fig. 3).** Self-consistent theory with the probed α at
  each current, approximate:

  | Current | Probed α | Theory | Measured |
  |---|---|---|---|
  | 10 A | 3.0 | 41 percent | 31 percent |
  | 21 A | 2.3 | 51 percent | 35 percent |
  | 35 A | 1.8 | 47 percent | 33 percent |
  | 48 A | 1.6 | 39 percent | 32 percent |

  The gap is smaller than for the long cavity, and the authors put the saturation of the
  efficiency down to α falling with current.
- **Table I, the three cavities** (theory at 80 kV, 35 A, minus 15 percent losses: 7
  percent Ohmic, 5 percent window, others):

  | | Short | Long | Two-section |
  |---|---|---|---|
  | L/λ | 4.8 | 6.0 | 6.3 |
  | Q | 311 | 468 | 508 |
  | Start current | 4.2 A | 1.8 A | 1.5 A |
  | Theory | 1.26 MW, 45 percent | 1.40 MW, 50 percent | 1.46 MW, 52 percent |
  | Best power | 0.93 MW at 104 kV, 40 A (22 percent) | 0.77 MW at 84 kV, 36 A (26 percent) | 1.2 MW at 78 kV, 48 A (32 percent) |
  | Best efficiency | 30 percent | 34 percent | 39 percent |

  - **Differs from the Phys. Fluids B paper:** there the long cavity has Q 420 and start
    current 1.5 A, the short one 4.2 λ, Q 300 and 6.4 A; the long-cavity peak is 30
    percent there, 34 percent here. The catalogue keeps the journal values and notes
    these.
- **Mode map at 74 kV, 35 A (Fig. 4)**, cavity field 5.6–6.3 T against cathode field
  2.0–3.0 kG:
  - TE15,2,1 (141.0 GHz) from about 5.68 to 5.77 T, TE16,2,1 (148.1 GHz) from about
    5.78 to 5.97 T, TE17,2,1 (155.1 GHz) up to about 6.25 T;
  - narrow TE(m,2,2) regions between them, on the backward branch (ω below the cyclotron
    frequency) as theory expects; TE14,2,2 (134.9 GHz), TE15,2,2 (142.1), TE15,2,3
    (143.5), an unnamed 154.0 GHz mode;
  - interception above about 2.6–2.9 kG cathode field, arcing below about 2.1–2.2 kG
    (mirrored electrons);
  - no TE(m,3,1), the main competitors in the long and short cavities;
  - 900 kW at low cathode field, high α; detuning Δ = 2/β⊥²(1 − Ωc/ω) = 0.56 there.
- **Probed α against cathode field (Fig. 5)**, the gun in the Bitter magnet at 80 kV,
  5.60 T, approximate:
  - α saturates as the cathode field falls, at about 2.8 or more (10 A), 1.9–2.0 (20 A),
    1.55 (30 A), 1.3–1.4 (40 A);
  - all currents fall to about 0.3 at 2.4–2.5 kG;
  - for 35 A the maximum is 1.4–1.6 against the design 1.93; the cause is unknown.
- **Spread diagnostics planned:** a retarding-potential analyser, and a short cavity
  with a start current of 35 A at α 2 that falls to 18 A with a 30 percent Gaussian
  spread in v∥.
- **Submillimetre step tuning (Fig. 6)**, long cavity, 80 kV, 35 A, Bitter magnet up to
  13 T:
  - TE(m,p,1) from TE5,2,1 at 141 GHz to TE27,6,1 at 328 GHz, p = 2 to 6, Q 460 to 2300;
  - mostly 300–600 kW;
  - TE27,6,1: 214 kW at 15 A (18 percent), 375 kW at 35 A (13 percent);
  - TE22,5,1 at 267 GHz: 330 kW at 15 A (27 percent), 537 kW at 35 A (19 percent); the
    figure the text refers to is missing from the report.
- **Table II, the 280 GHz design** against the 140 GHz one: TE42,7,1 (printed "TE4,7,1"),
  90 kV, 37 A, α 1.6, cavity radius 1.25 cm, beam radius 0.75 cm, L/λ 7.0, Q 620,
  compression 44, depression 5.6 percent. The 140 GHz column gives Q 450, 36 percent and
  4.0 percent depression (3.2 kV), again slightly different from the journal paper.

## MUGS checks (2026-12-31)

- **Cavity radius:** the Fig. 4 TE(m,2,1) frequencies give cutoff radii of 7.493 mm
  (TE15,2,1), 7.495 mm (TE16,2,1) and 7.501 mm (TE17,2,1), consistent with 0.75 cm and
  with the journal paper.
- **Effective length:** fitting f² = fc² + (qc/2L)² to TE15,2,1/2/3 (141.0, 142.1,
  143.5 GHz) gives L about 16 mm, 7.5 λ, with residuals of 60–100 MHz. Rough, but the
  same size as the 6.3 λ of a Gaussian fit.
- **Detuning:** Δ 0.56 at 74 kV with α 1.4–1.6 puts the 900 kW point at 5.77–5.79 T,
  the low-field edge of the TE16,2,1 region in Fig. 4. That is where the hard-excitation
  maximum should be, so the map and the text agree.

## For MUGS

- **Not a benchmark:** the two-section cavity has no dimensions.
- **Most useful:** Fig. 5 and Fig. 3 give α against current measured with the beam in the
  tube. They support the catalogue's note that the design α 1.93 was not reached above
  about 20 A. Any MUGS run of `mit-148-te16-2` should use the probed α, not the design.
- **The Fig. 4 map** is a measured mode map in (cavity field, cathode field), the kind
  MUGS's mode map produces, but without a cavity profile or gun model it can only be
  compared qualitatively.
