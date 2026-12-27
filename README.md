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
| `interaction` | Fixed-field interaction (MUGS-2, M4): Danly & Temkin slow-variable equations for harmonic n, η⊥ with Δ optimised, start currents, F² = η⊥ I closure; a beam in a cold-cavity mode in physical units (η_el, power, I_ST in A vs B) | Danly & Temkin peaks n = 2–5 (0.716 / 0.568 / 0.450 / 0.362 vs 0.72 / 0.57 / 0.45 / 0.36); small-signal I_ST vs their Eq. 17 to 1e-3; their worked example's μ and I, and its η⊥ = 0.43 read from the I–μ map (0.421 via the closure) |
| `fullorbit` | Test harness: a probe beam pushed with the relativistic Boris scheme (E and B, exact gyration) through a Cartesian TE field, for checking `interaction` | slow-variable η⊥ reproduced; difference → 0 as β⊥² (0.004 / 0.012 for n = 1 / 2 at β⊥ = 0.2) [@wu2025rock] |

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

### MUGS-1 cold cavity: W7-X TH1507

`src/mugs/cavity.py` solves the non-uniform waveguide equation
f″ + [ω²/c² − (χ′/R(z))²] f = 0 with outgoing-wave conditions at both ends for
the complex frequency ω (shooting + complex secant), giving the axial profile,
frequency and diffractive Q. Run `python examples/mugs1_cavity.py`.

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

![MUGS-1 cavity](mugs1_cavity.png)

### mugs-web (M3)

A small web app runs the chain from a form: an invented magnet tuned to the two
fields, beam compression, a tracked orbit, the operating mode and its coupling,
the cold cavity eigenmode, and (M4) the beam in that fixed cold field: the steady
state at the entered field and current, efficiency against B, and start currents of
the mode and its azimuthal neighbours. It shows the W7-X comparison (each row labelled
independent check, self-consistency, or depends on modelled geometry) and the
plots as inline SVG. Inputs are numbers only, checked against physical bounds;
one run at a time, in a child process with a timeout; repeated inputs are cached.

```bash
nix develop
python -m mugs_web          # http://127.0.0.1:8000  (HOST, PORT to change)
```

Endpoints: `/` (form), `/run?…` (HTML), `/api/run?…` (JSON), `/results` (precomputed
records), `/validation` (MUGS against published values), `/about`, `/healthz`.

### Batch runs and result records (M5)

Heavier work (sweeps) runs in batch, for example on the EliteDesk, and is stored as
result records: one directory per run with the parameters, all outputs, the arrays
and the plots (`src/mugs/results.py`). mugs-web lists and shows them at `/results`.

```bash
nix run .#mugs-cli -- run --set b_cavity_t=5.61 --out results
nix run .#mugs-cli -- sweep sweeps/w7x_field_current.toml --out results --jobs 6
nix run .#mugs-cli -- list results
nix run .#mugs-cli -- validate --jobs 6        # code benchmarks and measured W7-X points
python -m mugs validate --check --jobs 6        # what CI runs: have the /validation numbers moved?
python -m mugs validate --write --jobs 6        # store new ones (a worse status needs --accept "reason";
                                               # changed results need a new chain version)
nix run .#mugs-cli -- validate --jobs 6 --sensitivity   # plus the input sweep and α fits (~3 min)
tools/publish_results.sh testing results      # rsync to the EliteDesk (mugs.testing/results)
```

A sweep file (TOML) names a preset, fixed overrides and the axes to combine; see
`src/mugs/sweep.py` and `sweeps/`. Points already recorded are skipped, so an
interrupted sweep resumes; `--prune` removes the sweep's records that are no
longer among its points (an older chain version).

The sweeps in `sweeps/` run automatically: after each deploy to testing
(`.woodpecker/cd.yaml`) and each promotion to production (`release.yaml`), CI runs
them into that tier's results with the deployed commit (`tools/ci_sweep.sh`).
The manual commands above are for other sweeps and single runs. Don't publish
these with `--delete` from a directory that lacks the automatic sweeps' records:
that would remove them until the next deploy.
Live at **https://mugs.n8k.org** (production). Deployed on the EliteDesk as `mugs.testing`
(LAN only) and `mugs.production` by the
pipeline in `PIPELINE.md`; the image is `nix build .#image`.

## Layout

```
src/mugs/    package (constants, reference, magnet, beam, orbit, modes, cavity,
             chain, plots)
src/mugs_web/ web app (FastAPI + Jinja2 templates)
deploy/      compose.yaml run by the EliteDesk for each tier
examples/    runnable scripts
tests/       pytest validation — run `pytest`
LEARNING.md  study roadmap: physics topic -> MUGS module it unlocks
TODO.md      master to-do list (open actions; links to GitHub issues)
tools/       bib_todo.py: checklist of unverified bibliography entries
docs/        PROJECT.md (plan), ARCHITECTURE.md (software), MODEL.md (physics),
             BIBLIOGRAPHY.md + references.bib (sources; written by Zotero) + inbox/ (new, one file each)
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
(written by Zotero; new sources go to `docs/inbox/<key>.bib`) and cited by key
(`[@key]`); each entry records how far it has been checked. Conventions and workflow:
[`docs/BIBLIOGRAPHY.md`](docs/BIBLIOGRAPHY.md); open items: `python3 tools/bib_todo.py`.
Benchmark values in `src/mugs/reference.py` cite their keys. Main sources so far:
[@novarese2025integrated; @dammertz_w7x_kit; @dammertz2002tps;
@gantenbein_w7x_iaea; @avramides2012euridice].

## Citing

See [CITATION.cff](CITATION.cff); give the version you used.

## Licence

MIT — see [LICENSE](LICENSE).
