# Notes on Muggli 1991 (EPFL, 8 GHz TE0,1): a tube whose field offset has the other sign

**Citation key:** `muggli1991phd` (in French, scanned; from Nate, 2026-12-30)

Also `muggli1991lrp447`, a report in English on the Q 160 cavity (read in full 2026-12-30; section "The report" below).

Read: printed pages 15-19, 49-56, 63-68, 71-108, 109-131 (chapter 6), 135-145 and Annexe 2. Table 6.4.1.1 was used
earlier (NOTES_WINDOW_REFLECTION.md); the rest of chapter 6 and pp. 96-102 were read 2027-01-01 from the full scan
(Nate, doi 10.5075/EPFL-THESIS-964). Not read: chapters 1-3 apart from the pages above, 7.1-7.2, 8.
Paraphrased, numbers only.

## Setup in MUGS

- Copper-coil magnet, diode gun, 75 or 80 kV, up to 11 A. Straight-section radius 22.487 mm, beam 11.243 mm.
- Run scaled 17.5 times in frequency (lengths / 17.5, field x 17.5, same voltage and current): the equations are the
  same apart from wall loss, negligible here. Fields below are scaled back.
- **Cavity 160** (Q 160) is drawn. Read off the drawing, unadjusted: three axial modes within 1.6 MHz and 5-9 percent
  in Q. After moving the corners by at most 0.3 mm and rounding the last one: within 0.5 MHz and 3 percent.
- **Cavity 225** is not drawn; its wall is fitted to its three modes only: within 3.4 MHz and 6 percent. Weaker.
- MUGS took the output guide for the cavity, because the "straight" section opens by 0.2 degrees. The runs below were given
  the search window by hand; fixed the same day (`cavity.midsection`), with the same modes.
- No calibration of the magnet, and no error on the field, found in the pages read.

## Against the author's own self-consistent code (cavity 160, 75 kV, alpha 1.75, no depression)

| Quantity | Thesis | MUGS-3 |
|---|---|---|
| 3 A, 3.127 kG: frequency, efficiency | 8.012 GHz, 0.35 | 8.009 GHz, 0.29 |
| 9 A, 3.127 kG | 8.067 GHz, 0.28 | 8.057 GHz, 0.29 |
| Best efficiency at 3, 5, 6, 9 A | 0.35, 0.44, 0.46, 0.46 | 0.33, 0.40, 0.42, 0.42 |
| Lowest start current | 1.19 A in the text; about 2 A by its Figs. 3.2.1.2.4 and 3.2.2.1.2 | 2.3-2.5 A |

At a given field the frequencies agree to 3-11 MHz, worth 6-24 G. MUGS is lower in best efficiency by 2-4 points.

## Against the measurements: MUGS is about 2 percent LOW in field

MUGS minus measured, in gauss (0.1 mT), depression included:

| Test | alpha 1.5 | alpha 1.75 (EGUN) | alpha 2.0 |
|---|---|---|---|
| Low-field start current, cavity 160, 4-10 A | -32 to -57 | **-54 to -66** | -57 to -74 |
| Frequency against field, cavity 160, 3 A | no steady state | **-61 to -64** | -77 to -92 |
| the same, 5 A | -46 to -60 | **-74 to -83** | -84 to -125 |
| Low-field start current, cavity 225, 3-9 A | | **-39 to -55** | |

- At alpha 1.75 that is -1.3 to -2.6 percent. **The author finds the same with his own code** (Sec. 5.3.1): agreement
  apart from a shift of 2.5 percent in field. He gives no cause in the pages read.
- Not alpha: no value from 1.5 to 2.0 removes it, and his gyro-BWO measurement puts alpha 10-20 percent above EGUN,
  which makes it larger.
- Not energy: 2 percent of field would take about 12 kV.
- Two codes, two kinds of measurement and two cavities agree, so the likeliest cause is the stated field itself.
  **That is an inference.**
- The slope of frequency with field agrees at 3 A (0.46 against 0.47 MHz/G). At MIT 140 GHz (1984) MUGS was twice as steep.

