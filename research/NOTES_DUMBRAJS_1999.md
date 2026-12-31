# Notes on Dumbrajs and Koponen 1999: efficiency maps with velocity and energy spread

**Citation key:** `dumbrajs1999spread`

O. Dumbrajs, J. P. T. Koponen (Helsinki University of Technology), "Generalized gyrotron
theory with inclusion of electron velocity and energy spreads", *Phys. Plasmas* 6, 2618
(1999), doi:10.1063/1.873534.
- **Licence:** AIP, all rights reserved. These notes paraphrase; numbers are data.
- **Read in full:** 4 pages, 2026-12-31, from the text layer (the contour figures were not
  needed; their maxima are in the text).

## Content

- **Model:** the normalised fixed-field pendulum equation (Eq. 1), Gaussian profile
  exp[−(2ζ/μ − √3)²] on 0 to √3μ, η⊥ maximised over Δ at each (μ, F) (the Danly–Temkin
  maps).
- **Velocity spread:** μ, F, Δ written as functions of the error e in β⊥ at fixed γ
  (Eqs. 7–12): μ ∝ β⊥²/β∥, F ∝ β⊥^(n−4), Δ ∝ β⊥^(−2).
- **Energy spread:** the same with an error ε in γ (Eqs. 13–21); depends on α and γ0 too.
- **Spread definition:** δβ⊥ = (β⊥max − β⊥min)/(2β⊥0), the half range, = 1.8√2 σ
  (2.55 times the rms); the Gaussian is cut where it falls to 0.2 of its peak
  (|e| ≤ 1.794σ). Same for energy.
- **Sampling:** Monte Carlo, several hundred samples per point; **μ, F and Δ get
  independent random errors**, i.e. the correlation between them for one electron is
  dropped (stated in §V.A).
- **Results (α 1.5):**

  | n | ideal | δβ⊥ 10 percent (σ 3.93 percent) | 20 percent (σ 7.86 percent) |
  |---|---|---|---|
  | 1 | 0.72 | 0.58 | 0.44 |
  | 2 | 0.72 | 0.52 | 0.39 |
  | 3 | 0.57 | 0.46 | 0.34 |

  Energy spread 1 percent (σ 0.39 percent), n = 1, γ0 1.137: 0.71 to 0.63. The maxima move
  to smaller μ with spread.

## MUGS check (2026-12-31)

MUGS's normalised interaction module (`interaction.efficiency`, Danly–Temkin Gaussian on
±(√3/2)μ, the same profile shifted), n = 1, α 1.5, the same spread definition and cut,
15 classes, but **with one error per electron applied to μ, F and Δ together**. Grid μ 8–20
(step 1), F 0.04–0.30, Δ optimised. Script `mugs_scratch/dk_spread.py`, not committed.

| Case | MUGS η⊥ max (μ, F) | Change | Paper |
|---|---|---|---|
| ideal | 0.765 (20, 0.30) | – | 0.72 |
| δβ⊥ 10 percent | 0.718 (20, 0.30) | −6 percent | 0.58 (−19 percent) |
| δβ⊥ 20 percent | 0.645 (13, 0.14) | −16 percent | 0.44 (−39 percent) |
| energy 1 percent | 0.613 (12, 0.14) | −20 percent | 0.63 (−11 percent) |

- The ideal maximum sits at the corner of this grid (0.81 at μ 24, F 0.26 outside it), so
  the paper's 0.72 belongs to a smaller plotted range; at μ 17, F 0.13 MUGS gives 0.714.
  Compare the relative changes, not the absolute values.
- With correlated sampling the velocity spread costs much less (−6 and −16 against −19
  and −39 percent). Dropping the correlation between μ, F and Δ is the likely cause: an
  electron with a larger β⊥ has a larger μ and smaller Δ and F at the same time, and those
  partly compensate. The energy spread costs more in MUGS (−20 against −11 percent), not
  explained; the energy maps of Eqs. 19–21 were taken as printed.
- The maxima move to smaller μ with spread in both.
- MUGS averages η⊥ per electron like the paper (not weighted by each electron's own
  perpendicular energy).

## For MUGS

- A third source for the half-range convention (2.55 times rms, cut at 0.2 of the peak),
  agreeing with `thumm2019review`'s "15–30 percent equals 6–12 percent rms".
- Its velocity-spread maps overstate the effect because of the independent sampling;
  `zavolsky2006spread` (self-consistent field) and MUGS-3 both find a small effect.
- Fixed-profile reference for the energy-spread TODO item, with the caveat above.
