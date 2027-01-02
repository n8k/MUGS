# Notes on Samartsev et al. 2015: efficient step-tunable MW-class D-band gyrotron (KIT)

**Citation key:** `samartsev2015dband`

A. Samartsev, K. A. Avramidis, G. Gantenbein, G. Dammertz, M. Thumm, J. Jelonnek (KIT IHM),
"Efficient frequency step-tunable megawatt-class D-band gyrotron", *IEEE Trans. Electron Devices*
(2015, accepted version, pagination not final), doi:10.1109/TED.2015.2433016.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full:** 6 pages, 2027-01-01, as page images.
- Catalogue: new incomplete entry `kit-dband-140-te22-8` (taper angles not given). Measured table in
  `data/reference/samartsev2015_table2.csv`.

## What it reports

- **Tube:** modular demountable KIT D-band gyrotron, step-tuned by the superconducting magnet's field;
  triode LaB6 MIG (designed for the FZK 1 MW TE22,6 tube) run in diode mode; quasi-optical output
  (Prinz 2009 converter); NIFS Si3N4 Brewster window. A new cathode (the old one's emission was more
  than 50 percent non-uniform) and magnet alignment to about 0.1 mm.
- **Cavity:** TE22,8 at 140 GHz, radius 17.96 mm. Original midsection 14.5 mm (Q 830); EURIDICE study
  of 14.5–20.5 mm with fixed end radii and total length 122.35 mm (taper angles adjusted, values not
  given), σ = 1.73e7 S/m for roughness and heat. Single-mode efficiency keeps rising with length, but
  multimode start-up (29 competitors, within 95–105 percent in frequency and above 50 percent
  coupling) saturates at 18.5 mm (α 1.3) or 16.5 mm (α 1.4): 17.5 mm chosen (Q 1240), peak loading
  3 kW/cm² (above the usual 2–2.2 kW/cm² CW limit).
- **Design comparison (Table I, low / high α):**

  | | Original (14.5 mm, Q 830) | New (17.5 mm, Q 1240) |
  |---|---|---|
  | B₀ | 5.6 T | 5.6 T |
  | V_c / V_b | 90.0/93.0 kV, 83.9/86.5 kV | 94.5/95.0 kV, 88.3/88.4 kV |
  | I_b, α | 39.4/39.9 A, 1.28/1.41 | 40.2/40.2 A, 1.31/1.43 |
  | f | 140.11/140.10 GHz | 140.05/140.06 GHz |
  | P_out (end of uptaper) | 1000/1280 kW | 1400/1450 kW |
  | ohmic loss, peak loading | 40/48 kW, 2.0/2.4 kW/cm² | 61/62 kW, 3.0/3.0 kW/cm² |
  | η_el, η⊥, η_out | 31.5/38.5, 50.7/57.9, 28.2/34.5 percent | 41.2/42.5, 65.2/63.3, 36.9/38.0 percent |

  Each case is taken about 2.5 kV below the voltage where the mode is lost. Reference point:
  V_c 92 kV (about 86 kV beam energy), 40 A, 5.6 T, beam radius 7.95 mm (maximum coupling). ESRAY gives
  about 5 percent rms spread in α (used in the multimode runs, Fig. 5).
- **Measurements (Table II, about 1 ms pulses, at reduced voltage near 75 kV):** nine modes from
  TE20,7 at 124.2 GHz to TE28,9 at 169.2 GHz, all at least 1 MW (1004–1210 kW); beam radius scaled as
  f^(1/3) (7.97–8.33 mm) and α held by the gun coils (ESRAY: 1–1.5). **TE23,8 at 143.4 GHz: 1210 kW,
  37 percent** (74 kV, 44 A; 67.6 keV in the cavity, so η_el at least 40 percent); **1440 kW, 35 percent
  at 54 A** (Fig. 6). TE22,8: 1150 kW at 76 kV, 45 A. The authors note the measurements do not agree well
  with the simulations, blaming unknown beam parameters (α, spread, trapped electrons).

## MUGS check (2027-01-01)

- Hollow cutoffs at 17.96 mm against Table II: every measured frequency is 0.11–0.20 GHz above its
  mode's cutoff (e.g. TE22,8 139.90 against 140.1 GHz; TE23,8 143.23 against 143.4; TE28,9 169.04 against
  169.2), consistent with one cavity radius and a Q around 1000. The radius is as published.
- **Original cavity, Fig. 3 traced (2027-01-02):** input taper 2.52 degrees from 17.16 mm radius over 18.05 mm; straight section
  14.44 mm corner to corner; output taper 2.96 degrees, straight for about 16 mm, then an arc to 19.2 mm; corners over about 4 and
  6 mm, as the 2002 design says [@borie2002possibilities]. MUGS: Q 817 for the traced wall, 826 for 2.5 and 3 degrees with
  14.5 mm; published 830.
- **New cavity (17.5 mm), inferred.** The source keeps the end radii, the roundings and the total length, so the tapers lose 3 mm
  between them:

  | 3 mm taken from | Tapers (degrees) | Q (published 1240) |
  |---|---|---|
  | half from each (preset) | 2.77 / 3.11 | 1235 |
  | the input only | 3.04 / 2.96 | 1195 |
  | the output only | 2.52 / 3.29 | 1276 |

- **Preset `kit-dband-140-te22-8`, the low-α design point:** 140.048 GHz hot (published 140.05), electronic efficiency 42.2 percent
  (41.2), 1.50 MW from the beam (1.40 out plus 0.06 ohmic).
- **Measured point (76 kV, 45 A, 69.1 keV):** 1.35 MW at MUGS's best field, 5.436 T, with the design's α 1.31, against 1.15 MW. The
  source gives neither the field nor α.

## For MUGS

- A second KIT step-tuning data set beside Braz 1998's TE22,6 tube, at higher efficiency, with beam
  energy and radius per mode: a cold-cavity and interaction check once the profile is known.
- The wall-loss convention (σ 1.73e7 S/m) is KIT's usual roughness-and-temperature factor, 1.82 times
  ideal copper in surface resistance.
