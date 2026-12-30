# Start currents checked with full electron orbits (2026-12-30, chain 0.9.6)

**Citation keys:** `muggli1991phd`, `muggli1991lrp447`, `kreischer1984efficiency`

**Code:** `tools/orbit_start_current.py`

## Question

MUGS's lowest start current looked too high in two tubes with simple modes: EPFL 8 GHz TE0,1 (2.3-2.5 A against 1.45 measured) and MIT
140 GHz TE2,3 (0.31 A against 0.2).

## Test

Full relativistic orbits through the exact TE fields of the cold cavity mode, against the power that mode sends out. Nothing is
shared with MUGS but the cold mode itself. The field shape is fixed, so it is MUGS-2 that is tested. Converged in wave amplitude (factor 3) and
step (60 to 90 per period) to 1-2 percent near the minimum. The numerical drift of a run without a wave has to be taken off.

| Tube | Lowest start current, orbits | MUGS-2 | MUGS-2 minus orbits |
|---|---|---|---|
| EPFL 8 GHz, TE0,1, alpha 1.75 | 1.89 A at 3.12 kG | 1.69 A at 3.11 kG | -11 % |
| MIT 140 GHz, TE2,3 | 0.37 A at 5.384 T | 0.38 A at 5.384 T | +2 % |
| CAEP 140 GHz, TE7,3 | 1.02 A at 5.35 T | 1.02 A at 5.36 T | 0 % |
| MIT 110 GHz, TE22,6 | 5.98 A at 4.494 T | 4.98 A at 4.494 T | -17 % |
| W7-X, TE28,8 (main lobe) | 20.7 A at 5.637 T | 19.4 A at 5.637 T | -6 % |

(The last four on a field grid of 0.3 percent.)

## Answer

- **MUGS does not put start currents too high.** Where it differs it is low, by up to 17 percent.
- The field of the lowest start current agrees within about 0.3 percent, the grid. For MIT 110 GHz this excludes the
  interaction equations as the cause of the 0.9 percent field offset, as far as start currents go.
- **The likely cause of the high values is the pitch factor.** With 2.0 instead of 1.75, MUGS-3 gives 1.45-1.50 A for the EPFL tube; 1.45 was
  measured, and the author's own gyro-BWO measurement puts alpha 10-20 percent above the gun code (1.93-2.1). For MIT TE2,3 about 1.8 would be needed (not
  measured; the authors allow up to 2).
- The thesis's own lower values (1.2-1.45 A at 1.75) are not explained: orbits in the same field give 1.89.

## Relativistic electrons (`electron_model = "relativistic"`)

EPFL cavity 160, 75 kV, no spread, MUGS-3 at the stated field against the authors' code (LRP 447):

| I, alpha, B | Report | slow (default) | relativistic |
|---|---|---|---|
| 8 A, 1.75, 3.095 kG | 262 kW | -7 % | -6 % |
| 8 A, 2.0, 3.095 kG | 267 kW | -3 % | -6 % |
| 8 A, 1.5, 3.095 kG | 223 kW | -14 % | -1 % |
| 4 A, 1.75, 3.158 kG | 92.1 kW | -5 % | -5 % |
| 3 A, 1.5, 3.189 kG | 50 kW | -27 % | -18 % |

Best efficiency at 5 A, alpha 1.75 (depression included): 0.40 slow, 0.45 relativistic; the thesis has 0.44 (without). The lowest start current changes little
(2.33 to 2.24 A). The gap with 12 percent parallel spread remains: 243 kW against 198.
