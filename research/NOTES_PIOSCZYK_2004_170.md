# Notes on Piosczyk et al. 2004: a 2 MW, 170 GHz coaxial cavity gyrotron (design of the FZK short-pulse test)

**Citation key:** `piosczyk2004coax170`

B. Piosczyk, G. Dammertz, O. Dumbrajs, O. Drumm, S. Illy, J. Jin, M. Thumm, "A 2-MW, 170-GHz coaxial cavity
gyrotron", *IEEE Trans. Plasma Sci.* 32(3), 413–417 (2004), doi:10.1109/TPS.2004.827605.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** (5 pages; Fig. 1, Tables I–II and Figs. 2 and 4 as page images).
- Tube: the FZK 170 GHz coaxial pre-prototype, catalogue `fzk-coax-170`. Not the same paper as
  `piosczyk2004coax165` (the 165 GHz tube, same issue).
- Asked for as a stand-in for `dumbrajs2001coaxmode` (it cites that paper as its ref. [4] for the choice of
  TE34,19). It is not a substitute for the mode-selection study, but it gives the outcome (see below).

## What it reports

- **Cavity (Fig. 1):** outer radius 29.55 mm; downtaper 22 mm at 3°, straight section 16 mm, uptaper
  30 mm at 2.5°, **"parabolic smoothing 4 mm"** at both corners; insert 7.86 mm, tapered 1°, **75
  rectangular grooves 0.35 mm wide, 0.44 mm deep**. Outer-wall loading within 1 kW/cm² (ideal copper,
  273 K) at 2.2 MW generated; insert under 0.1 kW/cm².
- **Mode competition:** time-dependent multimode code with up to 13 modes; the main competition is between
  the triplets TE−33,19/TE−34,19/TE−35,19 and TE+32,20/TE+33,20/TE+34,20.
- **Table I (CW prototype / short-pulse test):** TE34,19 both; output 2 MW / about 1.5–1.7 MW; generated
  2.2 MW (10 percent internal losses); 75 A both; 90 / about 80 kV; collector retarding about −34 kV;
  output efficiency at least 45 percent; field 6.87 / 6.66–6.7 T; α about 1.3; beam radius 10.0 mm; beam
  width (guiding centres) 0.25 mm. The FZK magnet reaches only 6.66–6.70 T, hence about 80 kV.
- **Start-up (Fig. 2):** diode-gun scaling with α 1.3 and 70 A at 80 kV, 5 percent rms transverse spread:
  TE34,19 single-mode from about 63 to 77 kV depending on field (6.66 and 6.70 T shown), peaking near
  1.9 MW at 6.70 T (read from the figure); TE35,19 below, TE32,19 above. At about 6.73 T the range
  would reach about 80 kV.
- **Gun (Table II, Fig. 4):** coaxial MIG, about 4.4 A/cm²; insert adjustable to ±0.15 mm under operation;
  conical rear part to avoid trapped electrons (Penning discharge). At 75 A, 80 kV, 6.67 T: ESRAY
  β⊥ 0.392, β∥ 0.299, α 1.31, spread 2.1 percent rms (3.6 max); EPOSR β⊥ 0.407, β∥ 0.287, α 1.42.
- **Output:** the 165 GHz tube's smooth launcher lost 9 ± 1 percent as internal stray radiation; a
  dimpled-wall launcher (m = 1, 2, 3 perturbations), a quasi-elliptical mirror and two non-quadratic
  phase-correcting mirrors are expected to keep it to 5–6 percent; 25.4 mm beam radius at the window.
  Short-pulse experiments started May 2004; industrial prototype fabrication from June 2004.

## For MUGS

- Confirms `fzk-coax-170`'s geometry as catalogued (from Rześnicki 2007): 22/16/30 mm, 3°/2.5°, 4 mm
  smoothing, 7.86 mm insert at 1°, 75 × 0.35 × 0.44 mm grooves. MUGS reproduces Q 1662 with these 4 mm
  roundings (catalogue note). This settles the disagreement in research/NOTES_RUESS_2023.md: Ruess's
  "2 mm" for the same cavity is half the drawn smoothing, and Dammertz 2006's drawing (18 mm, 72 × 0.45 mm)
  is the odd one out.
- MUGS checks: β from Table II is consistent with 80 kV less depression (ESRAY β = 0.4930, γ 1.1494, i.e.
  76.3 keV; EPOSR β = 0.4980, γ 1.1532, 78.3 keV); α = β⊥/β∥ gives 1.311 and 1.418, as printed.
