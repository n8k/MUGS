# A window reflection in MUGS: MIT 140 GHz (1984) (2026-12-30, chain 0.9.6)

**Citation keys:** `kreischer1984frequency`, `kreischer1984efficiency`, `muggli1991phd`

**Code:** `tools/window_reflection.py`, `tools/muggli_reflection.py` (experiments; the solver has no reflection)

## Questions

1. TE4,2's frequency jumps at two fields, and the authors blame a window mismatch. Is that why MUGS's best field is 33-45 mT too high?
2. Why does TE2,3's measured frequency rise only about half as fast with field as MUGS's?

## The line and the window

- Line 0.8 m from cavity to window, quartz disc 5.54 mm (both published). Guide diameter 22 mm (1982 report).
- Distance between the centres of the three TE4,2 curves: 140-150 MHz measured; 187 MHz for c/2L, 178 MHz with the guide's own wave speed.
- **A plain quartz disc (permittivity 3.82, from general knowledge) reflects about 2-10 percent at TE4,2 and 14-26 percent at TE2,3**: 127 GHz is close to the
  disc's next resonance. The authors say TE4,2 is the worst matched. Either something other than the disc reflects, or the disc is not as stated.

## MUGS-3 with a reflection (3 A, alpha 1.5; the phase is unknown and scanned)

| Mode, power reflected | Best field | Against none | Frequency slope over the branch |
|---|---|---|---|
| TE4,2, none | 4.903 T | | 1.83 MHz/mT |
| TE4,2, 5 % (6 phases) | 4.890-4.904 T | -13 to +1 mT | 0.90-1.11 MHz/mT |
| TE4,2, 20 % (6 phases) | 4.878-4.931 T | -25 to +28 mT | 0.58-1.11 MHz/mT |
| TE4,2, measured | 4.867 T | | about 0.7 within each curve |
| TE2,3, none | 5.278 T | | 1.56 MHz/mT |
| TE2,3, 20 % (4 phases) | 5.249-5.296 T | -29 to +18 mT | **0.60-0.94 MHz/mT** |
| TE2,3, measured | 5.272 T | | **0.59 MHz/mT** |

The slopes run from one end of each branch to the other. Without a reflection the branch is longer than the measured curve and steepens at its top: over the
measured 5.26-5.39 T it is 1.2 MHz/mT (NOTES_KREISCHER_1984), the fair number to set against 0.59. Three of the four TE2,3 branches with
20 percent cover about the measured range: 0.60, 0.66 and 0.69 MHz/mT.

## Answers

- **The slow frequency tuning: probably yes.** A reflection like a plain disc's brings TE2,3's slope to the measured one, with nothing adjusted but the
  phase.
- **TE4,2's offset: partly.** At its best phase 20 percent takes away 25 of the 36 mT, 5 percent 13. The size
  and phase needed are not known, so this shows that it can, not that it does.
- TE2,3's agreement in field (6 mT) is then partly luck: a reflection of 20 percent moves its best field by up to 29 mT either way.
- **For any axial-output tube, a reflection of 5-20 percent is worth 0.3-0.6 percent in field.** **Not the cause for MIT 110 GHz's TE22,6**: its window
  (3.91 mm quartz, 22.23 mm guide) reflects only 0-4 percent there by the same disc formula. TE21,6 and TE23,6 reflect 25-45 percent, and
  have offsets of the same size and sign (53 and 42 mT against 37), so the offset does not follow the reflection.

## Checked against a measured reflection (Muggli's chapter 6)

EPFL 8 GHz tube, cavity 225, 80 kV, 4 A, alpha 1.75. Loads of known reflection rho (of the field) at the end of a line, phase turned through 360 degrees
(Table 6.4.1.1, `data/reference/muggli1991_reflection225.csv`). MUGS-3 at 3.12 kG with a matched load: 148 kW, 8.010 GHz; measured 130 kW, 8.015 GHz.
Half the range of the frequency over all phases, in MHz:

| rho | Line of 101 guide wavelengths: measured | MUGS, solution nearest the matched frequency | Short line: thesis's own code | MUGS, same rule |
|---|---|---|---|---|
| 0.31 | 6 | 6 | 14 | 15 |
| 0.45 | 7 | 9 | 16 | 24 |
| 0.53 | 7 | 9 | 18 | 25 |
| 0.63 | 7 | 9 | 21 | 26 |

- **The main effect comes out right:** on the long line the frequency range stops growing with the reflection, and is far smaller than on a short one.
  MUGS is up to 2-3 MHz too wide. At 3.14 kG it gives 6, 7, 9, 9 on the long line.
- Lowest power at rho 0.53 and 0.63: 103 and 80 kW, measured 86 and 89.
- **MUGS finds several solutions at most phases and cannot say which one the tube takes.** The rule used here (nearest the matched frequency) is mine.
  The thesis says the tube takes the most favourable one; taken as the strongest solution, that gives -32 to +43 MHz at rho 0.63, which was not measured.
  At rho 0.31 and 0.45 the nearest rule also catches weak solutions (25-75 kW) that are probably unstable. No stability was tested.
- The thesis gives the field as 3.12 kG in the figure's caption and 3.20 in the table's. MUGS's power at 3.20 kG, matched, is only 66 kW.
- Not compared: the Rieke diagrams of cavity 160, which need the field gradient used there (g = -0.188).

So the boundary condition and the line are right enough for the MIT question, where the run follows one continuous branch. As a general MUGS input it would need
a rule for choosing the solution: a time-dependent run (MUGS-4) with the reflected wave delayed by the line.

## Limits

Few phases; one current; the reflected wave is assumed to come back in the same mode, and wall loss in the line is ignored. The jumps themselves were not followed:
each run stays on one continuous branch.
