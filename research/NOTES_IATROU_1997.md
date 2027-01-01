# Notes on Iatrou et al. 1997: the FZK 165 GHz TE31,17 coaxial gyrotron (axial output)

**Citation key:** `iatrou1997coax165`

C. T. Iatrou, O. Braz, G. Dammertz, S. Kern, M. Kuntze, B. Piosczyk, M. Thumm (FZK), "Design and
experimental operation of a 165-GHz, 1.5-MW, coaxial-cavity gyrotron with axial RF output",
*IEEE Trans. Plasma Sci.* 25(3), 470–479 (1997), doi:10.1109/27.597262.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only; measured curves read by eye
  into `data/reference/iatrou1997_165ghz.csv`, no figure copied.
- **Read in full:** 10 pages, 2027-01-01; pp. 2–3 and 6–8 read as images (Figs. 1–4, 11–15).
- **The cavity source** that Iatrou 1996, Dumbrajs and Zaginaylov 2004 and Piosczyk 2004 point to
  (research/NOTES_IATROU_1996.md, NOTES_DUMBRAJS_2004.md, NOTES_PIOSCZYK_2004.md). This is the first,
  axial-output version of the tube; the later lateral-output version (q.o. launcher, depressed
  collector, up to 2.2 MW) is the one in Piosczyk 2004 and the catalogue's `kit-coax-165`.
- **Stated purpose:** an ITER-relevant 1.5 MW coaxial tube; first step with axial output, then
  lateral output with a dual-beam q.o. converter and a depressed collector toward CW.

## Design (Sect. II, Fig. 1, Table II)

- **Constraints:** FZK magnet about 6.5–6.6 T and the inverse MIG of the 140 GHz TE28,16 coaxial tube
  (50 A, 90 kV, α 1.4 at 5.54 T), so the voltage drops to about 75 kV and α to about 1.0; beam radius
  at least 9 mm because of the 16 mm non-removable inner conductor. TE31,17 (χ 94.62) chosen as
  degenerate with the whispering-gallery TE83,2 (χ 94.69) for the later dual-beam output.
- **Cavity (Fig. 1):** outer radius 27.38 mm (15λ0); input taper 22 mm at 3.0°; midsection 22 mm;
  4 mm parabolic smoothing (labelled in Fig. 1 at the input corner only); linear output taper 30 mm
  at 1.5°, then a non-linear taper to 100 mm diameter over 330 mm from the cavity centre (mode
  purity 99.8 percent). Down-taper mode purity 99.3 percent.
- **Insert:** 7.32 mm radius at the middle of the midsection, down-tapered 1° over the whole cavity;
  72 rectangular slots 0.35 mm wide and 0.38 mm deep (about 0.21λ0, to avoid second-harmonic
  competitors, as in Iatrou 1996). Normalised impedance w 2.1 at the middle (2.03–2.14 over the
  midsection, 1.93–2.31 overall, Fig. 2). The negative eigenvalue slope lowers TE31,17's Q by 8
  percent against an equal regular cylinder.
- **Cold cavity:** TE31,17 164.976 GHz, Q_dif 3010; Gaussian length 24.5 mm (μ about 16);
  neighbours TE30,17 and TE32,17 2.268 and 2.283 GHz away with Q 2685 and 3254. Ideal peak loading
  at 1.5 MW: 1.15 kW/cm² outer, 0.17 kW/cm² insert. Beam radius for maximum coupling 9.41 mm.
- **Design point (Table II, self-consistent):** 6.48 T, 74 kV cathode, 72.1 kV beam, 50 A, α 1.07,
  164.98 GHz, 1.46 MW RF without losses, η_el 40.6 percent, 1.36 MW out (7 percent ohmic and output
  losses assumed), 36.7 percent, cavity losses 29 kW, loading 0.95 / 0.14 kW/cm², Q_dif 2956,
  Gaussian length 24.2 mm (μ 15.7).
- **Other design results:** best power against field 1.57 MW at 6.59 T (Fig. 4, stationary code,
  cold beam); 1.08–1.56 MW for 40–60 A at 6.48 T, 74 kV (Fig. 5); hard-excitation maximum 1.47 MW at
  6.47 T (Fig. 6); start-up at 6.48 T with 6 percent rms β⊥ spread (Fig. 8): TE33,17 from 34 kV
  (0.39 MW at 50.7 kV), TE32,17 (0.83 MW at 62.3 kV), then TE31,17 1.34 MW at 74 kV, lost to TE30,17
  above 75.5 kV.

## Experiment (Sect. IV, Table III)

Pulses 0.15 ms at 1 Hz (single pulses to 0.5 ms), BN window, insert aligned to about 0.1 mm; high
cathode-voltage ripple had to be removed first (regulator tube taken out).

- **Gun coil ES1 (high α), 6.55 T, 9.62 mm (Figs. 11–14):** maximum power rising from 0.42 MW at
  22 A to 0.92 MW at 46 A (cathode voltage 75–77 kV); above α about 1 the beam became unstable
  (reflected and trapped electrons from high spread, LaB6 cathode at about 1400 °C). EGUN: α 1.0
  and 7 percent rms β⊥ spread at 77 kV, 40 A. Kern's single-mode code at ±1 kV brackets the points;
  the multimode code's maximum stable power is 15 percent above the measurement below 33 A and
  25–30 percent above at 40–50 A. Mode sequence with voltage: TE33,17 (169.52 GHz, 0.39 MW), TE32,17
  (167.27 GHz, 0.57 MW), TE31,17 (164.98 GHz, 71–76.5 kV, 0.90 MW at 41.7 A, 28.1 percent); the
  simulation keeps TE31,17 to 80.5 kV (1.14 MW).
