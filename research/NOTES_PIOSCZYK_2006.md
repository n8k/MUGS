# Notes on Piosczyk 2006: a coaxial magnetron injection gun for the 2 MW, 170 GHz coaxial gyrotron

**Citation key:** `piosczyk2006cmig`

B. Piosczyk (FZK IHM), "A coaxial magnetron injection gun (CMIG) for a 2 MW, 170 GHz coaxial cavity gyrotron",
*Int. J. Infrared Millim. Waves* 27, 1041–1061 (2006), doi:10.1007/s10762-006-9097-4.
- **Licence:** Springer, all rights reserved. Paraphrased, numbers only; figures not reproduced.
- **Read in full 2027-01-01** through Guy, from the page images (the PDF has no text layer; 21 pages, p. 1061
  not separately checked beyond the reference list).
- Tube: `fzk-coax-170` (the FZK short-pulse pre-prototype, TE34,19). Its gun is the reference for the
  industrial prototype's (`ted-coax-170-2mw`) but not identical.

## What it reports

- **Setting:** the previous FZK 165 GHz coaxial tube (TE31,17) rebuilt for TE34,19 at 170 GHz with the cavity
  and quasi-optics of the industrial design; the FZK magnet (about 6.7 T maximum) forces 80 kV instead of 90 kV,
  costing about 20 percent of power by calculation. Diode-type CMIG (electrons accelerated away from the insert),
  not an inverse MIG. The inner part of the insert is cooled and movable on a bellows; dipole coils and the
  insert current centre it to better than 0.1 mm.
- **Table 1, required beam:** 80 kV, 75 A, α about 1.3, 6.67 T, mean beam radius 10.0 mm, guiding-centre width
  about 0.26 mm (total with Larmor radii about 0.5 mm), depression about 3.3 kV, intermediate flow.
- **Magnet:** main coil in series with a cancellation coil, two gun coils either side of the emitter. Eq. 1 sets
  the gun-coil currents from one parameter χ (0 to 1: nearly laminar to non-laminar flow) while keeping the
  cavity beam radius and compression almost fixed; nominal χ 0.75, emitter at about 21 degrees to the field line
  (±1.1 degrees over the emitter).
- **Table 2 and Fig. 4, gun geometry:** mean emitter radius 59.0 mm, radial width 1.8 mm, axial width 4.5 mm, tilt
  21.80 degrees (tan 0.4), 4.2 A/cm² at 75 A (compatible with more than 10 000 h), cathode bore 78.0 mm,
  emitter centre to cavity 364 mm; cathode nose radii 1 mm and 8 mm drawn; compression (59/10)² = 34.8. Fig. 3
  gives the whole electrode outline to 0.4 m; Figs. 5a–b the technical part with field and potential lines
  (cathode −50 kV, anode and insert +30 kV; ceramics 150 and 170 mm inner diameter, 100 and 85 mm long).
- **Fields:** 6.4 kV/mm at the 1 mm rounded edge, 5.7 kV/mm at the nose, **3.6 kV/mm on the emitter** at 75 A
  (14 percent more at zero current).
- **Codes:** ESRAY (PIC), mesh 0.19 mm at the emitter and 0.18 × 0.08 mm at the cavity, time step 0.2 ps,
  144 beamlets; Larmor radius about 1.4 mm near the emitter, 0.13 mm in the cavity. Checked with EPOSR
  (Manuilov); EGUN for trapping. Mirror reflection would start when the maximum transverse-velocity spread
  exceeds about 25 percent (β0 = 0.493 with 3.3 kV depression); calculated below 4 percent.
- **Table 3:** ESRAY / EPOSR: β⊥ 0.392 / 0.408, β∥ 0.299 / 0.287, α 1.31 / 1.42, rms spread 2.1 / 0.5 percent,
  maximum 3.6 / 3.2 percent, full radial width 0.5 mm (ESRAY).
