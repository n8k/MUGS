# Notes on Choi et al. 2004

**Citation key:** `choi2004magy`

E. M. Choi, J. P. Anderson, J. R. Sirigiri, M. A. Shapiro, R. J. Temkin (MIT PSFC) and
A. N. Vlasov (SAIC), "MAGY simulations of 1.5 MW, 110 GHz MIT gyrotron with
non-uniform electron emission", Fifth IEEE International Vacuum Electronics Conference
(IVEC 2004), pp. 348–349, doi:10.1109/IVELEC.2004.1316355.
- **Licence:** IEEE copyright. These notes paraphrase and keep only numbers.
- **Read in full:** 2 pages, 2026-12-31. Until now it was known only from
  `anderson2005phd`.

## What it is

MAGY runs of the MIT 1.5 MW, 110 GHz tube, the TE22,6 cavity (MUGS's
`mit-110-te22-6`), against the measured power–field curve.
- **The beam:** 96 kV, 40 A, velocity ratio v⊥/v∥ = 1.43.
- **Measured:** 1.44 MW (37 percent) at 43.64 kG.
- **The point of the paper:** what velocity spread, mode competition and the measured
  azimuthal nonuniformity of emission (`anderson2002gun`) do to MAGY's result.

## The runs (text and Figs. 1–3)

Read from the text. The figures are scans (power against B for TE21,6, TE22,6, TE23,6,
MAGY and experiment) and were not digitised.

| MAGY run | TE22,6 peak | at B |
|---|---|---|
| one mode, no spread (Fig. 1) | 1.67 MW (43 %) | 44.00 kG |
| triplet TE21,6/22,6/23,6, 5.5 % spread (Fig. 2) | 1.32 MW (34.4 %) | 43.8 kG |
| triplet, measured emission nonuniformity (Fig. 3) | 1.33 MW (34.6 %) | 43.7 kG |
| measured | 1.44 MW (37 %) | 43.64 kG |

- **The fields are the fields of peak power.** The text gives no branch ends. In MUGS-3
  (and for the measured curve, NOTES_ANDERSON_2005) TE22,6's peak is at its low-field
  end, so these are read below as where TE22,6 stops; that reading is an assumption for
  MAGY's curves, which were not digitised.
- **The spread:** "about 5 percent", from EGUN with extra spread for surface roughness;
  5.5 percent in the triplet runs. The paper does not say whether it is a spread in v⊥ or
  in α.
- **The authors' reading:**
  - The spread is what moves the peak to the measured field, and multimode runs are
    needed.
  - The nonuniform run's power is lower than the measured value because the beamlets'
    α and spread also differ, by EGUN.
- **Not stated:** the depression, the field profile B(z), where α is defined, and
  whether the "5 percent" is in v⊥ or α.

## MUGS against it (2026-12-31, chain 0.9.6)

**Set-up:** the `mit-110-te22-6` preset at 96 kV, 40 A, α 1.43, slow electrons. MUGS-3,
one mode, at its best field, which is the branch end:

| Spread δv⊥/v⊥ (`velocity_spread`) | MUGS peak | at B |
|---|---|---|
| 0 | 1.69 MW | 4.4014 T |
| 0.025 (preset) | 1.68 MW | 4.4024 T |
| 0.055 | 1.61 MW | 4.4048 T |

**What this says.**
- **At like inputs, MUGS and MAGY agree:** one mode and no spread gives 4.4014 against
  4.400 T, and 1.69 against 1.67 MW. MUGS and MAGY then have the same field scale and
  the same physics within about 1 mT.
  - Until now MUGS's MIT notes compared MUGS's cold single-mode branch end with "MAGY
    about 4.37 T" (`anderson2004psfc`). That is MAGY's full run, with the triplet,
    spread and nonuniform emission (this paper's 43.7 kG). The two were not like for
    like.
- **Spread alone does not move MUGS's end down.** One mode with 5.5 percent spread moves
  it up by 3.4 mT. Read as an α spread, 5.5 percent is about 1.8 percent in v⊥, and the
  move would be smaller still.
- **So in MAGY the downward move, about 20 mT, comes with the triplet.**
  - MUGS-4's P3 notes say that mode competition can only end the operating mode
    earlier, at higher field in a downward sweep, never later.
  - MAGY's triplet runs end TE22,6 at lower field than its single-mode run. Each MAGY
    point is a start-up from noise at fixed B; the paper doesn't say whether it is a
    continuation.
  - That contradicts the P3 statement, or comes from how MAGY's spread or start-up is
    set up. MUGS-4 can test it with tools it already has: the triplet with spread, a
    downward field sweep across 4.36–4.41 T.
- **What is left of the MIT offset:** the measured end (43.64 kG) is 6 mT below MAGY's
  full run (43.7 kG), and 38 mT below MUGS's and MAGY's like-for-like single mode.

## Answers to the open questions (TODO, Outreach)

| Question | Answer |
|---|---|
| The "5 percent" spread | 5.5 percent in the triplet runs; v⊥ or α not stated |
| The 25 mT offset | MAGY's single-mode, cold run sits with MUGS. The offset comes in with MAGY's triplet and spread (and nonuniform emission), so it is a multimode question for P3 |
| α convention | v⊥/v∥ = 1.43; where it is defined is not stated |
| Depression, B(z), field scaling | not stated |
