# Notes on Genoud et al. 2016

**Citation key:** `genoud2016linspec`

J. Genoud, T. M. Tran, S. Alberti, F. Braunmueller, J.-Ph. Hogge, M. Q. Tran
(EPFL Swiss Plasma Center), D. S. Tax, W. C. Guss, R. J. Temkin (MIT PSFC),
*Novel linear analysis for a gyrotron oscillator based on a spectral
approach*. Phys. Plasmas 23(4), 043101 (2016), doi:10.1063/1.4945611.
Author's manuscript on MIT DSpace (hdl 1721.1/113067). Publisher's
copyright; these notes paraphrase.

**How it was read:** first (2026-12-21) through a fetch tool that answered
questions about the PDF; then **in full through Guy on 2027-01-01** (the
author's manuscript, 10 pages, text only; equations garbled in the text layer,
so equation numbers are kept as first reported). The direct read confirms the
summary and the tables below; additions are under "Checked in the PDF".

## What it is

TWANGlinspec, a linear, self-consistent spectral code in SPC's TWANG family.

- **Equations.** It starts from the electron momentum equations and a wave
  equation for the field envelope F. These are reduced to three equations,
  for two beam moments and F (Eqs. 1–3, 12).
- **Spectral step.** A Fourier transform in time turns them into a
  generalised eigenvalue problem, AX = ΩBX (Eqs. 19–20). Re Ω is the
  frequency and Im Ω the growth rate.
- **What it gives.** The start current is the beam current at which the
  growth rate changes sign. The spectrum includes stable modes as well as
  unstable ones.
- **Wall losses** enter self-consistently through a skin-depth correction
  to the normalised parallel wavenumber (Eq. 6).
- **Inhomogeneities.** Cavity-radius and magnetic-field profiles enter
  through their z dependence.
- **Benchmarks:**
  - against the cold-cavity code "Cavity" (agreement within about 0.09 %);
  - against the time-dependent TWANGlin;
  - against measured start currents of a 260 GHz DNP gyrotron.

## Examples (numbers confirmed in the PDF, 2027-01-01)

**260 GHz DNP gyrotron:**

- TE7,2, 9.55 T, 15.5 kV, beam radius 1.394 mm, pitch factor 1.9;
- wall conductivity 2.9e7 S/m, 10 mA.
- Its start currents against field are plotted only.
- The cavity profile appears in a figure, without numbers.

**MIT 110 GHz, 1.5 MW gyrotron:**

- Inputs: up to 4.38 T, 50 kV, pitch factor 0.7, beam radius 10.1 mm, wall
  conductivity 1.45e7 S/m.
- Modes TE21,6 and TE22,6.
- Start currents at 50 kV (Table IV), for three magnetic-field models:

| Mode | Constant B | Intermediate B | Real B |
|---|---|---|---|
| TE21,6 | 25.3 A (q = 4) | 27 A (q = 4) | 46.6 A (q = 3) |
| TE22,6 | 27.1 A (q = 3) | 26.8 A (q = 2) | 29.5 A (q = 1) |

- At 46 kV with the real field (Table V): TE21,6 31.7 A (q = 4) and TE22,6
  25.3 A (q = 3).
- The table shows the start current of TE21,6 depends strongly on the
  field profile: it nearly doubles going from a constant field to the real
  one.
- q is the axial index of the mode.
- Cavity radius (about 19–21 mm) and length (about 70 mm) were read off a
  figure, not given as numbers.

Neither the TCV dual-frequency tube nor the W7-X tubes appear in it, so it
does not give the TCV cavity length that was hoped for (NOTES_HOGGE_2019).

## Checked in the PDF (2027-01-01)

- **Simplifications of the linear model (inherited from TWANGlin):** the RF
  magnetic field is dropped (so the perturbed axial momentum is zero) and the
  beam has no velocity spread. What is new is that the field is no longer
  assumed constant during an electron's transit.
- **Solver:** the matrix depends on Ω through the outgoing-wave condition at
  the exit, so the problem is solved iteratively starting from Ω = 0 with
  Matlab `eigs` (ARPACK); Muller root-finding on det(A − ΩB) was the slower
  alternative above about 400–600 points. First-order finite differences, so
  at least 2000 points are used; the TWANGlin comparison spans 423 to 16 897.
- **Benchmarks:** against the cold-cavity FEM code "Cavity" at zero current,
  the first eigenvalue agrees to within 0.09 percent in both real and imaginary
  parts (4225 points); higher axial modes slightly worse. Against the measured
  DNP start currents (Fig. 4) the agreement is called remarkably good, while a
  fixed-field (non-self-consistent) calculation departs markedly below
  9.52 T, the positive-detuning side where high-power tubes run.
- **"Uptaper" eigenmodes:** besides the usual axial modes, the spectrum holds a
  family of strongly damped modes (growth rate below about −2e9 s⁻¹ in the DNP
  case) whose fields sit in the uptaper and whose frequencies are almost
  equidistant. A 3 percent change in α moves them by about 150 MHz, much more
  than the usual modes, as with the sidebands seen in that tube's
  non-stationary regime (linked there to anode-voltage ripple). The authors
  warn the link is only suggestive: the sidebands are nonlinear.
- **MIT 110 GHz case:** at t = 1.45 µs of Tax's start-up, all modes considered
  are backward waves. The field changes by about 2 percent at the end of the
  simulated region (under 0.2 percent to the end of the initial uptaper), yet
  TE21,6's start current nearly doubles. Table V compares 50 kV with 46 kV
  (4 kV computed space-charge depression), real field: TE21,6 46.6 A (q = 3)
  → 31.7 A (q = 4), TE22,6 29.5 A (q = 1) → 25.3 A (q = 3).
- No MUGS check is possible without the DNP or MIT cavity profiles (figures
  only).

## Why it matters for MUGS

- **A start-current method that includes wall losses and the real field
  profile.** MUGS's start-current work (R18) and the TCV start-up case
  (NOTES_HOGGE_2019) need exactly that.
- **The eigenvalue formulation is worth copying.** It gives every axial
  mode's frequency and growth rate in one solve, instead of scanning
  current until a growth rate crosses zero.
- **Table IV is a small test case**, but only once the MIT 110 GHz cavity
  profile is known. It is not in this paper as numbers; Tax, Guss and
  Temkin's papers on that tube may have it.
