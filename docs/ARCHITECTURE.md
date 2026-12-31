# MUGS — Architecture

Status: Approved 2026-12-20; M5 changes (CLI, records transport, 2026-12-21) approved 2026-12-22; M7 changes (2026-12-22) approved 2026-12-22; G1 gun-type note (2026-12-23) approved 2026-12-23; cavity-from-points and velocity-spread inputs (2026-12-23) approved 2026-12-23; coaxial insert inputs (2026-12-23) approved 2026-12-24; catalogue fields for presets (2026-12-24) approved 2026-12-24; M8 modules (2026-12-23) approved 2026-12-24; web About page and numbered sources (2026-12-25) approved 2026-12-25; loss inputs neutralisation and wall_loss_factor (2026-12-25) approved 2026-12-25; timedep (M8 P2, 2026-12-25) approved 2026-12-25; timedep multimode (M8 P3 step 2, 2026-12-25) and multimode voltage ramps and mode maps (P3 step 3, 2026-12-26) and start-up scenarios (P3 step 4, 2026-12-26) draft, awaiting approval; public mugs-web (validation page, headers, visit log, 2026-12-26) and presets from stored results with the version guard (2026-12-27) draft, awaiting approval

## Overview

MUGS is a Python library (`mugs`) organised as a chain of subsystem modules that
pass typed state objects to each other, plus a thin web app (`mugs-web`) that
runs the chain for a form's parameters and renders the results. Heavy runs are
executed in batch on the EliteDesk and stored as result records that mugs-web
can display.

This document describes the **software**. The **physics** each module
implements — component roles, equations, interfaces, time scales and fidelity
levels (G0–G3, T0–T3, C0–C5, Q0–Q4, W0–W3, K0–K3) — is in
[`docs/MODEL.md`](MODEL.md). Module names below map onto MODEL.md sections.

```mermaid
flowchart LR
    P[GyrotronParams\nreference.py / form] --> M[magnet\ncoils → B, ψ]
    M --> B[beam\nadiabatic α, radius]
    B --> O[orbit\nBoris check]
    M --> CC[cavity\ncold eigenmode f, Q\nMUGS-1]
    B --> I[interaction\nfixed field MUGS-2\nself-consistent MUGS-3]
    CC --> I
    I --> QO[qo\nQ0 ideal converter]
    QO --> WN[window\nW1 lossy slab]
    QO --> K[collector\nK0 energy bookkeeping]
    WN --> EB
    K --> EB[energy balance check]
    I --> R[(result record\nparams + outputs\n+ SVG plots)]
    EB --> R
    subgraph lib [mugs library]
      M; B; O; CC; I; QO; WN; K; EB; MD[modes]; ST[state objects]; RUN[chain runner]
    end
    MD --> CC
    RUN -.drives.-> M & B & CC & I
    U((Visitor / Nate)) -->|HTTPS| N[nginx on Pi]
    N --> W[mugs-web\nFastAPI]
    W -->|live: light stages| RUN
    W -->|reads| RS[(results/ store)]
    E[EliteDesk 32 GB\nbatch sweeps] -->|writes records| RS
    R --> RS
```

## Components

### mugs (library)

- Responsibility: physics models and the chain runner. Pure functions and small
  dataclasses; no I/O except in the runner and plotting helpers.
- Language and tier: Python, Tier 2 (reason: SciPy special functions — Bessel
  zeros, elliptic integrals — ODE/eigen solvers and matplotlib; existing code).
