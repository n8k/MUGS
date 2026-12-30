# Notes on Kreischer 1984 (MIT 140 GHz): best field against current for three modes

**Citation key:** `kreischer1984efficiency`

Also `kreischer1984frequency` (frequency against field), `temkin1982pulsed` (first cavity) and
`bajaj2007dnp` (last section). Read 2026-12-29 from Nate's PDFs. Paraphrased, numbers only.

## Why it matters

One cavity, one magnet, three modes, each with its measured best field against current at 64 kV, and the
authors' own nonlinear theory for one of them. It tests the field offset of the MIT 110 GHz tube on another
MIT tube with another magnet (a Bitter coil, homogeneous to 0.5 percent over the cavity; no error on the absolute field is given).

## Setup in MUGS

- Radius 3.47-3.48 mm (published), straight part five wavelengths, tapers 0.15 and 4 degrees, beam 1.82 mm: from
  the 1982 paper. **The 1984 cavity is a new one; that its shape is the same is assumed.** It fits: diffractive Q
  1488-1533 for TE2,3 and TE0,3 (1500 stated), field width 15.5 mm (15.3 stated).
- Input taper length not given: 20 mm assumed; 10 to 30 mm changes nothing.
- Radius fitted to each mode's frequency: 3.486-3.488 mm. An error of 40 MHz there is worth 1.5 mT.
- Velocity ratio not measured: 1.5 by design, up to 2 by the authors' gun simulations. Depression from MUGS's formula.

## Best field, MUGS minus measured (mT)

| Mode | Alpha | 1 A | 3 A | 5 A |
|---|---|---|---|---|
| TE2,3 | 1.25 | +27 | +25 | +16 |
| TE2,3 | **1.5** | **-5** | **+6** | **+1** |
| TE2,3 | 2.0 | -33 | -14 | -19 |
| TE4,2 | 1.25 | +68 | +49 | +54 |
| TE4,2 | **1.5** | **+43** | **+33** | **+36** |
| TE4,2 | 2.0 | +16 | +12 | +20 |
| TE0,3 | 1.25 | +10 | -27 | -30 |
| TE0,3 | **1.5** | **-20** | **-47** | **-46** |
| TE0,3 | 2.0 | -48 | -65 | -66 |

- **TE2,3, the cleanest case (no strong competitor), has no offset**: within 6 mT (0.1 percent) from 1 to 5 A at the design
  alpha. At 8 A MUGS is 23 mT low.
- **TE0,3 is not a test.** The authors say TE2,3 keeps it from its best field, so the measured field has to be higher
  than the best one. The sign is right; the size was not checked.
- **TE4,2 is 33-43 mT high**, in percent (0.7-0.9) like the 110 GHz tube. Its frequency jumps at two fields, which the authors
  put down to a window mismatch. Whether that moves the best field is open.
- **The offset differs from mode to mode in one magnet**, so neither the magnet's calibration nor one general error
  in MUGS gives all three.

## Against MIT's own 1984 theory (TE2,3, alpha 1.5, no depression in MUGS)

| | 1 A | 3 A | 5 A |
|---|---|---|---|
| Best field, MUGS minus theory | -12 mT | -8 mT | -5 mT |
| Low-field end, MUGS minus theory | -4 mT | +8 mT | +12 mT |
| Best field, theory minus measured | +9 mT | +18 mT | +10 mT |

Two independent codes agree within 12 mT up to 5 A. At 8 A MUGS (with depression) is 18 mT below the theory. Reading error is about 3 mT.

## What does not agree

- **Power:** with the cavity wall loss taken off, MUGS gives 81, 116 and 208 kW at 2.98, 4.08 and 7.64 A against 63, 97
  and 152 measured (+29, +19 and +37 percent). Velocity spread, beam thickness, window and waveguide losses are not in the run. The
  authors' own theory is high too (40 percent total efficiency against 36). These are the preset's red rows on the validation page.
- **Frequency tuning:** MUGS's frequency rises about twice as fast with field as measured (3 A: 1.2 against 0.59 MHz/mT). The authors' theory
  is also too steep (0.90).
- **Lowest start current of TE2,3:** 0.2 A measured, 0.31 A in MUGS at alpha 1.5, 0.14 at 2.0, so about 1.8 by interpolation. The
  authors' linear theory gives 0.26.

## What alpha is worth, and the 110 GHz tube

Best field against alpha in MUGS: about 70 mT from alpha 1 to 2 at 3 A here. The 110 GHz tube's low-field end
(V-2003, 96 kV, 40 A, measured 4.363 T), MUGS minus measured:

| Alpha | 1.2 | 1.4 | 1.6 | 1.8 |
|---|---|---|---|---|
| Offset | +60 mT | +38 mT | +27 mT | +25 mT |

**Alpha does not remove the 110 GHz offset.** It flattens at about 25 mT, and the start currents (NOTES_CHOI_2007_PHD)
ask for 24-34 mT at any alpha. An alpha of 1.6 instead of 1.4, just outside the probe's 10 percent, would take a third of it.

## MIT 250 GHz (`bajaj2007dnp`): not a benchmark, but the same sign

The paper gives no cavity radius, length or taper. Its Table 6 has the field of lowest start current, the authors' linear theory
minus measured: TE2,2 +20, TE8,1 0, TE2,3 +40, TE0,3 +60 mT for the fundamental modes, +10 to +20 mT for the second-harmonic ones.
The voltage used in the theory is not stated there (1 kV is worth about 0.2 percent).

## Data

`data/reference/kreischer1984_fig1_best_field.csv`, `_fig1_power.csv`, `_fig2_theory.csv`, `_te23_frequency.csv`; test
`tests/test_kreischer1984.py` (TE2,3 at 3 A). Preset `mit-140-te2-3`: TE2,3 at the best efficiency, 4.1 A and 5.26 T; the
radius from the measured frequency and the two taper lengths are marked derived and assumed (`catalogue.FILLED_IN`).
