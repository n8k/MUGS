# MUGS — Mostly Unified Gyrotron Simulator

A learning-first attempt to chain gyrotron subsystem models into one simulator:

```
magnet ─► electron beam ─► cavity interaction ─► output / launcher ─► collector
  (B field)  (radius, α)     (power, efficiency,     (Gaussian beam)    (spent-beam
                              mode competition)                          heat load)
```

**Why.** MW-class gyrotrons are a key component for ECRH in fusion devices. Mature
codes exist for *individual* subsystems (gun: ESRAY/DAPHNE/ARIADNE; cavity:
EURIDICE/ROCK/TWANG/SELFT; launcher; collector). A 2025 paper (Novarese et al.,
*Fusion Eng. Des.* 218) lays out the interfaces for an integrated simulator but
presents no coupled results. The closest coupled work follows the electron beam
from gun to collector in one electron-optics model with a prescribed cavity field
(Marti et al., *Phys. Plasmas* 31, 2024), but without the thermal and other
multiphysics loops. MUGS is an open, honest-sized attempt at the full
system-level coupling, built to learn the physics one module at a time.

**"Mostly."** Each module starts with the simplest physics that is still correct,
gets checked against analytic limits and published data, and only then gets more
detailed. Nothing here is design-grade.

## Status: MUGS-0

| Module | What it does | Validated against |
|---|---|---|
| `magnet` | Exact coil fields and flux from current loops (elliptic integrals) | textbook loop/solenoid, ∇·B = 0, ∂ψ/∂r = 2πrB_z |
| `beam` | Relativistic kinematics, cyclotron frequency, adiabatic α compression, mirror limit | 28 GHz/T, round-trip identities |
| `orbit` | Single-electron relativistic Boris pusher | energy conservation (~1e-15), Larmor radius, adiabatic theory |
| `modes` | TE_{m,p} cutoff, caustic, beam–wave coupling, resonance check | W7-X 140 GHz gyrotron |

### Benchmark: W7-X 140 GHz / 1 MW gyrotron (TE28,8)

Run `python examples/mugs0_chain.py` inside `nix develop` (or after `pip install -e .`):

| Quantity | MUGS-0 | Published |
|---|---|---|
| TE28,8 cutoff for R = 20.48 mm | 140.02 GHz | 140 GHz |
| Pitch factor at cavity (tracked orbit from gun end) | 1.293 | 1.3 (input) |
| Beam guiding-centre radius at cavity (tracked) | 10.10 mm | 10.1 mm |
| First co-rotating coupling maximum | 10.04 mm | beam radius 10.1 mm |

**Read these honestly.** The orbit rows check *self-consistency* (orbit tracking
agrees with adiabatic theory when given the published α and radius), not a
prediction. The magnet geometry is **invented**, just tuned to the published
cavity (5.56 T) and gun (0.237 T) fields, and it has no flat-top over the cavity.
The coupling-maximum row is a genuine independent check: the published beam
radius sits on the first maximum of the computed coupling factor.

![MUGS-0 chain](mugs0_chain.png)

### MUGS-1 cold cavity (draft: assumed tapers)

`src/mugs/cavity.py` solves the non-uniform waveguide equation
f″ + [ω²/c² − (χ′/R(z))²] f = 0 with outgoing-wave conditions at both ends for
the complex frequency ω (shooting + complex secant), giving the axial profile,
frequency and diffractive Q. Run `python examples/mugs1_cavity.py`.

The solver is validated in `tests/test_mugs1.py`: an exact closed resonator
(to 1e-10), an open step cavity solved independently, an energy-balance Q, and
independence from the output-guide length.

| Quantity | MUGS-1 | Published (cold cavity) |
|---|---|---|
| Frequency | 140.197 GHz | 140.3 GHz (short pulse, before thermal expansion) |
| Diffractive Q | 1174 | 855 (cold-cavity calculation) |
| Q over taper sweep (input 2–3°, output 2–3.5°) | 1114 – 1249 | – |

**Not a benchmark yet.** Only the midsection (R = 20.48 mm, L = 14.5 mm) is
published; the tapers are assumed typical values and the real cavity has rounded
transitions. The frequency is within 0.07 %, but Q is 37 % high and no typical
taper choice brings it down to 855. That is why M2 waits for the real wall
profile (TODO.md, issue #1).

![MUGS-1 cavity](mugs1_cavity.png)

## Layout

```
src/mugs/    package (constants, reference, magnet, beam, orbit, modes)
examples/    runnable scripts
tests/       pytest validation — run `pytest`
LEARNING.md  study roadmap: physics topic -> MUGS module it unlocks
TODO.md      master to-do list (open actions; links to GitHub issues)
docs/        PROJECT.md (plan), ARCHITECTURE.md (software), MODEL.md (physics)
research/    BRAINSTORM.md (where the plan came from)
```

## Roadmap

- **MUGS-1 — cold cavity:** solve the axial field profile of a tapered cavity
  (the non-uniform waveguide equation of Vlasov et al.), get frequency and diffractive Q;
  compare with the published cold-cavity Q ≈ 855 and the ≈ 140.3 GHz
  short-pulse frequency of W7-X.
- **MUGS-2 — single-mode interaction, fixed field:** slow-variable electron equations
  in a given cavity field → efficiency vs. detuning and field amplitude.
- **MUGS-3 — self-consistent single mode:** electrons modify the field; steady-state
  output power and electronic efficiency vs. W7-X (≈ 1 MW out; ≈ 30 % without,
  ≈ 45–50 % with depressed collector — see docs/MODEL.md §0.7), with K0
  collector energy bookkeeping and a whole-tube energy balance.
- **MUGS-4 — time-dependent multimode:** start-up and mode competition (TE28,8 vs
  neighbours); compare with EURIDICE-style published results.
- **MUGS-5 — spent beam and collector:** energy spectrum from MUGS-3/4 → depressed-
  collector efficiency and wall power loading.
- **Later:** a non-adiabatic gun model, launcher/quasi-optics, thermal drift loop
  (cavity heating → deformation → frequency shift), reduced-order "fast mode".

## Sources

All sources are in the master bibliography [`docs/references.bib`](docs/references.bib)
and cited by key (`[@key]`); each entry records how far it has been checked.
Benchmark values in `src/mugs/reference.py` cite their keys. Main sources so far:
[@novarese2025integrated; @dammertz_w7x_kit; @dammertz2002tps;
@gantenbein_w7x_iaea; @avramides2012euridice].

## Licence

MIT — see [LICENSE](LICENSE).
