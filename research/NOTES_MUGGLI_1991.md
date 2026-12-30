# Notes on Muggli 1991 (EPFL, 8 GHz TE0,1): a tube whose field offset has the other sign

**Citation key:** `muggli1991phd` (in French, scanned; from Nate, 2026-12-30)

Read: printed pages 15-19, 49-56, 63-68, 71-95, 103-108, 135-145 and Annexe 2. Not read: chapter 6 (reflections).
Paraphrased, numbers only.

## Setup in MUGS

- Copper-coil magnet, diode gun, 75 or 80 kV, up to 11 A. Straight-section radius 22.487 mm, beam 11.243 mm.
- Run scaled 17.5 times in frequency (lengths / 17.5, field x 17.5, same voltage and current): the equations are the
  same apart from wall loss, negligible here. Fields below are scaled back.
- **Cavity 160** (Q 160) is drawn. Read off the drawing, unadjusted: three axial modes within 1.6 MHz and 5-9 percent
  in Q. After moving the corners by at most 0.3 mm and rounding the last one: within 0.5 MHz and 3 percent.
- **Cavity 225** is not drawn; its wall is fitted to its three modes only: within 3.4 MHz and 6 percent. Weaker.
- MUGS cannot find these modes by itself: `cavity.estimate_frequency` takes the longest constant-radius stretch as the
  cavity, here the output guide, because the "straight" section opens by 0.2 degrees. The runs were given the search
  window by hand.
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

## Data

`data/reference/muggli1991_cavity160.csv`, `_modes.csv`, `_start_current.csv`, `_frequency160.csv`, `_power225.csv`.
