# MUGS-3: self-consistent single-mode steady state (M6, level C3)

**Citation keys:** `danly1986generalized`, `dammertz_w7x_kit`,
`gantenbein_w7x_iaea`, `pagonakis2025phaedra`

**Code:** `src/mugs/selfconsistent.py`, `tests/test_mugs3.py`,
`research/figures/make_selfconsistent.py` (figure `w7x_selfconsistent.svg`).
First results 2026-12-22.

## The model in one paragraph

MUGS-2 keeps the cold-cavity field profile and fits only its amplitude. MUGS-3
lets the beam shape the profile. The cold-cavity equation of MUGS-1 gets the
electrons' RF current as a source, A'' + κ²A = K⟨aⁿ⟩. The electrons follow
MUGS-2's slow-variable equations in that field. The ends keep the
outgoing-wave conditions. The frequency is real and the beam supplies the
power that leaves. Ohmic loss enters as an imaginary part of κ². The beam
power then equals diffracted plus ohmic power, and this follows from the form
of the source rather than being imposed. In the W7-X run the balance closes to
7e-10. K is fixed by MUGS-2's normalisation (Danly and Temkin Eq. 16), so
nothing new is fitted. The solve is a shooting method: Newton on the real
frequency and the gun-end amplitude, driving the output reflection to zero.
Details and assumptions are in the module docstring.

## W7-X result (preset, 40 A, nominal 5.56 T)

| Quantity | MUGS-3 | MUGS-2 (fixed cold field) | Published |
|---|---|---|---|
| Frequency | 140.245 GHz | 140.201 GHz (cold) | 140.3 GHz short pulse [@dammertz_w7x_kit] |
| Diffractive Q | 1238 | 854 (cold) | 1100 self-consistent, 855 cold [@dammertz_w7x_kit] |
| η_el | 0.317 | 0.258 | ≈ 0.35 design [@gantenbein_w7x_iaea] |
| P_rf (beam → wave) | 0.955 MW | 0.776 MW | slightly above the ≈ 1 MW output (MODEL.md §3.6) |
| of which ohmic | 12.8 kW | — | — |
| Peak field F | 0.092 | 0.065 | — |

Against the proposed ±20 % tolerance (PROJECT.md open question):
- **Q:** 13 % high.
- **η_el:** 9 % low against 0.35 design.
- **P_rf:** about 5–10 % below "slightly above 1 MW".

The Q.O. converter and window losses (M6 Q0/W1) will put the output below
P_rf. So the power gap after the window will be larger than the 5 % here.

What MUGS-3 changes against MUGS-2 is the direction the published numbers
point:
- **Q rises.** The beam raises Q from the cold 854 to 1238, the direction of
  the published 855 → 1100. *Update 2026-12-23:* Q depends steeply on B
  along the branch (1070 at 5.533 T, 1110 at 5.537 T, 1239 at 5.56 T). At the
  branch maximum, the operating point the validation uses, it is **1110**
  against the published 1100 (+0.9 %). The field leaks less at the output: there the
  self-consistent profile is 0.34 of its peak, against 0.44 for the cold one
  (figure, right panel).
- **Frequency shifts up.** It moves up by 44 MHz, towards the 140.3 GHz
  measured in short pulses.
- **Efficiency rises.** η_el goes from 0.26 to 0.32.

## The branch over B (figure, table)

Followed from 5.56 T in 5 mT steps (each solve starts from its neighbour):

| B [T] | f [GHz] | η_el | P_rf [MW] | Q_D | peak F |
|---|---|---|---|---|---|
| 5.540 | 140.213 | 0.350 | 1.055 | 1137 | 0.092 |
| 5.560 | 140.245 | 0.317 | 0.955 | 1238 | 0.092 |
| 5.580 | 140.269 | 0.276 | 0.830 | 1315 | 0.090 |
| 5.600 | 140.288 | 0.226 | 0.682 | 1435 | 0.086 |
| 5.620 | 140.306 | 0.178 | 0.536 | 1587 | 0.080 |
| 5.640 | 140.324 | 0.137 | 0.411 | 1733 | 0.073 |
| 5.660 | 140.344 | 0.101 | 0.303 | 1892 | 0.066 |
| 5.680 | 140.369 | 0.069 | 0.207 | 2112 | 0.057 |
| 5.700 | 140.402 | 0.042 | 0.125 | 2530 | 0.049 |

