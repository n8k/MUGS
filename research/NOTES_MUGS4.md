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
slow-variable equations. (Corrected 2026-12-26: that match used fixed-field
start currents, which are unreliable; see "Review" at the end of this note.)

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

## P2: time-dependent single mode (2026-12-25, `timedep`)

**Model.** The steady field equation of MUGS-3 with a slow envelope around a
carrier ω_c (waves as e^{−iωt}): A'' + κ²(ω_c) A + i γ_t ∂A/∂t = K S, with
γ_t = 2k_c/(c s²). Field on MUGS-3's grid, advanced by BDF2; the electrons
cross the frozen field twice per step (predictor–corrector), with either
electron model and the preset's spread. The carrier follows the field's
frequency (its |A|²-weighted turning rate, every 10 steps), so at a steady
state the radiation ends, κ² and the detuning are those of the actual
frequency. Time step: a tenth of the cold field time Q/ω (W7-X 96 ps, MIT
132 ps).

**Three numerical findings**, each found by a check that failed first:

- **Sign.** MUGS's radiation conditions (A' = +ik A outgoing) and wall loss
  (+i k²/Q) mean e^{−iωt}; the first version took e^{+iωt} and a cold
  cavity's field grew instead of decaying.
- **Crank–Nicolson flicker.** Started from noise, CN settled on "steady"
  states 0.3–0.9 percent below MUGS-3, depending on the time step. The field
  was not stationary: a step-to-step sign flip of relative size 1e-4, the
  undamped stiff components (CN's amplification factor → −1) of the steeply
  evanescent cut-off sections. BDF2 (L-stable) damps them; its steady state
  solves the steady equation whatever the step.
- **Ensemble phase.** With 128 evenly spaced entry phases the beam's
  efficiency depends on the field's absolute phase: η_el 0.2261 / 0.2251 /
  0.2238 / 0.2238 / 0.2261 over one phase spacing (W7-X, 5.60 T). MUGS-3 always
  works at the phase where A is real at the gun end; the time-dependent field
  has an arbitrary phase. The entry phases are now taken relative to the
  field's at the gun end, which makes the beam exactly symmetric under a
  rotation of the field and identical to MUGS-3's ensemble.

**Checks.**

| Check | Result |
|---|---|
| Cold ringdown, W7-X (beam off) | Q 852 / 872 at Δt = Q/ω ÷ 40 / ÷ 10 against 846 (second order); frequency within 3e-5 |
| MUGS-3 state as the start, W7-X 5.60 T | stays: power +0.07 percent, power balance with dW/dt to 1e-11 |
| Grid 3 / 6 / 12 steps per unit ζ (W7-X 5.60 T, from noise) | power +0.02 / +0.10 / −0.16 percent against MUGS-3 on the same grid; frequency 1.6e-6 / 7e-7 / 2e-7 |

**M8 criterion (2): settling on MUGS-3** from a small cold-mode-shaped seed
at soft-excitation points away from the fold (MUGS-2 start current below the
40 A beam), 150 ns. MUGS-3 at the same field, solved from its standard starts
or (MIT, where those find none at 4.48 T) from the time-dependent state:

| Tube, field, electrons | Power, time-dep. against MUGS-3 | Frequency | Tolerance |
|---|---|---|---|
| W7-X 5.60 T, slow | 0.6813 / 0.6811 MW (+0.02 percent) | +1.6e-6 | 1 percent, 1e-4 |
| W7-X 5.60 T, relativistic | 0.6872 / 0.6873 MW (−0.01 percent) | +1.6e-6 | |
| MIT 4.48 T, slow (2.5 percent spread) | 0.6622 / 0.6660 MW (−0.57 percent) | −1.9e-6 | |
| MIT 4.48 T, relativistic | 0.6703 / 0.6722 MW (−0.28 percent) | −1.5e-6 | |

**Met.** W7-X with a current ramp from 0 to 40 A over 30 ns ends on the
same state (test). The MIT offsets are larger than W7-X's; the 25 spread
classes of 64 phases are each a small ensemble, so the phase-discretisation
effect above is a likely part of it (not checked).

**Several stable states.** At W7-X's preset field (5.56 T) the run from
noise settles on a weak state, 0.12 MW at 140.163 GHz, while MUGS-3's
efficient state there (0.955 MW, 140.245 GHz) is also stable (started from
it, the run stays). The efficient state is reached along a path, not from
noise at that field: the voltage start-up below reaches it. Which start-up
path survives competing modes is P3's question.

**MIT downward field sweep** (slow electrons, 2.5 percent spread): settled at
4.48 T, then B down to 4.34 T over 1500 ns (about 0.13 mT per field time),
and at half that rate. Oscillation follows MUGS-3's branch, through its
maximum, and stops at the fold:

| | Best power | at | Last oscillating |
|---|---|---|---|
| sweep, 0.093 mT/ns | 1.6471 MW | 4.4043 T | 4.3984 T, stops 4.3982 T |
| sweep, 0.047 mT/ns | 1.6464 MW | 4.4043 T | 4.3992 T, stops 4.3990 T |
| MUGS-3 (steady branch) | 1.643 MW | 4.4046 T | branch end 4.4013 T |
| MAGY (anderson2004psfc) | | | about 4.37 T |

Halving the rate moves the stop 0.8 mT up. The delay in passing a fold
normally scales as rate^(2/3), which puts the quasi-static stop at about
4.4004 T, 1 mT below MUGS-3's fold (a linear extrapolation gives 4.3998 T).
Two rates cannot test the exponent. So **every state on the
MUGS-3 branch down to its end is stable**, and time dependence does not move
the end towards MAGY: of the 33 mT gap it explains nothing. With P1's
relativistic electrons (fold 4.3946 T) and the B(z) check (research/NOTES_BZ.md)
the gap left is about 25 mT; what remains is MAGY's inputs or the
experiment's field calibration, or P3 (mode competition can only end
oscillation earlier, not later, so it cannot close this gap).

**With relativistic electrons** (run on the EliteDesk, 2026-12-25,
`timedep/manual/`): a trimmed sweep (settle at 4.48 T, quickly to 4.42 T,
then 4.42 → 4.38 T at the 0.093 mT/ns of the full slow sweep) with 32 phases
per spread class (800 electrons), and the same with slow electrons as a check:

| | Best power | at | Last oscillating | Stops |
|---|---|---|---|---|
| slow, trimmed, 32 phases (check) | 1.6493 MW | 4.4034 T | 4.3985 T | 4.3983 T |
| slow, full sweep, 64 phases (above) | 1.6471 MW | 4.4043 T | 4.3984 T | 4.3982 T |
| relativistic, trimmed, 32 phases | 1.7385 MW | 4.3968 T | 4.3907 T | 4.3904 T |
| MUGS-3 relativistic (P1) | 1.741 MW | 4.3964 T | branch end 4.3946 T | |
| MAGY (anderson2004psfc) | | | | about 4.37 T |

- The check matches the full slow sweep (stop within 0.1 mT, best power
  0.1 percent), so neither the trimming nor 32 phases moves the answer.
- With relativistic electrons the oscillation follows MUGS-3's relativistic
  branch (best power −0.15 percent, 0.4 mT) and stops at 4.3904 T at this
  rate, 4.2 mT below the steady branch end. With the slow model's rate
  correction (+2.2 mT by the rate^(2/3) scaling; not measured for
  relativistic electrons) the quasi-static stop is about 4.393 T, 2 mT below
  MUGS-3's fold. The two solvers have the same steady states, so this
  remainder is numerical (rate correction, branch end), not physics.
- **MIT offset, all of M8 so far:** slow MUGS-3 4.401–4.403 T → relativistic
  electrons 4.395 T (P1), against MAGY's 4.37 T: about 9 of the 33 mT
  explained, about 25 mT left. Time dependence (P2) explains none of it, and
  B(z) moves the end the other way by 2 mT (research/NOTES_BZ.md).
- **Update 2026-12-31 (`choi2004magy`, research/NOTES_CHOI_2004.md):** MAGY's 4.37 T is
  its full run (triplet, 5.5 percent spread, nonuniform emission). MAGY with one mode and
  no spread peaks at 4.400 T, 1.67 MW, where slow MUGS-3 ends (4.4014 T, 1.69 MW): like
  for like, there is no MUGS–MAGY offset. Spread alone moves MUGS's end up 3.4 mT, so in
  MAGY the 20 mT downward move comes with the triplet. That contradicts "competition can
  only end oscillation earlier" (above), or comes from MAGY's set-up; a P3 test (TODO).
  nusinovich1986kfk4111 (research/NOTES_NUSINOVICH_1986.md): "earlier only" is true for
  amplitude-only competition; nonlinear excitation and phase locking of an equidistant
  triplet (TE21/22/23,6 is one) can keep a mode going beyond its single-mode end.

Cost on the EliteDesk: 6062 steps, 6 minutes (slow) and 41 minutes
(relativistic), one core each.

**Records (R27).** `timedep/mugs4_p2_w7x_startup.toml` (W7-X current ramp to
5.60 T, about 20 s) and `timedep/mugs4_p2_mit_sweep.toml` (the sweep above,
about 17 minutes) run with `python -m mugs timedep`; CI runs them after the
sweeps (`tools/ci_sweep.sh`), skipping recorded ones. Each record holds the
time series (power, frequency, B, current), the final profile and four plots.

**Cost.** Per step, two electron passes: W7-X 128 electrons slow about 6 ms,
relativistic about 50 ms; MIT 1600 electrons slow about 60 ms.

### Voltage ramps and the W7-X start-up (2026-12-25)

**Beam against voltage.** A voltage ramp moves the cavity beam through a
diode-gun model (`timedep.DiodeGun`), pinned to the preset's own (V, I, α,
depression): p⊥ ∝ V (cathode field ∝ V, adiabatic invariant, as
`validate.diode_alpha`), the depression from MUGS's formula (iterated with
α) scaled so that it is the preset's at the preset's V and I, then the
preset's neutralisation. When V or I has moved by 1e-4 (and at the ramp's
end), the MUGS-3 Setup is rebuilt for the new beam and the field is
interpolated onto its grid (the ζ scale moves with β⊥) and rescaled so that
its physical energy density, c_P γ_t s |A|² per unit z, stays continuous.
Without a voltage ramp a current ramp still changes only the drive.

**W7-X start-up at the preset point** (5.56 T, 40 A), from a small seed:

| Path | End state |
|---|---|
| fixed 81 kV | 0.12 MW at 140.163 GHz (the weak state) |
| 70 → 81 kV over 50 ns | 0.9538 MW at 140.24459 GHz |
| 60 → 81 kV over 100 ns | 0.9538 MW at 140.24459 GHz |
| MUGS-3, most efficient state | 0.9546 MW at 140.24466 GHz |

Raising the voltage reaches the efficient state (−0.08 percent in power,
5e-7 in frequency); it is the hard-excitation path the steady solver cannot
show. Also checked: 70 → 81 kV at 5.60 T ends on MUGS-3's state there
(−0.08 percent). Run file: `timedep/mugs4_p2_w7x_voltage_startup.toml`
(about 20 s).

## P3 step 1: competitors by frequency and coupling (2026-12-25, chain 0.8.2)

**Why.** The `competitors` stage looked only at the co-rotating neighbours
TE_{m±1,p}. MIT's V-2003 cavity lost its efficient region to the
counter-rotating TE19,7 (choi2006v2005, Figs. 5–6, 10), which that list
cannot contain. P3's multimode runs need the same list of modes.

**Selection** (`chain.competitor_candidates`):
- every TE_{m,p}, both rotations, whose cut-off eigenvalue is within 3 percent
  of the operating mode's. Their resonances then lie inside the scanned field
  range, which runs from about −5 to +8 percent in B;
- coupling at the beam radius at least half the operating mode's co-rotating
  coupling (start current ∝ 1/(C Q));
- at most 8, strongest coupling first.

Eigenvalues and couplings are those of the cross section where the operating
mode peaks (hollow cavity) or of the midsection (coaxial). Each selected mode
is then solved in the cavity by one secant refinement from the scaled
frequency (`chain.cavity_mode`), and its start current is computed against B,
as before.

**Cost.**
- Modes with m − 1 more than 3 m^{1/3} above k⊥r_b cannot couple
  (J_{m∓1} is evanescent at the beam), so the search stops there. Checked:
  the cut drops no mode that passes the filter, on any of the nine presets.
- Coaxial roots below the window are only counted, not refined
  (`coax.eigenvalues(exact_above=)`).
- The stage takes 1–2 s for hollow cavities. For coaxial ones it takes
  10–20 s, up from 7 s for two modes; kit-demo-238 has 53 candidates.