- **Tables 4–7 (ESRAY), α at the nominal point 1.31:**
  - current 0.1 / 25 / 50 / 75 / 90 A: α 1.75 / 1.6 / 1.45 / 1.31 / 1.23, rms spread 0.97 → 2.72 percent;
  - voltage 65 / 70 / 75 / 80 / 85 / 90 / 95 kV: α 0.88 / 1.04 / 1.19 / 1.31 / 1.41 / 1.48 / 1.55;
  - beam radius (compression varied, 6.667 T) 9.62 / 9.75 / 9.86 / 9.99 / 10.12 / 10.23 / 10.33 mm:
    α 1.69 / 1.51 / 1.41 / 1.31 / 1.215 / 1.11 / 1.011;
  - χ 0 → 1: α 0.78 → 1.41, spread about 2 percent throughout.
- **Technical part:** conical insert and lower cathode so field and equipotential lines form no trap; only a very
  small possible trap near the top of the upper ceramic.
- **Experiment:** Thales-built, impregnated tungsten emitter, about 550 W heating for 75 A at 80 kV; emission
  very sensitive to vacuum (below 1e-7 mbar, days of conditioning). Fig. 7: space-charge-limited current
  0.4·U^1.5 (U in kV) up to about 20 kV, then temperature-limited with a Schottky slope 8.1·U^0.5; the narrow
  transition points to uniform emission. No Penning discharge (100 ms at 1 A, 40 ms at 17 A); stable to 80 A and
  80 kV; insert current below 0.1 percent. **Fig. 8** (67 A, 6.718 T, about 2 ms): best power near χ 0.8, about
  1 MW at about 20 percent efficiency, limited by the low voltage (about 74 kV) at which TE34,19 stops
  oscillating; laminar flow worst; cavity beam radius 10.05 ± 0.03 mm throughout; α at 74 kV about 1.1.

## MUGS checks

- **G1 adiabatic gun** (`gun.cavity_beam`, emitter 59 mm, 21.8 degrees, B_gun = 6.67/34.8 = 0.192 T):
  - beam radius 10.00 mm against 10.0 (and 9.99 in Table 6): exact;
  - guiding-centre width 0.31 mm against about 0.26 mm;
  - with the published emitter field (3.6 kV/mm) α is only 0.76 (Larmor radius 0.09 mm against 0.13 mm);
    α 1.31 needs 4.74 kV/mm, 32 percent more than published (16 percent more than the zero-current 4.1 kV/mm).
    The G1 notes found 5–10 percent on two other diode guns, so this one is well outside that;
  - the gap formula with a gap read roughly off Fig. 4 (20–30 mm) gives 3.3–4.6 kV/mm, so the drawing cannot
    settle the gap better;
  - trend with voltage (field scaled with U, depression held): G1 α rises 0.66 → 0.86 from 65 to 95 kV, ESRAY
    0.88 → 1.55; with compression: G1 0.92 / 0.76 / 0.66 at 9.62 / 9.99 / 10.33 mm, ESRAY 1.69 / 1.31 / 1.01.
    G1 is too flat in both, as expected for a gun whose p⊥ is set partly beyond the adiabatic region.
  - Added as a row to NOTES_GUN_G1.md.
- **Catalogue:** `fzk-coax-170` gains the gun specs (diode, 59 mm, 4.85 mm slant width, 21.8 degrees,
  4.2 A/cm², maximum cathode field 6.4 kV/mm, compression 34.8, 0.364 m emitter to cavity). The published
  compression changes its derived gun field from 0.278 T (the default compression of 24) to 0.192 T; the
  validation results do not change (checked with `mugs validate --check`). Two tests that used this tube as the
  example of the default compression now use the published value, and `fzk-coax-140` for the default.
- **Trajectory code:** the best gun drawing so far for `gunoptics.py`: dimensioned cathode region (Fig. 4), the
  whole outline (Fig. 3), voltages, and ESRAY tables in five parameters to compare with. Missing: the axial field
  profile (only the coil scheme). Added to the candidates table in MIG_REFERENCES.md.

## Status

Read in full: `mugs_status` fulltext.
