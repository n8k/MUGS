# Notes on Koppenburg et al. 2004: design of the step-tunable 105–140 GHz, 1 MW gyrotron at FZK

**Citation key:** `koppenburg2004steptunable`

K. Koppenburg, A. Arnold, E. Borie, G. Dammertz, O. Drumm, M. V. Kartikeyan, B. Piosczyk, M. Thumm, X. Yang (FZK
IHM, Univ. Karlsruhe IHE), "Design of a step-tunable 105–140 GHz, 1 MW gyrotron at FZK", ITG-Fachbericht 183
(10th ITG Conf. Displays and Vacuum Electronics, Garmisch-Partenkirchen, 2004), pp. 55–59.
- **Licence:** not stated; treated as all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-02 through Guy** (5 pages, a scan with a text layer; Table 1 and Fig. 1 checked on the
  page image).
- Tube: `kit-dband-140-te22-8` at its 2003–2004 design stage.

## What it reports

- Cavity from BFCRAY and ESRAY with the constraints of the present gun and magnet; quadratic roundings, lengths
  and angles like the W7-X tube's; radius 17.96 mm. **Table 1** is the same nine-mode table as piosczyk2005ec13
  Table 2 without the fields (TE17,6 105.0 GHz, 8.21 mm, Q 551 … TE23,8 143.4 GHz, 8.09 mm, Q 915).
- **Fig. 1:** beam radius against frequency for the TEm,p families, with the diode-gun curve
  R_b = R_b0 (140/f)^(1/3) (through 7.93 mm at 140 GHz) picking the modes.
- Dimpled-wall launcher and three mirrors (the first quasi-elliptical, two non-quadratic phase correctors),
  optimised for the nine modes; cold tests with a coaxial-insert quasi-optical mode generator agree with the
  calculated TE22,8 pattern at the window. Two sets of the QO system were made.
- **Diamond Brewster window:** ε_r 5.67, 67.22°. With a 50 mm effective diameter and 74.5 mm half length, the
  smallest beam radius at the ends is 10.1 mm at 140 GHz and 11.6 mm at 105 GHz. For 0.1 percent of a Gaussian
  outside the aperture, r_eff = 1.858 R_min. A 3.5 mm beam shift at 105 GHz gives about 0.1 percent reflection
  (Fig. 5). 120 mm × 1.923 mm Element Six disk: tan δ 2e-5 to 8e-5, median 3.6e-5 (the same numbers as
  thumm2003dband). A cracked 140 mm disk leaves about 140 × 75 mm usable.
- **State:** gun, beam tunnel, mirror box, collector and housing of the TE22,6 tube are re-used; cavity, launcher
  and mirrors are new.

## MUGS checks

- **Gaussian optics:** w0² = λz/π and R_min = √2 w0 with z = 74.5 mm give 10.08 mm (140 GHz) and 11.64 mm
  (105 GHz); exp(−2 r²/R²) = 1e-3 gives r/R = 1.858. All match.
- **Fig. 1 curve:** 7.93 × (140/105)^(1/3) = 8.73 mm at 105 GHz, as drawn. The exponent 1/3 is stated, not derived.
- Table 1 matches piosczyk2005ec13 Table 2 row for row; the Q check there applies.