- **Gun coil ES2 (low α), 6.63 T, 9.63 mm (Fig. 15):** α 0.84 and 3.5 percent spread at 84 kV, 50 A
  (text, p. 477; the caption says 77 kV, 40 A, which does not fit the text's 0.86 at 86 kV);
  stable and easy. **TE31,17: 1.17 MW, 26.7 percent at 86 kV, 51 A**; with 7 percent losses and
  1.7 kV depression, η_el 29.2 percent and η⊥ 68.6 percent at α 0.86; 2.5 kV inside the hard-excitation
  region (from 83.5 kV). Simulation to 86.7 kV, 1.19 MW. The supply stopped at 86 kV.
- **Tuning (Table III):** TE31,17 164.98 GHz 1.17 MW (6.63 T, 9.63 mm, 86 kV, 51 A, 26.7 percent);
  TE32,17 167.14 GHz 1.02 MW (6.62 T, 9.70 mm, 76 kV, 50 A, 26.8 percent); TE33,17 169.46 GHz 0.63 MW
  (70 kV, 50 A, 18.0 percent); TE34,17 171.80 GHz 0.35 MW (6.62 T, 9.82 mm, 57 kV, 46 A, 13.3 percent).
- Far field of the TE31,17 output: 62 maxima and minima counted.

## MUGS check (2027-01-01)

**Cold cavity** (`coax.CoaxCavity`; slot fill 0.35 mm / (2π · 7.32 mm / 72) = 0.548; insert tapered
1° from z = 0 with 7.32 mm at the midsection centre):

| | TE30,17 | TE31,17 | TE32,17 |
|---|---|---|---|
| Paper | 162.708, Q 2685 (from the 2.268 GHz spacing) | 164.976, Q 3010 | 167.259, Q 3254 |
| MUGS, 4 mm smoothing at the input corner only | 162.707, 2746 | 164.977, 3046 | 167.247, 3267 |
| MUGS, 4 mm at both corners (centred) | 162.706, 2548 | 164.976, 2811 | 167.246, 3002 |
| MUGS, sharp corners | 162.704, 2865 | 164.974, 3177 | 167.244, 3407 |
| MUGS, 4 mm outside a 22 mm flat | 162.687, 3496 | 164.957, 3947 | 167.228, 4273 |

- **Frequency matches to 1 MHz** and, with the smoothing at the input corner as Fig. 1 labels it,
  **Q within 2.3 percent for all three modes** (1.2 percent for TE31,17). The spacings are 2.270 and
  2.270 GHz against 2.268 and 2.283. Whether the output corner is also rounded is not stated in the
  text; rounding both corners gives Q 7 percent low.
- The eigenvalue along z follows Fig. 2: 94.77 at the gun end, 94.63 at 20 mm, 94.62 over the
  midsection, 94.616 at the output (paper about 94.79 falling to 94.62).
- So the coaxial solver, the insert taper and the corrugation model reproduce a published FZK
  coaxial cavity completely. This is the cleanest coaxial match so far, beside Avramides 2004; the
  Peponis 2023 and Feuerstein 2026 gaps are most likely missing geometry in those papers.

**Self-consistent chain** (`run_chain`, the `fzk-coax-170` preset with this cavity, insert and beam,
smoothing at the input corner, v⊥ spread as "perp"):

| Point | Paper | MUGS |
|---|---|---|
| Table II design: 6.48 T, 74 kV, 1.9 kV depression, 50 A, α 1.07, 9.41 mm, no spread | 1.46 MW RF, η_el 40.6 percent, 164.98 GHz | 1.484 MW, 41.2 percent, 164.974 GHz |
| same with 6 percent rms spread | – | 1.439 MW, 39.9 percent |
| Experiment, Table III: 6.63 T, 86 kV, 1.7 kV depression, 51 A, α 0.86, 9.63 mm, 3.5 percent | 1.17 MW out, i.e. 1.258 MW RF at 7 percent loss; η_el 29.2 percent | 1.237 MW RF, 28.8 percent, 164.978 GHz |

- **Design point within 2 percent; the measured point within 2 percent** (with the paper's own
  7 percent loss, depression and α). MUGS's best field for the experimental point is 6.628 T, the
  6.63 T used: **no field offset here**, unlike the KIT cases in NOTES_RUESS_2018.md and
  NOTES_GANTENBEIN_2019.md (this tube's field and voltage come from a different magnet, supply and
  era; the point sits in the hard-excitation region, which MUGS reaches by continuation).
- Cold Q in the chain is 3061 (the chain's own grid), against 3046 above.

## For MUGS

- **Added as the `fzk-coax-165` preset (2027-01-01, Nate's decision)**, separate from `kit-coax-165`
  (the later lateral-output version; Dumbrajs 2004's Q 1866 with a 7.51 mm insert is also a later
  cavity). The preset is the highest measured point (6.63 T, 86 kV, 51 A, α 0.86, 9.63 mm, 1.7 kV,
  3.5 percent spread); the design point is a validation re-run. Validation (chain 0.9.7): cold f and
  Q green, measured 1.207 against 1.17 MW out (+3.2 percent, green), design 1.454 against 1.46 MW at
  the cavity exit (−0.4 percent, green).
- The 4 mm smoothing at the input corner only is an inference from Fig. 1 and the Q match; state it
  in the preset's notes.
- For the hysteresis item (Piosczyk 2004, lateral-output tube) this cavity is probably close but not
  certainly the same; the later tube's cavity is not published in what we have.
- Insert loading (Table II, 0.14 kW/cm²; 0.17 kW/cm² for Q 3010 at 1.5 MW) is a test for groove
  losses in `coax.ohmic_q` (TODO in the Dumbrajs PR), with the real geometry now in hand.
