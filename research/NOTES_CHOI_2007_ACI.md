# Notes on Choi et al. 2007: interaction after the cavity

**Citation key:** `choi2007aci`

E. M. Choi, M. A. Shapiro, J. R. Sirigiri, R. J. Temkin, "Experimental observation of the
effect of aftercavity interaction in a depressed collector gyrotron oscillator",
*Phys. Plasmas* 14, 093302 (2007), doi:10.1063/1.2776911.
- **Licence:** AIP, all rights reserved. These notes paraphrase, use the values as data,
  and do not reproduce figures.
- **Read in full:** 5 pages, 2026-12-31.

## What it is

- **The tube:** the MIT 110 GHz TE22,6 tube with the internal converter (launcher and four
  mirrors) and the single-stage depressed collector. That is the experiment of
  `choi2007sdc` and Sec. 6.3 of `choi2007phd`, so it is tagged `mit-110-te22-6-v2005` as
  there. The paper does not name the cavity.
- **The question:** the depression at which body current starts, measured against MAGY.
- **Most of it is also in the thesis** (NOTES_CHOI_2007_PHD.md, "Power taken back after
  the cavity"). What the journal paper adds is listed below.

## Numbers

| Quantity | Value |
|---|---|
| Measured, 96.6 kV, 42 A, 25 kV depression | 1.5 MW, 50 percent overall, no body current |
| Measured, 40 kV depression | 1.3 MW, 55 percent, 30 mA body current |
| Collector efficiency at 25 kV | 41 percent (`choi2007sdc` gives 44) |
| MAGY inputs | 96 kV, 42 A, α 1.3, 7 percent velocity spread, 81 beamlets, measured cavity and B(z) |
| MAGY power, cavity only | 1.58 MW (39 percent) |
| MAGY power, with the launcher | 1.44 MW (36 percent); the drop is at z about 11–13 cm |
| MAGY lowest spent-beam energy | 37.5 keV without the launcher (`choi2007sdc`: 35.6), 28.5 keV with it |
| Highest depression with no body current | 25 kV measured at 42 A. MAGY with the launcher matches at every current (Fig. 8); without it, it is about 12 kV too high |

- **Positions in MAGY's frame:** the cavity ends at z = 9.82 cm, and the launcher ends at
  25.02 cm.
- **The authors' estimate:** without the after-cavity interaction, the tube would have
  reached about 60 percent overall.

## What the paper adds to the thesis

- **The synchronism estimate (Eqs. 2–6).**
  - It is the Doppler-shifted resonance ω − Ω_c ≈ k_z v_z after the cavity.
  - Ω_c and the velocities follow the falling B(z), with the adiabatic invariant applied
    to the spent beam's mean velocity.
  - k_z follows the wall radius.
  - For this tube the condition is met at z about 11 cm, which matches where MAGY's power
    drops.
  - The inputs: γ0 = 1.1879 at 96 kV, and α 1.3, which gives β⊥ = 0.4278 and
    β∥ = 0.3291. Re-derived 2026-12-31: β = √(1 − 1/γ0²) = 0.5397, and
    β⊥ = β·α/√(1+α²) = 0.4278, as stated.
- **Mode conversion in the launcher:** CASCADE finds none of significance there, so a
  symmetric smooth-taper model of the launcher is adequate. KIT uses the same
  simplification (`avramidis2021multifaceted`).
- **The two papers differ:** the collector efficiency (41 against 44 percent) and MAGY's
  lowest spent-beam energy (37.5 against 35.6 keV). Neither paper says why.

## For MUGS

- **Spent beam:** MUGS's collector check (NOTES_CHOI_2007.md) gives a lowest spent energy of
  43.5 kV with 7 percent spread. That is 6 kV above MAGY without the launcher, and 15 kV
  above MAGY with it.
  - The gap to the measured 25 kV is 18.5 kV. MUGS against MAGY in the cavity is 6 kV.
    Interaction after the cavity is 9 kV. Lowest energy against the onset of body
    current is 3.5 kV, even with MAGY. MUGS's criterion uses an electron's whole energy,
    so it is an upper bound.
- **Power:** MUGS's 1.58 MW at the window with no spread is the cavity-only number. With
  interaction after the cavity, the window power would be about 9 percent lower.
- **A cheap first step before modelling the launcher:** evaluate the synchronism condition
  along the uptaper from MUGS's own B(z), wall radius and spent-beam velocities. It flags
  presets where interaction after the cavity is likely, and it costs no interaction run
  (TODO).
