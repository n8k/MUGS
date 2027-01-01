# Notes on Peponis et al. 2023: mode-converting outer corrugation for second-harmonic coaxial cavities

**Citation key:** `peponis2023modeconverting`

D. V. Peponis, K. A. Avramidis, I. G. Chelis, Z. C. Ioannidis, S. Illy, J. Jelonnek,
G. P. Latsas, I. G. Tigelis (University of Athens, KIT IHM), "Design of MW-class coaxial
gyrotron cavities with mode-converting corrugation operating at the second cyclotron
harmonic", *IEEE Trans. Electron Devices* 70(12), 6587–6593 (2023),
doi:10.1109/TED.2023.3326431.
- **Licence:** CC BY 4.0. Short quotations with attribution are allowed; these notes
  paraphrase.
- **Read in full:** 7 pages, 2027-01-01; pp. 4–6 read as images (Tables I–VI, Figs. 3–10).

## What the paper does

Adds a second tool to the corrugated-insert method of Avramides et al. 2004
([@avramides2004secondharmonic]): azimuthal corrugations on the outer wall (M of them,
depth D), chosen so that the worst fundamental competitor couples, by the spatial-harmonic
rule m_c = m ± qM, to a low-order, low-Q mode where their eigenvalue curves cross in the
midsection. The operating mode must stay uncoupled there. The outer corrugation is confined
to the midsection with a sigmoidal depth profile to avoid conversion at its ends.

Design steps (Sect. II): initial coaxial design with insert depth about 0.4λ0,
down-tapered insert and N ≫ 2m insert corrugations; start-up runs with second-harmonic
modes only, then with both harmonics to find the fundamental that blocks the operating
mode; choose M so that mode couples to a low-order mode in the midsection's C range; check
with the 3CI code and run EURIDICE (upgraded for azimuthally coupled modes).

## Example: TE37,18 at 170 GHz, second harmonic

- **Geometry (Table I):** outer radius 29.69 mm, downtaper 10° over 19 mm, midsection
  22 mm, uptaper 2.5° over 27 mm with 2 mm smoothing; insert 8.58 mm at the start of the
  midsection, tapered at −1°; insert depth 0.71 mm, N = 75. The text gives the outer
  radius as 29.86 mm; Table I's 29.69 mm is the one that puts χ 105.77 at 170 GHz, so the
  text value looks like a typo.
- **Beam (Table III):** 90 keV, 75 A, α 1.3, rms spreads 5 percent in α and 0.1 percent in
  energy; beam radius 10.55 mm (maximum coupling of TE37,18); B chosen for minimum start
  current of TE37,18 (value not given for this point).
- **Modes (Table II):** fundamentals TE12,12, TE16,10, TE17,10, TE18,09, TE18,10, TE19,10;
  second harmonic TE−32,19, TE−33,20, TE−33,21, TE36,18, TE37,18 (within 95–105 percent of
  χ and coupling above 70 percent of the operating mode's).
- **Without outer corrugation:** TE37,18 alone reaches about 1.45 MW near 90 keV (Fig. 3),
  but in the multimode run it is never excited; TE18,10, TE17,10 and TE16,10 follow each
  other (Fig. 4), TE17,10 being the one that blocks it.
- **With M = 25, D = 0.1 mm (cavity UpA):** TE17,10 couples to TE8,p for C = 3.46–3.61 and
  splits into two branches; TE37,18 gets a small eigenvalue dip in the midsection (Figs.
  5–8).
- **Diffractive Q (Tables IV–V):**

  | Mode | Initial | UpA (D 0.1, l_s 2) | UpB (D 0.05, l_s 2) | UpC (D 0.1, l_s 4.5) |
  |---|---|---|---|---|
  | TE37,18 | 2845 | 4119 | 3370 | 2503 |
  | TE17,10 | 452 | 268 / 234 (branches a / b) | – | – |

- **Results (Table VI; σ = 1.73e7 S/m, loading limits 2.2 and 0.39 kW/cm²):**

  | Cavity | E_b (keV) | I_b (A) | P_out (MW) | η (percent) | ρ_out / ρ_in (kW/cm²) |
  |---|---|---|---|---|---|
  | UpA | 90 | 70 | 1.30 | 22.0 | 2.21 / 0.35 |
  | UpB | 90 | 85 | 1.55 | 22.5 | 2.13 / 0.06 |
  | UpB | 110 | 65 | 1.50 | 21.0 | 2.20 / 0.06 |
  | UpB | 110 | 74.5 | 1.90 | 23.5 | 2.82 / 0.06 |
  | UpC | 90 | 85 | 0.97 | 15.0 | 0.97 / 0.09 |
  | UpC | 130 | 80 | 1.95 | 20.0 | 2.19 / 0.20 |

  UpA at 80 A gives 1.7 MW at 24 percent but exceeds the loading limits; TE37,18 is stable
  to 80 A (UpA) or 85 A (UpB, UpC). High-voltage points use B 3.58 T (UpB, 110 keV) and
  3.675 T (UpC, 130 keV). TE16,10 and TE18,10 are still excited outside the TE37,18 window.
- Compared with Chelis et al. 2024 (thicker insert, no outer corrugation), the insert
  loading here is low.

## MUGS check (2027-01-01)

- **Radius and beam:** hollow χ'37,18 = 105.767 gives 29.686 mm at 170 GHz (Table I's
  29.69). The first maximum of J_35 (co-rotating, n = 2) is at 10.57 mm (paper 10.55).
- **Coax eigenvalues (`coax.eigenvalue`, depth 0.71 mm, fill 0.5):** TE37,18 105.767 at
  C 3.46 and 3.61 (flat, as in Fig. 6); TE17,10 53.29 to 53.17 over the midsection, as in
  Fig. 5 (about 53.3 to 53.1). Here MUGS and the paper label TE17,10 the same. Slot fill
  is not given; 0.5 assumed.
- **Cold Q of the initial cavity (`coax.CoaxCavity`, insert 8.58 mm at z 19 mm, tapered
  1°; no downtaper smoothing, since Table I gives only the uptaper's):**

  | | Paper | MUGS, 2 mm centred | MUGS, sharp | MUGS, 2 mm outside a 22 mm flat |
  |---|---|---|---|---|
  | TE37,18 | 2845 | 170.062 GHz, 3394 | 3499 | 3852 |
  | TE17,10 | 452 | 85.675 GHz, 490 | 496 | 508 |

  MUGS is 19 percent high on the operating mode and 8 percent high on the competitor,
  whichever way the smoothing is placed. Unlike Avramides 2004, this is not a rounding
  question: the smoothing moves Q by at most 14 percent here and never down to 2845.
  Unknowns that could account for it: the downtaper corner (10°, no smoothing given), the
  insert's shape outside the midsection, the slot fill, and the field profile
  used for Q in EURIDICE. Not settled.
- **Not possible in MUGS:** outer-wall azimuthal corrugation (coupled modes, UpA–UpC),
  and the interaction at n = 2.

## For MUGS

- Outer-wall mode-converting corrugation is a new cavity feature MUGS has no model for
  (needs coupled-mode eigenvalues, as in 3CI). Recorded as a TODO sub-item, low priority.
- The initial cavity's Q values (2845, 452) are a second coaxial Q check beside Avramides
  2004 and Feuerstein 2026; MUGS is high here and low for Feuerstein's hollow case with
  the same rounding, so the coaxial Q question stays open.
- Table VI's UpB points are second-harmonic operating points once the chain couples at
  n = 2, but they need the outer corrugation; Avramides 2004 Table II remains the first
  benchmark.
