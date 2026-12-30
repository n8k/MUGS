# Validation against measured W7-X operating points (M6)

**Citation keys:** `dammertz_w7x_kit`, `w7x_longpulse_osti`, `thumm2025stateoftheart`,
`kalaria2017phd`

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
- `selfconsistent.refine_lower_end` resolved the end to about 2 mT in one
  batched solve (since chain 0.9.1 `selfconsistent.trace` follows the branch to
  the fold itself; research/NOTES_MUGS4.md). The maximum is the same from any entered B, within 0.002 in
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

*Superseded for the KIT rows (2026-12-23):* the curve was re-digitised
(35 A is 0.824 MW, not 0.80) and is now run with 80 keV in the cavity; see
"KIT's calculated P(I) curve" below.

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

## Code benchmark: KIT's 236 GHz design (step 4)

**The case.** Kalaria's thesis [@kalaria2017phd] states every input of a
self-consistent calculation with KIT's codes (EURIDICE). Read in full
2026-12-22, KITopen PDF, CC BY-SA text.
- **Cavity** (Table 2.4): radius 20.88 mm, 16 / 12 / 16 mm at 2.5° / 2°.
  Smoothing 4 / 5 mm centred on the corners (Table 5.7 gives the half-widths,
  2 / 2.5 mm). MUGS-1's cold Q is 1428 against 1443.
- **Mode:** TE−43,15. The thesis's negative sign means co-rotating, and
  MUGS's co-rotating coupling peaks at 9.069 mm, against the 9.06 mm beam.
- **Beam:** α 1.25; constant field along the cavity; "beam energy" is the
  energy in the cavity; ideal beam.
- **MUGS-3 runs at the stated field.** The most efficient steady state is
  taken; nothing is tuned.

| Point | Inputs | KIT | MUGS-3 | Deviation |
|---|---|---|---|---|
| Table 2.8 | σ 1.9e7 S/m, 9.165 T, 61 keV, 43 A | 960 kW, 38 % | 960.3 kW, 37.7 % | +0.0 %, −0.3 points |
| Fig. 2.6 | σ 1.4e7 S/m, 9.130 T, 58 keV, 39 A | 828 kW, 38.0 % | 812.5 kW, 37.2 % | −1.9 %, −0.8 points |

- **Converged.** 128 electrons at 3 RK4 steps per unit ζ agree with 256 at
  10 within 0.3 % (963.0 / 811.1 kW). The energy balance closes to 2e-4
  (7e-7 at 10 steps).
- **Field sensitivity:** about −3.6 kW per mT at both points. B is quoted to
  1 mT, which is ±0.2 % in power; the published rounding is ±0.5 % in power
  and ±0.5 points in efficiency (Table 2.8).
- **Table 2.8 agrees within the published rounding.** It is a single-mode
  steady state in a table.