**Results.**
- W7-X: TE27,8 and TE29,8 are still selected (TE27,8's start current at
  5.56 T is unchanged, 84.7 A). The strongest competitor at 5.56 T is the
  counter-rotating TE25,9, 0.4 percent below TE28,8 in frequency: 26.9 A,
  below the 40 A beam (TE28,8's own is 20.2 A). Linear start currents cannot
  say whether TE28,8, once oscillating, suppresses it; that is P3's multimode
  question.
- MIT: TE19,7 (counter-rotating) is now selected. Its start current against
  TE22,6's (minima over B, both near 4.48–4.50 T):

| rb/a | V-2003 TE22,6 | V-2003 TE−19,7 | V-2005 TE22,6 | V-2005 TE−19,7 | ratio (both) |
|---|---|---|---|---|---|
| 0.46 | 10.97 A | 6.75 A | 9.30 A | 5.72 A | 0.62 |
| 0.48 | 6.72 | 5.20 | 5.70 | 4.40 | 0.77 |
| 0.50 | 5.15 | 5.30 | 4.37 | 4.49 | 1.03 |
| 0.52 | 5.20 | 8.03 | 4.41 | 6.81 | 1.55 |

The couplings cross near rb/a = 0.5, as in Choi's Fig. 9. But the check that
TODO set, TE19,7 below TE22,6 at rb/a 0.48 for V-2003 and **not** for V-2005,
is not met: the ratio is the same in both cavities to two decimals. The
coupling sets it, and each cavity changes both modes' start currents alike.
No linear start-current check can therefore separate the cavities. Choi's
V-2005 keeping TE22,6 has to come from the start-up path (α(V) during the
voltage rise, Fig. 10) and nonlinear competition, which is P3 step 3.

## P3 step 2: multimode core (2026-12-25, `timedep.run_modes`)

**Model.** Each mode keeps the P2 field equation with its own carrier, radiation
ends, wall loss and normalised current K_k, on the operating mode's z grid
(`setups_for`; other modes solved in the same cavity by `chain.cavity_mode`).
The electrons are the operating mode's ensemble, with phases taken against the
first mode's carrier. Mode k's field reaches an electron as

  A_k(ζ) (s_k/s_0) e^{i(ℓ_k ψ − Θ_k − (Δ_k − Δ_0) ζ)},

where:
- ψ is the azimuth of the electron's guiding centre, and ℓ = m − n
  (co-rotating) or −(m + n) (counter-rotating), from Graf's addition theorem;
- Θ_k = ∫(ω_k − ω_0) dt is the beat between the carriers;
- (Δ_k − Δ_0) ζ is the part of the beat that accumulates in transit. It is
  not small: W7-X's TE28,8 and TE25,9 are 0.56 GHz apart, about 1 rad over
  the 0.27 ns transit;
- s_k/s_0 converts the ζ scale.

Mode k is driven by K_k ⟨c e^{−i(…)}⟩. The modes' amplitudes already carry
their coupling factors, so the drive is a plain sum. Energy closes per mode
and in total: the beam's power equals the sum given to the modes within 1e-3.

**Guiding-centre angles.** The beam is repeated at N evenly spaced ψ. Over N
angles Σ e^{idψ} vanishes unless N divides d, so the cross terms between modes
of different ℓ cancel up to order N − 1 in the fields, as for a beam uniform
in ψ. Cross-saturation (|A_j|² acting on mode i) does not depend on ψ and is
kept. N is the smallest prime from 7 that divides no difference of the ℓ
(`default_angles`). Two measurements set the choices:
- **5 angles:** an established TE25,9 (peak 0.07) held a suppressed TE28,8 at
  1e-5, the fifth-order term (0.07⁵ ≈ 2e-6). With 7 angles it decays.
  W7-X's competition outcome is the same at 7 and 11 angles (TE28,8 at
  0.6802 MW in both).
- **Entry phases:** each beamlet's phases are taken relative to the
  *strongest* mode's field as that beamlet sees it, so for that mode the
  beamlets are exact rotated copies and its current cancels exactly in the
  other modes' sources. A common phase set leaks: the discrete ensemble is
  not rotation symmetric, and the leak pulled a dead mode's carrier onto the
  live one's frequency. Phases following the first rather than the strongest
  mode still held TE28,8 at 3e-4 under TE25,9 with 64 phases.

Carriers of modes below 1e-3 of the strongest are not updated: a suppressed
mode's phase follows its forced response, not a frequency.

**Checks.**

| Check | Result |
|---|---|
| One mode, one angle, against P2's `run` | identical, bit for bit |
| One mode, 7 angles against 1 | equal to 1e-10 (exact copies) |
| TE28,8 with TE29,8, which cannot start at 5.60 T | TE29,8 decays; TE28,8 within 2e-3 of its run alone |
| TE25,9 alone, 5.60 T, current ramp to 40 A | 0.55 MW |
| TE28,8 and TE25,9 from equal seeds | TE28,8 takes the beam (0.680 MW, as alone); TE25,9 grows to about 5e-3, then decays to round-off once TE28,8 saturates (about 40 ns) |
| TE25,9 established, TE28,8 seeded | TE25,9 keeps the beam, TE28,8 decays: hysteresis, the established mode holds |

The record `timedep/mugs4_p3_w7x_competition.toml` (7 angles of 128 electrons,
73 s) gives TE28,8 0.680 MW at 140.28865 GHz, TE25,9 at 1e-16.

**Not yet.**
- **Voltage ramps with several modes:** step 3 needs them, as Choi's start-up
  follows α(V).
- **Relativistic electrons:** the RF magnetic term uses each mode's dA/dζ_k
  without the beat's own z derivative, and the operating mode's Bessel
  factors. Both are small against the drive, but neither is measured yet.
- **Cost:** N times the electrons, so two modes cost about 7 times P2.


## P3 step 3: mode map, first points (2026-12-26, in progress)

**Inputs.** The measured map is anderson2004psfc Fig. 3 (V-2003, 96 kV, 40 A),
digitised as the lower and upper cathode-field limit of each mode at each
cavity field. It agrees with Choi 2005 Fig. 5's lines within 2 mT
(NOTES_ANDERSON_2004). Scoring grid: the middle of each mode's range,
42 points (TE22,6 12, TE20,7 10, TE21,6 7, TE19,7 7, TE23,6 6).

The beam at a point comes from the adiabatic invariant (`modemap.params_at`),
anchored at the best TE22,6 point with EGUN α 1.45 (decision 2026-12-26). The
start-up is a voltage rise 60 → 96 kV over 300 ns at 40 A, then a 150 ns hold.
`run_modes(gun=)` is new; the diode gun's α(V) reproduces Fig. 8, 0.85 at
66 kV against 0.84 measured. Modes: TE22,6, TE21,6, TE23,6, TE-20,7 and
TE-19,7, which are exactly `competitor_candidates`' first four, and the map's
modes. 8 phases per spread class (200 electrons), 11 guiding-centre angles,
about 5–7 minutes a point on one core.

**First eight runs** (P = final power in MW: TE22,6 / TE21,6 / TE23,6 /
TE-20,7 / TE-19,7):

| Point (T, T) | α | Measured | MUGS at 96 kV | History |
|---|---|---|---|---|
| 4.3636, 0.1850 | 1.46 | TE22,6 | TE21,6 0.56 | TE22,6 to 1.23 MW at 85 kV, stops at 90 kV |
| 4.3921, 0.1845 | 1.50 | TE19,7 | mixed 0.17 / 0.53 / 0.10 | TE22,6 1.70 MW at 96 kV, then lost in the hold |
| 4.4209, 0.1925 | 1.24 | TE22,6 | **TE22,6 1.40** (pure) | |
| 4.4971, 0.2047 | 1.02 | TE23,6 | TE21,6 0.03 | TE23,6 to 0.38 MW at 78 kV, stops at 81 kV |

The same beams with the cavity field 34 mT higher (MUGS's known TE22,6 fold
offset, P2 above):

| Point + 34 mT | Measured | MUGS at 96 kV | History |
|---|---|---|---|
| 4.3976, 0.1850 | TE22,6 | mixed 0.26 / 0.48 / 0.10 | TE22,6 1.70 MW to 360 ns, then lost at its fold |
| 4.4072, 0.1933 | TE21,6 | none | TE22,6 to 1.18 MW at 91 kV, then stops |
| 4.4261, 0.1845 | TE19,7 | none (0.02 TE21,6) | TE-20,7 to 1.08 MW at 78 kV, stops at 84 kV |
| 4.5311, 0.2047 | TE23,6 | TE22,6 0.60 | TE23,6 to 0.50 MW at 85 kV, stops at 91 kV |

More electrons: at 4.3976 T, 16 and 32 phases per class end with the same
mix as 8, within about 10 percent per mode (32 phases: 0.26 / 0.47 / 0.09).
So the late takeover is not sampling noise. At 4.3921 T, 32 phases also end
in TE21,6, but at 0.19 MW against 0.53, with TE22,6 gone and a balance error
of 0.28: the run is still in its transient at 450 ns, so the powers there mean
nothing yet.

**What this says so far.**
- During the rise the sequence is physical and matches Fig. 8. Raising V
  lowers the cyclotron frequency, so the tube moves to lower-frequency
  modes: TE23,6 → TE22,6 → TE21,6.
- MUGS's map is shifted to higher cavity field. That is the known offset at
  TE22,6's fold, 22–33 mT. At this region width, about 30 mT, the offset
  alone moves most points into a neighbouring mode: 1 of 4 raw.
- A constant shift does not fix it (0 of 4). TE23,6 at α 1.0 needs more than
  +34 mT to survive to 96 kV. The offset check below shows this comes from
  TE23,6 alone, not from a trend in α.
- TE-19,7 never ran in any of the eight runs, at the TE19,7 point or
  elsewhere. (These runs had no noise floor; with one it does run, see "Three
  checks", 2026-12-27.)
- At points near a fold, 450 ns is too short for the end state to settle.

### Offset check: MUGS-3 folds against the measured low-field edges (2026-12-26)

Where the measured band rises with cavity field, as TE22,6's does, a mode's
upper cathode-field limit at a column is its low-field edge at that cathode
field. For each such point: the beam from `modemap.params_at`, then MUGS-3's
steady branch for that mode (the chain's selfconsistent stage with the mode
as operating mode; co-rotating modes only), and its lower end, the fold. Δ is
the normalised detuning 2(1 − Ω/ω)/β⊥². About 15 s a point.

| Mode | Edge (T) | α | MUGS fold (T) | Offset (mT) | Δ measured | Δ MUGS fold |
|---|---|---|---|---|---|---|
| TE22,6 best point | 4.3638 | 1.45 | 4.3968 | +33 | 0.61 | 0.53 |
| TE22,6 | 4.3636 | 1.41 | 4.4004 | +37 | 0.62 | 0.54 |
| TE22,6 | 4.3828 | 1.28 | 4.4160 | +33 | 0.62 | 0.54 |
| TE22,6 | 4.4017 | 1.18 | 4.4376 | +36 | 0.62 | 0.53 |
| TE22,6 | 4.4209 | 1.12 | 4.4489 | +28 | 0.60 | 0.52 |
| TE22,6 | 4.4398–4.4686 | 1.08–1.05 | 4.457–4.469 | +17 → 0 | 0.56–0.50 | 0.52–0.50 |
| TE23,6 best point | 4.4778 | 1.08 | 4.5661 | +88 | 0.79 | 0.54 |
| TE23,6 | 4.4782, 4.4875 | 0.98 | 4.595, 4.599 | +117, +112 | 0.86, 0.84 | 0.51, 0.50 |
| TE23,6 | 4.4971–4.5259 | 0.93–0.91 | no branch | | 0.86–0.78 | |

- **TE22,6:** the fold sits 28–37 mT above the measured edge, nearly the
  same from α 1.45 down to 1.12: a constant gap in Δ, 0.61 against 0.53. It
  does not grow as α falls. At the high-field end the gap closes, but there
  the edge borders TE23,6, so competition sets it there, not the fold. MAGY's
  curve in Fig. 5 starts at about 4.36 T at α 1.43, so at the same nominal
  beam and field this is a MUGS-against-MAGY difference. How MAGY's field, α
  and depression were set is not known. The measured edge itself carries the
  field calibration, about ±1 percent or ±44 mT (research/NOTES_TAX_2013.md).
- **TE23,6 is the outlier:** 88–117 mT, Δ 0.79–0.86 against 0.51–0.54, and
  above 4.497 T no steady state at all at the scaled α (0.91–0.93). For
  TE23,6 to run where it was measured, MUGS would need about α 1.45 there.
  The adiabatic scaling gives 1.0–1.08, and Fig. 6's EGUN 1.20 and probe 1.04
  at 4.46 T are no higher.
- **TE21,6:** its upper cathode limit is flat or falling, so it is not a
  field edge. Not used.
- **Depression:** taking it out moves the TE22,6 fold up, from 4.397 to
  4.430 T (half of it: 4.414 T). Closing the gap would need the cavity
  energy about 4–5 kV lower than MUGS's 96 kV − 5.5 kV, not higher.
- **Sizes of other known effects on TE22,6's fold:** relativistic electrons
  −8 mT, α read as the gun's value before depression −9 mT, both together
  −16 mT (fine-step values, "Review" below); B(z) +2 mT (P1); time
  dependence none (P2).


### TE23,6 (2026-12-26)

The question: why does TE23,6's fold sit 88–117 mT above its measured edge,
against TE22,6's 28–37 mT?

**Not velocity spread.** 5 percent instead of 2.5 percent moves either fold
by 4 mT at most.

**Not the electron model.** Relativistic electrons move TE22,6's fold by
−8 mT (α 1.45) and TE23,6's by −8 mT (α 1.08). (Fine-step values,
2026-12-26; the chain gave −2 and −6 mT because it stopped early.)

