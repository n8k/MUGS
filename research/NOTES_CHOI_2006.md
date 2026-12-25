# Choi et al. 2006: MIT 110 GHz with a lower-loss cavity

**Citation key:** `choi2006v2005`

E. M. Choi, C. D. Marchewka, I. Mastovsky, J. R. Sirigiri, M. A. Shapiro and
R. J. Temkin, "Experimental results for a 1.5 MW, 110 GHz gyrotron oscillator
with reduced mode competition", Phys. Plasmas 13, 023103 (2006),
doi:10.1063/1.2171522. AIP, all rights reserved: paraphrased here; the cavity
profile is digitised (numbers only), not copied as a figure.

## What it is

The MIT 1.5 MW, 110 GHz TE22,6 experiment of Anderson 2004
(`mit-110-te22-6`), same gun, magnet and axial output, with one change: a new
cavity. The old one (called V-2003 here; also used in CPI's industrial tube)
has a 2.5 deg input taper, an 18 mm straight section and a 1.2 deg linear
output taper. The new V-2005 keeps the input taper and length and lowers the
output taper to 0.7 deg, then a non-linear uptaper designed with CASCADE. The
aim was lower wall loading (0.8 kW/cm2, 24 percent below V-2003) at the same
efficiency; MAGY was used for the design scan (efficiency and ohmic loading
against the two taper angles, Fig. 1).

## Usable for MUGS

| Item | Value | Use |
|---|---|---|
| V-2003 shape | 2.5 deg / 18 mm / 1.2 deg + non-linear | `mit-110-te22-6` (added) |
| V-2005 shape | 2.5 deg / 18 mm / 0.7 deg + non-linear, Fig. 2 | `reference.CHOI_2006_FIG2`, new entry `mit-110-te22-6-v2005` |
| V-2005 cold | 110.069 GHz, Q 837, mu 16.1 (Table II) | MUGS-1 test |
| Five cold modes | Table III: computed and measured (within 45 MHz) | MUGS-1 test |
| Design point | 96 kV, 40 A, alpha 1.4, 4.3 T (Table I); beam radius 1.0 cm | chain test |
| MAGY | triplet 1.62 MW; 1.4 MW with 5 percent spread | chain test |
| Measured | 1.67 MW, 42 percent, 97 kV, 41 A, probe alpha 1.35, about 4.37 T (plus or minus 5 percent) | chain test |
| Old cavity, same setup | 1.43 MW, 37 percent | the step a single-mode code should not explain |
| Mode maps | Figs. 5–6 (B_main against B_gun), other modes up to 1.51 MW (TE24,5) | M8 P3 |
| Window | fused quartz, 3.91 mm | catalogue |

## Fig. 2 digitised (2026-12-24)

The figure is a 1-bit raster in the PDF. The profile line is bold (3–12 px
runs); the annotation lines (angle references, the 1.8 cm dimension) are thin,
so a seeded trace along the bold line separates them. Axes from the frame:
0–8 cm, 1.9–2.1 cm, about 7 micrometres per pixel in R. Read-off: straight
section 19.794 mm from z = 1.0 to 2.78 cm (1.78 cm; stated 1.8 cm);
input taper 2.44 deg (stated 2.5); output taper 0.70 deg. Sampled every 1 mm,
median over plus or minus 0.35 mm, straight section set to its median,
non-decreasing after it.

## MUGS-1 against Table III

Scaled to 19.80 mm (one factor, 1.0003; the same radius Anderson's figure
gives), all five modes are within 2 MHz of Choi's cold-cavity code:

| Mode | MUGS [GHz] | Choi calc | Choi measured | MUGS Q |
|---|---|---|---|---|
| TE24,5 | 107.056 | 107.055 | 107.10 | 791 |
| TE21,6 | 107.128 | 107.128 | 107.17 | 793 |
| TE22,6 | 110.069 | 110.069 | 110.05 | 839 (MAGY 837) |
| TE20,7 | 112.629 | 112.630 | 112.65 | 877 |
| TE23,6 | 112.999 | 113.001 | 113.00 | 882 |

## MUGS-3 (chain 0.6.2), single mode, beam radius 10.0 mm

| Point | V-2003 (Anderson) | V-2005 (Choi) | Published |
|---|---|---|---|
| 96 kV, 40 A, alpha 1.4, cold beam | 1.66 MW, eta_el 0.457 | 1.68 MW, 0.464 at 4.404 T | MAGY 1.62 MW (V-2005) |
| same, 5 percent spread | 1.62 MW | 1.63 MW | MAGY 1.4 MW |
| 97 kV, 41 A, alpha 1.35 | 1.66 MW | 1.69 MW, 0.450 at 4.413 T | measured 1.67 MW (V-2005), 1.43 MW (V-2003) |

- V-2005 is within 5 percent of both MAGY and the measurement.
- MUGS puts the two cavities within 2 percent of each other, as MAGY did
  (Choi's Fig. 1: both on the same efficiency contour). The measured
  37 to 42 percent step is mode competition, which a single-mode code cannot
  show. For V-2003 MUGS's 1.66 MW is 16 percent above the measured 1.43 MW
  for that reason (and the other suspects in NOTES_ANDERSON_2004.md).
- MUGS's 5 percent spread costs much less than MAGY's (3 against 14
  percent). MUGS's spread model is perpendicular-velocity only, at fixed
  energy (chain 0.5.0); MAGY's is not stated here. Open question.
- The first runs at alpha 1.40 gave 0.67–1.34 MW for V-2005: MUGS-3's start
  values missed the efficient branch and followed a dead-end side root. Fixed
  in chain 0.6.2 (TODO.md).

## Mode competition (for M8 P3 and the competitor check)

- V-2003 lost its high-efficiency region (low main field, low gun field) to
  the counter-rotating TE19,7; V-2005 did not (Figs. 5–6). TEm,7 modes
  (TE18,7, TE20,7) also appear in V-2003's map only.
- The coupling factors cross near rb/a = 0.5: above it TE22,6 couples more,
  below TE19,7 (Fig. 9). Choi's start-up analysis (Fig. 10, iso-start-current
  lines at 40 A in the alpha–voltage plane, with the adiabatic alpha(V) of the
  rising voltage) shows TE19,7 reached first in V-2003 at rb/a = 0.48, and
  TE22,6 first in V-2005 even there. Start currents from MAGY cold fields, an
  ideal beam.
- MUGS's `competitors` stage checked only TE_{m±1,p}, so it missed TE19,7.
  Since chain 0.8.2 it selects competitors by frequency and coupling, in both
  rotations: TE19,7 is selected, and the couplings cross near rb/a 0.5. But
  the start-current ratio is the same in both cavities, so the difference has
  to come from the start-up (research/NOTES_MUGS4.md, P3 step 1).