- **Fig. 2.6 is 1.9 % low**, about 4–5 mT of field. It is the final state of
  a 99-mode, time-dependent start-up run, whose power may be read from a
  trace. Open; a candidate cause is the cold-frequency offset (MUGS-1's Q is
  1 % lower and the frequency 0.03 % lower than KIT's CAVITY).
- **Not usable yet:** the thesis's 1.5 MW TE−52,18 design (Table 5.7, 1530 kW)
  is quoted with a realistic beam (6 % velocity spread, λ/4 width), which
  MUGS can't model.

**Conclusion.** Where every input is stated, MUGS-3 reproduces KIT's
self-consistent result to 0.0–1.9 % in power. The physics is implemented
correctly to about the 2 % level, so the 10 % W7-X gaps come from inputs,
above all α.

**α for W7-X.** The same thesis (Sec. 4.2.2, p. 93) puts the W7-X
gyrotron's α before space-charge neutralisation at about **1.45**
(α₀ + 0.2, for about 5 kV depression), and after it at α₀. Short pulses
(ms) are not neutralised. That fits α = 1.4 reproducing the Maquette's
short-pulse 1.15 MW above. The prototype's 11.7 s pulse would be partly
neutralised: a lower α, and a cavity energy closer to the cathode voltage.

## Input sensitivity (step 3)

`mugs validate --sensitivity` (about 3 min on 4 cores): one input at a time
at each reference point, MUGS at its branch maximum. Percent change in
P_out per step, (P₊ − P₋) / 2P₀:

| Point | α ±0.05 | r_beam ±0.1 mm | L ±0.5 mm | input taper ±0.5° | output taper ±0.5° | input rounding ±2 mm | output rounding ±2 mm | 60 % neutr. | 100 % neutr. |
|---|---|---|---|---|---|---|---|---|---|
| Maquette | +7.9 | −1.1 | +5.4 | −4.1 | −1.7 | −2.5 | −8.5 | −10.7 | −17.9 |
| Prototype | +7.7 | −0.8 | +5.0 | −4.0 | −1.7 | −2.3 | −7.9 | −10.8 | −18.5 |
| KIT 30 A | +10.5 | −1.5 | +8.2 | −6.5 | −1.8 | −3.9 | −13.4 | – | – |
| KIT 35 A | +9.2 | −1.1 | +6.6 | −5.2 | −1.7 | −3.0 | −11.0 | – | – |
| KIT 45 A | +7.1 | −0.8 | +4.7 | −3.4 | −2.1 | −2.2 | −8.0 | – | – |
| KIT 49 A | +6.4 | −0.9 | +4.0 | −2.8 | −1.9 | −2.0 | −7.1 | – | – |

Chain 0.4.3, with KIT's curve at 80 keV in the cavity (no depression, so
nothing to neutralise). Neutralisation removes that fraction of V_sc and
keeps p⊥ (the gun fixes it), so α falls ([@kalaria2017phd] Sec. 4.2.1).
- **Chain 0.4.2 got one cell wrong:** the Maquette's input rounding read
  −4.9 %. One of its steps had landed on a wrong branch, which 0.4.3's
  seeding fix corrected (below).

