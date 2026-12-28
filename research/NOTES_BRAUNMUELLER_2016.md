# Notes on Braunmueller 2016: EPFL 260 GHz TE7,2, start currents and a 50 mT field shift

**Citation key:** `braunmueller2016phd`

F. Braunmueller, EPFL thesis 6959 (2016), on Infoscience. Paraphrased. Read
2026-12-28 from Nate's PDF: chapters 2 and 4, parts of 3 and 5 (Figs. 3.5-3.7,
Secs. 5.1-5.4). Same tube as `genoud2016linspec`.

## The field shift

Sec. 2.1.2: simulations match the experiment only with 50 mT (0.5 percent) added
to the experimental field. The shift was the same in all simulations, so the
thesis takes the shifted value as the true field and adds it to **every**
experimental field it shows. Sec. 5.3.1 says the best shift may be slightly smaller.

## Cavity

Published: 2.3691 mm, 22 mm straight, 0.85 deg for 10 mm. With a sharp output
corner MUGS-1 has all three axial Q values 33 percent too high. Corner rounding
(3.5 mm) and the straight length (22.5 mm between corners) were fitted to Table
2.2 before any beam result was looked at: 260.522 GHz / 11 843, 260.714 / 2873,
261.033 / 1190 against 260.521 / 11 860, 260.713 / 2950, 261.034 / 1310.

## Start currents (Fig. 4.2)

`linear.start_current`, alpha 1.7, cold beam, uniform field, wall conductivity
2.9e7 S/m; lowest axial mode, in mA:

| B [T] | Measured | TWANGLIN | MUGS |
|---|---|---|---|
| 9.505 | 73 | 73 | 67 |
| 9.51 | 55 | 60 | 55 |
| 9.52 | 33 | 42 | 36 |
| 9.53 | 21.5 | 24 | 21 |
| 9.54 | 13 | 14 | 13 |
| 9.55 | 8.4 | 9.3 | 8.6 |
| 9.56 | 5.5 | 6.9 | 6.6 |

At equal current MUGS and the measured branch differ by 2 mT or less in field
(3 to 4 mT at alpha 1.9). Below 9.53 T the lowest mode is q = 2 and its current moves by up
to 15 percent with where the output taper is cut (47 to 95 mm; the table uses 60 mm). So **MUGS needs the same 50 mT shift as EPFL's codes.**

Above 9.58 T (backward wave) MUGS finds a start current at only some fields: the
root following loses the mode. Open.

## Power

20 mA, alpha 1.9 (Fig. 3.7), wall cut at 47.2 mm: 43.6, 42.9, 37.9, 34.7, 31.9, 22.5,
10.0 W at 9.52, 9.525, 9.53, 9.535, 9.54, 9.55, 9.57 T, against about 44.5, 43, 39,
35, 30.5, 23, 9.5 W from TWANG. MUGS-3 finds no state at 9.59 T and above.

100 mA (Fig. 4.14): converged at one of ten fields, 9.53 T, 117 W against 116 W from
TWANG-PIC. The experiment has 67 W; the thesis cannot explain its own factor of two.

## A MUGS-3 weakness found on the way

With the wall kept to 60 mm the run says "converged" with an energy balance 16 to
38 percent off and 26 W instead of 35. Cut at 47.2 mm the error is 0.4 percent. The
field turns fast in the open taper and the integration steps do not follow it.
**Every catalogue preset balances to 0.11 percent or better**, so none is
affected, but a user profile with a long open taper would be.

**Fixed in chain 0.9.2** (2026-12-28). Steps over which the wave turns by more than 0.45 rad are
split (`selfconsistent._split_steps`), and a state whose powers differ by more than 5 percent is no
longer reported (2 percent was too strict: the weak end of the MIT branch, efficiency 0.024, is 2.2
percent off). The published tubes turn at most 0.40 rad per step, so their results are unchanged
to the last digit at the stated points. With alpha 10 percent lower some steps are split, and the
best power moves by about 0.001 percent. Power out at 9.535 T, 20 mA, against the wall's length:

| Wall kept to | 0.9.1 | balance off by | 0.9.2 | balance off by |
|---|---|---|---|---|
| 47.2 mm | 34.7 W | 0.4 % | 34.9 W | 0.04 % |
| 53 mm | 32.6 W | 5 % | 35.1 W | 0.1 % |
| 60 mm | 23.7 W | 20 % | 35.0 W | 0.2 % |
| 75 mm | 2.4 W | 41 % | 34.2 W | 0.7 % |

(Taper carried on at its last slope.) The power given by the beam, 80–81 W, was right all along: only
its split between output and wall was wrong. TWANG gives about 35 W.
