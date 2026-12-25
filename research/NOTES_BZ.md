# B(z) check on the MIT branch end and on W7-X (M8 P1 prerequisite)

**Citation key:** `tax2013phd` (magnet shape), `anderson2004psfc` (MIT tube), `choi2006v2005`

Check of 2026-12-25 (TODO "Before M8 P1: B(z) on the MIT branch end"), run on
top of M8 P1 (#101, chain 0.8.0) so that both electron models are covered.
Question: does a static field that falls off along the tube explain part of
(a) the MIT branch-end offset (MUGS-3 4.40 T, relativistic 4.39 T, against
MAGY and the experiment at about 4.37 T), or (b) the W7-X power overshoot of
the relativistic model (P_out 1.07 MW against the 1.01 MW of the slow model,
which matched TH1507's 1 MW)?

**Answer: no to both.** With the field peak on the straight section, B(z)
changes the best power by under 0.6 percent and moves the MIT branch end
2–3 mT *up*, away from MAGY. Putting the cavity off the peak raises the
needed field further. B(z) is not the missing physics for either question.

## Method (scratch code, not in the repo)

`selfconsistent.shoot` was monkeypatched so the detuning varies along z:
Δ(z) = 2 (1 − n e B_peak g(z − z_peak) / (γ m ω)) / β⊥², evaluated at every
RK4 sub-step, for both the slow and the relativistic electrons. The adiabatic
change of the velocities with B is ignored (g ≥ 0.98 over the interaction).
With g ≡ 1 the patched solver reproduces the unpatched one exactly (W7-X,
both models, identical to the last digit). Everything else is the chain as
on #101: presets as in the catalogue, stages cavity → output.

- **MIT** (`mit-110-te22-6`, Anderson's digitised V-2003 wall): shape g(z)
  from Tax 2013 Fig. 3-3, digitised (research/NOTES_TAX_2013.md). Taken to
  be the same magnet as Anderson's (same MIT facility, same gun and
  compression 22.13; choi2006v2005 states the same gun and magnet as
  Anderson's), but neither thesis says so outright: **assumed**.
- **W7-X** (`th1507` preset): no published profile (the D-Mag paper's
  Figs. 4–5 would give one). Shape from MUGS's invented two-coil magnet
  (`magnet.illustrative_w7x_magnet`), **assumed**. Its falloff is close to
  Tax's (g = 0.961 at ±5 cm against 0.954).
- B in the tables is the **peak** field. The peak sits at the centre of the
  straight section, or 10 mm downstream (+) or upstream (−) of it.

A first run placed the peak by the smallest wall radius. On both tubes that
is the input cut-off section, 23–25 mm upstream of the straight section, and
MIT then lost 20 percent of its power. The placement was corrected to the
centre of the longest interior run of constant radius; only the corrected
runs are reported.

## Results

Best power is RF generated at the branch maximum; P_out after converter and
window; "branch end" is the lowest field of the high-efficiency branch.

**MIT 110 GHz TE22,6** (MAGY about 4.37 T; measured just over 1.4 MW):

| Electrons | Field | Best power | η_el | at B | Branch end | P_out |
|---|---|---|---|---|---|---|
| slow | uniform | 1.643 MW | 0.453 | 4.405 T | 4.401 T | 1.553 MW |
| slow | B(z), peak centred | 1.640 MW | 0.452 | 4.406 T | 4.405 T | 1.550 MW |
| slow | B(z), peak +10 mm | 1.626 MW | 0.448 | 4.417 T | 4.415 T | 1.536 MW |
| slow | B(z), peak −10 mm | 1.642 MW | 0.452 | 4.411 T | 4.409 T | 1.553 MW |
| relativistic | uniform | 1.735 MW | 0.478 | 4.396 T | 4.394 T | 1.641 MW |
| relativistic | B(z), peak centred | 1.740 MW | 0.479 | 4.398 T | 4.396 T | 1.644 MW |
| relativistic | B(z), peak +10 mm | 1.700 MW | 0.469 | 4.412 T | 4.406 T | 1.606 MW |
| relativistic | B(z), peak −10 mm | 1.419 MW (*) | 0.391 | 4.422 T | 4.422 T | 1.349 MW |

(*) The branch follower lost the branch's lower end here (best point and
branch end at the same field), as in the known MIT left-overs (TODO); the
slow model at the same placement is unchanged. Not physics.

**W7-X TH1507** (published 1 MW):

| Electrons | Field | Best power | η_el | at B | Branch end | P_out |
|---|---|---|---|---|---|---|
| slow | uniform | 1.059 MW | 0.352 | 5.537 T | 5.533 T | 1.006 MW |
| slow | B(z), peak centred | 1.053 MW | 0.350 | 5.537 T | 5.533 T | 1.000 MW |
| slow | B(z), peak +10 mm | 1.036 MW | 0.344 | 5.549 T | 5.546 T | 0.983 MW |
| slow | B(z), peak −10 mm | 1.066 MW | 0.354 | 5.542 T | 5.539 T | 1.012 MW |
| relativistic | uniform | 1.126 MW | 0.374 | 5.528 T | 5.526 T | 1.069 MW |
| relativistic | B(z), peak centred | 1.124 MW | 0.373 | 5.531 T | 5.526 T | 1.067 MW |
| relativistic | B(z), peak +10 mm | 1.106 MW | 0.367 | 5.540 T | 5.539 T | 1.049 MW |
| relativistic | B(z), peak −10 mm | 1.133 MW | 0.376 | 5.533 T | 5.531 T | 1.076 MW |

The W7-X branch end is resolved to the branch step (a few mT), so its
centred-peak shift is below resolution.

## What follows

- **MIT branch end:** with the peak centred, B(z) moves the end up by 3 mT
  (slow) and 2 mT (relativistic). The relativistic model's remaining gap to
  MAGY (about 24 mT) grows slightly. Off-peak placement raises the field by
  another 5–15 mT. As found on 2026-12-23 with the slow model alone
  (research/NOTES_ANDERSON_2004.md), the field profile and the cavity's
  placement in the magnet do not explain the offset. What is left: time
  dependence (M8 P2: whether the steady branch's lower end is where
  oscillation actually stops), MAGY's inputs, or the experiment's field
  calibration.
- **W7-X overshoot:** B(z) removes 0.2 percent of the relativistic model's
  6 percent excess. The question in #101, whether the M6 benchmark should be
  re-read with relativistic electrons, is not answered by B(z). Other inputs
  that lower the power, none of them in the chain yet: the wall-conductivity
  factor (real copper about 1.7 × ideal; cavity loss 1.3 → about 2.2 percent),
  space-charge neutralisation, and the beam's velocity spread (the W7-X preset
  runs a cold beam; TH1507U's gun has about 2 percent rms).
- **Gentle uptapers do not need B(z).** Both cavities taper slowly, so the
  beam leaves resonance before the field falls. B(z) matters where a long
  uptaper is modelled (Tax's dual-frequency cavity: up to 30 percent). The
  general TODO item stays, at low priority, for such cavities.