- **The cavity shape matters as much as α** at the branch maximum. The
  midsection length and the output rounding each move P_out 5–13 % per
  step, and the W7-X profile is not published (MUGS's is a reconstruction).
- **Every input is nearly common-mode.** Each moves all points in the same
  direction, larger at low current. So none of them explains the Maquette
  and the prototype pulling in opposite directions.
- **Neutralisation lowers P_out a lot** (−11 % at 60 %), because α falls
  faster than the energy rises.

**α that reproduces each point** (V_sc follows α; `fit_alpha_w7x`):

| Point | Maquette (84 kV) | Prototype (80.1 kV) | KIT 30 A | 35 A | 45 A | 49 A |
|---|---|---|---|---|---|---|
| α | 1.384 | 1.259 | 1.288 | 1.292 | 1.287 | 1.314 |

- **KIT's curve fits a nearly constant α of 1.29–1.31**, close to the 1.3
  KIT's own W7-X test case uses (App. A.5, below). That is what a
  calculation at fixed α gives. With V_sc following the current, the fit
  had to rise to 1.37 at 49 A, which a gun doesn't do.
- **The measured points differ by 0.13 in α, in the direction a diode gun
  predicts.**

### The reconstructed cavity against four codes on the real one

Kalaria's thesis, App. A.5 (Table A.4, Fig. A.10a), compares velocity-spread
models on a W7-X test case. KIT's EURIDICE and SPC's TWANG codes run on KIT's
real cavity:
- TE₋28,8 (co-rotating), constant 5.59 T;
- 80 keV, 40 A, α 1.3, beam radius 10.1 mm, σ 1.4e7 S/m.

At zero spread the codes give (read from the figure, ±5 kW):
- EURIDICE and EURIDICE quasi-PIC 1020 kW;
- TWANG-PIC 1012 kW;
- TWANG 1005 kW.

Their own spread is 1.5 %.

- **MUGS-3 on its reconstructed cavity gives 1027 kW**: +0.7 % against
  EURIDICE, +2.2 % against TWANG. "80 keV" has to be the cavity energy:
  with 5.7 kV less MUGS gives 0.66 MW, far from all four codes.
- At this fixed field, the same shape steps as above move P_out by
  −3.7 to +1.4 % (L ±0.5 mm), and −7.8 to +2.0 % (output rounding ±2 mm).
  So the reconstruction is consistent with the real cavity, to within about
  one step of either parameter.
- ±5 mT of field moves it ±2.3 %.

**So the W7-X model is not where the 10 % comes from.** With the inputs
stated, MUGS's W7-X chain agrees with the established codes to 1–2 %.

### α from the diode gun, not fitted

The TH1507 has a diode gun. With fixed coils the cathode field scales with
the voltage, and so does p⊥ at the cathode. The adiabatic invariant carries
that into the cavity. Pinning α 1.3 at the design point (81 kV, 40 A), with
V_sc iterated (`validate.diode_alpha`). "dev / band" is the deviation in units of the ±5 % calorimetric–electric agreement band, an agreement range rather than a standard deviation (the `σ` column of `python -m mugs validate`):

| Point | α | V_sc | P_out MUGS | measured | dev | dev / band |
|---|---|---|---|---|---|---|
| Maquette (84 kV, 40 A) | 1.359 | 5.74 kV | 1.116 MW | 1.15 ± 0.06 | −2.9 % | −0.6 |
| Prototype (80.1 kV, 41 A) | 1.287 | 5.81 kV | 1.015 MW | 0.97 ± 0.05 | +4.6 % | +0.9 |

- **Both measured points are within the ±5 % band** with no fitted parameter, against
  −10.5 % and +6.6 % at fixed α. The spread between them shrinks from 17
  points to 7.5. (Chain 0.4.2 gave the Maquette −3.2 %; 0.4.3's seeding
  finds a slightly higher branch maximum.)
- The remaining 7.5 points between them are inside the two measurements'
  combined ±7 %. The prototype's 11.7 s pulse is partly neutralised, which
  at 60 % would move it to about −7 %. The neutralised fraction isn't
  published.
- This is an input model, not a change to the chain: `mugs validate` prints
  both.
- **The gun's gap carries the full accelerating voltage.** The anode is at
  body potential ([@fzk_ecrh_w7x_10mw; @gantenbein_w7x_iaea]; MODEL.md
  §1.6), so p⊥ ∝ V_acc is the right scaling. A grounded anode would have
  needed p⊥ ∝ V_cathode, giving the Maquette α 1.55.
- **Decision 2026-12-23: the chain keeps α as an input.** The planned `mig`
  stage will compute α for diode and triode guns, and this scaling is its
  diode special case. Its two values are G1's acceptance test
  (MODEL.md §1.5).

## Where validation stands

| Test | Inputs stated | Deviation |
|---|---|---|
| KIT 236 GHz design, Table 2.8 | all | +0.0 % |
| KIT 236 GHz design, Fig. 2.6 (read off a figure) | all | −1.9 % |
| W7-X test case, 4 codes | all but the cavity shape | +0.7 to +2.2 % |
| W7-X measured, diode-gun α | V, I, V_dep; α scaled from the design point | −2.9 %, +4.6 % (inside the ±5 % band) |
| KIT W7-X P(I) curve (read off, ±0.03 MW) | I; 80 keV in the cavity read from KIT's code case | −1.9 to +2.5 % |

The physics agrees with established codes within 2.5 % wherever the inputs
are stated or can be read from the same group's other calculations. The
measurements are reproduced within their ±5 % once α follows the gun. The
measurement uncertainty is now the limit, not MUGS.

## KIT's calculated P(I) curve (2026-12-23)

Fig. 4 of [@dammertz_w7x_kit] has KIT's calculated output power at four
currents (squares) and the measurements. The text calls the calculation
"the theoretical value (straight line)"; the dashed line is drawn through the
squares. Voltage, field, α and depression are not stated.

**Re-digitised.** From a 300 dpi render, square centres against the axis frame
(1 px = 0.004 MW): 30 A 0.620, 35 A **0.824**, 45 A 1.224, 49 A 1.443 MW.
The 35 A point had been read as 0.80. The ±0.03 MW reading error is now
±0.01 MW, allowing for the marker size.

**The beam energy, not the current dependence.** MUGS's output against each
reading of the conditions (80 kV, α 1.3, branch maximum):

| Current | KIT | V_sc from the current (0.4.2) | V_sc fixed 5.7 kV | **80 keV in the cavity** |
|---|---|---|---|---|
| 30 A | 0.620 MW | +0.2 % | −0.6 % | **+2.5 %** |
| 35 A | 0.824 MW | −1.9 % | −2.4 % | **+1.1 %** |
| 45 A | 1.224 MW | −3.7 % | −3.2 % | **+1.3 %** |
| 49 A | 1.443 MW | −7.7 % | −6.9 % | **−1.9 %** |

- **80 keV in the cavity is KIT's own convention for this tube.** The W7-X
  code case (above) states "beam voltage 80 keV" with no depression, and
  MUGS matches its four codes on that reading. Here it brings all four
  points within 2.5 %, the size of the codes' own spread.
- **Holding V_sc fixed doesn't help** (−6.9 % at 49 A), so the gap was the
  lower energy, not how V_sc grows with current.
- **The fitted α is now flat** (1.29–1.31; table above). With V_sc from the
  current it had to rise to 1.37 at 49 A.
- **Output, not generated power.** MUGS's generated (cavity) power is 3–8 %
  above KIT's values on this reading, its output power within 2.5 %. So
  KIT's curve is most likely output power, as the axis says.
- `validate.kit_curve_params` runs the curve this way; the measured points
  keep V_sc from the current, since a real beam is depressed.

**A chain bug found on the way (fixed in 0.4.3).** At 80 keV the efficient
branch lies higher in B than at 75 keV. In two sensitivity steps the
branch search failed:
- **45 A, α 1.25:** no branch was followed. The most efficient start state
  sat at the branch's lower end and didn't converge when refined with 128
  electrons, and no other candidate was tried.
- **49 A, output rounding +2 mm:** the chain followed a near-zero side root
  420 MHz above the cold frequency (2.3 kW) instead of the 1.3 MW branch.

The fix, in the selfconsistent stage:
- the best 4 distinct start states are refined in one batch, and the best
  that converges is kept;
- a seed must reach the branch's own 2 % efficiency cut;
- the grid seeds add a high start amplitude (F 0.15) and a field 2 steps
  below MUGS-2's best.

None of the 65 published sweep points changes (compared with 0.4.2 point
by point). Test: `test_branch_seed_survives_a_lower_end_start_and_skips_side_roots`.

## Next

- The Fig. 2.6 gap (1.9 %): check the cold-cavity frequency against KIT's
  CAVITY, and the field it implies.
- α per operating point: from a gun simulation (needs the MIG geometry, not
  published) or a source that states it.

## Field of best power (2026-12-30, chain 0.9.6)

`validation._field_cases`, class `field`: green within 0.2 percent, amber within 0.5. MUGS minus measured:

| Tube, mode | mT | Status |
|---|---|---|
| MIT 110 GHz V-2003 / V-2005, TE22,6 | +40 / +44 | red |
| MIT 170 GHz, TE27,8 (two points) / TE29,8 | -6, -7 / +30 | green / amber |
| CAEP 140 GHz, TE7,3 | -10 | green |
| MIT 140 GHz, TE2,3 at 1.2, 3.1, 5.1 / 7.7 A | +1, +6, 0 / -23 | green / amber |
| MIT 140 GHz, TE4,2 at 1.1, 2.7, 5.2 / 8.0 A | +45, +33, +40 / +19 | red / amber |

Left out by the sources' own accounts: MIT 140 GHz TE0,3 and MIT 170 GHz TE28,8 (another mode kept them
from their best field), and tubes measured at a set or unstated field (FZK, W7-X).
The 110 GHz rows are MUGS's best field; the 36 mT quoted elsewhere is the low-field end.
