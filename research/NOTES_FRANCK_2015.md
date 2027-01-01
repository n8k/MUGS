# Notes on Franck et al. 2015: a generic mode-selection strategy for multi-frequency high-order gyrotrons

**Citation key:** `franck2015modeselection`

J. Franck, K. A. Avramidis, G. Gantenbein, S. Illy, J. Jin, M. Thumm, J. Jelonnek (KIT IHM), "A generic mode
selection strategy for high-order mode gyrotrons operating at multiple frequencies", *Nucl. Fusion* 55, 013005 (2015),
doi:10.1088/0029-5515/55/1/013005.
- **Licence:** IAEA / IOP, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (6 pages; Eq. 4 checked on the page image).

## What it reports

- **Setting:** DEMO-class tubes above 1 MW and operation at several frequencies 30–40 GHz apart (one at a time),
  with a single-disc diamond window and a quasi-optical launcher.
- **Linearity of eigenvalues (Sec. 2):** asymptotically χ_mp ≈ πm/2 + π/4 + πp; in practice the exact eigenvalues are
  close to linear in m and p already at moderate order. Eq. 4 gives χ ≈ −5.11 + 1.268 m + 3.415 p for m 31–43,
  p 11–17, with a maximum error of 0.3 (0.32 percent of χ37,14 = 92.2). So modes with similar indices have similar
  coupling spectra (Fig. 1: TE47,27 to TE51,31 in a 31.78 mm cavity).
- **Rating (Sec. 3):** a series of N modes suits multi-frequency operation if their relative caustic radii m/χ agree
  (launcher), their eigenvalues are near integer multiples of the window's transmission resonance (single disc,
  ε_r 5.67, aperture about 45 mm, thicknesses 1.4–2.52 mm), giving a 0–10 rating; 7 or more is suitable. Example:
  TE35,16 – TE42,19 – TE49,22 differs from exact 5:6:7 by about 0.1 percent, caustic radii 0.3628 / 0.3634 / 0.3637.
- **Highly rated series (Fig. 3):** (a)–(o), e.g. TE28,17 – TE35,21 – TE42,25 – TE49,29 – TE56,33; in the best ones m
  and p are successive multiples of two small integers (with an offset of one in p).
- **Examples:** a coaxial three-frequency tube at 170 GHz (TE35,21) with TE49,29 at 237.5 GHz, window resonance
  33.93 GHz, TE42,25 at 203.6 GHz and TE56,33 at 271.4 GHz; a 140 GHz series TE22,7 – TE29,9 – TE36,11 (106.13 /
  140.00 / 173.87 GHz), with the W7-X TE28,8 rated 3.

## MUGS checks

- **Eq. 4 is misprinted.** Over m 31–43, p 11–17 the printed formula is about 2.2–2.6 below the exact χ everywhere
  (e.g. χ37,14 = 92.21 against 89.62 from Eq. 4). A least-squares fit over the same range gives
  χ ≈ −2.68 + 1.263 m + 3.434 p with a maximum error of 0.27, matching the stated 0.3; so the printed intercept −5.11
  is wrong (the slopes are close).
- **Other eigenvalues:** χ47,27 = 148.81, χ51,31 = 167.31, χ49,29 = 158.06, as stated.
- **The 5:6:7 series:** χ = 96.46 / 115.59 / 134.71, i.e. 5.007 : 6 : 6.993 (within 0.15 percent); caustic radii
  0.3628 / 0.3634 / 0.3637, as stated.
- **Examples:** 170 GHz × χ49,29/χ35,21 = 237.51 GHz; TE42,25 203.75 GHz and TE56,33 271.26 GHz (the paper quotes the
  window resonances 203.6 and 271.4 GHz); TE22,7 / TE36,11 at 106.13 / 173.87 GHz against TE29,9 at 140 GHz, as stated.

## Status

Read in full: `mugs_status` fulltext.