- **Highest efficiency at the low-field end.** The best η_el is 0.351 at
  5.535 T (1.06 MW, Q 1090, f 140.201 GHz), and below 5.535 T there is no
  steady state on this branch. Efficiency rising towards the low-field edge of
  the oscillation zone is the usual gyrotron picture. There the tube needs a
  start-up path (hard excitation), which is why real tubes are run up in
  voltage or field. The design point 5.56 T sits 25 mT inside the edge.
- **A second steady state at 5.54 T.** Started from MUGS-2's amplitude instead
  of the neighbour, the solver finds another state: 140.158 GHz, η_el 0.26,
  Q 826. Which one a tube reaches depends on its history, which is C4
  (time-dependent) or Phaedra's start-up as a sequence of steady states
  [@pagonakis2025phaedra] (MODEL.md §3.8 P6).
- **A low-power tail at high field.** Above about 5.70 T the branch continues
  with little power. The frequency climbs far above the cold mode (140.5 to
  140.9 GHz by 5.85 T) and Q rises to several thousand. It was followed to
  5.855 T without an end. These states carry under 0.1 MW. Whether they are
  stable, and whether a real tube would show them, is a time-dependent
  question; they don't affect the operating point.

## The linear limit: why it differs from MUGS-2's start current

At vanishing amplitude MUGS-3 gives a start current, with the current and
the frequency as unknowns (`selfconsistent.start_current`).

- **The normalisation is consistent.** Take the self-consistent linear
  solution's own profile and Q and put them into MUGS-2's closure,
  1/(g I_per_amp). It reproduces the start current to 7e-4 (test).
- **The gap from MUGS-2 is physical.** Against the *cold* profile and Q the
  two differ, because the beam changes the profile even at threshold. The Q
  is very sensitive to that change. The outgoing wave is a small part of the
  field (|f_out|² ∝ 1/Q), so a percent-level change in the trapped field
  changes it by tens of percent.

| Cavity | Q cold | Q/Q_min | I_ST self-consistent / I_ST MUGS-2 |
|---|---|---|---|
| W7-X, 5.56 T | 854 | 1.5 | 1.39 (28 A / 20 A) |
| 30 mm midsection, 4° uptaper | 6672 | 2.7 | 1.35 (Q at threshold 4515) |
| 40 mm, 8° | 16762 | 3.8 | 1.23 |
| 30 mm, 15° | 9692 | 3.9 | 1.15 |

Q_min = 4π(L/λ)². The ratio falls slowly with Q/Q_min, as expected: the
fixed-field picture needs Q ≫ Q_min. One exception: cavities with an output
iris (Q/Q_min 4–6) gave 1.5 or more (the scan stopped at 1.6), so the trend
isn't uniform. Kept as a
finding, not used in any test.

### Along B: the curve is shifted, not scaled (chain 0.4.1)

The chain now follows the self-consistent start current of the operating mode
over the whole start-current grid (`selfconsistent.start_current_curve`).

**Why continuation.** At each B the linear problem has several roots (ω, I).
A solve from the cold frequency lands on whichever is nearest, for example at
−215 MHz near 5.35 T or −140 MHz at 5.66 T. So the root is found once, at
MUGS-2's lowest start current, and followed up and down in B on every 8th
grid point (about 0.012 T), extrapolating ω and ln I. The points in between
are then filled in one batch. Steps of 0.023 T jump roots.

**Cost.** 8 electrons agree with 128 to 1e-8: in the linear limit only the
phase average counts. The curve adds about 0.8 s to the stage.

W7-X, 40 A:

| | Fixed cold field (MUGS-2) | Self-consistent |
|---|---|---|
| At 5.56 T | 20.2 A | 28.1 A, at 140.155 GHz (−46 MHz) |
| Minimum | 19.4 A at 5.637 T | 16.2 A at 5.619 T |
| Range below 1200 A | 5.31–5.43 and 5.50–5.68 T | 5.31–5.71 T, unbroken |

