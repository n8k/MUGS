# Notes on Nusinovich 1988: linear theory with a weakly tapered field

**Citation key:** `nusinovich1988taperlinear`

G. S. Nusinovich (IAP Gorky, written at KfK), "Linear theory of a gyrotron with weakly
tapered external magnetic field", *Int. J. Electronics* 64(1), 127–135 (1988; received
1987), doi:10.1080/00207218808962789. The companion of `dumbrajs1988tapered`, which
follows it in the same issue.
- **Licence:** Taylor & Francis, all rights reserved. These notes paraphrase.
- **Read in full:** 9 pages plus the download cover, 2026-12-31. Equations and Figs. 1–3
  were read as images (pages 7–9).

## Content

- **Assumptions:** no velocity or guiding-centre spread, no space charge. The taper enters
  only the cyclotron mismatch Δ(ζ). Its effect on v∥ (transit angle) and on the guiding-
  centre radius (adiabatic compression) is neglected, which holds when
  2π(β∥/β⊥²)(L/λ) ≫ 1 and (π/β∥)(L/R0) ≫ 1 (stated after Eq. 24; the second only matters
  for very large cavities).
- **Equations:** the pendulum equations for energy w and phase (Eqs. 8–9, Gaponov,
  Petelin and Yulpatov 1967), orbital efficiency and beam susceptibility χ (Eqs. 10–12),
  power balance with the beam parameter I0 (Eqs. 13–15; for a Gaussian profile ∫f² dz =
  0.63L).
- **Start condition with a taper (Eq. 20):** χ″ expressed through the axial spectrum of the
  RF force seen by an electron, |∫ f(ζ) exp(i∫Δ dζ′) dζ|², differentiated with respect to
  the constant part Δ0. Valid for any harmonic, any TE mode, any profile f and any weak
  taper.
- **Gaussian profile, linear taper (Eqs. 21–24):** with Δ = Δ0 + αζ and
  v = (π L ΔB / (4 β∥ λ B0))²,
  - χ″ = (π/4) μ² (1 + v)^(−1/2) [Δ0 μ²/(4(1 + v)) − n] exp[−(Δ0 μ)²/(8(1 + v))];
  - θ_opt = Δ0,opt μ = (2n(1 + v)/μ)[1 + √(1 + μ²/(n²(1 + v)))];
  - neither depends on the sign of the taper.
- **Results:** θ_opt rises by about Δv (Fig. 1); the minimum start current rises about as
  1 + v, independent of μ for μ = 10–20 (Fig. 2). Reason: the taper makes the phase of the
  force the electrons see oscillate faster at large ζ, shortening the effective
  interaction.
- **KfK example (Fig. 3):** TE0,3 at 150 GHz, 70 kV, α 1.5, guiding-centre radius 1.7 mm,
  coupling 0.46 × 10⁻², L ≈ 10λ, μ = 18.5, "Q_dif = 4 × 10³" (as printed). A 5 percent
  rise (v = 2.24) moves the optimum about 0.1 T lower in field and raises the minimum start
  current about 4 times (from roughly 0.25 to roughly 1 A, read off the figure).

## Checks (2026-12-31)

- From the paper's own inputs: β∥ 0.264, so v = 2.21 for 5 percent over 10λ (paper 2.24)
  and μ = 18.7 (paper 18.5).
- Eqs. 23–24 evaluated: θ_opt 2.11 at v = 0 and 3.95 at v = 2.21 (shift 1.84, against
  Δv 2.21); χ″ max falls by 3.52, between the linear rule's 3.21 and the text's "about 4".
- **The printed Q of 4000 does not fit the cavity:** Borie and Jödicke's resonator (the KfK
  tube of the same experiments) has Q about 1000 in MUGS-1 (1016) and in Dumbrajs 1988
  (1000). MUGS's linear start current for TE0,3 in that cavity is 0.44 A at its minimum,
  against roughly 0.25 A in Fig. 3; with Q 4000 it would be about four times lower than
  MUGS's. Either the Q is a misprint or the example is a different resonator; not
  resolved.
- MUGS cannot run the tapered case yet (one field value in the linear stage).

## For MUGS

- Eqs. 23–24 are closed-form tests for the field-taper TODO item: for a Gaussian profile,
  the minimum start current against v (about 1 + v; 3.52 at v = 2.21 for μ 18.7) and the
  shift of θ_opt. They test the linear stage before the nonlinear maps of
  `dumbrajs1988tapered`.
