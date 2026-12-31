# Notes on Borie and Jödicke 1987: start-up and mode competition in a 150 GHz gyrotron

**Citation key:** `borie1987startup`

E. Borie, B. Jödicke (KfK Karlsruhe, IK2), "Startup and mode competition in a 150 GHz
gyrotron", *Int. J. Infrared Millim. Waves* 8(3), 207–226 (1987), doi:10.1007/BF01014555.
- **Licence:** Plenum (now Springer), all rights reserved. These notes paraphrase; values
  read off figures are approximate.
- **Read in full:** 20 pages, 2026-12-31. The text layer drops most equations and all
  figure detail, so Figs. 1 and 2 were read as images and the rest from the text.

## Why it was wanted

It is the KfK 150 GHz TE0,3 tube that `dumbrajs1988tapered` (NOTES_DUMBRAJS_1988.md) uses
as its example, and it gives the cavity.

## Content

- **Cavity (Fig. 2):** input taper 10 mm at 1°, a 19 mm midsection that widens at 0.05°
  from 3.24 mm radius (the slight taper lowers Q), output taper 15 mm at 3°. Operating
  mode TE0,3, competitors TE2,3 and TE5,2.
- **Theory:** the "fast" adiabatic equation of Fliflet et al. 1982 extended to several
  modes (Eq. 16, equivalent to Moiseev and Nusinovich); RF magnetic field neglected;
  efficiency of each mode from its own share of the energy change (Eqs. 20–23); average
  over the electrons in a ring and over the beat phase between the modes, since the
  transit and the beat period are both about 0.3 ns (Eq. 26). Fixed cold profiles, Q and
  frequency from Borie and Dumbrajs's cold-cavity code; mode powers stepped with the power
  balance (Eq. 27). Not self-consistent.
- **Start currents (Fig. 1):** three overlapping curves against field, TE2,3 lowest in
  field, then TE0,3, then TE5,2; minima near 5.84, 5.96 and 6.18 T at a few tenths of an
  ampere; steep high-field edges near 5.91, 6.03 and 6.24 T (read off the figure).
  Operating point X: 5.81 T, 8 A, where single-mode theory gives 75 kW in TE2,3 and
  250 kW in TE0,3.
- **Competition (Figs. 3–8):** at 5.81 T, 8 A whichever mode is there first suppresses
  the other within about 3 ns. At 5.81–5.82 T, 11 A a running TE0,3 cannot stop TE2,3, and
  the two oscillate together; a running TE2,3 still keeps TE0,3 out. At 5.78 T, 8 A
  TE0,3 dies and TE2,3 takes over. Fig. 8 maps the three zones (TE2,3 takes over, TE0,3
  holds, both) between about 5.80 and 5.84 T.
- **Start-up path (Figs. 9–11):** the supply rise (about 1 µs) is slow against the mode
  growth (about 3 ns), so the tube follows a sequence of steady states, and the path in
  (cyclotron frequency, current) decides the mode:
  - pulsing only the modulation voltage: TE2,3 starts first and stays;
  - accelerating and modulation voltage together with 50 kV between them: TE0,3 first;
  - µs pulses with the two voltages coupled: TE5,2 first, then TE0,3 takes over and holds
    TE2,3 off for the rest of the pulse.
- **Power against field (Fig. 12):** single and multimode curves at 8 and 11 A; the low-
  power branches cannot be reached with this start-up, and the curves differ only over a
  small field range at high current. TE0,3 should give over 200 kW pure.

## MUGS checks (2026-12-31)

Profile built from Fig. 2 (straight-line segments, no rounding), beam from
`dumbrajs1988tapered` (70 kV, α 1.5, guiding-centre radius 1.73 mm), no depression, no
spread. Scripts `mugs_scratch/borie_cav.py` and `borie_ist.py`, not committed.

- **Cold modes (MUGS-1, `cavity.find_modes`):** TE0,3 149.56 GHz, Q 1016 (Dumbrajs 1988
  used Q 1000 and 150 GHz); TE2,3 146.57 GHz, Q 997; TE5,2 154.64 GHz, Q 1038.
- **Linear start currents (`linear.start_current`):**

  | Mode | MUGS minimum | MUGS high-field edge (10 A) | Fig. 1 minimum | Fig. 1 edge |
  |---|---|---|---|---|
  | TE2,3 (co) | 0.42 A at 5.92 T | 5.95 T | about 5.84 T | about 5.91 T |
  | TE0,3 | 0.44 A at 6.04 T | 6.07 T | about 5.96 T | about 6.03 T |
  | TE5,2 (co) | 0.32 A at 6.24 T | 6.29 T | about 6.18 T | about 6.24 T |

  - The edges are 0.04–0.05 T higher in MUGS, about 0.8 percent, for all three modes; the
    order and spacing match. A uniform shift of that size would come from about 4–5 kV
    lower beam energy (depression, which this paper does not state) or from the
    different electron model (adiabatic fixed field). Not resolved.
  - At point X MUGS needs 10.6 A for TE0,3 at 5.81 T and reaches 8 A at about 5.82 T, so
    on the low-field branch MUGS and Fig. 1 agree closely.
- **`cavity.solve_mode` fails on this profile** ("no eigenmode found near cutoff"):
  `cavity.midsection` takes the widest radius at the end of the output taper as the
  midsection, so the search window misses the modes. `find_modes` with an explicit window
  works. Needs a fix before this cavity can be a preset (TODO).

## For MUGS

- With the cavity known, the KfK 150 GHz TE0,3 case is a P3 benchmark for MUGS-4: the
  suppression at 5.81 T, 8 A, the both-modes zone at about 11 A, and the start-up paths of
  Fig. 10. A catalogue entry is possible (design values only, no measurements here).
- The 0.05° midsection is a second case, after EPFL's, of a slightly conical midsection.
