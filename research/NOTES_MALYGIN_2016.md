# Notes on Malygin 2016: a second-harmonic 20 kW, 28 GHz CW gyrotron for emitter tests (KIT thesis)

**Citation key:** `malygin2016secondharmonic`

A. Malygin, *Design and Experimental Investigation of a Second Harmonic 20 kW Class 28 GHz Gyrotron
for Evaluation of New Emitter Technologies*, Dr.-Ing. dissertation, KIT (Fakultät für Elektrotechnik
und Informationstechnik), 2016; Karlsruher Forschungsberichte aus dem IHM, Band 10, KIT Scientific
Publishing, ISBN 978-3-7315-0584-6, doi:10.5445/KSP/1000059748. Referees: M. Thumm, A. F. Jacob.
- **Licence:** text CC BY-SA 3.0 DE, except the cover, pictures and graphs. Paraphrased here; figures
  not reproduced.
- **Read 2027-01-01:** front matter, Chapters 2, 5 (window table), 6.4, 7, 8 and 9 from the text layer;
  Chapters 1, 3, 4 and 6 skimmed; figures not read as images.
- Catalogue: new incomplete entry `kit-28-te1-2-h2` (harmonic 2; uptaper length only in a drawing).

## What it reports

- **Purpose:** a CW test bed for new emitters (controlled-porosity reservoir cathodes from CCR) at the
  emitter current densities of MW fusion tubes, usable also for materials processing at IHM.
- **Magnet:** normal-conducting, 0.58 T maximum, 60 mm bore, flat top 90 mm (−1 percent) and 120 mm
  (−5 percent). Coils #1–#3 make the flat top, coil #4 (same axial span as #2, larger radius) shapes the
  cavity field, plus a gun coil; geometry and turns in Table 2.1. So 28 GHz needs the second harmonic.
  Power supply: 26 kV, 2.3 A.
- **Mode choice (Table 2.3):** TE3,1, TE4,1, TE1,2, TE0,2 and TE4,2 at n = 2 compared by coupling and by
  the frequency gap to the strongest first-harmonic competitor; TE1,2 (R 9.08 mm, beam 3.13 mm at
  maximum coupling, G 0.103) has the largest gap, 30.9 percent to TE1,1.
- **Cavity (EURIDICE optimisation, Sec. 2.3):** modes TE±1,2, TE±4,1, TE±3,1 at n = 2 and TE±2,1,
  TE±1,1 at n = 1; start-up by a linear voltage ramp. A 67 mm cavity loses to the TE1,1 first-harmonic
  backward wave; 117 mm wins. Optimised: cylindrical section 124 mm, downtaper 1.5°, uptaper 3°, cut-off
  section radius 8.03 mm, parabolic smoothing 18 mm (down) and 22 mm (up); mode conversion under
  0.1 percent (MCONV). Best simulated point: 25 kV, 2.3 A, α 1.8, coil #4 1.2 A, 44.2 percent.
  Ramps faster than about 125 ns per kV let TE1,1 win; beam misalignment of 1.2 mm makes TE1,1 compete
  (0.5 mm allowed).
- **Gun:** triode MIG optimised with ESRAY for α 1.1–1.8 and 0.5–2.5 A/cm², spread under 10 percent,
  beam radius 3.13 mm (Table 3.1).
- **Window:** alumina AL-995, n 3.061; TE1,2 meets it at 27.0° in the 20 mm guide, 8.5° inside;
  5.306 mm = 3 half-wavelengths (Table 5.1).
- **Measured CW (Sec. 7.1):** 28.03 GHz; 17 kW for 5000 s; 22.5 kW for over 1000 s.

  | U (kV) | I (A) | P (kW) | η |
  |---|---|---|---|
  | 23.4 | 2.23 | 22.5 | 43 percent |
  | 21.8 | 2.23 | 19 | 39 percent |
  | 20.6 | 1.47 | 11.4 | 37 percent |
  | 20.6 | 1.02 | 7.6 | 36 percent (1.2 A/cm² at the emitter) |

  Power steps down to 1.6 kW by lowering the cavity field in 30 s steps (Fig. 7.6), or by the voltages.
- **Comparison (Sec. 8):** stepwise field sweeps in EURIDICE (0.003 T steps) at 23.4 kV, 2.23 A, α 1.8,
  8 percent spread agree with the measured power over a maximum cavity field of 0.512–0.524 T; below
  0.512 T TE1,1 takes over as a backward wave (about 4 kW towards the gun). At 20.6 kV, 2.08 A, power
  saturates with rising α (Fig. 8.2), and only at high α (1.8) does the low-field edge break sharply into
  TE1,1; at α about 1.2 the fall is smooth (Fig. 8.3).
- **Records (Ch. 9):** 43 percent is listed against 42 percent (IAP RAS, 10 kW), 38.7 percent
  (Mitsubishi, 10 kW) and 33.6 percent (CPI, 13 kW) for CW second-harmonic 28–30 GHz tubes.

## MUGS checks (2027-01-01)

- Cutoffs at 9.08 mm: TE1,2 28.016 GHz, TE1,1 9.675 GHz. Formula 2.2 divides each cutoff by its
  harmonic: (28.016/2 − 9.675)/(28.016/2) = 30.9 percent, as in Table 2.3.
- Cold cavity (`cavity.tapered_cavity` + `solve_mode`, TE1,2): with the 18/22 mm roundings,
  **28.038 GHz, Q about 3800** (uptaper 20, 30 or 40 mm: no difference); without roundings 28.098 GHz,
  Q about 1570. The measured 28.03 GHz is 0.03 percent below the rounded profile, so the smoothing
  lengths match MUGS's corner-centred rounding convention here too.
- Resonance field: n = 2 at 28.03 GHz and 23.4 kV (γ 1.0458) needs 0.524 T, the top of the
  measured 0.512–0.524 T window: the tube runs on the low-field side of resonance, as usual.
- Window: 27.0° for TE1,2 in a 20 mm radius guide at 28 GHz, 8.53° inside, and 1.769 mm per
  half-wavelength all reproduce by hand (Snell plus cos θ₂). `window.slab` is normal incidence only
  (TODO "Oblique incidence in `window`", PR #195): this disc is a clean test case for that item.

## For MUGS

- **A measured second-harmonic benchmark** with a published cavity (except the uptaper length) and
  coil geometry: 22.5 kW, 43 percent at 23.4 kV, 2.23 A, α 1.8, 8 percent spread. MUGS-3 runs n = 2;
  the chain does not. Kartikeyan 2004 (PR #190) is a design benchmark; this one is measured. Needs
  the uptaper length (Fig. 6.9) and the field profile (Table 2.1 coils, but the coil currents are not
  given; Fig. 2.1 shows the profile). The cavity is 124 mm long in a flat top of about 90 mm, so a uniform
  field is a poor approximation. TODO item added.
