# Early checks in detail: MUGS-0 to MUGS-2

The tables behind the short summaries in the [README](../README.md). The tube is the TH1507 of the Wendelstein 7-X (W7-X)
experiment: 140 GHz, 1 MW, mode TE28,8. Later parts are compared with published values on the
[validation page](https://mugs.n8k.org/validation).

## What each module was checked against

| Module | What it does | Validated against |
|---|---|---|
| `magnet` | Exact coil fields and flux from current loops (elliptic integrals) | textbook loop/solenoid, ∇·B = 0, ∂ψ/∂r = 2πrB_z |
| `beam` | Relativistic kinematics, cyclotron frequency, adiabatic α compression, mirror limit | 28 GHz/T, round-trip identities |
| `orbit` | Single-electron relativistic Boris pusher | energy conservation (~1e-15), Larmor radius, adiabatic theory |
| `modes` | TE_{m,p} cutoff, caustic, beam–wave coupling, resonance check | W7-X 140 GHz gyrotron |
| `interaction` | Fixed-field interaction (MUGS-2, M4): Danly & Temkin slow-variable equations for harmonic n, η⊥ with Δ optimised, start currents, F² = η⊥ I closure; a beam in a cold-cavity mode in physical units (η_el, power, I_ST in A vs B) | Danly & Temkin peaks n = 2–5 (0.716 / 0.568 / 0.450 / 0.362 vs 0.72 / 0.57 / 0.45 / 0.36); small-signal I_ST vs their Eq. 17 to 1e-3; their worked example's μ and I, and its η⊥ = 0.43 read from the I–μ map (0.421 via the closure) |
| `fullorbit` | Test harness: a probe beam pushed with the relativistic Boris scheme (E and B, exact gyration) through a Cartesian TE field, for checking `interaction` | slow-variable η⊥ reproduced; difference → 0 as β⊥² (0.004 / 0.012 for n = 1 / 2 at β⊥ = 0.2) [@wu2025rock] |

## MUGS-0: the beam in the magnet

`python examples/mugs0_chain.py`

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

![MUGS-0 chain](../mugs0_chain.png)

## MUGS-1: the cold cavity

`python examples/mugs1_cavity.py`

`src/mugs/cavity.py` solves the non-uniform waveguide equation
f″ + [ω²/c² − (χ′/R(z))²] f = 0 with outgoing-wave conditions at both ends for
the complex frequency ω (shooting and complex secant).

The solver is validated in `tests/test_mugs1.py`: an exact closed resonator
(to 1e-10), an open step cavity solved independently, an energy-balance Q, and
independence from the output-guide length.

Cavity geometry, all published [@dammertz_w7x_kit; @gantenbein_w7x_iaea]:
2.5° linear downtaper over 16.5 mm, 14.5 mm cylindrical part at R = 20.48 mm,
15.0 mm non-linear uptaper starting at 3°, transitions rounded over 4 mm
(input) and 6 mm (output).

| Quantity | MUGS-1 | Published (cold cavity) |
|---|---|---|
| Frequency | 140.201 GHz | 140.3 GHz (short pulse) |
| Diffractive Q | 854 | 855 (cold-cavity calculation) |

**Read these honestly.** Two things are not published and are modelled:
the uptaper's shape after its initial 3° (ending it at 2° or 5° moves Q by
about 1 %), and how "rounded over a length of 4/6 mm" is drawn (here a parabola
centred on each corner). Q depends strongly on the rounding: 950 at 3/5 mm,
758 at 5/7 mm, 1203 with sharp corners. So the Q match supports this reading
of the papers but is not an independent check of it. The frequency is 0.07 %
low; a 15 µm smaller radius would close it (−6.8 MHz per µm), within what the
published 20.48 mm can resolve.

![MUGS-1 cavity](../mugs1_cavity.png)
