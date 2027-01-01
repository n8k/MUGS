# Notes on Avramides, Iatrou and Vomvoridis 2004: second-harmonic coaxial cavities for CW

**Citation key:** `avramides2004secondharmonic`

K. A. Avramides, C. T. Iatrou, J. L. Vomvoridis (NTUA), "Design considerations for
powerful continuous-wave second-cyclotron-harmonic coaxial-cavity gyrotrons",
*IEEE Trans. Plasma Sci.* 32(3), 917–928 (2004), doi:10.1109/TPS.2004.828781.
- **Licence:** IEEE, all rights reserved. These notes paraphrase and keep numbers only;
  no figures are copied.
- **Read in full:** 12 pages, 2027-01-01; pp. 2–10 also read as images (equations,
  Figs. 2–9, Tables I–II).
- The first author is the same person as the later "Avramidis" (KIT); the 2004 paper
  spells it Avramides.

## What the paper does

An early systematic study of the idea that Feuerstein et al. 2026
([@feuerstein2026tapered], NOTES_FEUERSTEIN_2026.md) and Chelis et al. 2024
(NOTES_CHELIS_2024.md) develop: use a longitudinally corrugated coaxial insert to
suppress the fundamental-harmonic competitors of a second-harmonic operating mode.

- **Model (Sect. II):** surface-impedance model of the corrugated insert (valid for
  N > 2m corrugations), the eigenvalue equation of Iatrou et al. 1996, an ohmic-Q
  formula for both walls (Eqs. 2–3, correcting a misprint in Iatrou 1996), and peak
  wall loadings (Eqs. 4–6). Depth is written as d/λ_co, with λ_co the hollow cutoff
  wavelength of the mode; slot fill l/s = 0.5 throughout.
- **Eigenvalue against radius ratio C (Fig. 2a, TE40,15, hollow χ 99.435):** a smooth
  insert gives a minimum near the caustic; it deepens up to d/λ_co about 0.15, vanishes
  (monotonic curves) for 0.2–0.3 and reappears for 0.4–0.5, with period 0.5 in d/λ_co.
  Where the curve rises steeply (d/λ_co about 0.15) the field sits in the grooves
  ("surface mode"), ohmic Q collapses and insert loading exceeds CW limits.
- **Rule for the operating mode (Sect. III-A):** it must sit on the flat part of its
  eigenvalue curve (caustic outside the insert, m > 2π R_i/λ), so it is barely touched
  by the insert. An outer-wall loading limit then sets a lower bound on its eigenvalue
  (Eq. 8).
- **Highly conductive insert (Sect. III-B):** down-taper the insert and choose
  d/λ_co = 0.4–0.6 for the operating mode, which is 0.2–0.3 for the fundamental
  competitors (half the frequency), so their eigenvalue curves are monotonic with
  negative slope and their diffractive Q drops. Only more whispering-gallery
  fundamentals survive, and those couple weakly to the beam. d/λ_co = 0.4 beats 0.5
  and 0.6 (flatter positive slopes for second-harmonic competitors, thicker insert
  allowed); a smooth insert fails (Fig. 3c).
- **Resistive insert (Sect. III-C):** σ_in = 10^4 S/m with d/λ_co = 0.3 suppresses
  competitors through ohmic Q instead; no unique taper strategy. A 10^6 S/m insert may
  suffice.
- **Machining (Sect. III-D):** period s < λ/2 for the impedance model; insert loading
  grows exponentially as C falls, so a 2 percent smaller C (tolerance, thermal
  expansion) raises it 2.1–2.5 times.
- **Efficiency (Sect. IV):** at the second harmonic F is about β⊥ times its
  fundamental value (Eq. 10), and for CW submillimetre tubes F cannot exceed about
  0.05, which caps η⊥ below 45 percent for μ < 25 (Fig. 5, Danly–Temkin optimum 72
  percent at F 0.22 out of reach). Remedies: long cavities (but Q_dif grows as μ²;
  μ about 22 gives Q about 10 000), high-order volume modes (large R_mp, Fig. 7),
  low voltage and high current.

## Designs (Sect. V, Tables I–II)

Two 340 GHz, 100 kW CW designs, TE40,15 at the second harmonic, B 6.257 T,
20 kV, 20 A, α 1.5. Outer wall 13.95 mm; sections L1/L2/L3 = 30/19/35 mm; input taper
3.0°, insert taper 1.0° (down), insert parabolic smoothing 4.00 mm; slot fill 0.5.

| | Cavity A | Cavity B |
|---|---|---|
| insert | 4.934 mm, σ 5.7e7 S/m | 4.384 mm, σ 1.0e4 S/m |
| output taper, outer smoothing | 1.5°, 4.40 mm | 2.0°, 4.00 mm |
| corrugations N, period, depth | 100, 0.310 mm, 0.353 mm (d/λ_co 0.4) | 90, 0.306 mm, 0.265 mm (0.3) |
| operating mode, beam radius | counter-rotating, 6.29 mm | co-rotating, 5.71 mm |
| χ (C0) | 99.431 (2.827) | 99.435 (3.182) |
| f, Q_dif, Q_ohm, Q_tot | 340.157 GHz, 9570, 96 540, 8710 | 340.176 GHz, 9470, 99 440, 8650 |
| cathode voltage, depression | 21.44 kV, 6.7 percent | 21.58 kV, 7.3 percent |
| cavity / output power | 114.2 / 103.9 kW | 119.1 / 108.7 kW |
| η⊥, η_el, η_tot | 41.2, 28.6, 24.3 percent | 43.0, 29.8, 25.2 percent |
| loading outer / insert | 0.9 / 0.1 kW/cm² | 0.9 / 0.1 kW/cm² |
| limiting current | 45.0 A | 42.2 A |

