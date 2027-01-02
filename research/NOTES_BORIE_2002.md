# Notes on Borie et al. 2002: possibilities for multifrequency operation of a gyrotron at FZK

**Citation key:** `borie2002possibilities`

E. Borie, O. Drumm, S. Illy, K. Koppenburg, M. V. Kartikeyan, B. Piosczyk, D. Wagner, X. Yang, G. Dammertz,
M. K. Thumm (FZK IHM, Univ. Karlsruhe IHE, IPP Garching), "Possibilities for multifrequency operation of a gyrotron
at FZK", *IEEE Trans. Plasma Sci.* 30(3), 828–834 (2002), doi:10.1109/TPS.2002.801561.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-02** from the PDF Nate uploaded (7 pages; Tables I–IV and Figs. 3–7 read from page images).
- Tube: the FZK step-tunable D-band tube, later built and tested as `kit-dband-140-te22-8` (samartsev2015dband),
  here at its 2002 design stage.

## What it reports

- **Aim:** a 105–140 GHz step-tunable 1 MW gyrotron for NTM control (ASDEX Upgrade), using existing FZK equipment:
  the gun (Lygin et al. 1997, a diode gun for the 1 MW, 140 GHz TE22,6 tube) and the magnet with a main coil in
  series with a cancellation coil and two independent gun coils. 105 and 140 GHz match a CVD-diamond window of four
  half-wavelengths at 140 GHz (three at 105 GHz). Calculations: beam properties for given coil currents, voltage and
  current, then single-mode power and efficiency per mode; SELFT multimode start-up for two cases.
- **Mode families:** TE22,8 (140 GHz, 17.96 mm cavity) with TE19,6 (111 GHz) or TE17,6 (105 GHz); intermediate
  TE20,7 (124 GHz) or TE21,7 (127 GHz); alternatively TE22,10 (140 GHz, 20.30 mm cavity) with TE18,7 (104 GHz).
  The quasi-optical converter needs one rotation sense, hence nearly constant caustic (and beam) radius.
- **Beam (Table I, 81 kV, 40 A, equal gun-coil currents):** e.g. 140.0 GHz: B 5.548 T, beam 8.1 mm, α 1.45,
  75.7 keV; 105.0 GHz: 4.150 T, 8.6 mm, α 1.74, 75.6 keV; 111.6 GHz: 4.400 T, 8.6 mm, α 1.28, 76.5 keV; 120.9 GHz:
  α 1.32–2.02 depending on the gun coil (74.2–76.3 keV). Gun-coil current of 26 A near 105 GHz gave reflected
  electrons. **Table II:** flow parameter χ (I_g1 = (1 − χ) X1, I_g2 = χ X2; equal currents at χ = 0.494): α rises
  with χ, e.g. 5.548 T: α 1.35 / 1.45 / 1.58 at χ 0.375 / 0.494 / 0.625. α is not very sensitive to the voltage for
  this gun.
- **W7-X tube as a multifrequency tube:** TE22,6 at 106 GHz needs a beam radius of about 10.5 mm (compression
  21.6) and gives reflected electrons even at 76 kV; at compression 19.8 (just under 11 mm) it works (4.8 kV
  depression at 40 A, α 1.43 at 76 kV) and would give 635 kW at 4.215 T, or 790 kW if such a radius were allowed
  by the launcher.
- **Cavity (Table III):** quadratic roundings of 4 mm (input) and 6 mm (output), lengths and angles similar to the
  W7-X pre-prototype with a slightly longer midsection (not given). 21 modes with radius, optimum beam radius,
  frequency and Q; e.g. TE22,8 at 17.96 mm: 140.076 GHz, Q 881; TE17,6: 105.046 GHz, Q 551; TE22,10 at 20.30 mm:
  140.008 GHz, Q 915; TE18,7: 104.037 GHz, Q 546.
