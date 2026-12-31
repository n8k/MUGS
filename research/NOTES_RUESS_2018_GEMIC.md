# Notes on Ruess et al. 2018 (GeMiC): operating modes for future coaxial DEMO gyrotrons

**Citation key:** `ruess2018modeselection`

T. Ruess, K. A. Avramidis, G. Gantenbein, S. Illy, Z. Ioannidis, P. Kalaria, M. Obermaier,
I. Gr. Pagonakis, S. Ruess, T. Rzesnicki, M. Thumm, J. Jelonnek (KIT IHM, IHE),
"Considerations on the selection of operating modes for future coaxial-cavity gyrotrons
for DEMO", German Microwave Conference (GeMiC) 2018.
- **Venue and DOI to verify:** the venue is from the file name and the IEEE PDF eXpress
  stamp (January 2018); the paper itself prints neither.
- **Licence:** assumed IEEE, all rights reserved. These notes paraphrase; values are data.
- **Read in full:** 4 pages, 2026-12-31, from the text layer (tables are in the text;
  Figs. 2–5 have no numbers beyond the text).

## Content

- **Limits used (Table II):** emitter field at most 7 kV/mm, emitter current density at
  most 4 A/cm², outer-wall loading at most 2 kW/cm², insert loading at most 0.2 kW/cm².
- **Simulation set-up:** EURIDICE multimode with 0.2 percent kinetic-energy spread,
  20 percent rms α spread (the practical limit of a MIG), α 1.2 instead of 1.3 to lower
  the risk of parasitics, and the real field of the existing magnet. Voltage raised
  linearly for start-up (Fig. 3: at 204 GHz TE41,23 starts first and hands over to TE40,23
  at 65 kV).
- **Multi-frequency use of the existing 16 mm cavity (Table III):** modes chosen within
  3.6 percent in caustic radius so the same launcher works.

  | | TE34,19 | TE40,23 | TE48,26 | TE46,27 |
  |---|---|---|---|---|
  | Frequency | 170 GHz | 204.1 | 237.2 | 238.3 |
  | Eigenvalue | 105.2 | 126.3 | 146.8 | 147.5 |
  | Voltage, current | 90 kV, 75 A | 70.5, 80 | 60, 60 | 60, 60 |
  | Field | 6.86 T | 8.02 | 9.20 | 9.24 |
  | Beam radius | 10.0 mm | 9.77 | 10.11 | 9.65 |
  | Qdiff | 2132 | 2955 | 3889 | 4197 |
  | Wall loading | 1.99 kW/cm² | 1.99 | 1.53 | 1.50 |
  | Output | 2.3 MW, 35.2 percent | 1.8, 33.8 | 1.02, 30.2 | 1.02, 30.0 |

  At 204 GHz the wall loading limits the power, at 237–238 GHz mode stability does.
- **13.6 mm cavity (Table IV, maxima in brackets):** TE34,19 1.98 (2.78) MW, TE40,23 2.05
  (2.35) MW, TE48,26 1.6 MW; α 1.1–1.2.
- **Extreme volume mode TE25,22** (eigenvalue 102.9, caustic ratio 0.245) for the inverse
  MIG: beam radius 7.42 mm, cavity radius 28.9 mm, 14.4 mm long, insert radius 5.57 mm;
  87.5 A within the wall limit, about 30 percent more power than TE34,19, up to 3.2 MW.

## MUGS check (2026-12-31)

Preset `fzk-coax-170` (its corrugated-insert cavity, 29.55 mm, 16 mm), MUGS-3 at the
Table III point (90 kV, 75 A, 6.86 T), preset depression 3.3 kV. Script
`mugs_scratch/gemic.py`, not committed.

| Case | MUGS at 6.86 T | MUGS best on the branch |
|---|---|---|
| α 1.2, no spread | 2009 kW, η_el 30.9 percent | 2640 kW at 6.804 T |
| α 1.2, 10 percent rms v⊥ spread | 1638 kW, 25.2 percent | 2355 kW at 6.813 T |
| α 1.3, no spread | 1961 kW | 2842 kW at 6.792 T |

- **EURIDICE: 2.3 MW output, 35.2 percent at 6.86 T.** MUGS reaches that power only about
  0.05 T (0.7 percent) lower in field. That is the field offset again: MUGS's best point
  lies below the measured or KIT-computed one (NOTES_GANTENBEIN_2019.md, the late onset).
- **Spread:** KIT's 20 percent rms in α is about 12–14 percent in v⊥ by
  `avramidis2023backward`'s conversion. MUGS refuses 0.20 for α 1.2 and was run at 0.10.
- **Q:** Table III gives Qdiff 2132 for this cavity; MUGS-1 gives 1646 and the catalogue's
  source (App. A.1) 1662. Either Table III's cavity differs in its tapers or corners
  (MUGS with sharp corners and no insert: 1986), or its Q is not the cold one; not
  resolved.

## For MUGS

- A KIT-computed design point for `fzk-coax-170` (TE34,19, 90 kV, 75 A, 6.86 T, α 1.2) with
  the spreads stated, to set beside the measured sweeps.
- The 20 percent rms α spread KIT takes as realistic is larger than any preset uses.
- The DEMO multi-frequency modes and TE25,22 have no presets; the 13.6 mm cavity could be
  one if its tapers were given (they are not).
