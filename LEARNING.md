# Learning roadmap

Each stage pairs the physics and maths you need with the MUGS module it unlocks.
The idea: read until the next module makes sense, build it, check it against a
known answer, repeat. Timings depend heavily on hours per week, so none are given.

Books are listed as well-known standard texts; check editions and availability
yourself. MIT OpenCourseWare (ocw.mit.edu) has free lectures for most of the
foundations.

## Stage 0 — Foundations (runs alongside everything)

| Topic | Why gyrotrons need it | Suggested source |
|---|---|---|
| Single- and multivariable calculus | everything | MIT OCW 18.01 / 18.02 |
| Linear algebra | solvers, mode analysis | MIT OCW 18.06 (Strang) |
| Ordinary differential equations | electron equations of motion | MIT OCW 18.03 |
| Complex numbers & phasors | wave fields, slow-variable equations | any ODE / circuits text |
| Numerical methods in Python | building every module | NumPy/SciPy docs; "Numerical Recipes" for ideas |

## Stage 1 — Charged particles in magnetic fields  → MUGS-0 (done: `magnet`, `beam`, `orbit`)

- Classical mechanics, Lorentz force — MIT OCW 8.01; Taylor *Classical Mechanics*
- Magnetostatics, Biot–Savart, vector potential — MIT OCW 8.02; Griffiths *Introduction to Electrodynamics* ch. 5
- Special relativity (γ, relativistic momentum) — Griffiths ch. 12, or Taylor & Wheeler *Spacetime Physics*
- Gyration, drifts, adiabatic invariants, magnetic mirrors — Chen *Introduction to Plasma Physics and Controlled Fusion* ch. 2

**Exercises with MUGS-0:** change the gun coil target and watch α and the mirror
limit; halve `steps_per_turn` and see when the Boris orbit stops agreeing with
theory; give the electron α above the mirror limit and watch it bounce.

## Stage 2 — Waves and waveguides  → MUGS-1 (cold cavity)

- Maxwell's equations, EM waves — Griffiths ch. 7–9; MIT OCW 8.03 (waves), 8.07
- Circular waveguides, TE/TM modes, Bessel functions, cutoff — Pozar *Microwave Engineering* ch. 3
- Resonators and Q factor — Pozar ch. 6
- Boundary-value problems and eigenvalue solvers (shooting method, finite differences)

**Build:** solve the axial profile f(z) of a tapered cavity for TE28,8 and find the
complex eigenfrequency → frequency and diffractive Q. Target: ≈ 140.3 GHz,
cold Q ≈ 855 (the published 1100 is the self-consistent value, with beam).

## Stage 3 — Electron cyclotron masers  → MUGS-2/3 (interaction)

- Why gyrating electrons bunch in phase (relativistic mass effect) and give energy to the wave
- Slow-variable (averaged) equations, normalised parameters (field amplitude F,
  detuning Δ, length μ), efficiency maps
- Core text: Nusinovich *Introduction to the Physics of Gyrotrons* (Johns Hopkins UP)
- Reference text: Kartikeyan, Borie & Thumm *Gyrotrons: High Power Microwave and
  Millimeter Wave Technology* (Springer)
- Reviews: Thumm, "State-of-the-art of high power gyro-devices" (KIT report, updated yearly)

**Build:** reproduce a published efficiency-vs-detuning curve for a Gaussian field
profile before touching W7-X numbers.

## Stage 4 — Time dependence and mode competition  → MUGS-4

- Coupled-mode theory, time-dependent field equations, numerical stability
  (Crank–Nicolson etc. — see Avramides et al. on numerical schemes, EPJ Web Conf. 2012)
- Read: EURIDICE, ROCK (J. Infrared Millim. Terahertz Waves 2025), TWANG-PIC (Phys. Plasmas 2015) papers

## Stage 5 — Fusion context  (read throughout)

- Chen ch. 1 and later chapters; Freidberg *Plasma Physics and Fusion Energy*
- Electron-cyclotron heating and current drive: why 140/170 GHz and what DEMO needs
- Follow: Journal of Infrared, Millimeter, and Terahertz Waves; IEEE Transactions
  on Plasma Science; Fusion Engineering and Design; the EC workshop proceedings
  (EPJ Web of Conferences)

## Habits

- Every module ships with a test that compares it to an analytic or published value.
- Keep a short lab notebook (`notes/`) of what surprised you; it becomes the
  proposal's "preliminary work" section later.
- When a result disagrees with a paper, assume your code is wrong first. Then
  check whether the paper's definitions differ (sign conventions, efficiency
  definitions and normalisations often do).