**Not the cavity or the coupling.** Anderson's Fig. 8 draws his linear theory
(Gaussian field profile, 40 A, B = 4.4 T) as start-oscillation curves in the
α–voltage plane. They are vector paths: the curves' lowest points are TE23,6
α 0.76 at 68 kV, TE22,6 0.84 at 84 kV and TE21,6 0.95 at 99 kV, and the
curves cross at about 74.5 and 90.5 kV. MUGS-2's start currents on the same
plane (preset cavity, beam radius 10.1 mm), without the space-charge
depression, have their lowest points at about 68, 84 and 100 kV, and α 0.8
for each. With the depression they move about 5 kV higher. So the voltages
agree for all three modes, TE23,6 included, if his "beam energy" leaves out
the depression. The α values do not: his minima rise from 0.76 to 0.95,
MUGS's stay at 0.8. Both are fixed-profile theories, so this checks the
resonance condition and roughly the couplings, not the start currents of the
real, open cavity.

**Not the cathode-field scaling of α.** Fig. 8 is a voltage scan at a fixed
4.4 T with α measured by the probe at each voltage (0.84 at 66 kV to 1.20
at 96 kV). MUGS, five modes, the diode gun's α(V) through 1.2 at 96 kV
(which reproduces the measured α(V)), 60 → 100 kV over 800 ns and back down:

| Scan | MUGS | Measured (Fig. 8) |
|---|---|---|
| Rising, α(96 kV) 1.20 | TE23,6 only at 60–67 kV (0.04 MW), TE22,6 72–92 kV, TE21,6 from 93.5 kV | TE23,6 66–77 kV, TE22,6 81–96 kV, TE21,6 at 99.6 kV |
| Falling, 1.20 | TE21,6 from 100 down to 79 kV, then weak TE22,6 near 65 kV | |
| Rising, 1.32 | TE22,6 60–95 kV, TE21,6 from 97 kV | |

With the measured α, MUGS switches TE22,6 → TE21,6 about 5 kV too early.
At fixed voltage that is about 35 mT in field, the same as TE22,6's fold
gap in the map. It switches TE23,6 → TE22,6 about 9 kV too early, about
65 mT, and barely runs TE23,6 at all. So the larger gap at low α appears with
measured α too: it is MUGS's, not the cathode-field scaling's.

**Power is right.** At the TE23,6 best point (α 1.08 by the scaling), MUGS's
TE23,6 branch peaks at 1.09–1.10 MW, efficiency 0.30. Fig. 5 measures
1.1 MW, 0.29. Only the position is off. For the fold to reach the measured
edge, α would have to be above 1.6, and the power would then be 1.8 MW.

**Where that leaves it.** MUGS's resonance voltages match Anderson's theory,
and its peak power at TE23,6 matches the measurement. What differs is where
the high-power branch ends. MUGS's folds sit at a smaller detuning than the
experiment's mode edges: Δ 0.53 against 0.61 for TE22,6 at α 1.1–1.45, and
the gap grows below α 1.1, as in TE23,6 and in Fig. 8's low-voltage end.
MAGY's TE22,6 curve (Fig. 5) starts at the measured edge at α 1.43. In MUGS,
TE22,6 has almost no hard-excitation region: the high-power branch ends where
the self-consistent start current reaches 40 A ("Review" below).

### The fold: beam-shaped field against the fixed profile (2026-12-26)

The beams are the best points' (`modemap.params_at`). MUGS-2 is the
fixed-profile closure (`interaction.closure_roots`, 1 mT grid); MUGS-3 is
the chain's selfconsistent stage.

| Mode | α | MUGS-2 fold | MUGS-3 fold | Measured edge | MUGS-2 peak | MUGS-3 peak |
|---|---|---|---|---|---|---|
| TE22,6 | 1.45 | 4.4008 T | 4.3968 T | 4.3638 T | 1.54 MW | 1.70 MW |
| TE23,6 | 1.08 | 4.5358 T | 4.5661 T | 4.4778 T | 0.88 MW | 1.10 MW |

- **The beam-shaped field is not the cause.** It moves TE22,6's fold by
  −4 mT. It moves TE23,6's by +30 mT, away from the measurement: with the
  cold profile TE23,6's gap is 58 mT, not 88.
- **The fold is numerically converged.** 256 electrons at 20 steps per unit
  give the same ratio η⊥I/F² as 64 at 10, to 0.003. TE22,6's high-amplitude
  solution reaches η⊥I/F² = 1 at 4.400 T (Δ 0.526) and falls to 0.57 by
  4.380 T.
- **Withdrawn: the second self-excitation zone.** An earlier version of this
  note reported a zone below each fold where the start current drops under
  40 A again (TE22,6, 4.354–4.389 T) or nearly so (TE23,6, 4.43–4.47 T).
  Those were MUGS-2's fixed-field start currents. With the field shaped by
  the beam there is no such zone ("Review" below).
- **MUGS-2's fold against current** (fixed profile, effective current
  scaled): ×1.25 4.390 T, ×1.5 4.384 T, ×2 4.324 T, ×3 4.310 T. With the
  profile stretched in ζ at the same current: ×1.1 4.408 T, ×1.2 4.318 T. The
  drop of about 80 mT was read as the branch merging with the second zone. A
  rerun (1 mT grid, chain 0.9.0) gives the same folds up to ×1.5, but 4.373 T
  at ×2 and 4.309 T at ×3. The drop is a fixed-profile result; MUGS-3 is not
  yet followed reliably at those currents ("Review").
- **The coupling cannot supply it.** The beam radius, 10.1 mm, sits at
  TE22,6's coupling peak: 9.6, 9.8, 10.4 and 10.6 mm give 0.81, 0.93, 0.90
  and 0.74 of the effective current.

**Reading** (rewritten 2026-12-26). The fixed profile does not explain the
gap, and neither does the coupling. The earlier reading, that each branch stops
just short of a second zone that the tube reaches, is withdrawn with the zone.

### The fold against the cavity profile (2026-12-26)

Variants of the digitised V-2003 wall (`ANDERSON_2004_FIG2`: 16 mm straight
section, downtaper from z 10 mm, uptaper from z 38 mm), each rescaled in
radius so that TE22,6 stays at 110.0816 GHz. MUGS-3 folds at the best points'
beams: TE22,6 at α 1.45, TE23,6 at α 1.08.

