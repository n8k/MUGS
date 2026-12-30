# Notes on Ma et al. 2021: CAEP 140 GHz TE7,3, start current, frequency and power against field

**Citation key:** `ma2021caep140` (Chinese, read in full 2026-12-29)

## Why it matters

A tube from a third laboratory with a drawn wall, a known beam voltage, little space charge (about
0.65 kV of 48.2 kV) and three measured curves against field. The velocity ratio was not measured (1.3
to 1.4 from the gun design) and how the field was measured is not said.

Published: TE7,3, radius 5.64 mm, 15 mm straight, 140.1 GHz, Q 1270.7; beam radius 2.56 mm; -37.2 kV
cathode and +11 kV cavity, so 48.2 kV; 3.4 A; converter 91.4 and window 97.7 percent;
axial velocity spread 4.1 percent, transverse 2.4. Data: `data/reference/ma2021_*.csv`.

## Comparison (chain 0.9.6)

**Cold cavity.** The digitised wall gives 140.068 GHz and a diffractive Q of 1207 (paper 140.1 GHz, 1271,
-5 percent). The field shape agrees with the paper's within 0.02 from 4 to 25 mm.

**The tube is 0.31 GHz below its design** (measured 139.763 GHz at 5.34 T, 1.9 A; MUGS 140.078). The
authors name the machining (up to 150 MHz) and reflections. Below, the whole wall is scaled by
1.00225 (radius +0.013 mm) to match that one frequency; this moves the fields by -12 mT.

| Quantity | Measured | MUGS as drawn | MUGS scaled |
|---|---|---|---|
| Best power out, alpha 1.4 | 56 kW | 53.5 kW | 53.4 kW |
| the same, alpha 1.3 | 56 kW | 46.6 kW | 46.4 kW |
| Field for a start current of 3.76 A | 5.286 T | +16 to +18 mT | +3 to +5 mT |
| 2.5 A | 5.304 T | +11 mT | -2 mT |
| 1.9 A | 5.316 T | +7 to +12 mT | -1 to -6 mT |
| Lowest start current | 0.48 A or less, at 5.42 T or above | 0.74-0.92 A at 5.40 T | 0.75-0.93 A at 5.39 T |
| Frequency change, 5.328 to 5.400 T, 1.9 A | 78 MHz | 70 MHz | within 7 MHz of the shape |

(Ranges: alpha 1.3 to 1.4.)

- **Power against field, 5.292 to 5.382 T, alpha 1.4, scaled: MUGS is within 4 kW at all 16
  points and within 2.1 kW at 12.** (Cavity wall loss, 4 percent, converter and window included.) No parameter was fitted but the frequency; alpha is the top of the
  authors' own range, which they also favour.
- **No field offset beyond about 10 mT (0.2 percent)** on the steep low-field side, where the
  start current is a sharp test. Without the frequency correction it is 7 to 18 mT.
- Below 1.7 A the measured curve is flatter than MUGS's and falls to a lower minimum. The gap is up to
  30 mT there, but the curve is shallow, so it stands for 0.3 A or so. The authors' calculation misses
  it the same way; they suspect a Q changed by machining or reflections.
- Measured power jumps from 0 to 56 kW between 5.285 and 5.292 T. That is where the start current passes
  3.4 A (MUGS about 5.293 T): the tube does not start by itself below. MUGS's branch goes on to
  5.272 T, reachable only by hard excitation.

## The field offsets so far (MUGS minus measured)

| Tube | Offset |
|---|---|
| MIT 110 GHz | +36 mT, 0.8 percent |
| CAEP 140 GHz | within 10 mT, 0.2 percent |
| MIT 140 GHz (1984), TE2,3 / TE4,2 | within 6 mT / +33 to +43 mT (NOTES_KREISCHER_1984) |
| MIT 170 GHz | none consistent |
| IAP 250 GHz | -35 to -75 mT, 0.4-0.8 percent (wall in doubt) |
| EPFL 260 GHz | +50 mT, 0.5 percent (EPFL's own codes too) |

Both signs and one near zero: a common error in MUGS's resonance condition is unlikely. What sets each tube's is open.

## In MUGS

Catalogue id `caep-140-te7-3`, with the published inputs as they stand (alpha 1.3, radius 5.64 mm) and the
paper's own converter loss and window. Validation: the preset against 56 kW, and re-runs with alpha 1.4 and
the scaled radius at the best field and at four fields spread over the measured curve, the worst (its last
point) included. `tests/test_ma2021.py` holds the start current, frequency and power curves.

The preset's power balance closes to 1 percent only (other tubes 0.01 to 0.1). It is the step length in the long, steep
output horn (5.64 to 9.6 mm), the first catalogue tube whose steps are split there. With steps three times finer the
balance closes to 1e-4 and the output power moves by 0.05 percent, so the numbers stand.
