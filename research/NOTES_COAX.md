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

## Franck Eq. B.19 (corrugation term), added 2026-12-23

- ϖ enters only the transverse energy U⊥² (Eq. B.29), so the normalisation,
  coupling factors and ohmic Q. It is not in the eigenvalue equation (B.21)
  and the diffractive Q comes from the axial equation, so adding it changes
  no frequency or diffractive Q: the 46-mode results above stand as they are.
- `coax.normalisation` (B.29) with `coax.corrugation_term` (B.19, or the
  simplified ϖ′). Splitting B.19: ϖ = ϖ′ − a (k⊥D (1 + tan²) − tan),
  a = M_I k⊥ D_φ / 2π, and the second term is exactly the electric energy
  stored in rectangular grooves. Test: B.29 with B.19 equals the integral of
  Eq. B.27 over the annulus plus the grooves to 1e-6, smooth and corrugated,
  both geometries.
- Size: the groove fields add 0.01 % to U⊥² for TE34,19 and 1.5–2 % for the
  small-caustic modes (TE22,22, TE25,22/23).
- **A.1's coupling columns are not geometric coupling factors.** Rześnicki
  defines them as inversely proportional to the start current, so they hold Q,
  axial profile and detuning at his field. The geometric coupling
  Z²_{m∓1}(k⊥R_b)/U⊥ gives TE34,19 (+) 0.584 against the table's 0.388, with
  any of ϖ = 0, ϖ′ or B.19. They become a check once MUGS has coaxial start
  currents.

## Q in the approved band

Band (R19 criterion): caustic within 2 mm of the insert,
|r_c − R_I| ≤ 2 mm, r_c = R_O m / χ: 33 of the 46 modes.

| Set | modes | Q within 5 % |
|---|---|---|
| In band | 33 | 24 |
| Outside the band (caustic deeper inside the insert) | 13 | 8 |
| Operating mode and design competitors | 5 | 5 |

### Insert-geometry sensitivity, one common geometry

Each variant moves one parameter for the whole cavity and runs all 33 band
modes: insert taper 0.9 / 1.1° (base 1.0), the 7.86 mm point at z = 28 / 32 mm
(base 30), insert radius 7.83 / 7.89 mm, groove depth 0.42 / 0.46 mm.

| Variant | median \|Q error\| | within 5 % (of 33) | worst | worst of the 5 competitors |
|---|---|---|---|---|
| base | 2.5 % | 24 | 61 % | 1.5 % |
| taper 0.9° | 5.5 % | 15 | 75 % | 2.4 % |
| taper 1.1° | 2.0 % | 24 | 59 % | 2.0 % |
| 7.86 mm at 28 mm | 3.8 % | 18 | 63 % | 2.2 % |
| 7.86 mm at 32 mm | 1.7 % | 27 | 60 % | 2.0 % |
| R_I 7.83 mm | 3.9 % | 19 | 63 % | 2.0 % |
| R_I 7.89 mm | 1.7 % | 27 | 60 % | 1.7 % |
| depth 0.42 mm | 2.7 % | 25 | 59 % | 2.7 % |
| depth 0.46 mm | 3.8 % | 17 | 63 % | 2.4 % |

No single geometry fixes the band: the best variants reach 27 of 33, and the
TE25 pair stays near 60 % in all of them. The five competitors stay within
2.7 % throughout.

### Per-mode sensitivity of the 9 in-band failures

The same variants, read per mode. **The ranges are per mode**: a mode counts
as "within 5 % somewhere" if any one variant brings it there, and different
modes need different variants (the common-geometry table above shows no
variant does it for all). Q error against A.1:

| Mode | base | range over the variants | within 5 % in some variant |
|---|---|---|---|
| TE23,23 | +6 % | −3 … +16 % | yes |
| TE24,22 | −7 % | −14 … +3 % | yes |
| TE24,23 | +12 % | +3 … +22 % | yes |
| TE25,22 | −56 % | −56 … +5 % (just outside) | no |
| TE25,23 | +61 % | +49 … +75 % | no |
| TE26,23 | +17 % | +8 … +27 % | no |
| TE27,23 | +9 % | +1 … +18 % | yes |
| TE28,22 | +7 % | −1 … +16 % | yes |
| TE29,22 | +8 % | +1 … +16 % | yes |

- The taper angle dominates: 0.1° moves these Q values 10–20 %. Fig. 3.13 is
  schematic. This is a sensitivity statement; the geometry is not refitted.