| Wall | Q (TE22,6) | TE22,6 fold | TE23,6 fold |
|---|---|---|---|
| digitised (preset) | 924 | 4.4005 T | 4.5661 T |
| straight section +1 mm | 1030 | 4.3936 T | 4.5589 T |
| straight section +2 mm | 1145 | 4.3968 T | 4.5526 T |
| uptaper rise ×1.5 | 1008 | 4.3950 T | 4.5615 T |
| uptaper rise ×0.6 | 785 | no branch found | 4.5724 T |
| downtaper drop ×0.7 | 997 | 4.3957 T | 4.5616 T |
| downtaper drop ×1.4 | 866 | 4.3986 T | 4.5721 T |
| V-2005 wall (`CHOI_2006_FIG2`) | 833 | 4.3993 T | 4.5706 T |
| measured edge (V-2003; V-2005 the same, choi2005iter120 Fig. 3) | 935 (paper's cold-cavity value, not measured) | 4.364 T | 4.478 T |

The preset's TE22,6 fold here, 4.4005 T, differs from the 4.3968 T of the two
tables above for the same beam. The cause is not known; the chain's branch
end can stop early ("Review" below), so differences of a few mT between rows
mean little.

**The profile is probably not the lever.** Over Q 785–1145, with straight
sections, uptapers and downtapers well outside the digitising error, TE22,6's
fold stays within 4.393–4.401 T and TE23,6's within 4.553–4.572 T, against
gaps of about 33 and 88 mT. The V-2005 wall gives the same fold as V-2003, and
the measurements put both at 4.36 T. One case (uptaper rise ×0.6) found no
TE22,6 branch and is open.

### Review: start currents, folds and what is left (2026-12-26)

Run on `main` at e4dbb16 (chain 0.9.0) with the best points' beams
(`modemap.params_at`), cold beam, 40 A unless stated.

**Self-consistent start currents.** `interaction.start_current_amps` keeps the
cold field shape, which over-weights the forward lobe in an open cavity
(research/NOTES_LINEAR_START.md). TE22,6, α 1.45:

| B | Fixed field (MUGS-2) | Self-consistent (`linear.py`) | MUGS-3 tracking |
|---|---|---|---|
| 4.355 T | 31.8 A | 58.7 A | 58.9 A |
| 4.370 T | 18.5 A | 65.1 A | 65.1 A |
| 4.385 T | 24.5 A | 50.5 A | 50.4 A |
| 4.400 T | no start | 36.6 A | 36.5 A |

- TE22,6 cannot self-start at 40 A anywhere from 4.30 to 4.395 T: the start
  current is 57 A or more up to 4.3775 T. At the measured edge, 4.364 T, it
  is about 67 A.
- TE23,6 (α 1.08) needs 126–143 A at 4.43–4.46 T, where the fixed field gave
  about 42 A at its lowest, and about 100 A at the measured edge, 4.478 T.

**The fold follows the start current.** MUGS-3, TE22,6, with the depression
held fixed:

| Current | Start current reaches it at | Chain's fold |
|---|---|---|
| 40 A | 4.3960 T | 4.3968 T |
| 45 A | 4.3905 T | 4.3914 T |
| 50 A | 4.3855 T | 4.3859 T |
| 55 A | 4.3806 T | 4.3823 T |
| 60 A | 4.3757 T | 4.3786 T |

- So the high-power branch ends almost where soft excitation ends. Following
  the high-power state down in current at fixed field gives the same picture:
  it needs 45–56 A between 4.395 and 4.380 T. No detached branch at 40 A was
  found there; below 4.379 T the search lost the branch.
- Above 60 A the chain's branch end is erratic (4.351–4.382 T), so whether
  the fold jumps at higher current is open.
- TE23,6 is different. Its start current is below 40 A from about 4.53 T, but
  its high-power branch ends at 4.566 T. Below that, runs from a small seed
  reach only 2–8 kW. A time-dependent sweep down (0.11 mT/ns) also loses the
  high-power state, near 4.562 T.

**The chain's fold can stop early.** Small changes of α move it by up to
about 10 mT (relativistic: 4.3843, 4.3946 and 4.3805 T at α 1.50, 1.55 and
1.58), and at some α it is further off. It is an upper limit on the fold.
Following the branch in steps of 1 mT, halved at each failure down to about
0.1 mT (`tools/fine_fold.py`, about 6 minutes), gives:

| Mode, electrons | α as cavity value (after depression) | α as gun value (before) |
|---|---|---|
| TE22,6 slow | 4.3957 T (+32 mT) | 4.3868 T (+23 mT) |
| TE22,6 relativistic | 4.3873 T (+24 mT) | 4.3794 T (+16 mT) |
| TE23,6 slow | 4.5660 T (+88 mT) | 4.5557 T (+78 mT) |
| TE23,6 relativistic | 4.5584 T (+81 mT) | 4.5471 T (+69 mT) |

In brackets: above the measured edge (4.3638 and 4.4778 T). Cavity α:
TE22,6 1.450 and 1.609, TE23,6 1.082 and 1.144.

**The linear match with MAGY needs redoing.** NOTES_ANDERSON_2005 compares
fixed-field minima with MAGY's Fig. 4-5 (read by eye, ±10 mT). TE22,6 at
α 1.435 and 10.5 mm:

| | No depression | Depression 5.0 kV |
|---|---|---|
| fixed field | 4.533 T, 5.7 A | 4.498 T, 5.6 A |
| self-consistent, nearest minimum | 4.553 T, 8.2 A | 4.518 T, 8.0 A |
| MAGY | about 4.52 T, 6 A | (depression not stated) |

The self-consistent curve has several minima, and matching one to MAGY's is a
judgement. If the match is right, the field fits only with the depression.

**What is left.**
- **TE22,6:** the gap to the measured edge is 16–32 mT, depending on α's
  convention and the electron model. The ±44 mT field calibration covers it.
  It does not by itself explain the difference from MAGY.
- **TE23,6:** 69–88 mT. No common shift of field or energy fixes both modes: a
  pure energy offset would need about 5 kV less cavity energy for TE22,6,
  and would shift TE23,6 by the same fraction (38 mT). This is the real test
  of any explanation.
- Missing physics is therefore not established for TE22,6, and is a candidate
  for TE23,6. The field in the tapers as several coupled radial modes (MAGY)
  is still untested.

**Next.**
1. Done in chain 0.9.1, below: make the chain's branch end robust.
2. Done 2026-12-27 (NOTES_ANDERSON_2005): redo the MAGY start-current comparison for all
   three modes.
3. Get MAGY's inputs: α convention, depression, B(z), field scaling. The
   thesis (`anderson2005phd`) does not state the depression; `choi2004magy`
   may. Do this before building coupled radial modes.

### The branch end in the chain (2026-12-26, chain 0.9.1)

The chain's fold above could stop early. It now follows the branch along itself
(pseudo-arclength continuation, `selfconsistent.trace`): B is an unknown like
the frequency and the amplitude, so the steps do not fail where the branch turns
back. MIT TE22,6, 96 kV, 40 A, cold beam, slow electrons:

| α | End before | End now | Best power before | Best power now |
|---|---|---|---|---|
| 1.20 | 4.4237 T | 4.4212 T | 1.360 MW | 1.354 MW |
| 1.35 | 4.4043 T | 4.4032 T | 1.562 MW | 1.597 MW |
| 1.50 | 4.3936 T | 4.3925 T | 1.779 MW | 1.779 MW |
| 1.575 | 4.3886 T | 4.3883 T | 1.854 MW | 1.851 MW |
| 1.675 | 4.3862 T | 4.3850 T | 1.888 MW | 1.885 MW |
| 1.70 | 4.4063 T | 4.3850 T | 1.812 MW | 1.889 MW |

- **Relativistic electrons**, α 1.50, 1.55, 1.58: 4.3840, 4.3815, 4.3804 T
  (before: 4.3843, 4.3946, 4.3805 T).
- **The fold is not numerical.** At α 1.45 it lies at 4.3957 T, within 0.04 mT,
  for 128 to 2048 electrons and 3 to 12 steps per unit ζ, and with 2048
  electrons the trace goes round it. The ends agree with `tools/fine_fold.py`
  within about 0.5 mT. The gaps to the measured edges in the table above stand.
- **Higher current: no jump.** From 40 to 70 A the end falls smoothly, 4.3957,
  4.3900, 4.3853, 4.3807, 4.3770, 4.3739, 4.3706 T in steps of 5 A. The erratic
  values above 60 A were the search. At 70 A the efficient branch lies between
  two folds, 4.371 and 4.403 T.
- **Two sheets meet at the fold**, and a start value can land on the less
  efficient one (α 1.375). The chain now looks for the other one there.
- **Presets.** Power at the stated field is unchanged, and the best power moves
  by at most 0.5 percent. The end moves by at most 5 mT (KIT 238 GHz,
  0.05 percent).
- **Cost.** The stage takes longer for most presets, up to about twice, because
  more states are carried to the velocity spread. The slowest preset takes about
  as long as the slowest did before.
- **Left.** α 1.625 ends about 1.5 mT above its neighbours. The trace needs 256
  electrons: with 128 it stalled once in 24 cases.

## P3 step 4: Schlaich's EURIDICE start-up of W7-X SN6 (2026-12-26)

**The scenario** (schlaich2015timedependent Sections 3.3.3–3.3.5, read in full
2026-12-26; research/NOTES_SCHLAICH_2015.md for the thesis). KIT simulated the
measured SN6 voltage sweep with five codes, each point with a start-up ramp:
- V_cath from 25 kV over 2 µs to the flat top, then held to 2.5 µs; the
  current follows the Schottky effect.
- The sample point: V_b 77.0 kV (V_cath 82.3 kV), 41.7 A, α 1.34, rms α
  spread 8 percent, the cavity field as MAGGEN gives it (5.604 T on the axis
  of Fig. 3.3), no tuning.
- Mode list (Table 3.2): every mode with relative coupling at least 0.6 in
  the cavity and cut-off 125–155 GHz, less those that ran as "pathological"
  waves far from cut-off; 21 modes with TE28,7 co, which EVRIDIKI keeps and
  SELFT drops.
- KIT's minus sign is MUGS's co-rotation: KIT's TE−28,8 is MUGS's TE28,8 co.

Results (digitised, `data/reference/schlaich2015_startup.csv`,
`tools/digitise_schlaich2015_startup.py`):
- EVRIDIKI (Fig. 3.6): TE28,8 co alone at the end, 753 kW, 140.304 GHz.
- SELFT (Fig. 3.5): TE28,8 co alone at the end, 763 kW, 140.276 GHz.
- The measured frequency is 140.297 GHz, and the cavity-power corridor is
  711–820 kW.

**Inputs in MUGS** (`tools/schlaich2015_startup_run.py` →
`timedep/manual/mugs4_p3_w7x_schlaich_startup{,_spread}.toml`):
- **Current:** ln I = a + b √V fitted to the measured sweep (Schottky;
  residual 0.05 A), scaled by 1.020 to the 41.7 A the text gives at this
  point: 29.7 A at 25 kV.
- **α:** `DiodeGun` with p⊥ ∝ V^k. With k = 1 (fixed coils) α rises too
  slowly: 1.146 at 71.7 kV against ESRAY's 1.053. ESRAY's α and beam voltage
  along the whole sweep give k = 1.267, to 0.15 percent. The depression from
  MUGS's formula, scaled to the 5.3 kV at the anchor, matches ESRAY's within
  0.4 kV over the sweep. Outside the sweep (below 70 kV) both are
  extrapolations.
- **Ramp:** V_cath linear in time (the thesis gives only the end points).
- **Beam and grid:** cold beam, 64 electrons per beamlet, 31 guiding-centre
  angles, uniform 5.604 T.

**What `timedep` needed** (all in `run_modes` and its builders):
- **Modes with the same ℓ.** Table 3.2 has three such sets among the
  co-rotating modes: TE28,8 and TE28,7 (ℓ 27); TE29,8, TE29,9 and TE29,7;
  TE30,9 and TE30,8. `default_angles` refused them, saying their coupling
  would depend on the beam's ψ distribution. It does not: a beamlet at ψ sees
  every mode of one ℓ with the same e^{iℓψ}, so their cross terms are the
  same at every ψ, for any distribution. Now allowed. N is chosen from the
  non-zero differences of ℓ (31 here). Tested: TE28,8 with TE28,7 gives the
  same fields with 1 and 7 angles (1e-9), and TE28,7 moves.
- **A noise floor** (`floor_w`, 10 W per mode). A mode that decays through
  the first microsecond (ω/2Q ≈ 5e8 s⁻¹, so about e^{−500}) ends at
  round-off and can never start. EURIDICE's modes sit at a 10–100 W floor
  (Fig. 3.6). A mode below the floor is rescaled to it, the previous step
  with it, so BDF2 sees no jump.
- **The grid in z.** MUGS-3 sets its grid in ζ, and dζ/dz ∝ β⊥². At 25 kV
  (α 0.4) that gave 17 nodes over the cavity, coarser than a wavelength, and
  the field equation diverged. Rebuilt setups now never get a coarser z grid
  than the preset beam's (`_no_coarser`), so 217 nodes throughout. The P2
  and P3 tests pass unchanged. Ramps that start below the preset (the P2
  voltage start-up from 70 kV, the mode-map rises from 60 kV) now start on a
  slightly finer grid; their records were not rerun.
- **`rebuild_tol`.** A rebuild of 21 modes takes about 2 s. With 1e-3 there
  are about 1200 on this ramp, and each moves Δ by about 1e-3.

**Linear start currents along the ramp** (`linear.py`, cold beam, 21 modes):
- Nothing reaches the beam current below V_cath ≈ 66 kV (1430 ns).
- At 66 kV, TE28,8 co (21 A against 38.5), TE28,8 counter and TE29,8 co
  start together.
- From 78 kV TE27,8 co and counter have the lowest start currents (10–15 A).
  TE28,8 is the established mode there, and it holds.
- TE29,8 co needs 45–64 A at 54–62 kV, against a 36–37 A beam.

**Result** (cold beam, floor 10 W; 95 min on one core in the Claude
workspace):

| | MUGS-4 | EVRIDIKI | SELFT | measured |
|---|---|---|---|---|
| End mode | TE28,8 co alone | TE28,8 co | TE28,8 co | (one mode) |
| End power | 798 kW diffracted (807 kW given by the beam) | 753 kW | 763 kW | 711–820 kW (corridor) |
| End frequency | 140.2875 GHz | 140.304 GHz | 140.276 GHz | 140.297 GHz |
| TE28,8 passes 10 kW | 1259 ns (V_cath 61.1 kV) | 1400 ns | 1200 ns | – |
| 100 kW | 1598 ns | 1610 ns | 1460 ns | – |
| 600 kW | 1899 ns | 1930 ns | 1870 ns | – |
| Strongest transient | TE29,9 co 11.6 kW (1586 ns), TE29,8 co 8.8 kW (1659 ns) | TE29,8 co 36 kW (1350 ns) | TE26,9 counter 6.6 kW (1119 ns), TE29,8 co 5.8 kW (973 ns) | – |

Remaining neighbours at the end: TE28,7 co 1.2 kW, all others below 0.5 kW.
Energy balance at the end: the beam gives 814.6 kW, against 797.4 kW
diffracted plus 12.1 kW ohmic (0.6 percent).

- **The end state is reproduced.** The power is inside the measured corridor
  and 4.6 percent above SELFT (6.0 above EVRIDIKI). The frequency is 9.5 MHz below the measurement
  and inside the 20 MHz band the thesis uses for its codes (−16.5 MHz from
  EVRIDIKI, +11.5 from SELFT).
- **TE28,8's rise along the ramp** lies inside the band of KIT's two codes at
  every level from 10 to 600 kW. The two codes are 140–200 ns apart; MUGS is
  closer to EVRIDIKI from 100 kW up.
- **The transients are code-dependent.**
  - All three codes have neighbours at a few to a few tens of kW, TE29,8 co
    among them.
  - SELFT and EVRIDIKI disagree on which neighbours and when: SELFT's peak
    near 1 µs, EVRIDIKI's 36 kW TE29,8 at 1350 ns.
  - MUGS's TE29,8 comes after TE28,8 has started, not before. The linear
    start currents agree: TE29,8 cannot start below about 66 kV at this beam.
- **A weak early state.** From 1230 to 1450 ns (60–66 kV) TE28,8 runs at
  12–18 kW at 140.51–140.38 GHz, with TE28,7 co (same ℓ) at 3.5–5 kW. It
  then grows on the normal branch. This is where the thesis's SELFT+ run had
  TE28,7 frequency-locked to TE28,8. Here it leaves no trace at the end
  (TE28,7 1.2 kW).
- **The noise floor matters little.** At 100 W instead of 10 W, the end is
  813 kW given, 140.2875 GHz. TE28,8 passes 10 kW at 1214 ns instead of
  1259 ns, and the transients reshuffle (TE29,8 co 15.7 kW at 1784 ns).

**Criterion.** PROJECT.md asked for one published start-up scenario
"reproduced" with no tolerance. Approved 2026-12-26 (PROJECT.md decision log):
1. the same end mode, alone (others below 1 percent);
2. end power inside the measured corridor and within 10 percent of both KIT
   codes;
3. end frequency within 20 MHz of both codes and of the measurement;
4. TE28,8's 10, 100 and 600 kW times inside the band spanned by SELFT and
   EVRIDIKI.

The transients are reported, not scored: KIT's own two codes disagree on
them. The cold run meets 1–4.

**The 8 percent α spread** (2026-12-27, EliteDesk, chain 0.9.1).
`timedep/manual/mugs4_p3_w7x_schlaich_startup_spread.toml` (δv⊥/v⊥ = 0.0286,
16 phases per class), as EVRIDIKI and SELFT have it, run beside the cold file
on the same checkout. Read from the records (last step unless stated):

| | cold, 0d41a7623d659fe6 | spread, 49dc7b9669b20a36 | EVRIDIKI | SELFT | measured |
|---|---|---|---|---|---|
| Given by the beam | 797.8 kW | 799.1 kW | | | |
| Diffracted | 791.2 kW | 787.2 kW | 753 kW | 763 kW | 711–820 kW |
| Diffracted, last 500 ns | 788.3–799.3 kW | 787.2–793.0 kW | | | |
| Ohmic | 12.1 kW | 11.9 kW | | | |
| Frequency | 140.28776 GHz | 140.28721 GHz | 140.304 | 140.276 | 140.297 |
| TE28,8 share at the end | 99.65 % (TE28,7 0.35 %) | 99.82 % (TE28,7 0.17 %) | | | |
| TE28,8 passes 10 / 100 / 600 kW | 1259 / 1598 / 1899 ns | 1257 / 1599 / 1906 ns | 1400 / 1610 / 1930 | 1200 / 1460 / 1870 | |
| Run time | 6447 s | 32276 s | | | |

**Both records meet the approved criterion:**
1. TE28,8 co alone; the next mode, TE28,7 co, is 0.17–0.35 percent.
2. Diffracted power inside the corridor; 3.2–5.1 percent over the KIT codes.
3. Frequency 9.8–16.8 MHz from the codes and the measurement.
4. All three rise times inside the SELFT–EVRIDIKI band.

- **The spread changes almost nothing:** 4 kW less diffracted, 0.55 MHz
  lower, rise times within 7 ns. KIT's codes have the spread; MUGS's answer
  does not depend on it at this point.
- **The cold record against the first cold run** (Claude workspace, before
  chain 0.9.1: 797.4 kW diffracted, 140.2875 GHz): 6 kW and 0.3 MHz apart,
  inside the 11 kW the diffracted power moves over the last 500 ns. Same rise
  times to the nanosecond.
- **Power balance:** at the last step the beam's power equals diffracted plus
  ohmic to 0.7 percent (cold) and 0.0 percent (spread). The records' largest
  relative error over the whole run is 0.58 (cold) and 0.61 (spread); where it
  occurs is not yet checked. It is relative to the power at that step, so a
  step at noise level, or one where the floor rescales a mode, could give it.
- **Cost:** the spread run is 5.0 times the cold run.

**Not yet.**
- An EVR− analogue (without TE28,7 co), to see whether the weak early state
  needs it.
- **B(z).** EVR-BZ and SELFT-BZ treat it; MUGS uses one field.
- **Records (R27):** the cold and spread records, run on the EliteDesk, are
  to be published.
- Where the largest energy-balance error falls in each run.
- **Tax 2013** (the MIT V-2005 start-up) stays an extra test with an open
  outcome. A first look with linear start currents (2026-12-26) found none of
  its backward-wave q ≥ 2 modes starting at 47–69 kV, and TE23,6 first, which
  was not seen (research/NOTES_TAX_2013.md).

## Three checks: FZK 140 GHz, V-2003 against V-2005, MAGY's start currents (2026-12-27)

Chain 0.9.1. Tools: `tools/multimode_checks.py`, `tools/magy_start_currents.py`. Slow
electrons; every mode has a noise floor of 10 W unless stated.

### FZK 140 GHz: mode competition sets the usable field

**Set-up.** TE28,16 with TE27,16 co, TE29,16 co, TE25,17 counter and TE26,17 counter.
50 A; p⊥ ∝ V. The voltage rises 50 → 87 kV in 300 ns, holds to 450 ns, then rises to 97 kV
at 850 ns. Cold beam, as in Kern's stability maps, or the preset's 6 percent spread.
Kern (kern1996coaxial ch. 7, read 2026-12-27 through an automated extract of the PDF, not
page by page) leaves out the 1.6 kV depression, because poor vacuum neutralised the beam.

| B | Depression | Mode at 87 kV | Power given by the beam | TE28,16 lost at |
|---|---|---|---|---|
| 5.58 T | none | TE27,16 | 1.23 MW | never ran |
| 5.59 T | none | TE27,16 | 1.06 MW | 87.0 kV |
| 5.60 T | none | TE28,16 | 1.85 MW (1.74 with spread) | 88.0 kV |
| 5.62 T | none | TE28,16 | 1.75 MW (1.68 with spread) | 90.2 kV |
| 5.64 T | none | TE28,16 | 1.52 MW | 93.0 kV |
| 5.66 T | none | TE28,16 | 1.24 MW | 95.4 kV |
| 5.59 T | 1.6 kV | TE28,16 | 1.82 MW | 88.2 kV |
| 5.62 T | 1.6 kV | TE28,16 | 1.55 MW | 91.8 kV |

- **Kern's simulation is reproduced.** At his point (5.62 T, no depression, 6 percent
  spread) MUGS gives 1.68 MW against his multimode 1.67 MW, and TE27,16 takes over at
  higher voltage, as he describes. He puts the upper edge near 87 kV; MUGS has 90 kV at
  5.62 T. The red preset row (−10 percent) is the depression, not the physics.
