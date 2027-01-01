# Notes on Introini et al. 2024: sensitivity analysis of the lumped thermal model of the EU 170 GHz MIG

**Citation key:** `introini_sensitivity_mig`

C. Introini, N. Badodi, R. Bertazzoni, G. Carannante, J.-P. Hogge, S. Illy, A. Leggieri, F. Sanchez, L. Savoldi,
A. Cammi, "Sensitivity Analysis of the Lumped Thermal Model of the EU 170 GHz Gyrotron Magnetron Injection Gun",
*IEEE Trans. Plasma Sci.* 52(9), 3836–3841 (2024), doi:10.1109/TPS.2023.3348171.
- **Licence:** IEEE, all rights reserved. Paraphrased.
- **Read in full 2027-01-01** through Guy (6 pages; the text layer repeats some pages, read from the unique lines).
- Tube: the EU 170 GHz, 1 MW gyrotron at FALCON (EPFL SPC); no catalogue id.

## What it reports

- **Context:** the EU ITER gyrotron's MIG emits in the temperature-limited regime (about 2 MW of beam); no
  temperature can be measured, so a lumped thermal model (Python, from earlier PoliTO work) is used for control
  (the same line of work as `antonione2025control`).
- **Model:** each body at one temperature; conduction through contact resistances (prolongator–nose cone, nose
  cone–connector, connector–heat pipe), radiation inside the inner and outer cavities with view factors, convection to
  the cooling oil (Sieder–Tate, Graetz–Nusselt). The emitter is split into body, intermediate and a small "fictitious"
  surface mass for fast response (parameters C1, C2, R1, R2), plus a correction CB on the beam-cooling term. Eight
  parameters, fitted on ten training pulses, varied ±10 percent.
- **Pulse features from FALCON:** accelerating voltage 68–75 kV with a step to 70–75 kV; initial current peak, drop
  (by thermionic cooling), final current around 50 A; in one typical pulse the current varies by 5.56 A (10.57 percent
  of the final value).
- **Sensitivity (one-at-a-time and Sobol):** the contact resistances set mainly the initial peak (through the initial
  temperatures), the emitter-region parameters and CB set the drop and the final current; the emitter surface
  split matters most for the dynamics. Optimisation follows that hierarchy (peak first on short pulses, then dynamics
  on pulses longer than 10 s) and validates on pulses outside the training set.

## Relevance to MUGS

- Confirms, with a source, that the EU MIG is temperature-limited (the existing `mugs_note`).
- No MUGS check: MUGS has no emitter thermal model. The 10 percent current transient is the kind of slow input change
  MUGS takes as given.

## Status

Read in full: `mugs_status` fulltext (was abstract).