The beam pulls the frequency: it rises with B, about 1.25 GHz/T near the
minimum, from −100 MHz at 5.50 T to +100 MHz at 5.66 T. The mode thus stays
in resonance over a wider range of B than at the fixed cold frequency.
- **Shift.** The curve is shifted up in B by about 0.02 T, so on its
  low-field side the self-consistent value is higher. At 5.56 T it is 1.39×
  MUGS-2, the "40 % low" above. Near the minimum it is about 0.77×.
- **Gap filled.** Between 5.43 and 5.50 T MUGS-2 finds no start current, but
  the self-consistent root does (100–180 A, at −130 to −170 MHz).
- **High field.** Above 5.66 T the root stays near 40 A while its frequency
  runs up, to +340 MHz at 5.71 T, where the 3-bandwidth window stops it. That
  is the region where the steady-state branch carries on with almost no
  power; whether the tube would start there is a time-dependent question.

The operating point stays soft-excited (28 A < 40 A). The counter-rotating
mode and the neighbours TE27,8 and TE29,8 are still fixed-profile values
(plot and competitor table). A self-consistent curve for each costs another
~0.8 s; post-v1, with mode competition.

## Numerics

- **Electrons.** Converged against 512 electrons and 40 steps per unit ζ at
  5.56 T.

  | electrons | Δη_el | ΔQ |
  |---|---|---|
  | 16 | −0.036 | +134 |
  | 32 | −0.015 | +57 |
  | 64 | −0.006 | +21 |
  | 128 | −0.002 | +6 |
  | 256 | −0.0004 | +2 |

  The error falls as 1/N, as in MUGS-2 (electrons that give up nearly all
  their transverse energy jump in phase). Default 128.
- **Step.** 10 and 20 steps per unit ζ agree to 1e-4 in η_el. Default 10.
- **Gun-end amplitude.** It is about 6e-6 against a peak of 0.09 (evanescent
  downtaper), so the solver works in ln ε.
- **Linear limit.** At ε = 1e-10, η⊥ is below RK4 round-off (the free
  gyration's amplitude drifts by about 1e-7). The start-current solve
  therefore uses only the output condition. Its |r| floor is about 1e-9.
- **Cost.**
  - One solve from MUGS-2's start value: about 1.2 s here (7 Newton
    iterations).
  - A continuation step: about 0.5 s.
  - A vectorised batch of 26 fields: 12 s.
  - The figure script: about 1 min.

  The Pi is roughly 3× slower, so in mugs-web the chain stage should solve
  the entered B and only a coarse curve.

## Next

- ~~Chain stage and mugs-web panel~~ done (chain 0.3.0, sped up in 0.3.1).
  First Pi run of 0.3.0: the stage took 36 s, 7.6× its 4.7 s here, not 3×.
  What a solve costs is the number of *sequential* shots: a shot is ~100-300
  RK4 steps of NumPy calls on arrays of a few hundred elements, so its time is
  per-call overhead, nearly independent of the batch size and the electron
  count, and the Pi's per-call overhead is relatively worse. 0.3.1 cuts the
  shots and their length:
  - Newton shoots each trial point together with its two Jacobian columns,
    so an accepted step carries the next Jacobian: one shot per step, not two.
  - The diagnostic shot for the solved states is batched, and the wall-loss
    integral is skipped in Newton shots.
  - `branch()`: continuation on every 2nd point of the interaction grid
    (down and up in one batch, extrapolated and plain guesses in one batch),
    then the points in between in one batched solve from interpolated
    guesses. Same states as point-by-point continuation (test).
  - 3 RK4 steps per unit ζ instead of 5: η_el within 3e-4, Q within 5 of 10
    steps; energy balance 1.5e-4 (4e-6 at 5). 128 electrons throughout.
  W7-X stage: 4.7 s → 1.15 s here (211 → 54 shots). On the EliteDesk,
  where mugs-web now runs: 0.97 s, the whole uncached W7-X run 3.9 s.
