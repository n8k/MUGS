# Notes on Gantenbein 1993: KfK 140 GHz TE10,4, one point with three field values

**Citation key:** `gantenbein1993phd`

G. Gantenbein, dissertation, KfK 5229, Karlsruhe 1993, in German; free on
KITopen. All rights reserved: paraphrased. Read 2026-12-28 from Nate's PDF:
chapters 4 to 6 and 9. Not read: the theory in detail, most of the reflection
section (5.4.2), the TE22 design study (ch. 7).

## The three fields

For the voltage scan of Fig. 32 (p. 66-67) the thesis gives, for the same magnet setting:

| Cavity field | From |
|---|---|
| 5.48 T | the coil data |
| 5.56 T | needed by the thesis's code to match power and voltage |
| 5.63 T | a field probe |

So the field was known to no better than 150 mT, and the coil value was 80 mT
(1.5 percent) below what the interaction needs. MUGS prefers the same 5.56 T.

## MUGS against it

Second cavity: 2.5 deg x 12 mm, 16 mm, 3 deg x 11 mm, 8.11 mm, corners 4 mm.
MUGS-1: 139.985 GHz, Q 1157 (thesis Q 1150, measured 139.99 GHz). The first
cavity is Borie's (test in `test_mugs1.py`); six mode frequencies of Table 2 lie
6.0 to 6.6e-4 above MUGS, i.e. one radius error of about 5 micrometres.

25 A, 5.56 T, beta_perp 0.335 at the depressed energy, spread 8.2 percent rms
(the thesis averages three equal classes at -10, 0, +10 percent):

| kV | Measured [kW] | Thesis's code | MUGS-3 |
|---|---|---|---|
| 74 | 210 | 200 | 203 |
| 76 | 250 | 265 | 262 |
| 78 | 320 | 325 | 324 |
| 80 | 370 | 380 | 384 |
| 82 | 460 | 430 | 438 |
| 84 | 490 | 465 | 477 |

The thesis chose field and beta_perp to fit these points, so what this tests is
that two codes agree (within 4 percent). Beam thickness (0.53 mm) is not modelled.
Fig. 33 (alpha 1.1): MUGS is 2 to 9 percent below the thesis's code and 8 to 10
percent below the measurement.