- **Power (single mode, Figs. 3–7):** over 1 MW in TE22,8 and about 1 MW in TE18,6, TE19,6, TE19,7, TE20,7 in long
  pulses (after neutralisation) at 81 kV, 40 A; TE18,7 / TE22,10 about 0.9 MW at 104 GHz (4.12 T) and 1 MW at 140 GHz
  (5.54 T), close to 30 percent in short pulses. A 1 percent energy spread does almost nothing; 3 percent costs about
  30 kW of 800 kW.
- **Launcher (Table IV):** helical Vlasov-type cut; spread angle, Brillouin angle, optimal cut length and caustic
  radius for nine modes; TE19,6 needs the longest cut (64.95 mm), so the design cut is 65.0 mm.
- **Mode competition (SELFT):** at 140 GHz the counter-rotating TE19,9 could block TE22,8; 71 → 81 kV start-up at
  5.55–5.57 T: at 5.56 T about 0.94 MW before and 1.29 MW after neutralisation with no interference; at 5.55 T TE22,8
  stops at 80.5 keV and TE21,8 takes over at about 0.43 MW; with the lower-α coil setting 5.57 T is needed (about
  1.2 MW). TE19,6 at 111 GHz needs at least 4.45 T at 81 kV, else TE18,6 takes over at low power (Fig. 10).
  Experiments were to begin in spring 2002.

## MUGS checks

- **Table III against Bessel roots (cavity radii 17.96 and 20.30 mm):** all 21 optimum beam radii match the first
  co-rotating coupling maximum j'(m−1),1 R/χ within 0.02 mm. The listed frequencies lie 0.11–0.20 percent above
  cutoff, as expected for a low-Q cavity, **except the TE19,9 row**: it lists 109.054 GHz, the same as the TE17,8 row,
  but TE19,9 cuts off at 122.84 GHz in the 20.30 mm cavity. Its beam radius (7.82 mm) and Q (749, between TE19,7 at
  714 and TE20,9 at 782) fit TE19,9, so the frequency is a copying error; about 123.0 GHz would be expected.
- **Table IV (launcher):** every spread angle equals arccos(m/χ) to all five printed digits, and every caustic radius
  is 21.000 × m/χ mm: the launcher radius is 21.0 mm (not stated in the paper).
- **Depression (Table I, beam energies from the 81 kV accelerating voltage):** `beam.space_charge_depression` with the
  17.96 mm cavity wall gives about 30 percent more than the paper for every row (e.g. 6.91 against 5.3 kV at 8.1 mm,
  α 1.45). The paper's values are consistent with a wall radius of 14.9–15.2 mm in the same formula for all rows, so
  they were probably evaluated at the beam-tunnel or cavity-entrance radius (about 15 mm), not in the cavity. Not
  stated in the paper; inferred.
- **The gun:** this paper's gun is Lygin et al.'s diode gun for the TE22,6 tube; `kit-dband-140-te22-8` (from
  samartsev2015dband) calls it a triode MIG run in diode mode, designed for the same TE22,6 tube. Possibly the same
  gun described differently, or a later gun; left as a note.
- **The cavity can be inferred** (2027-01-02, MUGS-1). With the W7-X angles (2.5 degrees in, 3 degrees out), the paper's 4 and
  6 mm roundings and a 15 mm midsection (W7-X: 14.5 mm), MUGS gives all four modes checked:

  | Mode | Radius (mm) | Paper (GHz, Q) | MUGS (GHz, Q) |
  |---|---|---|---|
  | TE22,8 | 17.96 | 140.076, 881 | 140.079, 888 |
  | TE17,6 | 17.96 | 105.046, 551 | 105.046, 572 |
  | TE22,10 | 20.30 | 140.008, 915 | 140.010, 887 |
  | TE18,7 | 20.30 | 104.037, 546 | 104.040, 561 |

  The same shape gives the built tube's cavities [@samartsev2015dband, Table I]: 14.5 mm Q 826 (830 published); 17.5 mm
  140.044 GHz and Q 1246 (140.05 GHz and 1240). Half a degree on either taper moves the last Q by 3 to 5 percent, and samartsev2015dband
  says its angles were adjusted, so the shape is likely, not published. Taper lengths here: 22 and 16 mm, assumed.

## Status

Read in full: `mugs_status` fulltext.
