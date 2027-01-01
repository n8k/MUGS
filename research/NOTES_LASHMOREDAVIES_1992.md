# Notes on Lashmore-Davies 1992: a unified theory of gyrotron and peniotron interactions

**Citation key:** `lashmoredavies1992unified`

C. N. Lashmore-Davies (AEA Fusion, Culham), "A unified theory of gyrotron and peniotron interactions",
*Phys. Fluids B* 4(4), 1047–1057 (1992), doi:10.1063/1.860227.
- **Licence:** AIP, all rights reserved. Paraphrased, no equations reproduced.
- **Read 2027-01-01** through Guy (pages 1047–1055; the scan text garbles the equations, so only the structure
  and conclusions are recorded here).

## What it does

- **Model:** a thin, axis-encircling relativistic electron beam (beam radius = Larmor radius) in a uniform
  field inside a smooth cylindrical waveguide. Beam displacement is tracked in all three directions
  (radial, azimuthal, axial) with "polarisation variables", so both the gyrotron (longitudinal bunching) and the
  peniotron (transverse, radial displacement) interactions appear in one dispersion relation. Weak space
  charge is kept: the self-fields enter through jump conditions across the beam, and all field components are
  discontinuous there.
- **k = 0, no axial flow:** recovers the Briggs–Neil / Lau dispersion relation (negative-mass, cyclotron-maser
  and diocotron instabilities). New result: the slow peniotron mode is unstable when it is resonant with a TE
  waveguide mode, against earlier statements that transverse modes are stable without wall losses. The
  gyrotron interaction is unstable even off circuit resonance; the peniotron needs a resonant circuit.
- **General case:** a dispersion relation for any beam energy, pitch angle and propagation angle, covering
  gyrotron, CARM, peniotron and harmonic autoresonant peniotron (HARP) interactions and TE–TM coupling by
  space charge. Analytic weak-space-charge growth rates for TE and TM Doppler-shifted resonances with both
  beam modes. The TM growth rates vanish at grazing incidence (beam axial velocity equal to the wave's group
  velocity), as found earlier by Sprangle, Lau and Abubakirov.
- The TE slow-peniotron interaction is unstable for the fundamental radial mode; for higher radial modes the
  sign depends on the ratio of beam to wall radius.

## Relevance to MUGS

- No direct check: MUGS models MIG-type hollow beams whose guiding centres are off axis, not axis-encircling
  beams, and it has no space-charge coupling of TE and TM modes. The paper is background for the linear-theory
  work (MODEL.md T2, C4), and a reminder that a uniform-waveguide linear theory can have peniotron-type
  instabilities that a gyrotron-only model leaves out.
- The existing `mugs_note` describes it correctly.

## Status

Read in full (text; equations not transcribed): `mugs_status` fulltext.