Power, cavity 225, 80 kV, alpha as given at each point: MUGS 67, 181, 193, 257 kW at 2, 5, 7, 11 A; measured 49, 175,
240, 310; the thesis's calculation in the cold-cavity field 52, 205, 250, 350. MUGS is +37, +3, -20, -17 percent.

## What it says about the MIT 110 GHz offset

- An experiment can be 2 percent off in field against two codes with no explanation, so 0.9 percent at MIT is not
  extraordinary. The sign is opposite, which speaks against one common error in MUGS.
- **Window reflections make steps in the frequency.** Fig. 5.3.2.3: with a mismatched window the frequency of the TE2,1
  backward wave moves in plateaus and jumps about 60 MHz apart; with the window matched the same curve is smooth.
  Fig. 5.3.1.1 blames a load VSWR of 1.3 for an S-shape in TE0,1's curve. MIT reports the same kind of jumps for TE4,2 in
  1984 (NOTES_KREISCHER_1984), a mode that is up to 45 mT off. MUGS has no reflection.

## The report (LRP 447/91, Dec. 1991)

Mostly the thesis's chapter 5. **It does not mention the 2.5 percent field shift and gives no field calibration**; the flat field is
uniform to 1 percent over 18 cm. New for MUGS: single points of the authors' self-consistent code (75 kV, no spread, flat field):

| I, alpha, B | Report | MUGS-3 at that field |
|---|---|---|
| 8 A, 1.75, 3.095 kG | 262 kW | 244 kW (-7 %) |
| 8 A, 2.0, 3.095 kG | 267 kW | 259 kW (-3 %) |
| 8 A, 1.5, 3.095 kG | 223 kW | 193 kW (-14 %) |
| 4 A, 1.75, 3.158 kG | 92.1 kW | 87.6 kW (-5 %) |
| 3 A, 1.5, 3.189 kG | 50 kW (measured 48) | 37 kW (-27 %) |

- MUGS is low most where the current is nearest its start current. Its lowest start current is high too: 2.3-2.5 A at alpha 1.75
  against 1.45 A measured; at MIT 140 GHz (1984) 0.31 A against 0.2 measured and 0.26 in their linear theory. Checked the same day with full orbits: MUGS is not too
  high; a pitch factor of 2.0 gives 1.45-1.50 A (NOTES_START_CURRENT_ORBITS).
- Parallel velocity spread of 12 percent at 8 A: the report loses 24 percent of the power, MUGS 2 percent (as 3.9 percent perpendicular).
  The same side as MAGY and EURIDICE in NOTES_SPREAD, but a larger gap.
- The beam's real spread is put at about 4 percent perpendicular, 12 percent parallel (5 A, alpha 1.75), from the gyro-BWO.
- The opening angle of cavity 225 is 0.1 degrees here and 0.15 in the thesis. Its three modes fit 0.15 much better (0.4 MHz and 6 percent in Q,
  straight-section radius 22.61 mm, against 9 MHz and 29 percent), so 0.15 is kept.
- Window mismatch, with formulas: step = omega / (2 k_par L_line), band = omega / (2 pi Q_line), Q_line from the power reflection
  (0.13-0.32 here). Predicted steps 67 MHz, bands 18-29 MHz; measured 60 and 18-25. Enough to test MIT's TE4,2 jumps.

## Data

`data/reference/muggli1991_cavity160.csv`, `_modes.csv`, `_start_current.csv`, `_frequency160.csv`, `_power225.csv`.
- `data/reference/muggli1991_gradient160.csv` (Fig. 5.3.3.7, added 2027-01-01).

## Added 2027-01-01: the field gradient (Sec. 5.3.3) and the rest of chapter 6

**Field gradient (pp. 96-102).** The TE2,1 gyro-BWO in the Q 160 cavity is fed more by its own bunching than TE0,1,1 is: the thesis's
single-mode runs (75 kV, 3.158 kG, 4 A, alpha 1.75) give TE0,1,1 92.1 kW at 8.038 GHz and TE2,1 16.5 kW at 7.130 GHz, and the BWO alone
spreads a cold beam to about 17 percent in v_perp, 5 percent in v_par and 3 percent in energy (Fig. 5.3.3.2). With half that spread at
the entrance (8.5 and 2 percent) TE0,1,1 drops to 74 kW, with 12 and 3 percent to 42 kW. Two cures were tried:
- a second alumina window 3.9 cm from the first, matched to TE2,1: halves the BWO but raises |rho| at TE0,1,2 and TE0,1,3
  (8.114 and 8.232 GHz) from 0.06 and 0.136 to 0.131 and 0.266, so TE0,1,2 takes over (Figs. 5.3.3.3-5.3.3.4);
