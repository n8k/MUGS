# Notes on Singh et al. 2011: design of an electron gun for a 1.5 MW, 140 GHz gyrotron

**Citation key:** `mig140ghz_jfe2010`

U. Singh, N. Kumar, L. P. Purohit, A. K. Sinha (CEERI Pilani; Gurukul Kangri University), "Design of Electron
Gun for 1.5 MW, 140 GHz Gyrotron", *J. Fusion Energy* 30, 53–57 (2011; online 2010),
doi:10.1007/s10894-010-9343-6.
- **Licence:** Springer, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (5 pages; Figs. 3–5 described from the text).
- No catalogue tube: a design for a TE24,8 tube that is not in the catalogue.

## What it reports

- **Triode MIG** for a 140 GHz, 1.5 MW tube in TE24,8, beam on the first radial maximum.
- **Table 1 (nominal):** 85 kV, 50 A, 1.5 MW, 5.54 T in the cavity, 0.17 T at the cathode, beam radius 8.64 mm,
  α up to 1.5, maximum transverse spread below 5 percent.
- **Table 2 (gun):** mean emitter radius 48.4 mm, 2.6 A/cm², slant length 6.08 mm, emitter slope 28 degrees,
  compression 32.5. Initial dimensions from the in-house MIGSYN (Baird–Lawson trade-off equations), then EGUN
  (32 beamlets, 0.2 mm mesh) with the post-processor MIGANS, checked with TRAK.
- **Table 3 (EGUN / TRAK):** modulating-anode voltage 55 kV; maximum spread 1.28 / 1.5 percent; α 1.4 / 1.42;
  β⊥ 0.39 / 0.40; beam radius 8.5 / 8.55 mm. Surface roughness and cathode temperature not included.
- **Sensitivity:** α rises linearly from 1.16 to 1.62 as the anode voltage goes from 52 to 57 kV while the spread
  falls; α falls with a stronger cathode field (the spread rises); α falls with beam voltage (the spread rises).
  The adiabatic formulas (Eqs. 1–2) agree "to a large extent" with EGUN.

## MUGS checks

- **Beam radius:** for TE24,8 at 140 GHz the cavity radius is 18.80 mm and the first co-rotating coupling
  maximum 8.63 mm (counter 9.33 mm), matching the 8.64 mm target. Flux compression of the 48.4 mm emitter by
  5.54/0.17 = 32.6 gives 8.49 mm, the EGUN/TRAK 8.50–8.55 mm, about 1.6 percent inside the target.
- **Emitter:** 50 A at 2.6 A/cm² on a 48.4 mm radius needs a 6.32 mm slant width against the 6.08 mm given
  (4 percent).
- **G1:** α 1.4 at 85 kV needs 4.94 kV/mm on the emitter by adiabatic theory; the paper gives neither the field
  nor the gaps, so no comparison.

## Status

Read in full: `mugs_status` fulltext.
