# Notes on Schmid et al. 2013: series W7-X gyrotron tests and the KIT test-stand extension

**Citation key:** `schmid_recent_w7x`

M. Schmid, A. Roy Choudhury, G. Dammertz, V. Erckmann, G. Gantenbein, S. Illy, J. Jelonnek, S. Kern,
F. Legrand, T. Rzesnicki, A. Samartsev, A. Schlaich, M. Thumm, "Recent achievements on tests of series
gyrotrons for W7-X and planned extension at the KIT gyrotron test facility", *Fusion Eng. Des.* 88, 945–949
(2013), doi:10.1016/j.fusengdes.2013.01.041.
- **Licence:** © KIT, published by Elsevier, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (5 pages), in place of `w7x_longpulse_osti`, which Guy does not hold.
- Tube: `th1507`.

## What it reports

- **Beam-tunnel parasitics cured:** backward-wave oscillations in the beam tunnel of several TH1507 series tubes
  were removed by a corrugated beam tunnel (copper rings between BeO rings, conical contour). SN4R and SN6 with
  the new tunnel passed factory acceptance at KIT (180 s, 920 kW) and site acceptance at Greifswald; SN4R was
  the first TH1507 above 1 MW in a 6 min pulse.
- **Efficiency short of spec:** 37–41 percent with 27–29 kV depression against about 45 percent. Suspects:
  (i) a weak parasitic near 131–132 GHz, thought to be a dynamic after-cavity interaction in the uptaper, which
  may spread the spent-beam energies and so limit the usable depression (SN6 at 900 kW and above 44 A; a SELFT
  version with dB/dz ≠ 0 predicts such lines); (ii) emission uniformity of the cathode (a rotating-cathode
  probe rig is being built).
- **Alignment:** on the KIT 140 GHz TE28,8 step-tunable tube, beam–cavity misalignment beyond 0.3 mm (set with
  dipole coils, which the W7-X magnets lack) cuts the output power strongly (Fig. 4, not read off here).
- **Collector:** 7 Hz vertical sweep keeps the load below 500 W/cm² but dented the collectors by 3–5 mm at the
  reversal points; adding a 50 Hz transverse sweep removed the denting (Tmax down by up to 40 percent at W7-X).
  SN6 measured with 1.5 MW dissipated.
- **FULGOR:** new KIT test stand from 2013, a 10 MW DC modulator, 130 kV / 120 A for 5 ms and 90 kV / 120 A
  for up to 3600 s at 50 percent duty, for tubes up to 4 MW with multistage depressed collectors.

## MUGS checks

- **Efficiency:** MUGS-3 at the `th1507` preset gives 954.6 kW generated; with 27–29 kV depression that is
  42.6–44.2 percent with no internal losses, above the 37–41 percent measured. The gap is in line with the
  paper's suspects (parasitics, beam quality), none of which MUGS models.
- **Misalignment:** the Dumbrajs 1994 eccentric-beam factor for TE28,8 at 10.1 mm (see `NOTES_DUMBRAJS_1994.md`,
  PR #199) gives a coupling of 0.968 at 0.3 mm offset, 0.914 at 0.5 mm and 0.725 at 1 mm (squared: 0.94, 0.84,
  0.53). The small change at 0.3 mm suggests the strong power drop reported beyond 0.3 mm is more than the loss
  of coupling: a starting-current and mode-competition effect. Not checked against Fig. 4.
- Added to the `th1507` `efficiency_total` note.

## Status

Read in full: `mugs_status` fulltext (was abstract).
