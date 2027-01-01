# Notes on FZKA 6178 (Thumm et al. 1998): ITER coaxial gyrotron development, final report

**Citation key:** `thumm1998fzka6178`

M. Thumm, B. Piosczyk, O. Braz, G. Dammertz, M. Kuntze, G. Michel, "ITER ECRF coaxial gyrotron and
window development, Part 1: Coaxial gyrotron development, final report", Wissenschaftliche Berichte
FZKA 6178, Forschungszentrum Karlsruhe, October 1998 (ITER task G 52 TT 10 FE). 51 pp.
- **Licence:** FZK, all rights reserved; the appendices are IEEE reprints. Paraphrased, numbers only.
- **Read 2027-01-01:** report text (pp. 1–4) and Appendices A1 and A4 from the text layer; A2, A3 and
  A5 only skimmed. Figures not read as images.

## What is in it

The report is four pages of summary plus reprints:

| App. | Content | Status in MUGS |
|---|---|---|
| A1 | Piosczyk et al., "A 1.5-MW, 140-GHz, TE28,16-coaxial cavity gyrotron", *IEEE TPS* 25(3), 460–469 (1997) | not in the bibliography; read here (`fzk-coax-140`) |
| A2 | Iatrou et al., 165 GHz TE31,17 coaxial gyrotron with axial output, *IEEE TPS* 25(3), 470ff (1997) | already `iatrou1997coax165` (PR #194, preset `fzk-coax-165`) |
| A3 | three IRMMW 1996 digests: built-in mode converters for coaxial gyrotrons; low-power mode-purity measurements; tests of oversized components | skimmed |
| A4 | Piosczyk et al., "Coaxial cavity gyrotron with dual RF beam output", *IEEE TPS* 26(3), 393ff (1998) | not in the bibliography; read here |
| A5 | IRMMW 1997 digest: quasi-optical converter for the 165 GHz TE31,17 tube (Vlasov launcher, phase-correcting mirror) | skimmed |

A1 and A4 could get their own keys later if cited on their own; for now they are cited through this
report (page numbers are the report's).

## Report summary (pp. 1–3)

- Axial-output phase: both cavities (140 GHz TE28,16 and 165 GHz TE31,17) reached about 1.17 MW at
  almost 28 percent, transverse efficiency above 60 percent; multimode simulations with the measured
  parameters agree. Step tuning: 20 modes, 115.6–164.2 GHz, with the 140 GHz cavity; with the 165 GHz
  cavity 1.02 MW at 167.14 GHz (TE32,17), 0.63 MW at 169.46 GHz (TE33,17), 0.35 MW at 171.80 GHz (TE34,17).
  Stability shrinks where the window reflects strongly.
- With IAP: 1.5 MW at 33 percent in a similar 140 GHz axial tube; 1.1 MW at 30 percent with dual-beam
  output (90 kV, 40 A, 50 µs).
- Dual-beam output (A4): 950 kW at 20 percent, 29 percent with a single-stage depressed collector;
  about 30 percent power deficit against the calculations, blamed mainly on incomplete TE28,16 to
  TE76,2 conversion and energy spread from trapped electrons, with captured stray radiation making
  operation less stable.
- Next: the 165 GHz tube with a single Gaussian beam through one 100 mm fused-silica window (non-linear
  uptaper, smooth Vlasov launcher, two mirrors, the second phase-correcting), a new emitter, and a
  90 kV, 50 A coaxial gun with a smaller radius, a cooled insert and a dispenser cathode.

## Appendix A1: the 140 GHz TE28,16 axial tube (`fzk-coax-140`)

- **Design (Table I):** 140 GHz, 1.5 MW, 90 kV, 50 A, α 1.35, cavity radius 29.81 mm, beam radius 10.0 mm,
  depression 1.6 kV, limiting current about 400 A, peak loading 0.63 kW/cm² (ideal copper; realistic
  about twice). Self-consistent design: 1.5 MW at 139.97 GHz, 42 A, 40 percent; insert 0.07 kW/cm².
- **Gun:** diode inverse MIG (IMIG), LaB6 emitter of mean radius 56 mm, 2.8 A/cm² at 50 A; α from 1.15
  to about 1.4 with the gun-coil ratio; retarding-field spread about 9 percent rms.
- **Cavity:** 20 mm long, insert tapered −1°, C = R_cav/R_rod from 3.66 to 3.82 inside the cavity;
  72 slots 0.5 mm deep and 0.4 mm wide (surface impedance above 2); TE28,16 eigenvalue 87.35. Only the
  azimuthal neighbours TE27,16 (137.86 GHz) and TE29,16 (142.02 GHz) remain; a rippled outer wall
  (ρ = 0.066 mm, Δm = 44, as long as the cavity) converts them to TE17,19 and TE15,20, with under
  2 percent conversion of the working mode and under 4 percent more wall loss. The catalogue takes the
  insert from Kern's simulation model (0.5 mm, l/s 0.6; built rod in Kern Fig. 7.3: 0.4 × 0.48 mm).
- **Window:** fused silica 100 mm, 4.61 mm, said to be 9 half-wavelengths for the TE28,16 mode at
  140 GHz, with about 15 percent reflection at the two neighbours.
- **Measured:** 0.15 ms pulses (single pulses to 0.5 ms), 4 percent voltage overshoot. **1.17 MW, 27.2
  percent at 86 kV, 50 A, 5.63 T, 139.96 GHz**, calculated α only about 1.0 with 6 percent spread, η⊥ about
  57 percent; internal losses about 5.5 percent. Fig. 8 (5.62 T, 50–52 A): TE29,16 below, TE27,16 above the
  working range; the measured power peaks near 84 kV where the calculation rises to 87 kV. Beam unstable
  above α about 1.2. Inner-rod alignment to 0.1 mm with dipole coils; beam-to-cavity misalignment up to
  about 0.5 mm. Emission: Schottky law, I ≈ 37 A · exp[0.0566(√U − √26.5)] with U in kV.
- **Step tuning (Figs. 9–10):** constant compression, beam radius 10.0 mm; about 1 MW and above
  25 percent near the window's transmission peaks (122, 140, 158 GHz); 0.9 MW in TE25,14 at 123.0 GHz,
  1.16 MW in TE32,18 at 158.9 GHz.

## Appendix A4: dual RF beam output

- Same gun, magnet and cavity; Table I as A1 with α 1.4 (1.1). Uptaper linear part 1.5°, 15 mm;
  rippled-wall converter TE−28,16 → TE+76,2 (eigenvalues 87.36 and 87.38; 104 slots, spherical grooves of
  radius 1.043 mm, 0.113 mm deep, ρ = 0.058 mm; 78 mm, later 88 mm long); non-linear uptaper to a
  68.3 mm launcher with a double cut, dimples Δm₁ = 2, Δm₂ = 6; two windows of fused silica 100 mm,
  6.04 mm (11 half-wavelengths). Diffraction losses about 6 percent; ohmic and window losses estimated
  at 13 percent of the output. Collector 300 mm, single-stage depressed.
- Three configurations (original converter; longer converter and absorbing beam tunnel; plus absorbing
  plates in the mirror box). The captured stray power scales with output power; the plates cut it by
  about four.

## MUGS checks (2027-01-01)

- Azimuthal spreading angle 2 arccos(m/χ): 142.6° for TE28,16 and 59.1° for TE76,2, as printed.
  Caustic radii at the 34.15 mm launcher: 10.95 and 29.70 mm (printed 10.9 and 29.6). In the cavity the
  TE28,16 caustic is 9.56 mm, inside the 10.0 mm beam.
- `window.slab` at normal incidence (εr 3.8): the 6.04 mm dual-beam windows are exactly matched at
  139.96 GHz and reflect 10–12 percent at the neighbours. The axial 4.61 mm disc reflects 31 percent at
  normal incidence, so its matching is for the mode's oblique incidence, which `window` cannot model
  (TODO "Oblique incidence in `window`", PR #195). A simple single-angle estimate (wave at the mode's
  Brillouin angle in a 100 mm guide) did not reproduce 9 half-wavelengths either: not resolved.

## For MUGS

- `fzk-coax-140` gains notes on α, spread and the dual-beam phase.
- A1's Fig. 8 (power against voltage, measured and simulated) is a second validation curve for the
  coaxial chain beside Kern's; not digitised (the scan's figure is poor in the text layer; read it as an
  image if wanted).