- Modules:

  | Module | Stage | Input → output |
  |---|---|---|
  | `constants` | – | SI constants (scipy.constants) |
  | `reference` | – | Published benchmark parameter sets, each with its definition and citation |
  | `state` | M2+ | shared dataclasses passed between stages (MODEL.md §0.6, §2.6, §4.5): `BeamState`, `FieldMap`, `WaveState`, `CoolantState`, `Losses` |
  | `magnet` | MUGS-0 | coil set → B(r, z), ψ(r, z), field-line radius (MODEL.md §0.8 magnet) |
  | `beam` | MUGS-0 | energy, α, B profile → α(z), beam radius, mirror limit (MODEL.md §2, level T0) |
  | `orbit` | MUGS-0 | magnet + initial state → tracked electron (validation) |
  | `modes` | MUGS-0 | TE_{m,p}, radius → cutoff, caustic, coupling (MODEL.md §3, C0) |
  | `cavity` | MUGS-1 | wall profile R(z), mode → axial profile f(z), frequency, Q_diff, Q_ohm (MODEL.md §3, C1) |
  | `interaction` | MUGS-2/3 | `BeamState` (space-charge corrected) + cavity field → efficiency, `WaveState`, spent `BeamState` with energy distribution, cavity `Losses` (MODEL.md §3, C2–C3) |
  | `qo` | M6 | `WaveState` (cavity mode) + spent `BeamState` → Gaussian `WaveState`, spent `BeamState` passed on, Q.O. `Losses` (ohmic + stray) from stated parameters (MODEL.md §4, Q0) |
  | `window` | M6 | Gaussian `WaveState` + disc thickness, ε_r, tan δ → transmitted and reflected `WaveState`, absorbed power `Losses` (MODEL.md §5, W1) |
  | `gun` | M9 | adiabatic gun theory, level G1: `MagnetronInjectionGeometry` + fields and voltages → `MagnetronInjectionReport`. `carry`: chain inputs from a known point to another voltage and current (`VOLTAGE_RULES`), in front of the chain; used by `sweep` (`alpha_from`), mugs-web and `timedep.DiodeGun` |
  | `gunoptics` | M9 | electron trajectories in a gun, level G3: `Gun` from `geometries/mig/<name>.toml` → `Beam` (α, spread in the cavity); not in the chain yet |
  | `mig` | post-v1 | `MagnetronInjectionGeometry` (+ B from `magnet`) → level G1/G2/G3 solver → `MagnetronInjectionReport` incl. gun-exit `BeamState` (MODEL.md §1.5) |
  | `collector` | M6 | spent `BeamState` + depression voltage → recovered power, heat, reflected fraction, total efficiency (MODEL.md §6, K0) |
  | `balance` | M6 | all stages' `Losses` + beam power → energy-balance residual (MODEL.md §0.7) |
  | `chain` | MUGS-1+ | `GyrotronParams` → runs available stages → `ChainResult` |
  | `results` | M5 | `ChainResult` ↔ result record on disk |
  | `plots` | M3 | `ChainResult` → matplotlib figures / SVG strings |
  | `coax` | M7 | outer profile R(z), insert profile R_i(z) (+ optional corrugation: groove count, width, depth → surface impedance), mode → coaxial eigenvalue χ(z), axial profile, frequency, Q_diff, Q_ohm, coupling; limiting current and depression for a coaxial beam (MODEL.md §3, C1-coax). Same `CavityMode` result as `cavity`, so later stages do not change |
  | `catalogue` | M7 | `data/gyrotrons.toml` → validated entries; `preset(id)` → `GyrotronParams` plus the list of inputs that were defaulted (`assumed`) and their sources; `complete_presets()` for mugs-web. Replaces the tube parameters now held in `reference.py` for chain presets (R17 unchanged: modules stay tube-free) |
  | `schematic` | M7 | `GyrotronParams` + `ChainResult` → one SVG of the tube (R22). Generic shapes from numbers only; cavity drawn to scale, other parts schematic and labelled "not to scale" |
  | `relativistic` | M8 P1 | gyro-averaged relativistic electron equations (p⊥, p∥, phase; RF magnetic force) behind the same interface as the slow-variable push in `selfconsistent`, chosen by `GyrotronParams.electron_model` = `"slow"` (default) or `"relativistic"` (MODEL.md §3, C3r). Tested against `fullorbit` |
  | `timedep` | M8 P2–P3 | `GyrotronParams` + a ramp (voltage, current or field against time) + a list of modes → time series of each mode's amplitude, frequency and power, final field profiles, spent beam; one result record per run (MODEL.md §3, C4). Field: each mode's axial profile advanced in time on MUGS-3's grid by BDF2 (second order, L-stable; Crank–Nicolson left an undamped step-to-step flicker of the cut-off sections that biased the steady power by up to 1 percent), around a carrier that follows the field's frequency so the radiation ends and the detuning are exact at a steady state; electrons pushed through the frozen field twice per field step (predictor–corrector; transit ≪ field time), with either electron model, entry phases relative to the field's at the gun end; spreads as in MUGS-3. P2 (single mode, 2026-12-25): run files `timedep/*.toml` (tube, field, duration, current, field and voltage ramps; a voltage ramp moves the beam through a diode-gun model, `DiodeGun`, pinned to the preset, and rebuilds the MUGS-3 setup with the field's energy density kept continuous) → `python -m mugs timedep` → one result record each (id from the parameters and the run settings; CI runs them with the sweeps, skipping recorded ones). P3 multimode (2026-12-25): `run_modes` advances one envelope per mode, each with its own carrier, ends, wall loss and normalised current, on the operating mode's z grid (`setups_for`, other modes from `chain.cavity_mode`); the ensemble is the operating mode's, repeated at N guiding-centre angles ψ (N prime, ≥ 7, dividing no difference of the modes' azimuthal indices ℓ, so cross terms cancel up to order N − 1), with entry phases relative to the strongest mode's field; mode k reaches an electron with e^{i(ℓ_k ψ − Θ_k − (Δ_k − Δ_0)ζ)} (carrier beat and its transit part). Run files take `modes` and `competitors`. Voltage ramps with several modes (P3 step 3, 2026-12-26): `modes_gun_for` rebuilds every mode's setup for the new beam, each field keeping its physical energy. Mode maps (`modemap`, P3 step 3): the beam at a point (cavity field, cathode field) from the adiabatic invariant anchored at one known point, a voltage rise per point, and the strongest mode at the end, scored against a digitised measured map (`tools/mit_modemap.py`). Start-up scenarios (P3 step 4, 2026-12-26): modes with the same ℓ run together (their beam coupling does not depend on ψ; N is set by the non-zero differences of ℓ); a noise floor per mode (`floor_w`), so that modes decayed early in a long ramp can still start; the gun's p⊥ ∝ V^k (`DiodeGun(perp_exponent=)`, k fitted to the gun code's α along a measured sweep); rebuilt setups keep at least the preset beam's z grid (MUGS-3's grid is set in ζ ∝ β⊥² z); run-file keys `perp_exponent`, `rebuild_tol`, `floor_w`. Runs on the EliteDesk through the CLI; not a live mugs-web stage |

- Stage interfaces: each stage takes and returns the shared state objects of
  `mugs.state` (`BeamState`, `FieldMap`, `WaveState`, `CoolantState`, `Losses`,
  as defined in MODEL.md), plus stage-specific results (e.g. `CavityMode`), so
  stages can be swapped for higher-fidelity levels later without changing
  neighbours. This mirrors the input/output decomposition in Novarese et al.
  (2025), with the departures recorded in MODEL.md §0.4–§0.6.
- Slow (ODE) states exist only from post-v1 levels on (G2 gun thermal, C5
  thermal drift, W2/K3 thermal); v1 stages are algebraic, steady-state maps
  (MODEL.md §0.5). The chain runner is therefore a sequential pipeline in v1,
  and becomes a coupled ODE integrator only when slow states are added.
- **Array-backed electron ensembles (keeps a GPU path open).** Electron
  ensembles (in `BeamState` and inside `interaction`) are stored as arrays with
  one row per electron (structure of arrays: e.g. `p_perp`, `u_par`, `phase`,
  `r_gc` as 1-D arrays), never as lists of Python objects. Hot loops are
  written as whole-array operations, with the array module used through one
  name (`xp = numpy` by default) and no per-electron Python loops or in-place
  tricks specific to NumPy. Parameter sweeps take the grid as arrays or as
  independent points. Then the speed-up path is, in order: vectorise with
  NumPy → compile hot loops with Numba → run sweep points in parallel
  processes on the EliteDesk → swap `xp` for a GPU array library (CuPy or
  JAX) without restructuring. Double precision stays the default; any
  single-precision run must be checked against a double-precision one.
- Key libraries (all in nixpkgs as `python3Packages.*`): numpy, scipy,
  matplotlib; pytest (dev).
- Interfaces exposed: Python API; CLI `python -m mugs run|sweep|list` (M5;
  with the flake `nix run .#mugs-cli -- …`, which stamps records with the git
  commit) for batch runs; `examples/` scripts.

### Magnetron injection gun interface (post-v1, designed now)

So that gun geometries can be tested later without changing the rest of the
chain (MODEL.md §1.5):

- `MagnetronInjectionGeometry` — dataclass loaded from / saved to
  `geometries/mig/<name>.toml`; schema-versioned; electrode outlines as (r, z)
  point lists in metres; units SI.
- Solver protocol: `solve(geometry, field: FieldMap, level) ->
  MagnetronInjectionReport`. Levels G1 (analytic) and G3 (2-D electron optics,
  possibly wrapping an external open-source code) implement the same call.
- `MagnetronInjectionReport` — figures of merit (α, spreads, r_gc, peak cathode
  field, trapping flag) plus the gun-exit `BeamState`, so it plugs into the
  beam-tunnel stage unchanged.
- Sweeps reuse the chain runner and result records (M5): a sweep file lists
  geometries or parameter ranges; each run is one result record.
- Until the `mig` module exists, the chain starts from a prescribed
  `BeamState` (level G0), which is what v1 does. α stays an input until
  then; no voltage rule for α goes into the chain (MODEL.md §1.5, decision
  2026-12-23).
- G1 takes the cathode–anode gap voltage from the gun type: the accelerating
  voltage for a diode (anode at body potential, as in the TH1507), V_mod for
  a triode. Its acceptance test is W7-X's diode α: 1.359 at 84 kV and 1.287
  at 80.1 kV, pinned at 1.3 at 81 kV and 40 A (`validate.diode_alpha`).

### mugs-web

- Responsibility: form for parameters (presets: W7-X; from M7 a drop-down of
  complete catalogue entries, `GET /?tube=<id>`, with assumed inputs listed), run light stages live,
  render plots as inline SVG, show the benchmark comparison table, list and show
  precomputed result records.
- Language and tier: Python, Tier 2 (reason: imports the mugs library directly).
- Key libraries (nixpkgs `python3Packages.*`): fastapi, uvicorn, pydantic
  (input validation with bounds), jinja2 (HTML templates), matplotlib (SVG).
  No JavaScript framework; plain HTML forms.
- Interfaces exposed:
  - `GET /?tube=<id>` form filled with a catalogue preset, a drop-down of
    every complete entry (grouped measured / mixed / design) and the table of
    its inputs with kind, source and what each affects (R21, 2026-12-24;
    `?preset=w7x` still works). The form carries `tube`: the tube supplies
    what the form cannot show (a digitised wall), a coaxial tube adds the
    insert fields, and changed numbers make a custom run "from" that tube. A
    preset's run page shows the catalogue's published results next to
    MUGS's, each marked measured, calculated or target and compared where the
    catalogue's `[<tube>.compare]` says (`catalogue.references`: the cold cavity,
    the published field, or MUGS's branch maximum for measurements, or the field
    of the measurement (`b_t`); an interaction
    code's power before the converter; a target gets
    no difference), with the relative difference ("Variance"; a second column for
    the other reading of alpha) and the cited sources as
    a numbered IEEE-style list (`mugs.bibliography`, from the bibliography
    packaged with the library), and, where alpha's convention is assumed, the other reading's
    power from the `catalogue = "alternatives"` sweep's record (with a link
    to run it live)
  - `GET /run?…` run chain, return HTML page (query
    parameters, not `POST`: a run is a read-only computation, its URL can be
    shared, and no form-body parser is needed). Inputs with a complete result
    record (every stage, no errors, this chain version) are answered from the
    record at once and take no run slot: every preset, from
    `sweeps/web_presets.toml`. Without one (just after a deploy with a new chain
    version, until the sweeps are done) they run live
  - `GET /results`, `GET /results/{id}` precomputed records (M5)
  - `GET /about` what MUGS is, how the tube list is chosen, known limits, contact
    (`MUGS_CONTACT`, an e-mail address or URL, plus GitHub issues), how to cite, and
    links to MODEL.md, ARCHITECTURE.md, CITATION.cff and LICENSE on GitHub
  - `GET /validation` MUGS against published values, each row labelled by what it is
    worth and the misses listed first. The numbers are `src/mugs/validation.json`,
    computed by `python -m mugs validate --write` (`mugs.validation`) and packaged
    with the library; the page says so when the running chain is a newer version.
    Each compared row is green, amber or red by its class's limits
    (`validation.CLASSES`, PROJECT.md decision 2026-12-26). CI's `validate` step
    recomputes the rows and fails on a change the file does not record. It runs on
    `main` after a merge, so it stops the deploy, not the merge; storing a worse status needs
    `--accept "reason"`, which the page shows. It also fails if a result changed
    for the same inputs without a new chain version, or if the file is an older
    version's: stored results, the presets' pages among them, are matched by version
  - `GET /robots.txt` (production: everything but runs; other tiers: nothing),
    `/favicon.svg`, `/favicon.ico`
  - The pages answer `HEAD` too; `/run` and `/api/run` do not (it would cost a run)
  - `GET /healthz` health (returns version, stage list and whether a run is busy)
  - `GET /api/run?…` JSON result of a light run (read-only)
- Run control: one live run at a time (semaphore), per-run timeout (90 s on
  the Pi), in-memory LRU cache keyed by a hash of the validated parameters.
  Each run is a child process (forkserver with mugs preloaded) that computes
  and renders the SVGs, so a timed-out run is killed and `/healthz` stays
  responsive while a run is in progress. The sentence under the Run button
  reports the median time of the last 20 fresh, successful runs on the serving
  host (R23); before the first run it only says that results are cached.

### Catalogue fields added for M7

For the schematic and coaxial presets, `data/gyrotrons.toml` gains (all
optional, units in names): `output_coupling` ("radial" or "axial"),
`internal_mirrors` (count), `insert_taper_deg`, `insert_offset_m`,
`insert_corrugations`, `insert_groove_width_m`, `insert_groove_depth_m`,
`b_gun_t`, `cathode_cavity_distance_m`. Fields stay facts from cited sources;
defaults used by a preset live in `catalogue`, not in the TOML, so the file
never shows an invented number as published. `catalogue.preset(id)` returns, for
every chain input, its value and its kind (published with its citation, derived
with its formula, or assumed), and refuses an entry whose cavity-side inputs are
incomplete (R20). A pitch factor of unstated convention is taken as the cavity
value after depression and marked assumed; `Preset.alternatives` holds the
inputs for the other reading (R20 as amended 2026-12-24). Where MUGS has no steady
state at the published cavity field, the preset opens on MUGS's own branch
(`catalogue.OPEN_FIELD_T`, marked assumed); a tube with axial output gets no
converter loss. Gun field and
cathode-to-cavity distance only affect the illustrative magnet and the beam and
orbit plots; mugs-web lists them under those plots.

Added with `catalogue.py` (2026-12-24, approved 2026-12-24), so that
every preset input is a catalogue fact: `label` (top-level, the preset's
display name), `cavity_profile_table` (a digitised (z, R) table in
`reference.py`, scaled to `cavity_radius_m`), `insert_radius_ref_z_m`,
`insert_taper_start_m`, `insert_rounding_m` and `insert_groove_fraction` (the
surface-impedance model's groove share, when a source gives it rather than a
groove count and width). The W7-X entry gains `body_voltage_v` (26.3 kV, the
prototype's collector depression that `w7x_params` already used).

## Data

- **Parameters:** `GyrotronParams` dataclass; presets from `data/gyrotrons.toml` (`catalogue`); files as
  TOML for batch runs. Two optional inputs (2026-12-23): `cavity_profile_m`, a
  cavity wall as (z, R) points that replaces the tapered parameters (digitised
  or published profiles), and `velocity_spread`, the rms perpendicular velocity
  spread used by MUGS-3 (0 = cold beam, the default; MUGS-2 stays cold).
  Two loss inputs (2026-12-25, chain 0.8.1): `neutralisation`, the fraction of
  the space-charge depression removed by ions in long pulses (0 = none, the
  default; the cavity's energy and α follow, `beam.neutralise`), and
  `wall_loss_factor`, the wall's surface resistance against ideal copper
  (1 = ideal, the default; every ohmic Q uses σ_Cu / factor²). Both are on
  the mugs-web form; catalogue presets keep the defaults, marked assumed,
  until a source gives a value.
  Coaxial insert inputs (2026-12-23, chain 0.6.0; approved 2026-12-24): `insert_radius_m` (None = hollow, the default), `insert_ref_z_m`,
  `insert_taper_start_m`, `insert_taper_deg`, `insert_rounding_m`,
  `insert_corrugation_depth_m`, `insert_groove_fraction`. With an insert the
  `cavity` stage solves through `coax` and `interaction.couple` takes the
  coupling factor and ohmic Q from the coaxial cross section. Tube presets come
  from `catalogue.preset(id)` (`chain.preset_params(id)`, R20, 2026-12-24);
  `w7x_params` still reads `reference.W7X_140GHZ`, and a test keeps the two
  equal.
- **Result record:** a directory `results/<id>/` with `params.toml`,
  `outputs.json` (scalar outputs, stage versions, MUGS git commit, timestamp,
  host), `arrays.npz` (profiles), and `*.svg` plots. `<id>` = short hash of
  params + MUGS version.
- **Volume:** a record is typically kilobytes to a few MB; sweeps may produce
  hundreds of records (tens to hundreds of MB). Retention: keep all curated
  records; prune scratch runs manually.
- **On the EliteDesk** (on the Pi until 2026-12-22): `/opt/cicd/mugs/<tier>/results/`
  mounted read-only into the mugs-web container as `/results` (`MUGS_RESULTS_DIR`).
  The sweeps in `sweeps/` are run into each tier by CI after its deploy
  (`tools/ci_sweep.sh`, decision 2026-12-22). Other records get there by rsync
  over SSH (`tools/publish_results.sh <tier> <dir>`, decision 2026-12-21): the `mugs-results` user owns the two results
  directories and its key may only run rrsync under `/opt/cicd/mugs`, so it
  cannot touch the deploy files. `--delay-updates` keeps half-copied records
  out of view; mugs-web re-reads a record when its `outputs.json` changes.
- **Backups:** source in git (GitHub + Gitea). Curated result records are
  reproducible from params + commit; include `/opt/cicd/mugs/production/results`
  in the existing Borg backup if regeneration is slow.

## Interfaces

- Python API and CLI (above).
- HTTP: mugs-web endpoints (above). No MCP endpoint in v1.
- Scheduled jobs: none in v1.
- External APIs: none at runtime. All benchmark data is in `reference.py` with
  citations.

## Deployment

- **Built by:** project `flake.nix`
  - `devShells.default`: python3 with numpy, scipy, matplotlib, pytest, fastapi,
    uvicorn, pydantic, jinja2 (+ ruff for lint)
  - `devShells.ci`: same minus interactive tools
  - `packages.mugs`: `buildPythonPackage` from `pyproject.toml`
  - `packages.mugs-web` and `packages.image`
    (`dockerTools.streamLayeredImage`, x86_64 for the EliteDesk)
  - systems: `aarch64-linux` (Pi), `x86_64-linux` (EliteDesk, NixyBookPro)
- **CI (Woodpecker, server on the Pi, from the Gitea mirror; image and deploys on the
  EliteDesk's agent):** `nix develop .#ci -c
  pytest` (including the whole-tube energy-balance test once M6 stages exist);
  lint; run `examples/mugs0_chain.py` as a smoke test; build the
  mugs-web image; deploy to testing on green `main`; production on manual
  approval.
- **Runs as:** mugs-web container per tier (testing, production), uvicorn with a
  single worker, bound to `127.0.0.1`.
- **Ports and hostnames:** ports from the project's reserved block 8270–8279
  (testing 8270, production 8271); nginx hostnames `mugs.testing` and
  `mugs.production` with the shared certificate (SAN list and
  `modules/etc-hosts.nix` updated per the usual workflow), on the Pi's nginx,
  which proxies to the EliteDesk. NixOS modules: `hosts/elitedesk/projects/mugs.nix`
  (the tiers) and `hosts/nixos/projects/mugs-pipeline.nix` (names, probes); deploy
  contract in `PIPELINE.md`.
- **Resource expectations on the Pi:** idle ~150–250 MB RAM per tier
  (Python + NumPy/SciPy/matplotlib; estimate, to be measured); a live MUGS-0
  chain took ~4 s of one core on a laptop at M3, likely 2–4× longer on the Pi
  (estimate); the full M6 chain with plots takes about 3 s on an x86_64
  workspace core (measured 2026-12-22). mugs-web now runs on the EliteDesk, and
  the page reports the time measured there (R23). Disk: image ~0.5–1 GB
  (estimate), results as above.
- **EliteDesk (batch host, not a deploy target in v1):** `nix run .#mugs --
  chain …` or `nix develop` + CLI; x86_64; 32 GB RAM for sweeps and later
  MUGS-3/4 runs.
  CPU: Intel Core i5-9500, 6 cores / 6 threads, 3.0 GHz base, up to 4.4 GHz,
  9 MB L3, AVX2 + FMA (Nate, 2026-12-18). Theoretical double-precision peak
  about 6 cores × 4.4 GHz × 16 flop/cycle ≈ 420 GFLOP/s (two 4-wide FMA units
  per core; all-core turbo is lower, NumPy reaches a fraction of it). Sweeps
  parallelise over the 6 cores.
  No discrete GPU. The SFF case takes a low-profile card up to about 70 W
  (Nate, 2026-12-18), an option kept open by the array-backed ensembles
  above; see "GPU acceleration" under Alternatives considered for when to
  revisit it. CPU core count, not GPU, sets sweep throughput in v1.
- **Lenovo Legion laptop (optional second batch host, not always on):**
  AMD Ryzen 7 5800H, 8 cores / 16 threads, AVX2 + FMA, 16 MB L3; NVIDIA
  GeForce RTX 3060 Laptop GPU (GA106M, 6 GB), driver installed (Nate,
  2026-12-18). Same flake and CLI as the EliteDesk (x86_64-linux), with a
  CUDA-enabled build (`allowUnfree`) only if the GPU is used. On CPU it is
  likely as fast as or faster than the EliteDesk for sweeps, but sustained
  load is thermally limited and sleep, battery and availability interrupt
  long runs, so the EliteDesk stays the main batch host. Its GPU is a
  consumer GeForce part: FP64 runs at about 1/64 of FP32 (as far as known),
  so it is useful only for runs that tolerate FP32 (checked against FP64).

## Secrets

| Name | Scope (runtime / CI) | Used by |
|---|---|---|
| (none in v1) | – | – |

## Observability

- `GET /healthz` per tier → Prometheus blackbox probe; alert if down > 5 min
  (production only).
- Logs: app logs to stdout → journald → Loki on the EliteDesk (both keep 30
  days). Each request but /healthz logs one JSON `"event": "visit"` line
  (`mugs_web/visits.py`: host, path, status, ms, tube, Cloudflare's country, the
  visitor's network cut to /24 or /48, user agent, referrer); it replaces uvicorn's
  access log. Each run logs param hash, stages run, duration, cache hit/miss,
  outcome (`"event": "run"`). The "MUGS visitors" Grafana dashboard reads both
  (NixOS config repo, `hosts/nixos/projects/mugs-pipeline.nix`).
- Metrics worth having later: run duration histogram, timeouts, cache hit rate
  (prometheus-client), if the demo gets real use.

## Security

- Trust boundaries: testing, home network → the Pi's nginx (TLS) → the
  EliteDesk's LAN proxy → mugs-web on 127.0.0.1. Production, the same plus the
  internet → Cloudflare (TLS, a rate-limiting rule) → the cv-mcp Cloudflare
  Tunnel → cloudflared on the Pi → the LAN proxy, at https://mugs.n8k.org with
  no sign-in (PROJECT.md decision 2026-12-26). No inbound port is opened.
- What a visitor can reach: the form, runs (GET only), result records (mounted
  read-only), /about, /healthz and the JSON API. No write endpoint, no secrets,
  no accounts and no cookies. The visit log (Observability) keeps a visitor's
  network (/24 or /48, not the full address), country, user agent and referrer
  for 30 days, as /about says.
- Inputs: only numeric parameters and preset names, validated by pydantic with
  physical bounds (e.g. 0 < B ≤ 15 T, 1 kV ≤ V ≤ 200 kV, 0 < α < 3, small mode
  indices). No file paths, code or formulas accepted from users.
- Response headers (`mugs_web/security.py`), on every response: a content security
  policy (scripts only with the request's nonce, nothing loaded from elsewhere, no
  framing), `nosniff`, a referrer policy and a permissions policy.
  Strict-Transport-Security is left to Cloudflare.
- Abuse: worst case is CPU exhaustion; mitigated by the single-run semaphore
  (one run at a time, a busy page after the queue wait), the timeout, the cache
  and, in production, Cloudflare's per-client rate limit on run requests. A
  flood makes the demo answer "busy" but cannot use more than one EliteDesk
  core. Results store is mounted read-only.
- No secrets and no user accounts. The only personal data kept is the visit log
  (Observability): a visitor's network cut to /24 or /48, country, user agent and
  referrer, for 30 days, as /about says.

## Alternatives considered

- **Full 3-D particle-in-cell of the whole tube (VSim, CST Particle Studio,
  MAGIC):** rejected. These model everything self-consistently
  [@smith_techx_gyrotron_sim], but even a 42 GHz low-order-mode tube with a
  prescribed beam took ~7.7 h on a data-centre GPU [@balk2015cst]; a 140 GHz
  TE28,8 fusion tube is far larger, and system-level, thermal-time-scale
  studies need thousands of runs. MUGS uses reduced models and raises fidelity
  per component instead.
- **Whole-beam-path electron optics with a prescribed cavity field** (Ariadne +
  Phaedra, [@marti2024overall]): the closest existing coupled approach and the
  model for MUGS level C3 + electron tracking; not reused directly (code not
  open as far as known), and electrostatic only — MUGS adds the multiphysics
  and system-level loops.

- **Rust/Go core (Tier 1):** rejected for v1; no scientific stack comparable to
  SciPy for special functions and solvers, and the bottleneck is learning
  physics. Revisit for hot loops (multimode, PIC) post-v1, e.g. via PyO3.
- **Streamlit / Panel:** less code for interactive controls, but heavier,
  unverified on aarch64 in nixpkgs, and less control over health endpoints;
  FastAPI chosen.
- **Wrapping existing codes (EURIDICE, ESRAY…) as in Novarese et al.:** most
  are closed or unavailable; MUGS implements its own simplified models to learn
  the physics and stay open.
- **GPU acceleration:** not needed for v1. v1 problems are small (single
  runs take milliseconds to seconds; an F–μ efficiency map with a vectorised
  grid takes seconds to minutes on a CPU; estimates), sweeps parallelise
  across CPU cores, and, as far as known, the ~70 W low-profile cards that fit
  the EliteDesk (RTX A2000 / RTX 4000 SFF class) run FP64 at a small fraction
  of their FP32 rate, while interaction codes normally use double precision.
  Order of magnitude (Claude, from memory, to check before buying): an RTX
  A2000-class card at roughly 8 TFLOP/s FP32 and 1/32 of that in FP64 gives
  about 0.25 TFLOP/s FP64, below the i5-9500's ≈ 0.4 TFLOP/s theoretical
  FP64 peak. A GPU only pays off here for work that tolerates FP32.
  **Kept open** by the array-backed ensembles rule (Components). **Revisit
  when** C4 (time-dependent multimode; EURIDICE needs ~24 h on 16 cores for a
  heavy start-up run [@avramides2012euridice]) is started, or when a sweep no
  longer finishes overnight on the EliteDesk after the NumPy → Numba →
  multiprocessing steps, or for machine-learning surrogates (a PROJECT.md
  non-goal for v1). Before buying, check the card's FP64 rate and whether the
  run tolerates FP32.
- **Live heavy runs with a job queue on the Pi:** rejected; precompute on the
  EliteDesk instead.
- **GitHub Actions CI:** rejected in favour of Nate's standard Woodpecker setup.
