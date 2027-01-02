# Notes on Lygin et al. 1997: the diode gun of the FZK 140 GHz TE22,6 tube

**Citation key:** `lygin1997diode`

V. K. Lygin, B. Piosczyk, G. Dammertz, A. N. Kuftin, V. E. Zapevalov (IAP Nizhny Novgorod, FZK ITP), "A diode
electron gun for a 1 MW 140 GHz gyrotron", *Int. J. Electronics* 82(2), 193–201 (1997), doi 10.1080/002072197136192.
- **Licence:** Taylor & Francis, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-02 through Guy** (10 PDF pages; tables from the text layer, checked against each other).
- Tubes: `fzk-140-te22-6` (designed for it) and `kit-dband-140-te22-8` (the same gun, per gantenbein2014stepfrequency).

## What it reports

- **Diode MIG, no control anode**, LaB6 emitter at about 1400 °C, made at IAP. Parameter space widened by two
  independently supplied gun coils (G1, G2) beside the main and compensation coils; the compensation coil lets
  the emitter sit 368 mm below the cavity (about 65 cm without it). Maximum axial field gradient about
  0.267 T/cm, about 17 cm below the field maximum; 275 mm warm bore.
- **Table 1 (nominal beam):** 80 kV, 40 A, 3.2 MW; guiding-centre radius 8.1 mm, spread 0.23 mm; cavity field
  5.528 T; α 1.40. The radius is 0.2 mm above the best coupling of TE22,6, against the main competitor, printed "TE19,17" (TE19,7 is the plausible reading: cutoff 139.24 GHz in a 15.57 mm cavity, counter-rotating coupling maximum 7.61 mm; TE19,17 cuts off at 241 GHz).
  Design assumed about 31 percent output efficiency (40 percent electronic).
- **Table 2 (gun):** emitter radius 45.2 mm, tilt 21.48°, width 3.6 mm, 3.6 A/cm²; axial field 0.187 T at the
  emitter position, 0.168 T at the emitter centre (r = Re); emitter-to-cavity 368 mm; peak field in the gun
  7.5 kV/mm, at the emitter 4.3 kV/mm. Angle between emitter and field line about 21° (quasi-laminar flow).
- **Table 3 (EGUN, EPOSR in brackets):** α 1.40 (1.35), β⊥ 0.397, β∥ 0.283, δβ⊥max 5.7 (3.0) percent, depression
  5.8 kV. rms spread about 0.7 δβ⊥max.
- **Tables 4–8 (EGUN):** current 0.2–40 A changes α by under 1 percent (space-charge-limited current about 200 A);
  voltage 70–90 kV gives α 1.31 / 1.37 / 1.40 / 1.36 / 1.30, peaking at 80 kV (non-adiabatic); gun-coil ratio
  G1/G2 from 64.9/0 to 0/67.37 A moves the emitter-field angle 20.0–24.3° and α 1.10–1.81 at fixed radius;
  compression b = B_cav/B_e0 from 32.9 to 27.0 (gun coils ±5, ±10 percent) gives radius 7.7–8.5 mm and
  α 1.88 to 1.01; magnet shifts of ±8 mm give α 1.90 to 1.21, and ±4 mm can be compensated with the coils.
- **Measured (scaled by 10, test magnet with a non-laminar 12° field angle):** t⊥ agrees with the calculations;
  spread up to ±15 percent (10–90 percent of the current distribution), taken as an upper value. EPOSV with a 10 eV
  effective emission temperature (about 10 µm roughness) reproduces the measured spread.
- **In a tube (test magnet, 40 µs):** over 600 kW in TE22,6 at 140 GHz and about 750 kW in TE23,6 at
  143.7 GHz; TEm,6 for m = 20–26 (132–151 GHz) by field tuning (Fig. 5, not digitised).

## MUGS checks

- **G1 (`gun.cavity_beam`) with Table 2 and the emitter field 4.3 kV/mm, 80 kV, 40 A, 15.57 mm wall:**
  - with 0.168 T (field at the emitter centre): α 1.415, depression 5.81 kV; the paper gives 1.40 and 5.8 kV.
    Guiding-centre radius 7.88 mm against 8.1 mm.
  - with 0.187 T (on-axis field at the emitter plane): α 0.95, radius 8.31 mm.
  - The radius needs the field averaged over the emitter disc (about 0.1775 T gives 8.10 mm), while α needs
    the local field at the emitter. G1 uses one b_gun_t for both. Worth a `b_gun` convention note in the
    catalogue: Lygin's "B_e0" (0.187 T) is the axial field, not the field the electrons start in.
- **Table 7 with G1 (0.168 T scaled by the coil factor):** α 2.01 / 1.41 / 1.15 / 0.98 against 1.48 / 1.40 / 1.23 /
  1.01, and mirrored at −10 percent (paper 1.88). Radius scaled to the 8.1 mm point: 7.68 / 7.90 / 8.10 / 8.30 /
  8.49 against 7.7 / 7.9 / 8.1 / 8.3 / 8.5, i.e. Busch's theorem. (The paper says the radius changes "in
  proportion to √b"; the numbers fall as b rises, i.e. as 1/√b.)
- **Table 5 with G1 (emitter field scaled with voltage):** α 1.21 / 1.30 / 1.41 / 1.54 / 1.69 against
  1.31 / 1.37 / 1.40 / 1.36 / 1.30. Adiabatic theory rises monotonically; EGUN peaks at 80 kV. The paper says
  the same: non-adiabatic effects. G1 should not be used for diode-gun voltage scans far from the design point.
- **Depression:** `space_charge_depression` with α 1.40, 8.1 mm, 15.57 mm wall: 5.52 kV against 5.8 kV.
- **Compression:** 5.528 / 0.187 = 29.6, as Table 7's nominal row. `fzk-140-te22-6` carries compression 36 from
  braz1998fzka6164 Table 4.1, which does not match its own 5.5 T and 0.187 T (29.4). Noted in the catalogue.
