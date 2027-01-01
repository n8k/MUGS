# Notes on Thumm et al. 2008: progress in the 10 MW, 140 GHz ECH system for W7-X

**Citation key:** `thumm2008w7xech`

M. Thumm, P. Brand, H. Braune, G. Dammertz, V. Erckmann, G. Gantenbein, S. Illy, W. Kasparek, H. P. Laqua,
C. Lechte, W. Leonhardt, G. Michel, G. Neffe, B. Piosczyk, M. Schmid, M. Weissgerber, "Progress in the 10-MW
140-GHz ECH System for the Stellarator W7-X", *IEEE Trans. Plasma Sci.* 36(2), 341–355 (2008),
doi:10.1109/TPS.2008.917950.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (15 pages; Table II checked on the page image). Pages 347–355 are
  the transmission line and launchers, summarised in one line below.
- Tubes: `th1507` (TED), `cpi-140-te28-7` (CPI).

## What it reports

- **Table II, design parameters (TED / CPI):** 1 MW, 140.2 GHz, CW, modulation below 10 kHz; 81 / 82 kV;
  collector depression 27 / below 30 kV; 40 / below 45 A; TE28,8 / TE28,7; efficiency 45 / above 40 percent;
  cavity radius 20.48 / 19.26 mm; "hot" Q 1100 / 1130; 5.56 / 5.43 T; TED launcher uptaper 4 mrad, launcher
  efficiency 98 percent; window aperture 88 mm (CVD diamond, 106 mm disc, 1.8 mm thick, four half-wavelengths).
- **TED cavity:** linear input taper, nonlinear output taper; the 1100 is a self-consistent Q including thermal
  expansion and deformation (so not a cold value, as the catalogue already says).
- **Prototypes:** 1 MW not quite reached (uneven cathode emission); pulses limited to about 15 min at 534 kW by
  gas from internal ion pumps heated by stray RF. Fixes: emitter quality checks, external ion pumps.
- **S.No.1:** the same results as `fzk_status_w7x` (power linear in current, 1 MW at 40 A and 1.15 MW at 50 A,
  31 and 30 percent without depression; 5.52–5.56 T with no power maximum; beam radius 10.25–10.43 mm; 906 kW
  in the load and 920 kW total for 3 min at almost 45 percent with 25–30 kV depression). Frequency chirp
  typically 300 MHz in the first seconds. Current scan up to 0.96 MW at 44 percent (1–5 min pulses). At IPP,
  30 min at 0.92 MW in the directed beam, 0.87 MW in the load (CPI: 0.9 and 0.83 MW); power modulation up to
  20 kHz through the body voltage, nearly linear.
- **S.No.2 and S.No.3:** 1 MW in short pulses, but the voltage had to be lowered to avoid the parasitic TE27,8,
  so power and efficiency were unacceptable; S.No.3 reached about 650 kW in 3 min pulses (Fig. 8: power against
  voltage for several field and beam-radius settings, 41–44 A, 3 ms). Opened tubes had defective absorbing
  ceramic disks and braces in the beam tunnel near the cavity entrance.
- **S.No.4** (good beam tunnel): the same as S.No.1 (920 kW, 3 min, close to 45 percent, 97 percent purity).
  Gaussian content of S.No.2–4 about 97 percent.
- **Collector:** unswept beam FWHM about 50 mm, about 20 MW/m²; 7 Hz vertical sweep is standard; a 50 Hz
  rotating transverse field (tested at 15 A, 50 kV) alone did not help, combined with the vertical sweep it
  gave an almost flat profile and about half the peak load.
- **Transmission:** multi-beam mirror line, about 90 percent expected end to end; not a MUGS topic.

## MUGS checks

- **Cutoffs:** TE28,8 at 20.48 mm cuts off at 140.02 GHz, TE28,7 at 19.26 mm at 140.01 GHz (MUGS `chi_prime`),
  both matching Table II; the competitor TE27,8 at 20.48 mm cuts off at 137.16 GHz.
- **Q and power:** MUGS gives a cold diffractive Q of 854 for the TH1507 profile against the self-consistent
  1100 of Table II, the known gap. MUGS-3 at the preset point (81 kV, 40 A, α 1.3, 10.1 mm, 5.56 T): 954.6 kW
  generated, 140.20 GHz. With 27 kV depression that is 44.2 percent against the specified 45 percent
  (MUGS has no internal losses, so this is an upper bound on what it predicts for the output).
- **Beam-radius window:** MUGS puts the first co-rotating coupling maximum of TE28,8 at 10.03 mm
  (counter-rotating at 10.74 mm). MUGS-3 single-mode power: 956 kW at 9.9 mm, 955 kW at 10.1 and 10.25 mm,
  938 kW at 10.34 mm, 898 kW at 10.43 mm, no oscillation at 10.6 mm. The measured window (10.25–10.43 mm) lies
  on the falling side of this curve; the edges come from arcing and a rival mode, which single-mode MUGS does not
  model. Added to the `th1507` `beam_radius_m` note.

## Status

Read in full: `mugs_status` fulltext.
