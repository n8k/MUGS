# Notes on Dammertz et al. 2001 (Frequenz) and 2002 (IRMMW digest): the W7-X Maquette and Prototype 1

**Citation key:** `dammertz2001frequenz`

Also covers `dammertz_progress`.

- G. Dammertz et al. (25 authors), "Development of a 140 GHz, 1 MW, continuous wave gyrotron for the W7-X
  stellarator", *Frequenz* 55(9–10), 270–275 (2001), doi:10.1515/FREQ.2001.55.9-10.270. Read in full through Guy
  2027-01-01 (text layer; figures not read).
- G. Dammertz et al., "Progress of the 1 MW, 140 GHz, CW gyrotron for W7-X", 27th IRMMW, San Diego 2002, pp. 3–4,
  doi:10.1109/ICIMW.2002.1076055 (`dammertz_progress`). Read in full through Guy (a scan, 2 pages).
- **Licence:** De Gruyter and IEEE, all rights reserved. Paraphrased, numbers only.
- Tube: `th1507` (Maquette, then Prototype 1). The Frequenz paper is the earlier version of `dammertz2002tps`
  (research/NOTES_DAMMERTZ_2002.md); only what differs or is new is listed here.

## Frequenz 2001: what it adds to the 2002 TPS paper

- **Table 1:** design at 80 kV (TPS: 81 kV), 40 A, α 1.3, α spread 1.2 percent (rms), **emitter radius 50 mm**,
  cathode half-angle 21.8°, cathode–cavity 350 mm, beam 10.1 mm, cavity 20.48 mm × 14.5 mm, launcher 211 mm
  tapered 0.23°. Cavity downtaper 2.5°, non-linear uptaper starting at 3°; roundings 4 and 6 mm; peak loss
  under 2 kW/cm² assuming 270 °C and a roughness factor 1.3.
- Frequency chosen 140.3 GHz in short pulses, 139.8 GHz after thermal expansion; theoretical output efficiency
  34 percent without depression. Launcher and mirrors: about 3.2 percent ohmic loss, 1.1 percent diffraction;
  internal losses about 8 percent in total. Nominal potentials: cathode −50 kV, body +30 kV.
- Fig. 6 = TPS Fig. 12 (same data). The text gives electronic efficiencies of 34 and 30 percent for the
  84 kV (with depression) and 82 kV points. Stray radiation under 5 percent (TPS: under 3 percent); cathode
  current time constant 30 s (TPS: 20 s). Table 2 has one more row than TPS: 1.0 MW for 1.5 ms at 33 kV
  depression, (48) percent with SDC (efficiency digits partly illegible in the text layer).

## IRMMW 2002 digest (`dammertz_progress`)

- Table 1 gives the design accelerating voltage as **82 kV** (Frequenz 80, TPS 81).
- Maquette inspection: collector deformed (sweep coils run at 0.7 Hz instead of 7 Hz, or running without a
  mode), melted spots under and behind mirror 2 (stray radiation or arcing to the grounded plate). After repair:
  power modulated 0.1–0.8 MW up to 50 kHz (sinusoidal) by 12–13 kV of cathode-voltage modulation; with the body
  voltage only 10 kHz (external capacitance) and about 30 percent more collector loading as power falls (Fig. 1,
  1 s pulses at 58 kV cathode voltage).
- **Prototype 1** (corrected mirrors, window disc tilted 1.5°, better mirror-box cooling, relief window, more
  stainless-steel absorber): without optimisation, **0.85 MW for 180 s** and **0.97 MW for 11.8 s at about
  44 percent** (26 kV depression); vacuum fine (ion-pump current a tenth of the limit); limits from mode loss or
  a beam-current interlock, "not yet understood". (The abstract's "kW" is a misprint for MW.)

## MUGS checks (2027-01-01)

- The design accelerating voltage is given as 80, 81 and 82 kV in three papers a year apart; the catalogue's
  81 kV (TPS 2002) sits in the middle. Nothing new to check beyond NOTES_DAMMERTZ_2002.md.

## For MUGS

- `th1507` gains the 50 mm emitter radius (cited to this paper) and a status note on Prototype 1.
