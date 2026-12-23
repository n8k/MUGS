# Anderson et al. 2004 — MIT 1.5 MW 110 GHz gyrotron experiment

**Citation key:** `anderson2004psfc`

Source: J. P. Anderson, M. A. Shapiro, R. J. Temkin, I. Mastovsky, S. Cauffman,
*Studies of the 1.5-MW, 110-GHz Gyrotron Experiment*, MIT PSFC report
PSFC/JA-04-8 (2004), preprint of the IEEE Trans. Plasma Sci. paper of the same
title (volume and DOI not checked). https://hdl.handle.net/1721.1/94064.
Not under an open licence: paraphrased below. Catalogue entry:
`mit-110-te22-6`.

## What it is

The short-pulse (3 microsecond) axial-output version of the MIT/CPI 1.5 MW,
110 GHz design: diode MIG, cavity, hollow copper collector as output
waveguide, fused-quartz window, no depressed collector, no internal
converter. The later internal-converter tube with a new cavity is in
Tax 2013 (`mit-dual-110-124`). A 2002 run with an older triode gun at 82 kV,
50 A gave just over 1 MW (25 percent).

## Usable for MUGS

| Item | Use |
|---|---|
| Table 1 design: 96 kV, 40 A, alpha 1.4, TE22,6, 4.3 T, 39 percent (50+ with depressed collector) | operating point |
| Perpendicular velocity spread 2.5 percent (gun optics) | resolves Tax's unspecified "velocity spread" |
| Fig. 2 cavity profile, Q 935, 110.08 GHz | **MUGS-1 benchmark** (digitised, tested) |
| Table 2: cold-cavity vs measured frequencies, nine modes | **MUGS-1 mode-spectrum benchmark** (tested for four) |
| Measured 1.4 MW, 37 percent at 4.36 T; alpha probe 1.33 there (EGUN 1.43) | MUGS-3 check (not run yet) |
| Fig. 5 power vs field for TE21,6 / TE22,6 / TE23,6, with MAGY | shape check for MUGS-3 |
| Figs. 7a/b power vs current and vs voltage at 4.4 T, alpha 1.2; start at 75 kV measured, 68 kV MAGY | start-oscillation check |
| Fig. 3 mode map (cavity 4.35–4.5 T, cathode 0.17–0.22 T); Fig. 8 start-up contours vs alpha | qualitative MUGS-3/start-current check |

Points worth remembering:
- The gun coil sets the cathode field, and with it alpha and the beam radius
  (adiabatic compression). Lowering the cathode field raises alpha until
  electrons reflect; raising it makes the beam hit the wall (body current).
- Alpha could not be pushed to the design value: at lower cathode field the
  tube jumped to TE19,7. So the 37 percent versus 39 percent gap is put down to
  alpha 1.33 instead of 1.43 (theory gives 36.4 percent at 1.33), plus beam
  spreads and possible misalignment.
- At its best point the design mode was pure: no other frequencies.
- MAGY runs did not include velocity spread, radial spread or emission
  nonuniformity.

## Fig. 2 cavity, digitised (2026-12-23)

Vector figure rendered at 400 dpi; frame and tick marks give the scales
(188.6 px per cm in z, 1338.8 px per cm in R); the solid wall line traced
column by column. Shape: 19.39 mm entrance, linear downtaper (2.5 deg) from
z = 1.1 to 2.1 cm, straight section 19.81 mm read off from about 2.1 to
3.9 cm, then a gentle uptaper (about 1.2 deg to 5.5 cm, steeper to 7 cm)
flattening at 21.0 mm by 7.5 cm. The points (every 1 mm, lightly smoothed)
are in `tests/test_mugs1.py` (`ANDERSON_FIG2`).

### MUGS-1 against Table 2 (dense digitised profile)

| Mode | MUGS-1 f [GHz] | Q | Paper cold-cavity | Measured |
|---|---|---|---|---|
| TE17,7 | 103.526 | 821 | 103.55 | 103.64 |
| TE18,7 | 106.568 | 878 | 106.60 | 106.70 |
| TE21,6 | 107.109 | 887 | 107.14 | 107.15 |
| TE19,7 | 109.595 | 930 | 109.63 | 109.70 |
| TE22,6 | 110.049 | 938 | 110.08 (Q 935) | 110.08 |
| TE20,7 | 112.608 | 978 | 112.64 | 112.65 |
| TE23,6 | 112.978 | 984 | 113.01 | 113.01 |
| TE21,7 | 115.607 | 1026 | 115.64 | 115.65 |
| TE22,7 | 118.594 | 1078 | 118.63 | 118.64 |

- Every mode is 0.024–0.032 percent below the paper's cold-cavity value: a
  common offset, i.e. the read-off radius is 0.03 percent (6 micrometres)
  too large. Scaling R to 19.80 mm gives 110.082 GHz for TE22,6.
- TE22,6 Q: 938 against 935. But Q depends on digitisation detail: 970 with
  the raw pixel trace, 936 smoothed at 0.5 mm, 925 at 1 mm, 880 at 2.5 mm
  sampling. So Q is a benchmark at about 5 percent, not better.
- The TEm,7 modes were measured about 0.1 percent above the cold-cavity value
  (both MUGS and the paper's code); the TEm,6 modes within 0.04 percent.

`test_anderson_cavity` checks TE22,6 (frequency within 0.1 percent, Q within
5 percent) and the frequencies of TE21,6, TE19,7, TE23,6.

## Next

- MUGS-3 power check on this cavity: 96 kV, 40 A, alpha 1.33 and 1.4, with
  the Tax 2013 magnet shape (same Cryomagnetics 4.3 T magnet, very likely)
  through the B(z) prototype. Needs the chain to accept a profile from
  points, not only the tapered parameters.
- The gun paper PSFC/JA-03-1 (Anderson, Korbly et al. 2002, open on CORE)
  should give the MIG geometry (`has_gun_geometry`).
