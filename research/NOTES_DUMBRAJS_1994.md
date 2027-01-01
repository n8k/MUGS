# Notes on Dumbrajs 1994: an off-centre electron beam in a gyrotron cavity

**Citation key:** `dumbrajs1994eccentricity`

O. Dumbrajs, "Eccentricity of the electron beam in a gyrotron cavity", *Int. J. Infrared Millim. Waves* 15(7),
1255–1262 (1994), doi:10.1007/BF02096079.
- **Licence:** Springer (Plenum), all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (a scan; Eq. 1 and Fig. 1b checked on page images).

## What it reports

- A short note of graphs. Start current of a beam whose axis is d off the cavity axis (from Dumbrajs and Liu
  1992): I_st(d) = I_st(0) · J²_{m±1}(k R_e) / Σ_q J_q²(k d) J²_{m−q±1}(k R_e), with k = 2π/λ and R_e the beam
  radius, placed on a field maximum. Plotted as F(d)/F(0) = [I_st(0)/I_st(d)]^{1/2}, the ratio of the beam–wave
  coupling, against m for d/λ = 0.1–0.5, for the first and second field maximum, co-rotating (m − 1). The
  reduction is weaker for higher m on the first maximum, and behaves differently on the second.

## MUGS checks (2027-01-01)

- Eq. 1 summed over q = −60…60 with k R_e at the first maximum of J_{m−1}: m = 10 gives 0.971, 0.892, 0.780, 0.668,
  0.596 for d/λ = 0.1…0.5; Fig. 1b reads about 0.96, 0.89, 0.78, 0.67, 0.60. m = 50: 0.989, 0.957, 0.907, 0.842, 0.771
  (figure about 0.98, 0.95, 0.90, 0.84, 0.76). m = 28 (W7-X): 0.984, 0.939, 0.870, 0.786, 0.702 (figure read a
  little lower, about 0.97–0.69; the curves are steep there).
- For the TH1507 (λ 2.14 mm) a 0.2 mm offset is d/λ ≈ 0.1: coupling down about 1.6 percent, start current up
  about 3 percent.

## For MUGS

- A closed formula for beam eccentricity, cheap to add to `interaction.couple` as an optional offset; the
  figure gives a check. Fits the post-v1 misalignment TODO with NOTES_DUMBRAJS_1997.md.