- The failures that remain are mostly high (+6 to +17 %) for modes whose
  caustic lies near or inside the insert. A likely cause is the
  equivalent-hollow-profile approximation: it keeps one mode along z and so
  leaves out mode conversion at the tapered insert, which would leak energy
  and lower Q. The schematic drawing adds to it.
- TE25,22 jumps between −56 % and −7 % for the smallest changes: it sits on an
  avoided crossing (mode mixing), with its partner TE25,23.

## Status against R19 (1)

- Eigenvalues to 0.1 %: **met** for all 46 (2e-4).
- Franck Table 3.1 (SIM) to 0.1 %: **met** (6e-7).
- Diffractive Q to 5 %: **met for the operating mode and its four design
  competitors**; reported for the band: median 2.5 %, 24 of 33 within 5 %
  (regression test `test_rzesnicki_band_statistics`). Criterion amended
  2026-12-23 (PROJECT.md decision row).

## Through the chain (chain 0.6.0, 2026-12-23)

`GyrotronParams` gains insert inputs; with an insert, the `modes` stage uses
the coaxial cross section in the middle of the cylinder, the `cavity` stage
solves through `coax`, `interaction.couple` takes the coupling factor (B.29
with B.19) and ohmic Q (Franck Eq. B.32) from the real cross section where
|f| peaks, and the competitors TE_{m±1,p} are solved in the same coaxial
cavity. The self-consistent stage needs nothing new: it only uses k⊥(z),
which the equivalent profile carries. Hollow tubes are unchanged (W7-X
validation numbers identical).

Checks added: thin insert → hollow coupling factor and ohmic Q (1e-6);
TE34,19's insert wall loading 3 % of the outer wall's with a smooth insert
(Rześnicki: below 0.1 against 1 kW/cm²), about 1e-6 with the corrugated
insert near quarter-wave depth (groove losses not modelled).

| | FZK 170 GHz (TE34,19) | KIT 238 GHz design (TE49,29) |
|---|---|---|
| Entered point | 80 kV, 75 A, 6.67 T, α 1.3, 2.1 % spread | 87.43 kV (85.6 keV in the cavity), 69.3 A, 9.58 T, α 1.22, 6 % spread |
| Cold f, Q | 169.988 GHz, 1646 (A.1: 170.024, 1662) | 237.430 GHz, 2837 (none published) |
| Q_ohm (ideal Cu) | 1.65e5 | 2.12e5 |
| At the entered B | no TE34,19 steady state (start current 96 A > 75 A) | η_el 0.300, P_rf 1.78 MW, P_out 1.68 MW (published 0.33, 1.9 MW) |
| Branch maximum | 6.701 T: η_el 0.451, P_rf 2.59 MW | 9.528 T: η_el 0.384, P_rf 2.28 MW |
| Competitors' start current at the entered B | TE33,19 157 A, TE35,19 none | TE48,29 13.5 A, TE50,29 1082 A |
| Run time here | 24 s | 22 s |

- **FZK:** Rześnicki's own simulation (Fig. 3.15a, 6.667 T) loses TE34,19 at
  75.5 kV, with TE32,19 oscillating at 80 kV, so "no TE34,19 at 6.67 T, 80 kV"
  agrees with it. At 6.716 T (Fig. 3.15b) his TE34,19 reaches about 2.6 MW
  near 80 kV; MUGS's single-mode branch peaks at 2.59 MW at 6.70 T. MUGS is
  single-mode: whether TE34,19 survives its competitors there needs M8's
  multimode model.
- **KIT:** at the design point MUGS is 9 % below EVRIDIKI's multimode 1.9 MW
  (η_el 0.30 against 0.33), with W7-X's converter fractions and no collector
  (assumed). TE48,29's fixed-field start current (13.5 A) is far below the
  beam current: the design relies on mode competition, which MUGS-3 does not
  model.
- **Magnet:** the invented two-coil magnet cannot carry KIT's 50:1
  compression (the bucking gun coil leaves too little flux inside the bore at
  the cathode). The `beam` stage now says so; it and `orbit` are
  illustrative, and nothing after the cavity depends on them. A wider bore
  makes it worse, and only an unsourced cathode distance of 0.5 m works, so
  the magnet is not tuned to force it.
- **Assumed inputs:** FZK gun field (W7-X's compression), cathode distance
  (both tubes), FZK window (a disc resonant at 170 GHz), collector depression
  0 (both), converter fractions (W7-X's). Listed in `reference.py`.
