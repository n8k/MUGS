# Rao, Thottappan and Jain 2019 — thermo-mechanical analysis of a 95 GHz TE6,2 cavity

**Citation key:** `rao2019wband95`

V. Sivavenkateswara Rao, M. Thottappan, P. K. Jain, "Thermo-Mechanical
Analysis and Its Effect on RF Behaviour of a Tapered Cavity of the W-Band
Gyrotron Oscillator," *Int. J. Innov. Technol. Explor. Eng.* 8(9),
1170–1178 (2019), doi 10.35940/ijitee.I8037.078919. Read in full 2026-12-26.
No licence statement found: paraphrased. The journal's peer review has a
poor reputation; treat as low weight.

## Content

Design study: 95 GHz, 100 kW, TE6,2, 50 kV, 5 A, 3.60 T (parameters after
the CPI VGB8095 datasheet; not measured data of that tube). Cavity (Table I,
Fig. 13): 2.2° × 13 mm, straight 20 mm at R 5.907 mm, 2.8° × 26 mm (to about
7.18 mm). Cold (Fig. 14): 95.01 GHz, Q_D 743; deformed 94.962 GHz, Q_D 721.

COMSOL thermal/structural runs: Tables IV–V give the largest inner-radius
growth and mean outer temperature for no fins and four radial-fin groups
(10 fins, 1 mm high, 2–3.5 mm wide, 1 mm apart), heat transfer coefficients
8000–16000 W/(m² K) and wall thicknesses 3–5 mm (copper, 293.5 K ambient).
Chosen: fins 3 mm × 1 mm, h 15000, wall 5 mm → about 3.2 µm growth, outer
wall about 308 K; −48 MHz, Q −20, output −2 kW (Fig. 16 about 115 kW).

## MUGS check (2026-12-26)

MUGS-1: cutoff 94.788 GHz, q = 1 94.965 GHz, Q_D 1132 (paper 743; about
50 percent higher), ohmic Q 20344 at copper. The paper's Fig. 14 field
keeps about a quarter of its peak at the output end, i.e. more output
coupling than MUGS finds; cause not resolved. Thermal shift: widening the
profile by 3.2 µm gives −52 MHz (paper −48 MHz for at most 3.2 µm).
Catalogue `iitbhu-95-te6-2` (design); no test.