- **Competition does not lower the power; it sets how close to the optimum the tube can
  run.** Where TE28,16 runs alone it gives its single-mode power, but at the optimum field
  the margin to TE27,16 is only about 1 kV.
- **A 4 kV overshoot, the size Kern reports, decides it.** 87 → 91 → 87 kV, cold beam,
  1.6 kV depression: at 5.592 T (the preset's best field) TE27,16 takes over and stays when
  the voltage returns, with 0.80 MW. At 5.63 T TE28,16 survives, with 1.46 MW before and
  after.
- **Repeated at Kern's conditions (evening, no depression):** 87 → 91 → 87 kV at 5.62 T
  switches to TE27,16, which stays with 0.58 MW; at 5.63 T TE28,16 survives, 1.65 MW before
  and after. So 5.62–5.63 T is where MUGS too puts the lowest field that stands the overshoot.
- **So the +46 percent row compares different fields.** It sets MUGS's best power
  (1.71 MW out, at 5.592 T) against 1.17 MW measured at 5.63 T. At 5.63 T the preset gives
  1.34 MW out, 15 percent above the measurement (1.57 MW without the depression, 34
  percent). Kern gives window reflection and averaging over poorly reproducible pulses as
  further reasons for the low measured power.
- **The row now uses +34 percent, not +15.** Kern compares without the depression (poor
  vacuum, space charge partly neutralised), so 5.63 T with no depression is the fair case.
  Table 7.3 gives 5.63 T with the 1.17 MW, but Sec. 7.4 and Fig. 7.7 say 5.62 T, where MUGS
  gives 1.66 MW without the depression (+42 percent) and 1.50 MW with it (+28 percent). The
  excess is not explained by the field alone: Kern's own simulation is 43 percent high too.

### V-2003 against V-2005: TE19,7 appears, the cavity difference is not established

**Set-up.** The same beam in both cavities: 96 kV, 40 A, α 1.45, radius 10.02 mm, 2.5
percent spread, 60 → 96 kV in 300 ns, held to 330–450 ns; TE22,6, TE21,6, TE23,6, TE-20,7,
TE-19,7. Mode at the end:

| B | V-2003 | V-2005 |
|---|---|---|
| 4.400 T | TE19,7 (1.59 MW) | TE19,7 (1.64 MW) |
| 4.405 T | – | TE19,7; mixed at 100 W floor |
| 4.410 T | TE19,7; TE22,6 at 3 W and 100 W | TE22,6 at 3, 10 and 100 W |
| 4.415 T | TE22,6; TE19,7 at 100 W | TE22,6 |
| 4.420 T | TE22,6 (1.56 MW) | TE22,6 (1.58 MW) |

- **TE19,7 now takes the low-field edge of TE22,6,** next to its best point, as measured in
  V-2003 (choi2006v2005). It never ran in the first mode-map runs above. Those had no noise
  floor: at 4.400 T in V-2003 a floor of 10 W gives TE19,7 and no floor gives TE22,6.
  **The mode-map runs should be repeated with a floor** (`modemap.run_point` has one since
  the evening of 2026-12-27, 10 W by default).
- **The cavity difference is not established.** With a 10 W floor alone, 4.410 T looked
  like Choi's result: TE19,7 in V-2003, TE22,6 in V-2005. Another floor reverses V-2003.
  Between about 4.400 and 4.415 T the start-up noise picks the mode. TE19,7 reaches up to
  4.415 T in V-2003 and 4.405 T in V-2005, the right direction, but at 4.410–4.415 T that
  is 2 of 5 runs against 0 of 4, which chance can give.
- **At rb/a 0.48 (9.5 mm), 4.420 T, both cavities end in TE19,7** (one run each). Choi's
  linear analysis has TE22,6 first in V-2005 there.
- What would settle it: 10 or more noise seeds per point at 4.405, 4.410 and 4.415 T in
  both cavities, about 60 runs of 10 minutes.
- **The batch (2026-12-27):** `tools/mit_seed_batch.py`, 3 fields × 2 cavities × 10 draws.
  Draw 0 is the run above (every mode seeded alike, 10 W floor each); draw n > 0 draws each
  mode's floor log-uniform in 3–100 W (the floors tried here; Schlaich's EURIDICE floor is
  10–100 W) and scales its seed by 10^U(−1, 1) with a random phase, the same draws in both
  cavities. `summary` gives TE19,7's share per field and cavity with Fisher's exact test.
  Draw 0 at 4.410 T reproduces the table: V-2003 TE-19,7 1.54 MW, V-2005 TE22,6 1.22 MW
  (595 s each on one core). `modemap.run_point` now keeps a 10 W floor (`StartUp.floor_w`, PR #140).
- **Changed before any batch run (2026-12-27, late):** the hold is 150 ns, because TE22,6 lost
  1.70 MW during the hold at two points of the first map (one at about 360 ns; these runs
  ended at 330 ns). The default is draws 1–10: draw 0 raised the question, so it is no
  evidence for the answer. Each field has its own noise, the same in both cavities, so the
  fields can be pooled. The CSV has every mode's final power, and ends with less than 90
  percent in one mode are listed as mixed. **Test, fixed beforehand:** TE19,7 strongest at
  the end or not, all fields together, V-2003 against V-2005, Fisher two-sided, p < 0.05.
  With 30 runs a cavity it sees 6 against 0 or 12 against 3, not a small difference.

**Result of the seed batch (EliteDesk, 2026-12-28; `research/figures/mit_seeds_2026-12-27.csv`):
MUGS does not reproduce the measured cavity difference.** Runs ending in TE19,7:

| B | V-2003 | V-2005 |
|---|---|---|
| 4.405 T | 2 of 10 | 2 of 10 |
| 4.410 T | 1 of 10 | 2 of 10 |
| 4.415 T | 1 of 10 | 4 of 10 |
| all | 4 of 30 (13 percent) | 8 of 30 (27 percent) |

- The test fixed beforehand gives p = 0.33. The lean is the opposite of Choi's, and V-2003
  would have needed 17 of 30 against V-2005's 8. Pairs with the same noise: V-2003 alone once,
  V-2005 alone five times (p = 0.22).
- **The batch ran the tool from before PR #146:** 30 ns hold, only the winning mode's power,
  draws 1–10, 11–20 and 21–30 at the three fields. All eight V-2005 runs at 4.405 T that did
  not end in TE19,7 had 0.4–0.7 MW, so probably mixed or still changing. Three V-2003 runs
  had an energy error above 2e-3; if all three had gone to TE19,7 it would be 7 against 8.
- One beam only: α 1.45, 10.02 mm. Choi's analysis has rb/a 0.48.

### The mode map with a noise floor (2026-12-28)

`tools/mit_modemap.py`, V-2003, 42 points, 10 W floor, 150 ns hold (EliteDesk;
`research/figures/mit_modemap_floor10_2026-12-28.csv`). **12 of 42 points match, 29 percent;
the criterion is 70 percent: not met.** TE22,6 at every point would score the same.

Each point was then solved for the measured mode alone (`tools/mit_modemap_diagnose.py`:
cold beam, states above 0.2 MW, 15 mT steps):

| Measured | Match | Misses where it has no such state | Field increase it needs |
|---|---|---|---|
| TE21,6 | 7 of 7 | – | none |
| TE19,7 | 1 of 7 | 1 of 6 | 15 mT |
| TE22,6 | 4 of 12 | 6 of 8 | 15–45 mT |
| TE20,7 | 0 of 10 | 10 of 10 | 30–90 mT |
| TE23,6 | 0 of 6 | 6 of 6 | 75–105 mT |

- **Mode competition is not the main cause.** In 23 of the 30 misses the measured mode has no
  such state there, so perfect competition would reach 19 of 42 (45 percent).
- **Not α alone.** Of those 23 points, 13 have no state at any α from 1.0 to 2.4 at the
  point's field and beam radius. The other 10 need 1.4–2.4 where the map's scaling gives
  1.0–1.7, always at least 10 percent more, and the probe reads 10 percent less than the
  scaling (Fig. 6: 1.04–1.33).
- **The voltage scan agrees better than the map** (Fig. 8: 4.4 T, measured α, self-consistent
  start current at 40 A, 5 kV depression). TE22,6 can start up to 96 kV (38 A), measured to
  95.9. TE23,6 can start up to between 70 and 77 kV (32 A at 70, 64 A at 74, 47 A at 77.4),
  measured to 77.4. Without depression TE22,6 stops near 88 kV and TE23,6 near 66 kV. The
  values scatter by tens of percent from point to point.
- **The two measurements do not obviously fit each other.** Scaled by B ∝ γ, Fig. 8's last
  TE23,6 point (77.4 keV, 4.4 T) lies at 4.54 T at 96 kV, but the map has TE23,6 down to
  4.478 T at 96 kV. Start currents put MUGS's edge there at 4.540 T. For TE22,6's lowest point
  (4.364 T) they give 4.398 T, so 34 mT against 62 mT. α and the cathode field differ
  between the figures, and Fig. 8's cathode field is not given.
- **Answered from Anderson's thesis** (2026-12-28, research/NOTES_ANDERSON_2005.md, "Read from
  the thesis"): the map's modes are flat-top modes at 96 kV, so the voltage rise does not
  explain the misses. At their best points the three TE_m,6 modes end 37–53 mT below MUGS at
  α 1.4, a nearly common offset. So **the shifts in the table above do not grow with the mode's
  frequency alone:** they add this offset to the low α (1.0–1.05) the map's scaling gives the
  TE23,6 points.
- **With the field raised by 36 mT everywhere** (measured mode alone, as above; TE19,7 left
  out), TE22,6 can run at every missed point at the scaling's α, within 0.05. TE23,6 needs α
  1.7 at its lowest field and 1.2 at its highest, where the scaling gives 1.05 and 1.00.
  TE20,7 fits its two highest points, needs more α at five and finds no state at three. So a
  common offset explains TE22,6, and TE23,6 only with a higher α than the scaling.
- **Two things to settle:** the field scale (0.8–1.3 percent), and α at high cathode field. The
  scaling is anchored at the best TE22,6 point only.
- Until then a cavity comparison at the edges (also at 9.5 mm) says little.

### The map with the field raised by 36 mT (2026-12-28)

All 42 points run again with the full multimode calculation at the measured field plus 36 mT,
α and beam radius unchanged (EliteDesk, `2026-12-28-map-shift36/map_shift36.csv`, SHA-256
c3c06216…): **20 of 42 (48 percent) against 12 (29 percent)**. Eight gained, none lost.

| Measured | Points | Unshifted | +36 mT |
|---|---|---|---|
| TE21,6 | 7 | 7 | 7 |
| TE22,6 | 12 | 4 | 11 |
| TE19,7 | 7 | 1 | 2 |
| TE20,7 | 10 | 0 | 0 |
| TE23,6 | 6 | 0 | 0 |

- The shift explains the TE22,6 misses, as the single-mode check said. It was taken from the
  same experiment, so this is no independent evidence for its cause.
- It does not touch TE19,7 and TE20,7 (15 of the 22 remaining misses): TE22,6 wins most of
  them. TE23,6 stays wrong at α near 1.0.
- Four runs had not settled (energy balance 7 to 150 percent off), all misses.
- **Other tubes:** the EPFL 260 GHz tube needs +50 mT (0.5 percent) on its stated field
  [@braunmueller2016phd], the KfK 140 GHz tube +80 mT (1.5 percent) on its coil field and
  −70 mT on its probe field [@gantenbein1993phd], the MIT 170 GHz tube no common shift
  [@kimura1997phd]. In the first two MUGS agrees with the authors' own codes at the shifted
  field. So +36 mT (0.8 percent) is the size of error a stated field can have.
- **Cause still open** (Choi's thesis, research/NOTES_CHOI_2007_PHD.md). For a common offset: the
  measured start currents at 29–41 A need 24–34 mT too, for any α from 1.2 to 1.6. Against a plain
  calibration error: at 22 A they need about none, and the only other constant known for the magnet
  would move the true field the other way. The measured frequencies do not decide.

### MAGY's start currents

In research/NOTES_ANDERSON_2005.md ("Read from the thesis", 2026-12-28). In short: with the
figure read properly, MUGS's fixed-field start currents without depression lie within 5 mT of
MAGY's for all three modes, and MUGS-3 loses TE22,6 at the same voltage as MAGY at 4.4 T.

## The noise floor had a bug (fixed in chain 0.9.7, 2026-12-30)

Found in the SN6 runs below: with a noise floor, an idle mode could jump to full power in one time step.

- **What it did.** `run_modes(floor_w=)` lifted a mode to the floor by its outgoing power. Under a strong mode that power can pass
  through zero while the mode has a field. In an exact replay of an SN6 pulse, TE27,8 fell to 0.002 W at 1859.950 ns. The floor multiplied
  its field by 67, above TE28,8's, and 0.5 ns later it gave 0.7 MW.
- **Fix.** The floor now goes by the mode's stored energy, times the cold mode's own loss rate (`_cold_loss`, within 2 percent of the cold
  profile's). The same pulse then has no burst. Tests: a field with a node at the output stays as it is (it grew 5.4 times before).
- **How often.** In that run, one correction out of 88 478 after the first nanosecond was by more than 10, and four more by 5 to 8. So most runs were not hit, but
  it can decide which mode wins, and a finished run does not show it.
- **Results that used the floor and must be run again:** both W7-X start-up records (0d41a7623d659fe6, 49dc7b9669b20a36), the MIT seed
  batch (V-2003 against V-2005), both MIT mode maps (12 and 20 of 42), the FZK 140 GHz table.
- **What stands without them:** the MIT map criterion is missed either way. Solved for the measured mode alone, 23 of the 42 points have
  no such state, so no competition result can pass 19 of 42 at the measured field. Runs with one mode, or without a floor
  (`mugs4_p3_w7x_competition.toml`, all P1 and P2 records), are not affected.

## W7-X SN6: where does the tube leave TE28,8? (2026-12-30)

**Measured** (schlaich2015timedependent Figs. 3.1, 3.3): at 5.604 T, TE28,8 up to 87.7 kV cathode voltage; at 88.3 kV a mode near 137.5 GHz,
probably TE27,8, at less than half the power. None of KIT's codes reproduces it.

**MUGS-4** (`tools/sn6_mode_switch.py`, chain 0.9.7): current and alpha follow the voltage as in the start-up runs (alpha within 1 percent of
ESRAY's along the sweep). TE28,8 with TE27,8 co and counter, TE29,8, TE28,7 co and TE25,9 counter; 10 W floor.

| Run | Result |
|---|---|
| 5.604 T, voltage raised 20 V/ns, cold beam | TE28,8 to 96 kV, unsteady above 92.5 kV; no switch |
| The same with 8 percent alpha spread | TE28,8 to 93 kV (end of the run); no switch |
| 5.604 T, start-up pulse to 88.3 kV (2 us rise) | TE28,8, 1315 kW |
| **5.56 T, 10 V/ns** | **TE27,8 from 89.5 kV, at 137.50 GHz** |

- **The switch is there, to the right mode and frequency** (thesis: 137.51 GHz in another pulse, about 137.5 GHz in this sweep), but not at
  the published field below 96 kV. At 5.56 T it comes 1.5 kV above the measured one.
- **A lower field is not the explanation.** MUGS-3 at 5.55-5.56 T gives 1.6 to 2.2 times the power leaving the cavity (middle of the corridor) along the sweep and 34 to 81 MHz too low a
  frequency. At 5.604 T the frequency is within 10 MHz up to 85.7 kV, and the power is inside the corridor at most points up to 83 kV.
- **It is the opposite of MIT 110 GHz.** There MUGS's TE22,6 ends at a higher field than measured; here TE28,8 lasts to a lower
  one (about 5.55 T at 88 kV) than measured. So one common error in MUGS's field scale does not explain both.
- The misfit starts before the switch: from 84.3 kV on MUGS gives too much power (1261 against 888-1005 kW at 87.7 kV). Whatever costs the
  real tube that power may also end TE28,8. Candidates, none tested: a wider alpha spread or reflected electrons as alpha
  passes 1.5, uneven emission, the 130 GHz parasitic oscillation seen above about 82 kV.
- Above about 96 kV the gun rule sends alpha to infinity (2.1 at 96 kV, 2.8 at 100), so higher voltages say nothing.
- Not run: the full 21-mode list, the 88.3 kV pulse with spread.

## The reruns with the fixed noise floor (EliteDesk, chain 0.9.7, 2026-12-30/31)

Commit a6855ce, `/opt/data/mugs-results/2026-12-30-rerun-097` in Hermes' container. Numbers as reported by Hermes from the files.

**W7-X start-up: the approved criterion is met again, both runs.** These records replace 0d41a7623d659fe6 and 49dc7b9669b20a36.

| | cold, 598e260aff49757e | spread, b8afc3c810e7faa3 | before the fix |
|---|---|---|---|
| Diffracted | 791.9 kW | 787.0 kW | 791.2 / 787.2 kW |
| Diffracted, last 500 ns | 785.0-796.5 kW | 786.8-788.3 kW | |
| Frequency | 140.28767 GHz | 140.28722 GHz | 140.28776 / 140.28721 GHz |
| TE28,8 share at the end | 99.83 % | 99.83 % | 99.65 / 99.82 % |
| TE28,8 passes 10 / 100 / 600 kW | 1259 / 1598 / 1899 ns | 1257 / 1598 / 1906 ns | the same within 1 ns |

**V-2003 against V-2005: the measured cavity difference is still not reproduced.** Runs ending in TE19,7 (10 draws each, 150 ns hold):

| B | V-2003 | V-2005 |
|---|---|---|
| 4.405 T | 0 of 10 | 1 of 10 |
| 4.410 T | 0 of 10 | 0 of 10 |
| 4.415 T | 0 of 10 | 1 of 10 |
| all | 0 of 30 | 2 of 30 (p = 0.49) |

- **TE19,7 has nearly gone:** 2 of 60 runs, against 12 of 60 before. So "TE19,7 now takes the low-field edge of TE22,6" above is no longer
  supported at this beam. Two things changed at once (the floor, and the hold from 30 to 150 ns), so not all of the drop is shown to be the bug.
- V-2005 at 4.405 T mostly ends mixed: TE22,6 at 0.65 MW with TE21,6 and TE23,6.

**MIT mode map: 13 of 42 (31 percent; before 12), criterion 70 percent: not met** (`research/figures/mit_modemap_097_2026-12-30.csv`).

| Measured | Points | Before | Now |
|---|---|---|---|
| TE21,6 | 7 | 7 | 7 |
| TE22,6 | 12 | 4 | 6 |
| TE19,7 | 7 | 1 | 0 |
| TE20,7 | 10 | 0 | 0 |
| TE23,6 | 6 | 0 | 0 |

- **The score hardly moves, but the winning mode changed at 12 of the 42 points.** Near a mode boundary the winner depends on the noise model, so
  a single run there says little.
- TE22,6 now runs at every point where the single-mode check gives it a state (6 of 12). TE19,7 wins at two points, both measured as TE20,7.
- Two runs had not settled (energy balance 10 and 47 percent off), both misses.
- The +36 mT map (20 of 42) was not run again: do not quote it without that.

**FZK 140 GHz: nine of ten cases as before.** At 5.60 T, cold, no depression, TE27,16 now wins (0.92 MW at 87 kV; before, TE28,16 with 1.85 MW). With the
6 percent spread TE28,16 holds as before (1.73 MW, lost at 87.5 kV). Kern's point (5.62 T, spread) stands: 1.68 MW against his 1.67, lost at
90.4 kV. So 5.60 T sits on the boundary; the 87 -> 91 -> 87 kV overshoot runs were not repeated.

## What errors in α and spread do to the winning mode (M9 item 4, batch of 2027-01-01)

`tools/alpha_mode_batch.py` (commit 7bea93f), 221 runs on the EliteDesk, chain 0.9.7. Numbers as reported by Hermes from the files; the maps' match counts
were recomputed here and agree. Maps: `research/figures/mit_modemap_alpha_2027-01-01.csv`.

**Answer:** a 10 percent error in α moves mode boundaries and can change the winner at points near one. It does not explain the misfit of the MIT
map, nor W7-X SN6's mode switch. Spread hardly matters for the winner.

### MIT 110 GHz, 42 points

![Winning mode at the 42 points: noise, spread, alpha](figures/mit_modemap_alpha_2027-01-01.png)

| Map | Matches of 42 | Winner differs from the 2026-12-30 map | Winner that no noise run gave |
|---|---|---|---|
| Preset, 2026-12-30 | 13 | | |
| Other start-up noise, two sets | 14, 14 | 7, 7 | |
| Spread 6 percent (preset 2.5) | 13 | 3 | 1 |
| α −10 percent (1.305 at the anchor) | 10 | 9 | 5 |
| α +10 percent (1.595) | 15 | 10 | 5 |

- **By the rule fixed before the runs, α does not pass.** It had to change the winner at clearly more points than noise does: 9 and 10 against 7 and 7 is not
  clear. Noise alone makes 9 of the 42 points uncertain.
- **Along one boundary the α effect is systematic, not noise.** On the upper row of measured TE22,6 points, TE22,6 settles from 4.421 T up in all
  three noise runs, from 4.449 T with α −10 percent and from 4.411 T with α +10 percent. (One noise run also has TE22,6 ahead at 4.392 T, but at
  10 kW, so nothing had settled.) Measured, TE22,6 already runs at 4.364 T. So α +10 percent closes one grid step, about 10 mT, of a gap of about 57 mT.
- **What no map gets right:** TE20,7 (10 points) and TE23,6 (6 points), in none of the six maps. TE19,7 (7 points) is matched once each in two maps, as the
  counter-rotating TE-19,7. The best case, a different run for each point, would be 17 of 42. Something other than α, spread or noise is missing.
- The preset keeps α 1.45: 15 against 13 or 14 is within the noise and is no reason to change it.
- Not settled (power balance off by more than 5 percent): 3 points at α −10 percent, 4 at +10 percent, 4 in each noise map, none with the larger spread.

### FZK 140 GHz, 6 percent spread, no depression

| B | α −10 percent | Preset α | α +10 percent |
|---|---|---|---|
| 5.60 T | TE27,16 at 87 kV | TE28,16, lost at 87.5 kV | TE28,16, lost at 88.4 kV |
| 5.62 T (Kern's point) | TE27,16 at 87 kV | TE28,16, lost at 90.4 kV | TE28,16, lost at 90.9 kV |
| 5.64 T | TE28,16, lost at 91.8 kV | TE28,16, lost at 93.0 kV | TE28,16, lost at 93.7 kV |

- With α 10 percent low the design mode is lost at Kern's operating point. Where TE28,16 runs, ±10 percent in α moves its upper end by 0.5 to 1.2 kV.
- Only one noise set was run here. At 5.60 T the winner had already changed with the noise floor (cold beam, above), so that row may be chance; at 5.62 T this is
  not tested.

### W7-X SN6 at 5.604 T, voltage raised 80 to 96 kV at 20 V/ns, cold beam

| α (at 82.3 kV, preset 1.34) | TE28,8 at 87 kV | Highest TE28,8 power | End, 96 kV |
|---|---|---|---|
| −10 percent | 1147 kW | still rising at 96 kV | TE28,8, 1843 kW |
| −5 percent | 1177 kW | about 1770 kW near 94 kV | TE28,8, 1493 kW |
| +5 percent | 1225 kW | about 1545 kW near 91 kV | TE-27,8 (137.38 GHz), 502 kW at 95.96 kV |
| +10 percent | 1223 kW | about 1350 kW near 89 kV | TE28,8, 648 kW, with 360 kW of TE27,8 |

- **No α within ±10 percent gives the measured switch** (between 87.7 and 88.3 kV). The only switch comes near 96 kV.
- More α makes TE28,8 weaken earlier, at 89 kV instead of above 96 kV, but the competitor stays below 10 kW there.
- α does not remove the excess power either: 1147 to 1225 kW at 87 kV against 888-1005 kW measured at 87.7 kV.
- Schlaich's own list of possible reasons includes α overestimated or spread underestimated above α 1.5, misalignment, voltage ripple, the parasitic
  oscillation and missing modes [@schlaich2015timedependent, p. 65]. An error in α of this size, alone, is now unlikely; misalignment is not tested.

### How sharp is the measured MIT map?

Not sharp at every boundary. In the later mode map of this tube (smooth-mirror converter, 96.7 kV, 42 A),
some transitions between modes are "ill-defined" because the beam varies a little from shot to shot; near them either neighbour can win, most
of all around TE19,7 [@tax2013startup, p. 864]. They call the map similar to Anderson's, with slightly larger TE19,7 and TE20,7 regions.

- **What this supports:** one miss next to a boundary, above all at TE19,7, is weak evidence against the model.
- **What it does not support:** a low score as a whole. The paper gives no width for the uncertain zones and no size for the variation, so no
  number of points can be excused with it.
- **It is about the beam, not start-up noise.** The paper blames small changes of the beam. That is nearer to the α maps of this batch than to
  the noise maps, which keep the beam fixed.
- They also back off from peak efficiency, because small changes of the inputs there can bring in unwanted modes (p. 864).

## Mode loss in three W7-X tubes (literature check, 2027-01-01)

B/γ at the voltage where TE28,8 is lost, with γ from the beam voltage after space-charge depression:

| Tube | Field | Cathode voltage | Depression taken | B/γ |
|---|---|---|---|---|
| Prototype, short pulse [@dammertz2002tps, Fig. 12] | 5.56 T | 82–83 kV | 5.7 kV | 4.834 T |
| SN6, short pulse [@schlaich2015timedependent, p. 64] | 5.604 T | 88 kV | 5.9 kV | 4.828 T |
| SN1, 1 s pulses [@dammertz2006fzk, Fig. 6] | 5.538–5.610 T | 75.8–83.7 kV | 5.7 kV / 2.3 kV / 0 | 4.868 / 4.840 / 4.821 T |
| MUGS-4 | 5.56 T | 89.5 kV | 5.8 kV | 4.778 T |

- **The tubes agree with each other.** SN1 joins the others if its beam is 60 percent or more neutralised,
  which is assumed: 1 s is long against the neutralisation time.
- **MUGS holds the mode about 1.2 percent in B/γ too long:** 7 kV at 5.56 T, or about 64 mT at equal voltage.
- KIT's codes are late too, on SN6 and by 1–2 kV on the 1.5 MW tube [@avramidis2021multifaceted, p. 4].
- Not explained by the window: a 1.8 mm diamond disc reflects 5 percent at TE27,8. Not by α within ±10 percent
  (above). Untested: a displaced beam. On KIT's step-tunable tube the TE28,8 power falls from about 900 to
  360 kW at a 0.9 mm shift in one direction [@schmid_recent_w7x, Fig. 4], and the W7-X magnets have no dipole coils.

## Hard excitation: two published cavities with the efficient point at the branch's low end (2027-01-01)

**The question.** Two fully dimensioned cavities seemed to have their efficient operating point where MUGS-3 found no
steady state: the MIT 140 GHz minimum-Q cavity (kreischer1986minimumq, research/NOTES_SAITO_1986.md) and the UESTC
250 GHz TE45,18 design (jia2024demo250, research/NOTES_JIA_2024.md). Was it (a) a state that exists but the chain's
seeding misses, (b) a fold before the paper's point, or (c) a numerical failure?
- **Inputs:** `tools/hard_excitation.py` (`case_a`, `case_b`). Both cold, no depression, slow electrons unless said.
- **Branches:** `data/reference/saito1986_mugs3_branch.csv` and `jia2024_mugs3_branch.csv`, the chain's grid with 256
  electrons, followed along themselves (`selfconsistent.trace`).
- **Tests:** `tests/test_hard_excitation.py`.

### Case A, the MIT minimum-Q cavity (TE0,3, 65 kV, α 1.5, 1.82 mm): the chain already gets it

| | MUGS-3 (chain 0.9.7) | MUGS-4, voltage ramp | paper (Fliflet's code) |
|---|---|---|---|
| 5 A, optimum | 60.3 % (60.4 % on the trace), 196.1 kW at the fold, 5.3730 T | — | 60 %, 195 kW at 5.37 T |
| 5 A, 5.375 T | 59.9 %, 194.7 kW, 139.505 GHz | 59.2 %, 192.6 kW, 139.566 GHz | — |
| 5 A, 5.38 T | 56.8 %, 184.8 kW | 56.9 %, 184.9 kW | — |
| 2.9 A, optimum | 53.9 %, 101.6 kW at 5.397 T | — | 54 %, 100 kW |

- **(a), seeding missed the branch on some platforms; fixed in the chain (2027-01-02):**
  - The efficient sheet exists and reaches the paper's optimum: a fold at 5.3730 T, 60.4 percent.
  - Before the fix the chain's result was platform-dependent. In this container (Python 3.13, numpy 2.5.3) it
    followed the sheet to the fold. Under CI's Nix (Python 3.14, numpy 2.5.4), pipeline 277, it ended at 5.3859 T,
    46.5 percent at best, with no state at 5.375 T.
  - **Why:** under Nix the start batch found nothing. The wide batch (`SC_WIDE_BELOW`) found one state, a 46.5
    percent root at the grid field 5.38586 T. It was a dead end: a branch of one state, with a trace that finds
    none.
    - The efficient root at that field (52.2 percent, 139.470 GHz, 0.9 bandwidths below the cold mode) is outside
      the wide batch's frequencies (−0.4 to +0.8 bandwidths).
    - It does not exist at all with the 32 electrons of the start batches; it needs 128.
    - Continuation in B dies at exactly that field, where the sheet has a kink (data/reference/
      saito1986_mugs3_branch.csv, 5.3859 T).
  - **The fix (`run_selfconsistent`):**
    - A branch of fewer than `SC_MIN_BRANCH` states counts as a dead end. It triggers the wide batch and is
      replaced by any real branch, however efficient it is itself.
    - If the wide batch too gives only a dead end, a batch of start values around it (`SC_DEAD_DF`, −1.5 to +1.5
      bandwidths, `SC_DEAD_F`, at its field and one grid step up) is solved with the full 128 electrons.
  - **Result:** under Nix the chain now gives the same answer as here: 59.9 percent at 5.375 T, fold 5.37293 T,
    best 60.4 percent.
  - **Cost:** about 3 min extra, only when there is nothing but a dead end. Scalar `sc_dead_end_batch` (1 when the
    branch came from that batch, 0 when it ran without success).
  - **Presets:** unchanged: `validate --check` shows no change, both here and under Nix.
  - At exactly 5.37 T there is no state: MUGS's fold is 3 mT above the paper's field (0.055 percent).
  - The notes' earlier "31 and 35.4 percent, nothing below 5.40 T" came from a hand `solve` + `follow`. It
    started on the less efficient "upper" sheet (35–40 percent near 5.40 T, a short piece between 5.396 and
    5.400 T).
- **The efficient sheet lies below the cold frequency at 5.40 T**: 139.435 GHz, 1.2 cold bandwidths under it, rising to
  139.52 GHz at the fold. The paper says its self-consistent frequency is always above the cold one; MUGS's is below it
  on this sheet.
- **Grid:** the fold is at 5.3729–5.3731 T and the best efficiency 0.592–0.604 from 3 to 10 steps per unit, `max_phase`
  0.45 to 0.1 and 128 to 512 electrons. On the chain's grid (3 steps per unit, 0.45) the energy error is 1.4 percent
  (the 112 mm uptaper); `max_phase` 0.2 brings it to 0.03 percent without moving the state. One trace on a fine grid
  with 256 electrons stalled at 5.385 T; with 512 electrons the same grid reaches 5.373 T.
- **MUGS-4:** 45 → 65 kV in 300 ns through the diode gun (p⊥ ∝ V), 5 A held, uniform grid of 6 steps per unit
  (`timedep` needs a uniform grid). Oscillation starts near 46 kV, 1.4 bandwidths above the cold mode, and is carried up
  quasi-statically.
  - At 5.375 T: settles to 0.08 percent over the last tenth.
  - Polished with `solve_many` from the end frequency and gun-end amplitude: 59.2 percent, 192.3 kW, valid on the
    chain's grid and on a fine one, 0.12 bandwidths from the cold mode. A second root at 5.375 T, 62 MHz above the
    chain's.
  - At 5.39 T: 136.6 kW.
- **A downward field sweep** (5.42 → 5.37 T at 65 kV) did not build up at 5.42 T before the field moved (peak 20 kW). Its
  frequency tracker then ran away (155–163 GHz). Not a valid run; not used.

### Case B, the UESTC 250 GHz design (TE45,18, 80 kV, 35 A, α 1.3, 8.94 mm): (b), a real MUGS-3 fold

| | MUGS-3 | MUGS-4, 55 → 80 kV in 250 ns | paper (22 modes) |
|---|---|---|---|
| radius 22.14 mm | fold 10.0115 T; best 30.4 %, 851 kW at 10.018 T | settles at 10.02 T (849 kW) and 10.04 T (813 kW); lost after the ramp at 9.96–10.01 T | — |
| radius 22.16 mm | fold 10.0027 T; best 30.3 %, 848 kW | lost after the ramp at 9.96 T | 1070 kW, 38.21 % at 9.96 T |
| 22.16 mm, relativistic electrons | fold 9.9939 T; best 31.7 %, 889 kW | — | — |

- **The fold is real:**
  - The two sheets meet there, traced from both sides.
  - The trace ends at 10.0115 T from 128 to 512 electrons, 3 to 6 steps per unit and `max_phase` 0.45 to 0.2 (within
    0.03 mT), with energy errors under 0.1 percent.
  - A wide start batch at 9.96, 9.98 and 10.00 T (136 start values each: −1.5 to +2.5 bandwidths, F 0.02–0.45, full
    electrons) converges nowhere.
- **In voltage it folds too:** MUGS-3 continued in voltage at 9.96 T (diode gun, current linear from 31.29 A at 55 kV)
  runs from 72 kV (22.6 percent) to a fold at 75.1 kV (26.5 percent, 680 kW).
- **The ramp shows the same:**
  - At 9.96–10.01 T the mode starts during the ramp and peaks at 710–840 kW between 210 and 248 ns (76–80 kV).
  - Then it dies: past the fold in voltage there is nothing to land on.
  - At 10.02 T the end state settles (1.3 percent over the last tenth). Polished: 30.44 percent, 852.3 kW, the
    chain's branch.
- **The gun:** `DiodeGun` with p⊥ ∝ V (the default k = 1) gives the paper's α 0.89 at 55 kV exactly. The paper's
  current follows a Richardson–Schottky law; a linear current ramp between its end values was used here.
- **How far off:** the fold is 52 mT above the paper's field at 22.14 mm and 43 mT (0.43 percent) at 22.16 mm, where
  the cold frequency is the paper's; 34 mT with relativistic electrons. MUGS's best efficiency is 8 points under the
  paper's. The sign and size of the field gap are like the unexplained TE22,6 offset on the MIT tube (16–32 mT at
  4.4 T, MUGS high; research/NOTES_KREISCHER_1984.md), but one case does not show they are the same thing.
- **Not established:** whether mode competition changes this. The paper's 1070 kW comes from a 22-mode run in which
  TE+46,18 starts first and is then suppressed; a single-mode model cannot say whether the beam's bunching by a
  neighbour carries TE45,18 past its single-mode fold. A `run_modes` start-up with the paper's competitor list (about
  an hour on 4 cores) would test it. The paper's beam, cavity or code may differ in ways not reported (it gives the
  radius only as "about 22.14 mm").

**Chain change (2027-01-02):** the dead-end batch above, for case A. Case B has no state to find.

### Case B with the paper's 22 modes (MUGS-4, 2027-01-02)

- **Set-up:**
  - `run_modes`, with the 21 competitors of the paper's Fig. 13 caption, each with its rotation.
  - Ramp: 55 → 80 kV and 31.29 → 35 A in 250 ns, through the diode gun; held to 500 ns.
  - Cold beam, 128 electrons, 37 guiding-centre angles (`default_angles`), noise floor 10 W per mode.
  - Cost: about 1 h 50 min per run on one core.
- **Results, final state at 500 ns:**

| B, radius | sequence | final state at 500 ns |
|---|---|---|
| 9.96 T, 22.16 mm | TE−43,19 first (434 kW at 125 ns), then TE+44,18 | TE+44,18, 685 kW, 247.34 GHz, η 25.3 % |
| 9.96 T, 22.14 mm | the same | TE+44,18, 712 kW, 247.56 GHz |
| 9.98 T, 22.16 mm | TE−43,19 (513 kW at 150 ns), then TE+44,18 | TE+44,18, 620 kW |
| 10.00 T, 22.16 mm | TE+46,18 first (419 kW at 125 ns), then TE+45,18 (826 kW at 250 ns), then it collapses within 25 ns and TE+44,18 takes over | TE+44,18, 547 kW |

- **The paper's sequence appears only at 10.00 T.** There TE+46,18 starts first and TE+45,18 takes over as the
  voltage rises, as in the paper's Fig. 13(a).
- **But TE+45,18 does not hold at 80 kV.** 10.00 T is below MUGS's fold at 22.16 mm (10.0027 T), so the mode
  loses its steady state once the ramp ends, as in the single-mode runs.
- **At 9.96 T, TE+45,18 never starts.** Competition does not carry it past its single-mode fold here; it hands
  the tube to TE+44,18.
- **So the gap to the paper is MUGS-3's fold, not a missing mode.** The multimode runs change which mode wins
  (TE+44,18, not TE+45,18 or nothing), not whether TE+45,18 can be held at 9.96 T.
- **Drift and energy error:** the 9.96–9.98 T final states drift 0.3–0.5 percent over the last tenth, with energy
  errors under 0.5 percent. At 10.00 T the energy error reaches 7 percent during the collapse; its final state has
  settled.
- **Not run:** the spread cases and the 2000 ns ramp.

## An off-centre beam (2027-01-02)

**Question.** Does a beam displaced parallel to the cavity axis explain the modes MUGS-4 misses: W7-X losing TE28,8 too late,
and BVERI's TE-19,7 at 5.40-5.45 T (research/NOTES_BVERI_140.md)?

**Model.** `timedep.run_modes(shift_m=)`, `timedep.shifted_factor` (docs/MODEL.md, C4). Zero shift is the old code to the bit.

**Checks** (`tests/test_beam_shift.py`):
- The mean coupling equals the sum of [@dumbrajs1994eccentricity, Eq. 1] to rounding, and the weak-field source follows it.
- Start currents of [@gantenbein1995order, Fig. 13], rise over the centred beam, MUGS / read by eye:

| Shift / cavity radius | TE22,6 | TE19,7 counter | TE17,8 |
|---|---|---|---|
| 5 percent | 1.59 / 1.6 | 1.51 / 1.6 | 2.72 / 2.7 |
| 10 percent | 2.84 / 2.9 | 1.86 / 1.9 | 1.55 / 1.5 |
| 15 percent | 3.11 / 3.1 | 2.91 / 3.0 | 1.37 / 1.3 |

- **Angles:** seven are no longer enough. 26 to 56 are, chosen so that no product of two modes' factors is aliased
  (`timedep.shifted_angles`); 24 or 47 drive the silent modes of W7-X at 0.9 mm with 8-10 percent of the strong one's source.
- **A strong mode now drives its neighbours directly:** at 0.3 mm TE27,8 gets about 5 percent, at 0.9 mm 21 percent, of TE28,8's own
  source, at TE28,8's frequency. So a neighbour's power does not show by itself that it oscillates.

**Plan for the runs** (`tools/beam_shift.py`): shifts 0, 0.3, 0.6, 0.9 mm; BVERI at seven fields, W7-X SN6 with rising voltage at
5.604 T. Rule set before the runs: a shift explains a tube only if 0.6 mm or less gives the measured modes without losing a point
that is right at 0. A positive result is repeated with other noise.

**First two runs (timing, one core each):** BVERI at 5.43 T, 0.3 mm: TE22,6, 685 kW, no TE-19,7 (229 s). SN6 at 0.6 mm: TE28,8 to
92 kV, no switch (1516 s).

**All 32 runs (EliteDesk, commit 9ba8ab5, 10 W floor, one noise set): by the rule, a shift explains neither tube.**

BVERI, mode and cavity power (kW):

| Shift | 5.40 T | 5.43 T | 5.46 T | 5.48 T | 5.50 T | 5.54 T | 5.58 T |
|---|---|---|---|---|---|---|---|
| Measured | TE-19,7 | TE-19,7 | TE22,6 | TE22,6 | TE22,6 (430, out) | TE22,6 | more modes |
| 0 | TE21,6, 228 | TE22,6, 696 | TE22,6, 598 | TE22,6, 499 | TE22,6, 403 | TE22,6, 244 | TE-20,7, 620 |
| 0.3 mm | TE21,6, 225 | TE22,6, 685 | TE22,6, 599 | TE22,6, 508 | TE22,6, 415 | TE22,6, 253 | TE23,6, 694 |
| 0.6 mm | TE21,6, 200 | TE21,6, 109 | TE22,6, 574 | TE22,6, 506 | TE22,6, 423 | TE22,6, 262 | TE23,6, 658 |
| 0.9 mm | TE21,6, 159 | TE21,6, 83 (*) | TE22,6, 394 | TE22,6, 403 | TE22,6, 358 | TE22,6, 231 | TE22,6, 102 |

(*) energy balance off by 20 percent: not reliable. 3.6 percent at 0.6 mm and 5.43 T, 3.1 percent at 0.9 mm and 5.58 T; below 1 percent elsewhere.

- TE-19,7 stays at noise in every run. From 0.6 mm on, TE22,6 is lost between 5.43 and 5.46 T, near the measured edge (5.45 T), but
  to TE21,6.
- At 5.58 T the centred beam gave TE23,6 in the earlier map and TE-20,7 here, so that point is not settled by one run.

W7-X SN6, 5.604 T, 82 to 92 kV:

| Shift | Result | Leading mode at 92 kV |
|---|---|---|
| Measured | TE28,8 to 87.7 kV; near 137.5 GHz from 88.3 kV, less than half the power | |
| 0, 0.3, 0.6 mm | no switch | TE28,8, 1621, 1633, 1558 kW |
| 0.9 mm | switch at 87.8 kV to TE-27,8 at 137.47 GHz | TE-27,8, 426 kW |

- **0.9 mm gives the measured voltage, frequency and roughly the power, but lies past the limit set beforehand**, so it does not count as an
  explanation. It is one run with one noise set.
- For scale: the autopsy of the W7-X prototype, the same design, found cavity and injector 0.239 mm apart and the gun 0.836 mm off
  the axis, with no loss of power [@thales_th1507] (research/NOTES_LEGGIERI_2019.md). The field lines shrink a gun offset on the way
  to the cavity. One 170 GHz tube had its beam 0.69 mm off (research/NOTES_DUMBRAJS_2013.md, TODO R22).
  Nothing found gives SN6's own alignment.
- Open: whether 0.9 mm repeats with other noise, where between 0.6 and 0.9 mm the switch appears, and whether the power before the
  switch falls to the measured 888-1005 kW at 87.7 kV.

**Follow-up runs** (Nate, 2027-01-02; set before they start): SN6 at 0.9 mm with two more noise sets (`--noise 1 2`), and at 0, 0.7 and 0.8 mm
with the 10 W floor, each with its voltage sweep saved. The 0.9 mm result counts as reproducible only if both sets switch to a mode near
137.5 GHz between 87 and 89 kV. It is taken further only if the power leaving the cavity at 87.7 kV, before any switch, also falls to
about 888-1005 kW. Even then, 0.9 mm stays past the first limit: a lead, not an explanation.

**Result of the follow-up runs (EliteDesk, commit bdc3b0b, 2027-01-02): both criteria are met. A lead, with one misfit.**

| Shift, noise | Switch to TE-27,8 | Leaving the cavity at 87.6 kV |
|---|---|---|
| Measured | between 87.7 and 88.3 kV | 888-1005 kW (87.7 kV) |
| 0, 10 W | none to 92 kV | 1270 kW |
| 0.7 mm, 10 W | none to 92 kV | 1188 kW |
| 0.8 mm, 10 W | 91.2 kV | 1102 kW |
| 0.9 mm, noise sets 1 and 2 | 87.8 kV, 137.47 GHz, both (and at 10 W) | 903 and 902 kW |

- **After the switch** (88.3 kV, 0.9 mm): 355 kW at 137.47 GHz; measured 318-412 kW, near 137.5 GHz.
- **Before it**, TE28,8 against the measured sweep (power leaving the cavity; frequency minus measured):

| kV | Measured, kW | Centred | 0.9 mm |
|---|---|---|---|
| 82.3 | 711-820 | 791, -9 MHz | 638, -71 MHz |
| 83.0 | 740-851 | 846, -2 MHz | 685, -67 MHz |
| 84.3 | 812-925 | 972, +2 MHz | 770, -66 MHz |
| 85.7 | 829-943 | 1088, +5 MHz | 850, -69 MHz |
| 86.3 | 863-979 | 1139, +19 MHz | 879, -58 MHz |
| 87.7 | 888-1005 | 1275, +29 MHz | 903, -62 MHz |

- **For it:** one number, the shift, brings the switch, the powers on both sides of it and the new mode's frequency together. The frequency's
  trend also fits better: its error stays within 13 MHz, against 38 MHz for the centred beam.
- **Against it:** TE28,8 is 58 to 71 MHz too low throughout, where the centred beam is within 10 MHz up to 85.7 kV. A cavity radius about
  10 µm smaller would remove that, but it would also move TE-27,8 up by about the same. The power is 5 to 10 percent below the measured
  range up to 84.3 kV.
- The switch voltage is sensitive: 3.4 kV for the last 0.1 mm. So 0.9 mm is in effect fitted to it; only the powers and frequencies test it.

**Is the frequency drop real? Yes, for this model** (`tools/beam_shift_steady.py`, 2027-01-02). A steady single-mode calculation that puts
each beamlet at its true distance from the axis, with its own integrator and no angular factors, gives the same as MUGS-4:

| kV | Shift | MUGS-4 (sweep) | Independent, steady |
|---|---|---|---|
| 82.0 | 0 | 140.2889 GHz, 768 kW | 140.2888 GHz, 768 kW |
| 82.0 | 0.9 mm | 140.2272 GHz, 619 kW | 140.2274 GHz, 620 kW |
| 84.0 | 0.9 mm | 140.2168 GHz, 752 kW | 140.2170 GHz, 749 kW |
| 86.05 | 0.9 mm | 140.2028 GHz, 869 kW | 140.2026 GHz, 870 kW |
| 87.62 | 0.9 mm | 140.1802 GHz, 903 kW | 140.1821 GHz, 912 kW |

- **Cause:** at 0.9 mm the mean squared coupling falls to 58 percent. A centred beam with that coupling gives 57 of the 68 MHz at 84.3 kV.
- **It cannot be tuned away** at 84.3 kV (measured 140.281 GHz, 812-925 kW): beam radii of 9.7 to 10.5 mm give 140.195 to 140.226 GHz at
  5.604 T. A field 30 mT higher gives at most 140.261 GHz and then too little power, and the field is known to about ±0.1 percent, ±6 mT
  (research/NOTES_SCHLAICH_2015.md, Sec. 4; corrected 2027-01-02, this line said 1 mT).
- **Verdict:** the shift code is right, so the frequency counts against a 0.9 mm shift. The centred beam has the measured frequency within
  10 MHz up to 85.7 kV with the nominal wall. The shift stays an explanation only if SN6's cavity radius was about 10 µm below nominal.
- Open: the alignment and cavity radius of SN6; other ways to weaken TE28,8 above 84 kV that leave the frequency below it alone; the sweep with
  8 percent alpha spread and a shift.
- **The new mode's rotation also counts against it.** The thesis takes the mode for the co-rotating TE27,8 (MUGS's TE27,8 co). The shifted runs
  switch to TE-27,8, the counter-rotating one. Their cold frequencies are the same, so the measured 137.5 GHz does not tell them apart.

**A wider alpha spread instead?** (`tools/sn6_spread.py`, MUGS-3, centred beam, steady, the measured sweep's voltage, current and alpha;
power leaving the cavity in kW, frequency minus measured in MHz):

| kV | Measured | No spread | 8-10 % | 20 % | 30 % | 40 % | Spread that fits the power |
|---|---|---|---|---|---|---|---|
| 82.3 | 711-820 | 780, -10 | 768, -11 | 688, -10 | 615, -8 | | up to 17 % |
| 83.0 | 740-851 | 839, -3 | 821, -3 | 739, -4 | 661, -2 | | up to 20 % |
| 84.3 | 812-925 | 958, +2 | 924, +1 | 843, 0 | 767, 0 | 692, +1 | 10-24 % |
| 85.7 | 829-943 | 1044, +5 | 1040, +3 | 960, 0 | 881, -1 | 807, -1 | 22-37 % |
| 86.3 | 863-979 | 1131, +18 | 1102, +17 | 1021, +14 | 937, +12 | 864, +11 | 26-40 % |
| 87.7 | 888-1005 | 1248, +29 | 1222, +27 | 1152, +23 | 1069, +20 | 984, +17 | 37 % and up |

- **Spread does what the shift could not:** it takes power away and leaves the frequency alone, or improves it.
- **But it would have to grow from at most 20 percent at 83 kV to about 37 at 87.7.** The thesis uses 8 percent, and a fixed relative spread of v⊥
  grows only 1.2 times from 82.3 to 87.7 kV, as 1 + α². Nothing published here gives such a growth.
- **A lower mean alpha** (no spread) also takes power away, but moves the frequency: at 87.7 kV, α 1.25 in place of 1.56 gives 1071 kW at
  -19 MHz, and at 85.7 kV α 1.18 in place of 1.47 gives 882 kW at -45 MHz.
- A steady state says nothing about a switch. Whether TE28,8 gives way at such a spread was not tried.
- **The parasitic oscillations are not a likely cause of such a spread** [@schlaich2015timedependent, Ch. 6, pp. 118, 133-142, 172, 214; read
  in part through Guy, 2027-01-02]. One ahead of the cavity would widen the spreads of energy and α (p. 118). But the thesis places those of the
  W7-X tubes after the cavity, in the launcher (pp. 140, 172, 214), where they cannot disturb the beam beforehand.
- **The power after the switch is no test.** The launcher does not match TE27,8 and the window reflects more at its frequency, so its measured
  power means little (p. 134, for SN7). The 355 against 318-412 kW above does not count for the shift.
- **A cleaner test exists:** SN7 with the field swept at 82 kV, energy and α nearly constant (Fig. 6.5, pp. 137-140). TE28,8 takes over from
  TE27,8 at 40.3 A for a main-coil current of 83.3 A, and at 44.1 A for 83.2 A (p. 140). Close to the switch both modes run together
  (pp. 134, 139).
