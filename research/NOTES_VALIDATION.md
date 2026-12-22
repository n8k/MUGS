# Validation against measured W7-X operating points (M6)

**Citation keys:** `dammertz_w7x_kit`, `w7x_longpulse_osti`, `thummStateoftheArtHighPowerGyroDevices2024`

Chain 0.4.2. Code: `src/mugs/validate.py` (`python -m mugs validate`),
reference data `reference.W7X_MEASURED`, `W7X_PROTOTYPE_BUDGET`,
`W7X_CALCULATED_POWER_VS_CURRENT`. Prompted by Nate (2026-12-22): ±20 % is
too loose, and the nominal comparison's −8 to +13 % is not good enough.

## Why the nominal comparison was the wrong test

The comparison table checked MUGS at 5.56 T, 81 kV, 40 A against "1 MW",
"about 30 %", "45–50 %" and "Q 1100". Those are design targets and ranges,
not measurements at one stated operating point. So the comparison mixed three
things: model error, reference vagueness, and the choice of field.

## Reference data, now from the full text of [@dammertz_w7x_kit]

Read in full 2026-12-22 (5 pages, KIT library PDF).

**Measured operating points:**

| Point | V | I | V_dep | P_out | η_total | Pulse |
|---|---|---|---|---|---|---|
| Maquette record | 84 kV | 40 A | 25 kV [@w7x_longpulse_osti] | 1.15 MW | 49 % | few ms |
| Prototype | 80.1 kV (inferred) | 41 A | 26.3 kV | 0.97 MW | 44 % | 11.7 s |

Power is calorimetric. Electric and calorimetric measurements agree within
±5 %, which sets the uncertainty used here.

**Resolved: the 26.3 kV.** It belongs to the prototype's 970 kW point, not
to the Maquette record. The 25 kV vs 26.3 kV "conflict" in `reference.py`
and MODEL.md §6.6 was a misattribution. Both points close arithmetically:
1.15 / (3.36 − 1.00) = 0.487, and 0.97 / (41 × 53.8 kV) = 0.44.

**Prototype power budget** (Table 3, 922 kW pulse, kW): generated 972 ± 48,
ohmic 37 ± 5, internal stray 13 ± 4, window 0.4, output 922 ± 46.
- External stray is 16 ± 4 and directed power 907 ± 45.
- Output / generated is 0.948 ± 0.007 (the error comes from the losses).
- Total stray radiation is about 3 %, against a calculated 1.1–1.2 %; the
  paper attributes the difference to fabrication tolerances.

**KIT's calculated output power against current** (Fig. 4, read off,
±0.03 MW): 0.62 / 0.80 / 1.22 / 1.44 MW at 30 / 35 / 45 / 49 A. Voltage,
field and α are not stated. The prototype's measurements follow it up to
about 35 A and saturate above. The paper puts that down to azimuthally
inhomogeneous emission (seen on the emitter), so above 35 A the prototype is
not an ideal-beam benchmark.

**Window.** The design loss tangent is 4e-5 (705 W absorbed at 1 MW), with
2e-5 as an option. The measured 0.4 kW at 922 kW (A ≈ 4.3e-4 at 139.8 GHz)
fits about 2e-5, MUGS's default.

**Not stated in any source read so far:** the cavity field, α and gun-coil
setting of each point.

## What changed in MUGS

**Comparison at the branch maximum.** An operator tunes B, so MUGS now
reports the output at the most efficient point of the self-consistent branch
(`out_best_*`).
- The efficiency peaks just above the branch's lower end, a fold with no
  steady state below. On the 0.015 T grid that peak was missed by up to 1 %
  in η_el, depending on the entered field.
- `selfconsistent.refine_lower_end` now resolves the end to about 2 mT in one
  batched solve. The maximum is the same from any entered B, within 0.002 in
  η_el (test).
- Cost: up to about 1 s more for the stage.

**Converter defaults.** These are now taken from the measured budget, not the
TH1507U design. Everything between the cavity and the output is 5.2 % of
the generated power. With MUGS's ideal-copper cavity loss (1.3 %) that leaves
3.8 % for the converter, including 1.35 % internal stray.

**Space-charge depression.** For each point it comes from the thin-beam
formula (`beam.space_charge_depression`), which gives 5.67 kV at the nominal
point against the published 5.7 kV.

## Results (chain 0.4.2, α = 1.3)

| Point | Quantity | MUGS | Reference | Deviation | σ |
|---|---|---|---|---|---|
| Maquette record | P_out | 1.030 MW | 1.15 ± 0.06 MW | −10.5 % | −2.1 |
| Maquette record | η_total | 43.6 % | 49 ± 2.5 % | −11.0 % | −2.2 |
| Prototype 970 kW | P_out | 1.034 MW | 0.97 ± 0.05 MW | +6.6 % | +1.3 |
| Prototype 970 kW | η_total | 46.9 % | 44 ± 2.2 % | +6.5 % | +1.3 |
| KIT calculation 30 A | P_out | 0.621 MW | 0.62 ± 0.03 MW | +0.2 % | 0.0 |
| KIT calculation 35 A | P_out | 0.808 MW | 0.80 ± 0.03 MW | +1.0 % | +0.3 |
| KIT calculation 45 A | P_out | 1.179 MW | 1.22 ± 0.03 MW | −3.4 % | −1.4 |
| KIT calculation 49 A | P_out | 1.332 MW | 1.44 ± 0.03 MW | −7.5 % | −3.6 |

The nominal case (81 kV, 40 A, 26.3 kV) at its branch maximum, 5.537 T:
1.006 MW out, η_out 31.0 %, η_total 46.0 %.

## What limits the comparison: α

Sensitivity at the branch maximum (chain 0.4.1 converter, MW out):

| Case | α 1.2 | α 1.3 | α 1.4 | V_sc = 0 |
|---|---|---|---|---|
| Maquette (84 kV, 40 A) | 0.805 | 1.017 | **1.150** | 1.056 |
| 80 kV, 49 A | 1.126 | 1.316 | 1.468 | 1.398 |
| 80 kV, 35 A | 0.645 | 0.798 | 0.923 | 0.823 |

- **α is the dominant input.** ±0.1 moves the output by 13–20 %, while
  publications give "1.2–1.3". α = 1.4 reproduces the Maquette record
  exactly. A diode gun's α rises with voltage at fixed coil settings, so a
  higher α at 84 kV is plausible, but nothing published states it.
- **Fixing V_sc doesn't explain KIT's high-current points.** With V_sc held
  at the design 5.7 kV, MUGS is still −7 to −8 % at 49 A. KIT's efficiency
  rises more steeply with current than MUGS's; without that calculation's
  conditions this stays open.

**Conclusion.** Against W7-X measurements, MUGS can't be validated more
tightly than its least-known input allows. As long as α is known only to
±0.1, a 5 % tolerance can't be told apart from an α error. The tight test of
the physics has to be a code benchmark with every input given (next step). A
W7-X test needs either α per point, or α treated as a fitted parameter: fit
it on one point, test on the others.

## Next

- Sensitivity sweep over α, beam radius and the cavity's unpublished shape
  (step 3 of the plan).
- A self-consistent code benchmark with every input stated (step 4).
- α per operating point: from a gun simulation (needs the MIG geometry, not
  published) or a source that states it.