- a linear field gradient B0(z) = B0 (1 + g (z - z0)), z0 the middle of the straight section: negative g (field falling along the beam)
  suppresses the BWO and raises TE0,1,1. Measured at 3 A: 48 kW at g = 0 to 79 kW at g = -0.188 per metre, with the EGUN alpha rising
  from 1.50 to 2.035 (Fig. 5.3.3.7, digitised); at 6 A the BWO vanishes below g about -0.15 and TE0,1,1 gains about 30 percent, to
  about 155 kW (Fig. 5.3.3.8). Computed alone, TE2,1 falls to about 10 percent of its flat-field power at g = -0.27 while TE0,1,1 gains
  20 percent (Fig. 5.3.3.6).
- **For MUGS:** a measured, tabulated test of a tapered field in a hollow cavity, with the author's own self-consistent line beside it.
  MUGS-3 takes one uniform field (`selfconsistent.shoot`'s `b_t` is a scalar), so this needs a z-dependent detuning first (TODO).

**Chapter 6, beyond Table 6.4.1.1.**
- Method: loads made of teflon or phenolic discs in front of absorbing liquids (octanol, water-octanol mixtures), |rho| set by the
  disc's thickness, phase stepped by pi/4 with guide sections of lambda_par/16 (Figs. 6.3.1-6.3.2); the reflected power stays in TE0,1.
- Computed Rieke diagrams (the author's steady-state code, line of 2-3 guide wavelengths): the high-Q cavity (Q 2375) looks like a
  Van der Pol oscillator (Fig. 6.2.1); the Q 225 cavity has an unstable region where all iso-frequency lines meet, and its best power is
  at a non-zero |rho| (Fig. 6.2.2).
- Cavity 225 (80 kV, 4 A): frequency range plus or minus 7 MHz on the 101-wavelength line whatever |rho|; power above the matched value
  at some phases; arcs at |rho| 0.63 (two pulses in three), though the computed peak field is only about 4 MV/m against the Kilpatrick
  limit of about 75 MV/m. The author suspects conversion to TE1,1 and TM0,1, which propagate in the 17.3 mm gun-side section
  (cutoff radii 11 and 14 mm) where the beam runs close to the wall. Above 5 A, TE0,1,1 ran only into a matched load.
- Cavity 160 (75 kV, gradient g = -0.188): any |rho| above 0.17 switches the tube to TE0,1,2 (Q 136 at 8.114 GHz against Q 160 at
  8.006 GHz for TE0,1,1); the loads' discs (thickness above the minimum-reflection value) also reflect more at the q = 2, 3 frequencies.
  Measured Rieke diagrams on the long line (Fig. 6.4.2.1) and on a 47-wavelength line (Fig. 6.5.1): frequency spread under 20 MHz on
  the long line, 17-30 MHz on the short one, with arcs at lower |rho| (Fig. 6.5.2).
- Long-line model (Sec. 6.5): the line plus load is an outer cavity with mode spacing omega/(2 k_par L) and Q_ext = omega k L/(k_par c |ln|rho||);
  for 101 guide wavelengths the thesis gives 40.3 MHz and Q_ext 670-1612 for |rho| 0.33-0.63, i.e. half-widths 12 to 5 MHz, so the
  measured plus or minus 7 MHz is set by the line, not by the Rieke diagram (plus or minus 21 MHz). **MUGS check:** the Q_ext ratio
  1612/670 = 2.41 equals ln(0.33)/ln(0.63) = 2.40, and 8.015 GHz/670 and /1612 give 12.0 and 5.0 MHz, as printed.
- Conclusion (Sec. 6.7): a low-Q cavity's sensitivity to reflections sets a lower limit to Q (between 410 and 225 for TE0,1,1 at 8 GHz);
  a long line stabilises the frequency; windows and loads should be specified for every mode the tube could oscillate in.

