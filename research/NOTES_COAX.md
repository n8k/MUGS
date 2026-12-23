# Coaxial cavity solver (M7 R19): build notes and checks

**Citation keys:** `rzesnicki2007fzka7299`, `franck2017coaxdemo`

Claude, 2026-12-23. Code: `src/mugs/coax.py`; tests: `tests/test_coax.py`,
`tests/test_coax_reference.py`; tables: `data/reference/`.

## Model

- **Cross section.** TE_{m,p} between insert R_I and outer wall R_O,
  H_z ∝ A J_m + B Y_m. Smooth outer wall. Insert smooth or with longitudinal
  grooves in the surface impedance model (SIM, Franck Annex B.3–B.4):
  Z′_m + C_φ tan(k⊥D) Z_m = 0 at R_I, C_φ = groove fraction of the
  circumference, D = depth, k⊥ = χ/R_O. Solved in Franck's pole-free form
  (Eq. B.21), scanned in χ (step 0.02) and refined by Brent.
- **Surface waves.** A corrugated insert also carries fields bound to it
  inside the caustic. They satisfy the insert-only condition
  cos(κ) Y′_m(x_I) + C_φ sin(κ) Y_m(x_I) = 0, κ = χD/R_O, and add one root
  each. The coupled root nearest each one is removed before counting p.
  Without this, every Franck mode came out one p too low (TE_{m,p−1}).
- **Cold cavity.** The MUGS-1 solver only uses k⊥(z) = χ/R(z). The coaxial
  cavity is solved as a hollow one of equivalent radius
  R_eq(z) = R_O(z) χ′_{m,p} / χ(z), with χ(z) tracked along z from the
  midsection. `cavity.py` is unchanged.

## Checks

| Check | Result |
|---|---|
| Thin insert → hollow j′_mp | 1e-6 |
| Rześnicki A.1 eigenvalues, all 46, smooth insert, R_I 7.86 mm | worst 2.0e-4 (criterion 0.1 %) |
| same with R_I 7.8547 mm (fitted) | worst 7e-6 |
| Franck Table 3.1, SIM column, all 10, exact geometry (R_O 31.78, R_I 8.589292, D 0.3009566 mm, C_φ 0.5) | worst 6e-7 |
| Rześnicki cavity, f of all 46 modes | worst 5.6e-3, 38 within 1.5e-3, 32 within 1e-3 |
| Rześnicki cavity, Q of all 46 modes | 32 within 5 %, 41 within 10 % |
| TE34,19 and its competitors TE33,19, TE35,19, TE31,20, TE32,20 | f within 2.3e-4, Q within 1.5 % |

- **App. A.1 mixes two models.** Its χ column is the smooth-insert
  eigenvalue: a corrugated insert misses by up to 2 %, the smooth one fits
  every row. Its f and Q columns are the corrugated, tapered cavity: a smooth
  insert puts low-m frequencies 2 % low, a straight insert puts their Q 4–6
  times too high. The CSV header says so.
- **Insert geometry** (Fig. 3.13, schematic): 1° narrowing towards the
  collector over the whole cavity, 7.86 mm marked near the middle of the
  cylinder. MUGS takes 7.86 mm at z = 30 mm. Moving that point ±1 mm
  changes the Q statistics little (rms 13.6 / 13.4 / 13.3 % at 29 / 30 / 31
  mm). Placing 7.86 mm at the cavity start instead gives Q errors of +46 to
  +576 % for TE22–29; a straight insert tapered only from z = 22 or 30 mm is
  also clearly worse.
- **Corrugation depth.** 0.44 mm puts the groove's quarter-wave pole at
  χ ≈ 105.5, in the middle of this mode range. Scaling D by 1.0015 or 1.003
  (k = ω/c instead of k⊥) leaves every Q unchanged to 1 %: with a large tan,
  the insert acts almost as a fixed boundary.

## Q outliers (beyond 10 %)

| Mode | caustic [mm] | MUGS Q | A.1 Q |
|---|---|---|---|
| TE19,25 | 5.14 | 257 | 216 (+19 %) |
| TE24,23 | 6.71 | 356 | 317 (+12 %) |
| TE25,22 | 7.17 | 178 | 405 (−56 %) |
| TE25,23 | 6.93 | 386 | 239 (+61 %) |
| TE26,23 | 7.14 | 421 | 360 (+17 %) |

The TE25 pair has its caustic on the insert, next to the surface wave; the
modes are strongly mixed, and MUGS's two Q values look like A.1's with the
partners swapped. The others are modes with the caustic just inside the
insert. Not resolved: possible causes are the insert's exact profile (the
drawing is schematic), how KIT's code labels mixed modes, and the SIM
corrections inside the grooves (Franck Eq. B.19), which MUGS leaves out.

## Status against R19 (1)

- Eigenvalues to 0.1 %: **met** for all 46 (2e-4).
- Franck Table 3.1 (SIM) to 0.1 %: **met** (6e-7).
- Diffractive Q to 5 %: **met for the operating mode and its four design
  competitors**, 32 of 46 overall; 5 modes beyond 10 %, listed above.
  Needs Nate's decision.
