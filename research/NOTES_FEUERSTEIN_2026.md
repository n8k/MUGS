# Notes on Feuerstein et al. 2026: tapered corrugation depth for second-harmonic coaxial cavities

**Citation key:** `feuerstein2026tapered`

L. Feuerstein, K. A. Avramidis, I. Chelis, B. Ell, S. Illy, J. Jelonnek, E. Katsara,
D. Peponis, A. Schmidt, M. Thumm, I. Tigelis, N. Wirth, C. Wu (KIT IHM, University of
Athens), "Enhanced suppression of first harmonic competing modes in harmonic coaxial
gyrotron cavities with tapered corrugation depth", *J. Infrared Millim. Terahertz Waves*
47:21 (2026), doi:10.1007/s10762-026-01128-1.
- **Licence:** CC BY 4.0. Short quotations with attribution are allowed; these notes
  mostly paraphrase.
- **Read in full:** 12 pages, 2027-01-01; Fig. 3 read as an image.
  The follow-up of `feuerstein2023secondharmonic` (NOTES_FEUERSTEIN_2023.md).

## Content

- **Idea:** in a second-harmonic coaxial cavity the insert's corrugation depth (0.4–0.6 of
  the operating wavelength) looks shallow to the operating mode and deep to the
  first-harmonic competitors. Deepening the grooves moves a competitor's TE_{m,n}
  eigenvalue toward the hollow TE_{m,n−1} value (Fig. 1). Tapering the depth along z,
  together with the insert radius, lowers the competitors' eigenvalue along the cavity
  (Fig. 2), so their diffractive Q drops further. Tapering depth and radius together
  spreads the effect over a longer stretch and relaxes the tolerances. Avoid the region
  where the insert's surface ("inner") mode appears, and very small radius ratios.
- **Geometry (Sect. 3, Fig. 3):** on the mechanical interfaces of the KIT short-pulse
  coaxial tube. Outer wall 29.55 mm, downtaper 3.0°, uptaper 2.5°, midsection 20 mm with
  6 mm parabolic roundings, domain 0–68 mm. Insert 8.5 mm, tapered at 2.5° from
  z = 19 mm. Grooves 0.3 mm wide on a 0.6 mm period (Fig. 1).
  - **Case I:** constant depth 0.4λ (0.705 mm at 170 GHz).
  - **Case II:** depth rising from 0.5 to 0.71 mm over z = 19–53 mm.
- **Cold Q of the main competitor TE17,10:** 957 in the hollow cavity of the same outer
  contour, 495 in Case I, 297 in Case II.
- **Operating point (Table 1):** 90 keV, 70 A, α 1.3, guiding-centre radius 9.62 mm,
  3.5 T, spreads 8 percent in α, 0.8 percent in guiding-centre radius, 0.02 percent in
  energy. Codes ROCK (cyclotron coordinates) and simpleRick (PIC), up to 95 modes.
  - Both cases: 1.3 MW, 21 percent, 2 kV below mode loss.
  - Range in α (Fig. 4, 300 ns quasi-steady runs): Case I 1.1–1.3 (TE17,10 above),
    Case II up to 1.8.
  - Current: Case II to 100 A and 1.9 MW within 2.5 kW/cm² outer and 0.39 kW/cm² insert
    loading.
  - Misalignment (simpleRick, Fig. 5): Case II holds to 0.6 mm beam shift, at 500 kW.
  - Insert radius: TE17,10 wins below 8.3 mm in Case I, 7.9 mm in Case II.
- **Injection locking (Sect. 1):** by Adler's rule, locking 1 MW at 170 GHz with Q 1500
  over ±30 MHz (±5 µm tolerance) needs 100–200 kW of injected power.

## MUGS check (2027-01-01)

Cold modes of Case I with the coaxial solver (`coax.CoaxCavity`, depth 0.705 mm, fill 0.5)
and the same outer contour hollow. The 6 mm roundings were put outside the 20 mm flat, as
the text reads; the insert tapers from z = 19 mm. MUGS's TE17,9 here is KIT's TE17,10 (the
labelling difference in NOTES_FEUERSTEIN_2023.md; cutoff about 80.5 GHz).

| | Paper | MUGS, 6 mm roundings | MUGS, sharp corners |
|---|---|---|---|
| TE17,10 hollow (85.7 GHz) | Q 957 | Q 1131 | Q 797 |
| TE17,10 (KIT) Case I (80.5 GHz) | Q 495 | Q 410 | Q 639 |
| TE34,19 Case I | – | 169.913 GHz, Q 4713 | 169.940 GHz, Q 3440 |

- The insert roughly halves the competitor's Q, as in the paper, but the values depend
  strongly on how the roundings are placed (the paper's 957 and 495 fall between MUGS's
  two variants). The ratio is 0.52 in the paper, 0.36 and 0.80 in MUGS. Not a clean match;
  the rounding convention needs settling before this is a test.
- **Update:** Avramides et al. 2004 (NOTES_AVRAMIDES_2004.md) matches MUGS's centred
  rounding to 0.4 percent in Q. Here the centred rounding gives the hollow TE17,10 Q 683
  (taper lengths guessed as 19/20/29 mm), so the gap is probably the taper lengths or
  domain, not only the rounding.
- **Case II cannot be built yet:** `CoaxCavity` has one corrugation depth for the whole
  insert.
- **The interaction cannot be run yet:** the chain couples at the fundamental only.

## For MUGS

- Closes "get the PDF" in the second-harmonic preset TODO item. What a preset still needs:
  second-harmonic coupling in the chain; a corrugation depth that varies with z for Case
  II; the rounding convention checked against the Q values above.
- The Table 1 spreads (8 percent in α) and 95-mode runs are the reference set-up.
