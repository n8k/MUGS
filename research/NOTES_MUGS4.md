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


## P1: relativistic gyro-averaged electrons (2026-12-25, chain 0.8.0)

`src/mugs/relativistic.py`; in MUGS-3 as `GyrotronParams.electron_model =
"relativistic"` (default `"slow"`, MUGS-3 as validated in M6).

**Equations.** The probe field of `fullorbit` (and the field every MUGS cavity
model uses) is the one Graf term synchronous with harmonic n, centred on the
guiding centre. Holding the guiding centre fixed, the electron moves on the
circle ρ = r_L = p⊥/(eB₀) and the Lorentz force on it contains only that one
frequency, so "gyro-averaging" is exact apart from the guiding-centre drift.
Written for (p⊥, p∥, θ) in MUGS's ζ, A, A' (equations in the module
docstring): exact γ, the RF magnetic force (the A' terms, B⊥ from the axial
variation of the field, and B_z next to the radial electric force), J_n and
J_n' of k⊥r_L in full. As β⊥ → 0 they become Danly and Temkin's term by
term. The beam drives the field with K⟨c⟩, c the electron's share of the
transverse RF current, for which du/dζ = 2 Im(A* c) holds exactly, so the
energy balance of MUGS-3 is untouched (4e-7 for W7-X at the default step,
against 1e-6). Cost: about 5 times the slow push (Bessel functions from a
table).

**Two numerical traps found on the way** (both now in the test setup):

- *Ensemble noise.* With 63 electrons η⊥ jumps by up to 0.01 between
  detunings 0.002 apart in the strongly bunched, low-Δ part of the plateau
  (electrons pass through p⊥ ≈ 0 and their phase jumps), in every model.
  The first comparison showed a plateau "gap" of 0.006–0.007 there at all β⊥,
  even β⊥ 0.15, where the slow model had the same gap: noise, not physics.
  With 511 electrons the full orbit and the relativistic push agree to 1e-4
  at the same points. The same holds in MUGS-3: with its default 128
  electrons, η⊥ at 0.54 carries about 1 percent of noise, so model-to-model
  comparisons use 512.
- *Cut window.* Danly and Temkin's Gaussian ends at its e⁻³ points, a 5
  percent field jump. The full orbit does not converge on it in its time step
  (η⊥ at β⊥ 0.15 went 0.2805, 0.2844, 0.2834, 0.2794, 0.2776 for 40 to 640
  steps per period). With the window at ±1.6 μ (e⁻¹⁰) it converges, to 6e-4 at
  320 steps. The earlier tables of this note used 63 electrons, the cut window
  and 40 steps; their conclusions on the slow model stand, their small
  numbers do not.

**Against the full orbit** (criterion: η⊥ within 0.005 where above half its
peak, edge within 0.002 in Δ). Reference: `data/reference/fullorbit_gaussian.csv`
(`tools/fullorbit_reference.py`: 511 electrons, window ±1.6 μ, 320 steps per
period, 320 against 640 within 3e-5), Δ 0.16–0.64 in steps of 0.02, alpha 1.4,
511 electrons in every model:

| μ, F | β⊥ | Plateau gap rel / slow | Edge shift rel / slow | Peak η⊥ over slow: full orbit / rel |
|---|---|---|---|---|
| 16, 0.08 | 0.15 | 0.0001 / 0.0077 | 0.0000 / −0.0007 | +0.28 / +0.29 % |
| | 0.20 | 0.0000 / 0.0137 | 0.0000 / −0.0013 | +0.51 / +0.51 % |
| | 0.30 | 0.0000 / 0.0312 | 0.0000 / −0.0029 | +1.14 / +1.15 % |
| | 0.43 | 0.0004 / 0.0651 | −0.0001 / −0.0065 | +2.34 / +2.36 % |
| | 0.45 | 0.0004 / 0.0714 | −0.0001 / −0.0072 | +2.56 / +2.58 % |
| 20, 0.06 | 0.15 | 0.0000 / 0.0045 | 0.0000 / −0.0008 | +0.22 / +0.22 % |
| | 0.20 | 0.0000 / 0.0080 | 0.0000 / −0.0015 | +0.47 / +0.47 % |
| | 0.30 | 0.0000 / 0.0181 | 0.0000 / −0.0035 | +1.19 / +1.20 % |
| | 0.43 | 0.0003 / 0.0706 | 0.0000 / −0.0067 | +2.57 / +2.58 % |
| | 0.45 | 0.0003 / 0.0773 | 0.0000 / −0.0072 | +2.83 / +2.84 % |

The relativistic push passes by a factor of ten or more everywhere; the slow
model fails the plateau from β⊥ 0.2 and the edge from 0.3. Its peak gain over
the slow model follows the full orbit's to 0.02 percentage points, growing as
β⊥² (about 12.5 β⊥² percent).

**MUGS-3, low β⊥ and β⊥² scaling.** Compared on one normalised problem:
W7-X's, carried to other β⊥ at the same alpha with the field equation in ζ
unchanged (axial grid stretched by s_ref/s, wall radius chosen so k_z/s is
W7-X's, Q_ohm scaled, current for the same K, field for the same Δ). The slow
model then gives the same η⊥ (0.5423) at every β⊥, and every relativistic
correction, the n∥β∥ of the travelling output wave included, scales as β⊥²
(`tests/test_relativistic.py::_same_normalised_problem`). 512 electrons:

| β⊥ | 0.02 | 0.05 | 0.15 | 0.30 | 0.45 |
|---|---|---|---|---|---|
| relativistic / slow − 1 | +0.006 % | +0.035 % | +0.317 % | +1.258 % | +2.808 % |
| gap / β⊥² | 0.14 | 0.14 | 0.141 | 0.140 | 0.139 |

Criterion: within 0.5 percent at 0.15 (0.32), growing as β⊥² (constant to 1
percent). W7-X itself (β⊥ 0.389): P_rf 0.955 → 0.981 MW (+2.7 percent),
η_el 0.317 → 0.326, Q 1238 → 1244, frequency +6 MHz.
At the branch maximum (the M6 benchmark point, chain run) the gain is larger,
because the maximum moves to a lower field: P_rf 1.059 → 1.126 MW (+6.3
percent), P_out 1.006 → 1.069 MW (records of `sweeps/mugs4_p1_w7x.toml`
against `w7x_field_current.toml`). The M6 benchmark stays defined with the
slow model, which TH1507's published 1 MW matched; with relativistic electrons
W7-X sits about 7 percent above it, a gap that spread, neutralisation or the
real pitch factor would have to explain (TODO).

**MIT 1.5 MW branch end (reported, not a criterion).** Alpha 1.4, 96 kV,
40 A, chain at 512 electrons (128 gives the same fields):

| | Branch end | Best power | at |
|---|---|---|---|
| slow (MUGS-3, M6) | 4.4034 T | 1.646 MW | 4.4052 T |
| relativistic | 4.3946 T | 1.741 MW | 4.3964 T |
| MAGY (anderson2004psfc) | about 4.37 T | | |
| measured | | 1.4 MW (best point 4.35–4.36 T) | |

The branch end moves 8.8 mT (0.20 percent) towards MAGY: about a quarter of
the 33 mT gap, a little more than the fixed-field estimate above (0.07–0.15
percent), the rest presumably from the self-consistent field and the
travelling wave's RF magnetic force. The power rises 5.8 percent, further
above the measurement. So the relativistic electrons explain part of MAGY's
lower branch end, not most of it; time dependence (P2) is next.