- Which state at the entered B (0.3.2). The 0.3.1 sweep (13 fields × 5
  currents) showed that one start value (cold frequency, MUGS-2's amplitude)
  is not enough: Newton failed at fields where the branch exists, and
  elsewhere converged on a side solution (Q ≈ 455, η_el ≈ 0.004 at 5.68 T,
  50-60 A) or on another axial mode (141.04 GHz at 5.64 T, 60 A). 0.3.2
  solves a batch of start values (4 amplitudes × 2 frequencies at the
  entered B; 2 × 2 at MUGS-2's best B and 29 and 58 mT above it, since the
  best B can lie just below the self-consistent branch), with 32 electrons
  and at most 12 Newton steps. It keeps states within 3 cold bandwidths
  f/Q of the cold mode, refines the most efficient with 128 electrons,
  follows the branch from it and takes the entered B's state from the
  branch (a direct state at the entered B only outside the branch, and only
  with η_el ≥ 0.02). The sweep is now smooth in B and I, and the branch's
  best η_el and lower end are the same at every entered B of a current:
  best η_el 0.18 / 0.29 / 0.35 / 0.38 / 0.41 at 20 / 30 / 40 / 50 / 60 A,
  branch from 5.60 / 5.56 / 5.54 / 5.53 / 5.52 T. At 20 A, below the
  self-consistent start current (~28 A), the states (5.60-5.70 T) are hard
  excitation. W7-X stage 1.05 s here.
- Seeding made robust (0.4.3, 2026-12-23). With the beam at 80 keV in the
  cavity (KIT's P(I) curve), two sensitivity steps failed. In one, the most
  efficient start state sat at the branch's lower end and didn't converge
  with 128 electrons, so nothing was followed. In the other, the best valid
  start was a near-zero side root 420 MHz off (2.3 kW instead of 1.3 MW).
  Now:
  - the best 4 distinct start states are refined in one batch, and the
    best that converges is kept;
  - a seed must reach η_el ≥ 0.02, the branch's own cut;
  - the grid seeds also use F 0.15 and a field 2 steps below MUGS-2's best.

  The 65-point W7-X sweep is unchanged point by point
  (`research/NOTES_VALIDATION.md`).
- Q0 converter, W1 window, K0 collector, then the whole-tube energy balance
  (R5a–R5d), and agreeing the tolerance.

## Holes and false upper ends of the branch (chain 0.9.3, 2026-12-28)

At 96 kV, 40 A, alpha 1.4 the MIT V-2005 tube had "no steady state" at 4.457 T, with 1.26 MW at 4.450 T.
With 128 electrons the equations are slightly rough, and Newton's method from one start value can
stall next to the root. That left holes, and it ended branches: the first field that failed on the way up was
taken for the branch's end, and any field entered above it had no start value.

**Scan:** all ten presets at 13 fields each, 0.1 to 2.5 percent above the branch's lower end.

| | 0.9.2 | 0.9.3 |
|---|---|---|
| Fields without a state, below one that has it | 9 | 0 |
| Weak-end fields newly found | – | 2 |
| Wrong state reported | 1 | 0 |

- **Affected:** `fzk-coax-170` (six fields, 6.75–6.82 T, up to 0.31 efficiency), `ted-coax-170-2mw`,
  `mit-110-te22-6` and `mit-110-te22-6-v2005`. The other six had none.
- **The wrong state:** V-2005 at 4.450 T gave efficiency 0.068, a side solution found directly at that field
  because the branch had stopped early. It is 0.349.
- One value moved without having been missing: `ted-coax-170-2mw` at 6.866 T, 0.293 → 0.302, now in line with
  its neighbours.
- **The repair** (`selfconsistent.mend`, `solve_near`) tries nine start values around the branch's own at each hole,
  and carries the upper end on until the efficiency is below 2 percent. Below 10 percent it must go on falling:
  without that rule two branches ran on into another solution whose efficiency rises again (3 to 4 percent).
- States found before stay the same (to 2e-10), and so do all values on the validation page.
- `mit-110-te22-6` ends at 0.037 and `fzk-coax-170` at 0.030, where that rule or the solver stops them.

## Away from the presets' own settings (chain 0.9.4, 2026-12-28)

`tools/gap_scan.py` on the EliteDesk, chain 0.9.3: ten presets at 11 settings (voltage +-6 percent, current
+-40 percent, alpha +-10 percent, one at a time and four corners), 13 fields each: 110 settings, 1430 fields.
CSV in Hermes' folder `/opt/data/mugs-results/2026-12-28-gap-scan/`, SHA-256
7c26ad02cea675f2993b36bad647e8447f742883b9c2be2c8f69086fc58fb6ef.

- **One setting was wrong:** V-2005 at 90.2 kV, 56 A, alpha 1.54. Nine of 13 fields had no state, three followed a
  side sheet (best efficiency 0.30) and one a piece of the curve. The main sheet reaches 0.547 and is the same with
  64 to 512 electrons. Which of them came out hung on the seventh digit of the entered field.
- **Cause:** the start batch missed the main sheet. **Now:** where the best efficiency found is below 0.85 of MUGS-2's
  best, a second, wider batch is tried (`SC_WIDE_*`). All presets and the other 109 settings are above that, so
  it costs them nothing; their best efficiencies agree with 0.9.3 within 0.004.
- `mend` took a steep, real fall (0.46 to 0.34 in 4 mT) for another solution. A fall is now accepted
  where the frequency goes on smoothly.
- **TED coaxial tube:** the weak tail rose from 2 to 4 percent, another solution. A curve is now cut there.
- **False alarms of the scan:** V-2005 at 56 A, and at alpha 1.54: the steep fall is real.
- **Left:** three curves of 110 stop at 7 to 9 percent efficiency instead of 2 (`mit-170-te28-8` at 1.4 times the
  current and at the high-current corner, `mit-110-te22-6` at that corner). The full scan was not repeated
  with 0.9.4: each setting was run at one field, the wrong one at 12.

### Not yet the same on every machine (chain 0.9.5, 2026-12-29)

CI on the EliteDesk refused 0.9.4: V-2005 at the setting above gave 0.297 at 4.3742 T, where this machine gives
0.476. Random changes of 1e-5 in the start values reproduce it: 11 of 24 runs wrong, now none. Two causes:

- **Wrong state on the right curve (8 runs):** every start value stalled at that very field, and the last resort took
  any state from the start batch. Now start values five times as far, more electrons, and a field 0.002 percent off are
  tried, and a start-batch state counts only if it lies near the curve.
- **Wrong curve (3 runs):** the wide batch refined its four most efficient states, all at the fold, where refining
  fails. It now refines the best at each field and compares the curves.
- **A curve stitched from two sheets**, found by the same noise at that corner of the V-2003 cavity (best 0.235 instead of
  0.54): following hopped from one to the other. The curve now goes through every refined start state that lies
  more than 0.05 above it.

Check: all 110 settings at one field, with noise: every one on its curve, best efficiency within 0.005 of 0.9.4's.

### States are matched by frequency and amplitude, not by efficiency (chain 0.9.6, 2026-12-29)

CI refused 0.9.5 too: V-2005 at 4.383 T gave 0.409 on the EliteDesk instead of 0.318. The true value there is 0.32: with 64 to 1024 electrons the state is 0.317 to 0.324
(78 MHz above the cold mode, amplitude F 0.138), and the side sheet is 0.285 (46 MHz, F 0.027).

The mistake was to judge by efficiency whether a state belongs to the branch. It falls from 0.457 at 4.378 T to
0.318 at 4.383 T, so interpolation between grid points is far off just there. Frequency (71 to 78 MHz) and amplitude
(0.138 at both) go on smoothly. `selfconsistent.off_sheet` now decides everywhere: the filling of holes, the
entered field, the leftovers of the start batch, and whether a better state shows the curve to be wrong.

Checks with noise of 1e-5 in the start values: V-2005 and V-2003 at that corner, 13 fields each, two noise patterns: the
same curve within 0.004. All 110 settings at one field: none off its curve, best efficiency within 0.005 of 0.9.4's.

**A third sheet** (found by tracing the case on the EliteDesk before merging): at 4.386 T there is a state of efficiency
0.39, 197 MHz below the cold mode, amplitude F 0.013. The rule against stitched curves took it for a better point of
the branch and cut the correct upper half off; 0.409 was interpolated onto that. A better state now has to be nearer in
amplitude too (`selfconsistent.back_to_sheet`).
