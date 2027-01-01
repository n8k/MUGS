# Notes on Fokin 2018: IAP 250 GHz TE19,8, measured power, start current and frequency

**Citation key:** `fokin2018phd` (Russian; Sec. 2.1, 2.2 and appendix 1 read 2026-12-29)

## What is published (Sec. 2.1)

Cavity radius 9.34 mm, 10 mm straight, wall drawn in Fig. 2.1.4, total Q about 1600; beam 3.93 mm;
55 kV, no depressed collector; pulses of 20-40 us, so no ion neutralisation. Velocity spread
"moderate", under 30 percent. The BN window absorbs about 11 percent. Voltage divider good to 1.5
percent. The field scale: a JASTEC magnet, **how the field was measured or calibrated is not said.**
Pitch factor not measured: 1.1 inferred from the efficiency and the start current.

Data: `data/reference/fokin2018_cavity.csv`, `fokin2018_fig2-1-11_power.csv`,
`fokin2018_fig2-1-12_current.csv`.

## Comparison (chain 0.9.6, digitised wall, cold beam, depression 2.28 kV at 12.5 A)

| Quantity | Measured | MUGS, alpha 1.1 | MUGS, alpha 1.1, no depression |
|---|---|---|---|
| Lower end of the power curve | about 9.598 T | 9.561 T | 9.595 T |
| Field of best power, 12.5 A | 9.605 T | 9.570 T | 9.596 T |
| Best power, 12.5 A | 205 kW after the window | 244 kW in the cavity | 253 kW |
| Lowest start current | 2.5 A | 3.45 A | 3.46 A |
| its field | 9.79 T | 9.715 T | 9.721 T |
| Frequency at 9.625 T | 249.74 GHz | 249.87 GHz | 249.84 GHz |

- 244 kW less the window's 11 percent is 217 kW, 6 percent above the measurement before any
  converter loss.
- **MUGS's fields are 35-37 mT (0.4 percent) too low on the power curve and 75 mT too low at the
  start current.** The MIT 110 GHz tube is the other way: MUGS's are about 36 mT (0.8 percent)
  too high there, and so are they for EPFL's 260 GHz tube (50 mT, 0.5 percent).
- Without depression the power curve fits within 10 mT, but not the start current, and it makes the
  MIT tubes worse: best field up by 32 mT on both 110 GHz tubes, 71 mT on the 170 GHz one.
- Measured power falls by 39 percent from 9.605 to 9.651 T; MUGS's falls by 24 percent over 50 mT.

## Why it is not a benchmark yet

- **The wall and the field in Fig. 2.1.4 do not belong together.** The drawn field peaks at 17.5 mm and
  is at half height from about 9 to 33 mm. MUGS's peaks at 12.5 mm (cold) or 13 mm (with beam) in the drawn wall.
  MUGS's cold diffractive Q is 1853 (about 1800 with ohmic loss) against the stated 1600.
- So the tube may have had another wall than drawn, and the field comparison depends on it. An earlier
  run with guessed straight tapers gave a start current at 9.79 T and best power at 9.587 T: that
  agreement was an accident of the guess.
- The thesis's own calculation (Fig. 2.1.7, 20 A, alpha 1.1) peaks at about 9.60 T with 38 percent; MUGS has
  9.512 T (9.564 T without depression) with 42 percent.

Next: the tube's journal paper, Denisov et al., Rev. Sci. Instrum. 89, 084702 (2018), and EPJ Web Conf. 187, 01006 (2018, open
access) for the wall, the field scale and the converter loss. Both read: neither has the wall, the field
calibration or the converter loss (NOTES_DENISOV_2018.md, 2027-01-01).