- **Start-up (Fig. 9, NTUA time-dependent multimode multiharmonic fixed-field code):**
  the fundamental TE23,7 starts first (A: 11.8 kV, peak 90.2 kW at 16.4 kV, lost at
  17.4 kV; B: 12.8 kV, 36.2 kW at 14.6 kV, lost at 15.4 kV), then TE40,15 takes over;
  stable to 20.6 kV, where the second-harmonic TE37,16 wins. TE43,14 in A is kept out by
  the hard-excitation region of TE23,7.
- **Spreads:** 20 percent rms in α (stated as 6.2 percent rms in β⊥) lowers η_el from
  28.6 to 26.7 percent (A) and 29.8 to 27.9 percent (B), and the stability edge from
  20.6 to about 20.4 kV. A guiding-centre spread of ±3 Larmor radii keeps 96.3 percent of
  peak coupling on average, above 86.5 percent at the edges.
- **Neutralisation:** depression is about 1.5 kV, so a neutralised beam would push the
  point past 21 kV and lose the mode; run at about 20 kV cathode voltage (about 70 kW)
  instead.

## MUGS check (2027-01-01)

- **Coax eigenvalues:** `coax.eigenvalue(40, 15, C0, d, 0.5, 13.95 mm)` gives 99.431 for
  A and 99.435 for B, the Table II values.
- **Cold cavities (`coax.CoaxCavity` with `cavity.tapered_cavity` outer wall,
  `coax.insert_profile` with 1° taper and 4 mm rounding):**

  | | Paper | MUGS, smoothing within L1/L2/L3 | MUGS, sharp corners | MUGS, smoothing outside a 19 mm flat |
  |---|---|---|---|---|
  | A: f, Q_dif | 340.157 GHz, 9570 | 340.157 GHz, 9532 | 340.149 GHz, 15 580 | 340.133 GHz, 18 421 |
  | B: f, Q_dif | 340.176 GHz, 9470 | 340.174 GHz, 9464 | – | – |

  With MUGS's default rounding (centred on the corners, so the flat is 19 − 4.4 mm)
  frequency matches to 2 MHz and Q to 0.4 percent. Both the outer-wall and insert
  smoothing therefore sit within the quoted section lengths in NTUA's convention. This
  is the cleanest coaxial Q match MUGS has so far.
- **The same convention does not fix Feuerstein 2026:** its hollow TE17,10 (MUGS
  labels, 85.7 GHz) comes out Q 683 centred, 797 sharp, 1131 outside, against the
  paper's 957 (taper lengths there were my guess, 19/20/29 mm). The Feuerstein gap is
  not only the rounding convention.
- **Second-harmonic efficiency (`interaction.efficiency`, n = 2, Gaussian profile,
  optimised over Δ):** 0.43 at μ 20, F 0.05 and 0.47 at μ 25, F 0.05 (paper: below
  about 45 percent for F < 0.05, μ < 25); peak found 0.69 at μ 18, F 0.19 (Fig. 5 shows
  0.70 near there; Danly–Temkin 0.72). The map was sampled coarsely (Δ step 0.02) and
  is not monotonic at μ 22–25, so read these as a rough agreement, not a benchmark.
- **Beam radii:** the first maxima of J_38 and J_42 at χ 99.435 give 5.715 mm and
  6.289 mm (paper 5.71 and 6.29). The guiding-centre spread figure (±3 r_L with
  r_L 0.064 mm) comes out 96.0–96.2 percent average and 86.6–90.3 percent at the edges,
  as stated.
- **Not run:** the Table II operating point, because the chain couples at n = 1 only.
  Ohmic Q and the resistive insert are not modelled in `coax`.

## For MUGS

- Closes the rounding-convention question for NTUA/KIT coaxial cavities: MUGS's
  centred rounding is the right reading of "parabolic smoothing" here.
- Table II is a complete second-harmonic coaxial operating point (geometry, beam,
  Q, powers, efficiencies, depression) for when the chain couples at n = 2.
- Spread convention: δβ⊥/β⊥ = (δα/α)/(1 + α²) at fixed energy (0.20/3.25 = 6.2
  percent). Avramidis et al. 2023 quote 5 percent in α as about 3 percent in v⊥ and
  10 percent as 6–7 percent at α 1.3, which this formula does not give (1.9 and 3.7
  percent); worth settling in the spread-convention audit.
- Start currents in Fig. 8 come from the nonlinear code in the low-power limit and
  could check `linear.start_current` at n = 2 once linear theory handles harmonics
  in coaxial cavities.
