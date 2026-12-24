# MUGS-4 (M8) — working notes

**Citation keys:** `anderson2004psfc`, `anderson2005phd`, `avramides2012euridice`, `wu2025rock`

Plan and requirements: docs/PROJECT.md M8, R24–R27; physics: docs/MODEL.md
§3.5 C3r and C4; modules: docs/ARCHITECTURE.md `relativistic`, `timedep`.

## Why (2026-12-23)

On the MIT 1.5 MW tube MUGS-3's high-efficiency branch ends at 4.401 T (a
genuine fold: no efficient steady state below it), while MAGY's curve goes on
to about 4.37 T and the measured best point is 4.35–4.36 T
(research/NOTES_ANDERSON_2004.md, NOTES_ANDERSON_2005.md). MUGS-2 start
currents match MAGY's field scale within about 0.3 percent, so the offset is
in the nonlinear, high-efficiency regime. Suspect: the weakly relativistic
slow-variable equations.

## First check: full orbit against slow variable at MIT velocities

`fullorbit.efficiency` (relativistic Boris pusher, RF magnetic field on)
against `interaction.efficiency` (slow-variable), n = 1, 63 electrons,
β⊥ 0.430 and β∥ 0.307 (96 kV, 5.15 kV depression, alpha 1.4), 110 GHz,
Gaussian profiles. η⊥ for Δ = 0.40 to 0.60 in steps of 0.02:

| Case | Model | η⊥ |
|---|---|---|
| μ 16, F 0.08 | slow variable | 0.55 0.58 0.58 0.54 0.44 0.23 0.06 0.02 0.01 0.00 0.00 |
| | full orbit | 0.56 0.59 0.59 0.57 0.49 0.31 0.10 0.02 0.01 0.00 0.00 |
| μ 20, F 0.06 | slow variable | 0.49 0.35 0.12 0.02 0.01 0.00 ... |
| | full orbit | 0.51 0.40 0.18 0.03 0.01 0.01 ... |

Spot checks at F 0.08 and 0.12, Δ 0.2–0.8: the two agree within 0.01
except at the edge; switching off the RF magnetic field changes the full-orbit
result by up to 0.01.

- The full orbit keeps the efficient region to slightly larger Δ (lower field):
  the edge moves by about 0.015 in Δ. With ΔB/B = −(β⊥²/2) ΔΔ that is about
  0.14 percent in field, the right direction but about a sixth of the
  0.9 percent MIT offset.
- Caveats: fixed field (not self-consistent), Gaussian profile, the
  full-orbit field is the single synchronous Graf term at cutoff, uniform
  static field. The self-consistent C3r result (P1) is the real test.
- Consequence: the relativistic electrons alone probably do not close the MIT
  gap; time dependence (P2) and MAGY's own conventions remain. The MIT target
  in M8 is a test with an open outcome.

## Tolerance check across β⊥ (2026-12-24)

Same comparison (Gaussian μ 16, F 0.08, n = 1, 63 electrons, alpha 1.4 so
β∥ = β⊥ / 1.4), Δ 0.30 to 0.64 in steps of 0.02. "Plateau" is Δ ≤ 0.44,
where η⊥ is above half its peak; "edge" is the Δ where η⊥ falls to half
its peak (interpolated).

| β⊥ | Plateau max gap | Max gap anywhere | Peak η⊥ (full orbit against slow) | Edge shift in Δ |
|---|---|---|---|---|
| 0.15 | 0.0006 | 0.004 | +0.15 percent | 0.0003 |
| 0.20 | 0.0016 | 0.012 | +0.45 percent | 0.0009 |
| 0.30 | 0.0049 | 0.035 | +1.25 percent | 0.0028 |
| 0.43 | 0.0108 | 0.083 | +2.8 percent | 0.0071 |

- The gap grows about as β⊥² (peak: 0.15, 0.45, 1.25, 2.8 percent), so a
  relativistic model has a scaling to reproduce, not only a size.
- At the edge η⊥ falls about 12 per unit Δ, so an absolute 0.01 there would
  pin the edge to 0.001 in Δ, finer than the numerics can be trusted to;
  the edge is compared in Δ instead (0.002, under a third of the slow
  model's 0.007 at MIT velocities).
- The edge shift at MIT velocities, 0.007 in Δ, is about 0.07 percent in
  field (ΔB/B = β⊥²/2 · ΔΔ): again far below the 0.9 percent MIT offset.
- These became the revised M8 criteria (PROJECT.md, 2026-12-24).

