# Notes on Genoud et al. 2016

**Citation key:** `genoud2016linspec`

J. Genoud, T. M. Tran, S. Alberti, F. Braunmueller, J.-Ph. Hogge, M. Q. Tran
(EPFL Swiss Plasma Center), D. S. Tax, W. C. Guss, R. J. Temkin (MIT PSFC),
*Novel linear analysis for a gyrotron oscillator based on a spectral
approach*. Phys. Plasmas 23(4), 043101 (2016), doi:10.1063/1.4945611.
Author's manuscript on MIT DSpace (hdl 1721.1/113067). Publisher's
copyright; these notes paraphrase.

**How it was read (2026-12-21):** through a fetch tool that returns answers
to questions about the PDF, not the PDF itself. I did not see the equations
or figures directly, so the summary below is second-hand and equation
numbers are as the tool reported them. If this paper becomes a reference for
MUGS's start-current code, read the PDF itself first.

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

## Examples (numbers as reported by the fetch tool)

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
