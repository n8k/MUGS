# MUGS — Physical Model

Status: Draft — all six components walked through; awaiting review

This document describes the **physics** of a gyrotron as MUGS models it.
`ARCHITECTURE.md` describes the **software**. The decomposition follows
Novarese et al., "An integrated simulator towards a digital twin for MW-class
Gyrotrons for fusion reactors", *Fusion Eng. Des.* 218 (2025) 115157
(below: "Novarese"), which splits the tube into six main components.

## Conventions

**Citations.** Sources are cited by key, pandoc style — `[@key]` — and every
key is an entry in the master bibliography [`docs/references.bib`](references.bib),
which also records how far each source has been checked (`mugs_status`:
fulltext / summary / abstract / secondary / textbook). New sources may sit in
`docs/inbox/` (one `<key>.bib` file per entry) until imported into Zotero. A test checks that
every cited key exists. Conventions and workflow: [`BIBLIOGRAPHY.md`](BIBLIOGRAPHY.md).

Provenance labels used throughout: **[N]** = stated in Novarese
[@novarese2025integrated]; **[std]** =
standard textbook physics supplied by MUGS (Novarese gives no explicit
equations); **[MUGS]** = a modelling choice made by this project;
**[unverified]** = plausible but not yet checked against a source.

Each component section (§1–§6) uses the same template:

1. **Role** — what the component does.
2. **Physics** — the processes inside it.
3. **Novarese interface** — u, x, y exactly as the paper lists them.
4. **Time scales** — which quantities are true (slow) states and which are
   instantaneous (algebraic) maps.
5. **MUGS model** — a fidelity ladder from simplest to most detailed, and
   which level MUGS has.
6. **Sources and open questions.**

---

## 0. Overall model

### 0.1 What a gyrotron does, end to end [std]

A gyrotron converts the kinetic energy of a gyrating electron beam into a
high-power millimetre-wave beam. Electrons emitted in the MIG are accelerated
(~80 kV) and magnetically compressed into a thin hollow beam whose electrons
spiral at the cyclotron frequency. In the cavity, which resonates in a high-
order TE mode near that frequency, the electrons bunch in gyration phase and
give part of their transverse energy to the wave. The wave is converted to a
Gaussian beam by the quasi-optical system and leaves through the diamond
window; the spent electrons continue to the collector, where part of their
remaining energy is recovered by a decelerating ("depressed") potential and
the rest becomes heat.

### 0.2 Formulation: interconnected state-space blocks [N]

Each component is a dynamic block (Novarese Eq. 1):

```
dx/dt = f(x, u, t),   x(0) = x0,   y = h(x, u)
```

with f: R+ × Rⁿ × Rᵐ → Rⁿ and h: Rⁿ × Rᵐ → Rᵖ [N]. Outputs of one block are
inputs of its neighbours. The whole tube is the interconnection of the six
blocks plus their external inputs; its state is the concatenation of the
block states. Stated reasons: easier interconnection, and linearisation for
stability analysis and control design [N].

### 0.3 Block diagram and signals [N, Fig. 3]

Novarese Fig. 3, redrawn (the paper's figure is not copied into this repo):

```mermaid
flowchart LR
    FP[Filament power] --> MIG
    CC[Coil current s] --> MIG
    AV[Anode s and cathode voltage] --> MIG
    OIL[Oil IN] --> MIG --> OILO[Oil OUT]
    MIG -->|"S1 e⁻ current density"| BT[B.T.]
    MIG -->|"S2 E and B field"| BT
    BT -->|"S3 parasitic wave"| MIG
    BT --> ABS[Absorbed field]
    BT -->|"S4 e⁻ current density"| CAV[Cavity]
    SC[SC coil current s] --> CAV
    CW[Coolant IN] --> CAV --> CWO[Coolant OUT]
    CAV -->|"S5 spent e⁻ current density"| QO[Q.O.]
    CAV -->|"S6 mm-EM waves"| QO
    QW[Coolant IN] --> QO --> QWO[Coolant OUT]
    QO -->|"S7 spent e⁻ current density"| COL[Collector]
    QO -->|"S8 Gaussian wave beam"| WIN[C.V.D.W.]
    SW[Sweeping coil current s] --> COL
    KW[Coolant IN] --> COL --> KWO[Coolant OUT]
    WW[Coolant IN] --> WIN --> WWO[Coolant OUT]
    WIN --> TX[Transmitted Gaussian wave beam]
    WIN --> RF[Reflected wave beam]
```

**Internal signals (block → block)**

| # | From | To | Signal | Physical carrier |
|---|---|---|---|---|
| S1 | MIG | B.T. | e⁻ current density (ρ_e, v_e) | electron beam |
| S2 | MIG | B.T. | E and B fields | fields at the gun exit |
| S3 | B.T. | MIG | parasitic wave (E_p, B_p) | backward-travelling EM waves |
| S4 | B.T. | Cavity | e⁻ current density | electron beam at cavity entry |
| S5 | Cavity | Q.O. | spent e⁻ current density | electron beam after interaction |
| S6 | Cavity | Q.O. | mm-EM waves | TE_{m,p} output mode |
| S7 | Q.O. | Collector | spent e⁻ current density | beam passing the launcher (not touching its wall [N]) |
| S8 | Q.O. | C.V.D.W. | Gaussian wave beam | converted output beam |

**External inputs (actuators and boundary conditions)**

| Block | Inputs |
|---|---|
| MIG | filament power (I_filament, ΔV_filament), anode(s) & cathode voltage, coil current(s), oil Γ/T/p IN |
| B.T. | — (none drawn) |
| Cavity | superconducting (SC) coil current(s), coolant Γ/T/p IN |
| Q.O. | coolant Γ/T/p IN |
| C.V.D.W. | coolant Γ/T/p IN |
| Collector | sweeping coil current(s), coolant Γ/T/p IN |

**External outputs**

| Block | Outputs |
|---|---|
| MIG, Cavity, Q.O., C.V.D.W., Collector | coolant / oil Γ/T/p OUT |
| B.T. | absorbed field (power absorbed in the lossy ceramic rings) |
| C.V.D.W. | **transmitted Gaussian wave beam** (the useful output), reflected wave beam |

### 0.4 Gaps and inconsistencies in Fig. 3 [MUGS]

Things the figure (or the paper) does not show, and how MUGS treats them:

1. **Body / depression voltage** is absent from Fig. 3. Novarese uses the tube
   body potential only as a collector parameter with the collector grounded
   [N]. MUGS makes it an explicit power-supply input, because it sets energy
   recovery and overall efficiency (§0.7).
2. **Window reflection is drawn leaving the system**, but physically a
   reflected wave travels back through the Q.O. system into the cavity and can
   perturb frequency and mode stability. MUGS keeps a reflected-power path
   Window → Q.O. → Cavity as an optional feedback (off in v1).
3. **Stray radiation** in the Q.O. system (η_stray, Eq. 5 [N]) and **ohmic
   wall losses** appear in the component equations but not in Fig. 3. MUGS
   lists them as loss outputs so the energy balance closes (§0.7).
4. **No coolant on the beam tunnel**, although it absorbs parasitic power.
   Kept as drawn for now; revisit in §2.
5. **The magnetic field is global.** Fig. 3 attaches coil currents to the MIG,
   cavity and collector only, but the same superconducting magnet sets B in
   the beam tunnel and Q.O. region too. MUGS computes B(r, z) once in the
   magnet auxiliary model and gives every block the field it needs.
6. **Eq. 2 vs Fig. 3/4:** the MIG's coil current(s) appear in the figures but
   not in Eq. 2's input vector (see §1.3).
7. **Notation:** Novarese lists E, B (and ρ_e, v_e) as both states and outputs
   of several blocks without explaining why [N]; see §0.5.

### 0.5 Feedback loops and time scales

**Feedback loops** (Novarese notes that the physics spans different time
scales with several feedback loops, e.g. cavity wall deformation shifting the
frequency and the beam feeding back on the field [N]):

| Loop | Path | Time scale | In MUGS v1? |
|---|---|---|---|
| L1 Emission–temperature | emitter T → I_b → emission cooling → T (§1) | s–min | no (G2 level) |
| L2 Parasitic waves | B.T. waves → MIG trajectories → beam → B.T. | ns | no |
| L3 Beam–wave | electrons ↔ cavity field (self-consistency) | ns–µs | yes (MUGS-3) |
| L4 Thermal drift | ohmic loss → wall T → deformation → frequency shift | s–min | no (post-v1 thesis candidate) |
| L5 Window reflection | window → Q.O. → cavity | ns | no |
| L6 Beam-current control | measured I_b → filament power (operator / controller) | s | no |
| L7 Collector reflection | electrons reflected by the depression field → Q.O. → cavity (§6) | ns | no |

**Departure from Novarese: fast vs slow variables [MUGS].** Fields and beam
quantities settle in nanoseconds; temperatures and coolant evolve over seconds
to minutes. MUGS treats fast quantities as **algebraic** (instantaneous maps
evaluated at each step) and keeps only slow quantities as ODE states. The
exception is the cavity field amplitude and phase, a true dynamic state in
time-dependent interaction models (MUGS-4). This keeps the coupled model small
and non-stiff, and is consistent with Novarese's preference for lumped /
reduced models over high-fidelity codes for system-level use [N].

### 0.6 What is passed between blocks [MUGS]

Novarese passes the beam as ρ_e, v_e and the waves as E, B (full
distributions/fields). MUGS passes compact objects:

| Object | Contents (provisional) | Signals |
|---|---|---|
| **BeamState** | kinetic energy, current, guiding-centre radius, pitch factor α, spreads (Δα, ΔE/E); optionally a sampled electron ensemble | S1, S4, S5, S7 |
| **FieldMap** | B(r, z) from the magnet model; E only where needed | S2, auxiliary |
| **WaveState** | mode (m, p), frequency, power, (complex amplitude); later Gaussian-beam parameters | S6, S8, reflected |
| **CoolantState** | Γ, T, p | all coolant ports |
| **Losses** | absorbed / ohmic / stray power per block | closes the energy balance |

The BeamState is defined in §2.6.

### 0.7 Global quantities and energy balance [std]

With beam voltage V_b, beam current I_b and collector depression voltage
V_dep:

```
P_beam    = V_b · I_b                              electron beam power
P_rf      = power transferred from beam to wave in the cavity
P_out     = transmitted power after the window
P_rec     ≈ V_dep · I_b                            power recovered by depression
η_el      = P_rf  / P_beam                         electronic (interaction) efficiency
η_out     = P_out / P_beam                         output efficiency (no depression)
η_total   = P_out / (P_beam − P_rec)               total efficiency with depressed collector
```

Energy must balance:

```
P_beam = P_out + P_cavity,ohmic + P_QO,losses+stray + P_window,abs + P_refl
       + P_BT,abs + P_collector,heat + P_rec
```

MUGS uses this balance as a **global validation test**: every block reports
its losses, and the chain must account for P_beam within numerical tolerance.
Once space charge and depression fields are included, beam power must be
accounted for as **total** energy (kinetic + electrostatic potential), not
kinetic energy alone — the approach used by Marti et al. for whole-beam-path
power accounting [@marti2024overall]. The size matters: in their Fig. 3 the
kinetic-only estimate shows a ≈ 0.05 MW "loss" with no RF field at all
(≈ 4 percent of the 1.17 MW generated), because the space-charge potential at
the cavity exit differs from the entrance (values read from the plot; see
`research/NOTES_MARTI_2024.md`). That is the same size as MUGS's benchmark
tolerances, so MUGS evaluates the space-charge potential (§2) at the cavity
entrance and exit and books the difference. At cavity level the same balance does
more than check the result: it **determines the operating frequency** (§3.8,
note P3) [@pagonakis2025phaedra].
Published efficiencies use different definitions (with/without depression,
before/after the window); every MUGS benchmark states which one it uses.

### 0.8 Auxiliary systems [MUGS]

Novarese covers the six main components and treats magnet, power supplies and
cooling as inputs; it states that the magnet system, power supplies and
cooling loops are not covered in detail [N]. MUGS makes them explicit:

| Auxiliary | Provides | MUGS status |
|---|---|---|
| Magnet system (SC main coil, gun coil, sweep coils) | B(r, z) for all blocks; coil currents as inputs | MUGS-0 (`magnet.py`, invented geometry) |
| Power supplies (cathode, modulation anode, body/depression, filament) | voltages, filament power; W7-X limits: V_cathode < 65 kV, I_beam < 60 A, V_body < 35 kV, P_DC < 3.3 MW, accelerating voltage = V_cathode + V_body [@avramidis_towards15mw] | not yet |
| Cooling loops (MIG oil; water for cavity, Q.O., window, collector) | coolant Γ, T, p | not yet |

### 0.9 Related integrated work [MUGS]

Novarese et al. state that an overall simulator is missing and only define its
interfaces [@novarese2025integrated]. The closest existing coupled simulation
is Marti et al. [@marti2024overall]: the electron-optics code Ariadne follows
the beam through the **whole gyrotron geometry** (MIG, cavity, launcher end,
mirror box, single-stage depressed collector), with a fixed-profile,
self-consistent cavity field whose profile, frequency and Q come from the
interaction code Phaedra; generated power agrees with Phaedra to ~2.5 % (TCV
dual-frequency gyrotron, 126 GHz, TE26,7, 1 MW). It is electrostatic plus a
prescribed RF field, without thermal, cooling or drift loops, beam tunnel or
quasi-optics. Full 3-D particle-in-cell tools (VSim, CST, MAGIC) can in
principle simulate a whole tube [@smith_techx_gyrotron_sim] but are far too
costly for system-level studies [@balk2015cst].

The same ETH group describes the cavity code Phaedra in detail and states
its direction: Ariadne's electron optics and a new quasi-optical module are to
be built into Phaedra, with the ultimate goal of unifying all simulation tools
required for gyrotron *design* into a single code [@pagonakis2025phaedra].
That is unification of high-fidelity design tools (electron optics, cavity,
quasi-optics), not of the thermal, cooling, power-supply and drift physics of
a running tube; Phaedra's implementation is to be published separately and
there is no indication it is open source.

So MUGS's contribution is not "the first coupled simulation" but an **open,
multiphysics, system-level** coupling of all six components plus auxiliaries,
with reduced models whose fidelity can be raised component by component.

### 0.10 MUGS coverage by component

| § | Component | Novarese eq. | MUGS v1 level | Milestone |
|---|---|---|---|---|
| 1 | MIG | Eq. 2 | G0 prescribed beam; for voltage ramps a diode-gun scaling, p⊥ ∝ V^k (`timedep.DiodeGun`, M8); G1/G2 post-v1 | M0, M8 |
| 2 | Beam tunnel | Eq. 3 | T0 adiabatic transport (done); of T1, the space-charge depression (M6), its long-pulse neutralisation (chain 0.8.1) and the α spread as an input (chain 0.5.0, Gaussian in α from 0.7.0); spread propagation and reflected fraction not built | M0, M6 |
| 3 | Cavity | Eq. 4 | cold cavity → fixed-field → self-consistent single mode (C0–C3), coaxial cavities (M7), relativistic electrons (C3r) and time-dependent single mode and multimode (C4) | M2, M4, M6, M7, M8 |
| 4 | Q.O. system | Eq. 5 | Q0 ideal converter (stated loss parameters) | M6 — done (chain 0.4.0, `converter.py`) |
| 5 | C.V.D.W. (window) | Eq. 6 | W1 lossy-slab transmission / reflection / absorption | M6 — done (chain 0.4.0, `window.py`) |
| 6 | Depressed collector | Eq. 7 | K0 bookkeeping in v1 (chain 0.4.0, `collector.py`); K1–K3 post-v1 | K0 done; rest post-v1 |
| – | Magnet | – | coil fields, flux, field lines | M0 |

---

## 1. Magnetron Injection Gun (MIG)

### 1.1 Role

Produces the electron beam: a thin, hollow, gyrating annular beam with the
required energy (~81 keV for W7-X), current (~40 A), radius and pitch factor
α, and the smallest practical velocity spread. Velocity spread matters because
electrons with different α resonate differently in the cavity, reducing
efficiency and favouring unwanted modes.

### 1.2 Physics

Novarese Fig. 4 splits the MIG into four interacting sub-models. MUGS uses the
same split.

**(a) Heat conduction (slow).** A tungsten emitter is heated by radiation from
current-carrying filaments; it is cooled by the energy carried off by emitted
electrons, by conduction and radiation to other MIG parts, and by convection to
cooling oil [N]. Novarese's state is T_i, "the temperature of the i-th
component of the MIG" [N], i.e. a **multi-node lumped thermal network**, not a
single temperature. Generic node equation [std]:

```
C_i · dT_i/dt = P_in,i
              − Σ_j G_ij · (T_i − T_j)                 conduction between nodes
              − Σ_j ε_ij σ_SB A_ij · (T_i⁴ − T_j⁴)      radiation between nodes
              − h_i A_i · (T_i − T_oil)                 convection to oil
              − δ_emitter · (I_b/e) · (W_eff + 2 k T_i) emission ("evaporative") cooling
```

with P_in = I_filament · ΔV_filament on the filament node, δ_emitter = 1 only on
the emitter node, σ_SB the Stefan–Boltzmann constant, W_eff the effective work
function. Lumped MIG thermal models of exactly this kind exist for the EU
170 GHz ITER gyrotron: Badodi et al. (2021), Antonione et al. (2025), with a
sensitivity analysis by Introini et al. These are likely the "lumped model"
references Novarese points to [unverified — check their ref. numbers 27, 29].

**(b) Thermo-hydraulics (slow).** The oil circuit removes heat from the MIG:
inputs Γ_oil, T_oil, p_oil (IN), outputs the same (OUT) [N]. Simplest model
[std]: one or more well-mixed oil volumes,

```
ρ c_p V · dT_oil/dt = Γ_oil c_p (T_oil,IN − T_oil) + Σ_i h_i A_i (T_i − T_oil)
```

with pressure drop Δp = K Γ_oil² if needed. Novarese gives no equations for
cooling loops [N].

**(c) Electromagnetism (fast).** The electric field comes from the potential
difference between cathode (emitter) and anode; triode MIGs add a modulation
anode for beam quality; a coil system provides the magnetic field [N]. Fig. 4
shows this block taking anode & cathode voltage and coil current(s), and
producing (i) E and B at the emitter, (ii) the **emitter surface voltage /
field**, and (iii) E and B passed to the beam tunnel; parasitic waves from the
beam tunnel also enter here [N]. In MUGS, B comes from the magnet auxiliary
model; E needs an electrostatic solve (Laplace, plus Poisson for space charge)
or, at low fidelity, a parametrised surface field E_c. [std]

**(d) Electrodynamics (fast).** Emission and electron motion.

- *Emission* [std]: Richardson–Dushman with Schottky lowering,

  ```
  J = A_G · T_e² · exp(−W_eff / (k T_e)),     W_eff = W − sqrt(e³ E_c / (4π ε_0))
  ```

  Fusion-gyrotron MIGs operate in the **temperature-limited** regime, so beam
  current is set by emitter temperature, not by voltage (confirmed:
  [@lawson2004scl; @introini_sensitivity_mig; @nusinovich2001emission]).
  Consequence: the exponential makes I_b very sensitive to T_e. Emission
  cooling then lowers T_e, which lowers I_b — the mechanism behind the
  **output power drop at the start of a pulse** studied by Badodi et al.
  (2021). Operators compensate with a pre-programmed filament-power waveform,
  and QST has demonstrated closed-loop beam-current control (47 A within
  ±0.5 % for 900 s; Shinya et al., Nucl. Fusion 2024). Temperature-limited
  guns are also sensitive to azimuthal non-uniformity of emission (emitter
  temperature or work-function variations).

- *Trajectories* [std]: electrons start at the emitter in crossed E and B; the
  initial transverse velocity is roughly the E×B drift, v⊥ ≈ E⊥/B_c; then the
  beam accelerates and is magnetically compressed toward the cavity
  (adiabatic gun theory, Baird & Lawson; Tsimring). Real gun design needs
  trajectory codes (space charge, non-adiabatic effects); Novarese cites
  ARIADNE and ESRAY, and EGUN elsewhere [N].

**(e) Trapped electron clouds [std].** Electrons can be trapped in potential
wells in and near the gun (the adiabatic trap and the magnetic potential well
[@pagonakis2016trapping]). Trapped clouds can grow until they drive parasitic
currents and **trip the high-voltage supply**; their growth and loss are
governed by the diocotron instability, which needs 3-D particle-in-cell
simulation to capture (FENNECS 3D, validated on the T-REX trapping experiment
[@giroudgarampon2026fennecs]). At whole-tube scale, Marti et al. report
trapping wells of ~27 kV for electrons between gun and launcher
[@marti2024overall]. MUGS does not simulate the clouds; it maps this risk to
the **trapping-risk flag** in the `MagnetronInjectionReport` (§1.5).

**Feedback loops inside and around the MIG**

- T_e → I_b → emission cooling → T_e (internal, slow; causes the start-of-pulse
  power drop).
- Parasitic waves from the beam tunnel → trajectories → beam quality (fast).
- Modulation-anode voltage → α (fast; the main actuator for α at fixed energy
  — **triode guns only**. The W7-X TH1507 uses a **diode-type** MIG (Dammertz
  et al.), so there α is set by gun geometry, voltage and the gun-coil field.)

### 1.3 Novarese interface (Eq. 2, Fig. 4)

| | Variables [N] |
|---|---|
| **u** | I_filament, ΔV_filament, V_cathode, V_anode(s), E_p, B_p (parasitic fields from the beam tunnel), Γ_oil^IN, T_oil^IN, p_oil^IN |
| **x** | T_i (each MIG component), ρ_e, v_e, E, B, Γ_oil, T_oil, p_oil |
| **y** | ρ_e, v_e, E, B, Γ_oil, T_oil, p_oil |

Notes:
- The subscript on E_p, B_p is garbled in the published text; "p" = parasitic.
- **Inconsistency:** Fig. 4 shows "Coil Current(s)" as an input to the
  Electromagnetism block, but Eq. 2's u_MIG does not list it. MUGS resolves
  this by taking B from the magnet auxiliary model (coil currents are inputs
  there).
- Fig. 4 has e⁻ current density as the Electrodynamics output and E & B as the
  output to the beam tunnel; Eq. 2's y lists ρ_e, v_e, E, B. Consistent.

### 1.4 Time scales [MUGS]

| Quantity | Time scale | MUGS treatment |
|---|---|---|
| T_i (emitter, filament, structure) | ~seconds to minutes | ODE states |
| Oil Γ, T, p | ~seconds | ODE states (T); Γ, p algebraic |
| E, B at emitter | instantaneous (quasi-static) | algebraic |
| J, I_b | instantaneous given T_e, E_c | algebraic |
| ρ_e, v_e (beam leaving the gun) | ~ns transit | algebraic → BeamState |
| Parasitic waves | ~ns | algebraic input from beam tunnel |

### 1.5 MUGS model — fidelity ladder

| Level | Model | Inputs → outputs | Status |
|---|---|---|---|
| G0 | Prescribed beam at the gun exit | V, I_b, α, r_b set directly | **current** (MUGS-0) |
| G1 | Adiabatic gun theory | `MagnetronInjectionGeometry` (emitter radius, slant angle, cathode surface field E_c; V_mod for triodes) + B_c → `MagnetronInjectionReport` (α, r_b, guiding-centre width) | built 2026-12-31 (M9, `gun.py`); in front of the chain through `gun.carry` (below). Radius within 3 percent; p⊥ about 10 percent low for diodes, so α needs one known point (`gun.calibrated`); wrong for non-adiabatic triodes (research/NOTES_GUN_G1.md) |
| G2 | G1 + lumped thermal network + oil + Richardson–Dushman | + I_filament, ΔV_filament, oil IN → T_i(t), I_b(t), report and BeamState over time | post-v1; first true MUGS dynamic states. Blueprint: Badodi et al. — emitter ring in six uniform-temperature sub-zones, conduction between zones, radiation to nose cone / wall / prolongator, emission cooling on one sub-zone; inputs heater power and anode–cathode voltage; plausibility values ~1200 K surface temperature, ~4.9 kV/mm surface field, ~0.1 eV Schottky lowering; reproduces a >20 % current drop over seconds (EU 170 GHz tube, not TH1507) [@badodi2021lumped] |
| G3 | 2-D axisymmetric electrostatic trajectory solver with space charge | full `MagnetronInjectionGeometry` (electrode outlines) → beam distribution and spreads | built 2026-12-31 (M9, `gunoptics.py`: boundary elements, own code); p⊥ within about 3 percent of EGUN for the MIT 170 GHz triode (research/NOTES_GUN_G3.md); not yet in the chain |

G1–G2 enable the "gun → cavity sensitivity" study (how emitter temperature and
velocity spread propagate to efficiency and mode stability).

**α from one known point [decision 2026-12-31, replaces the one below for the tubes named].**
`gun.carry` gives α and the space-charge depression at another voltage and current: p⊥ ∝ V^k with
k = 1.267 for W7-X (ESRAY along SN6's sweep, 71.7-87.7 kV) and 1.03 for MIT 110 GHz (G3 and the alpha
probe, 66-100 kV); the current acts through the depression. It sits in front of the chain and only
fills in inputs, so chain results and record ids do not change. There is no default for other
tubes: published guns range from k = 0.4 to 2.2. Magnetic field, beam radius and spread stay typed.

**α comes from the gun stage, not from a chain rule [decision 2026-12-23].**
Until `mig` exists, α stays a prescribed input (G0), the same at every
operating point. A voltage rule for α is not added to the chain, not even
as an option. It would be wrong for triode guns, and `mig` replaces it.
- **G1 must cover both gun types.** Adiabatic theory takes p⊥ from the
  electric field at the cathode, and that field is set by the voltage across
  the cathode–anode gap:
  - **Diode, anode at body potential:** the gap voltage is the full
    accelerating voltage V_cathode + V_body, so p⊥ ∝ V_acc. α then rises
    with the beam voltage at fixed coils. The TH1507 is this case (§1.6).
  - **Triode:** the gap voltage is the modulation-anode voltage V_mod, set
    independently. α can be changed without changing the beam energy.
- **Acceptance test for G1 (W7-X, diode).** Pinned at α 1.3 at the design
  point (81 kV, 40 A), G1 must reproduce α 1.359 for the Maquette record
  (84 kV, 40 A) and 1.287 for the 970 kW prototype pulse (80.1 kV, 41 A).
  These are `validate.diode_alpha`'s values. With them, MUGS puts both
  measured points within the ±5 % measurement band (−2.9 %, +4.6 %;
  `research/NOTES_VALIDATION.md`).
  With k = 1.267 the two α are 1.401 and 1.276, and MUGS's powers come out +1.7 and +2.5 percent
  from the measured ones, against −3.3 and +4.2 percent with p⊥ ∝ V run the same day (chain 0.9.7).
  `/validation` keeps p⊥ ∝ V for now.
- **The pin stays until a gun geometry is known.** Without the TH1507's
  emitter radius, slant angle and gap (below), G1 for W7-X still needs one
  reference α. That is the same assumption as now, moved to one point.

**Testing gun geometries [MUGS].** Geometry, solver and scoring are kept
separate so that any geometry can be run through any level and scored the
same way:

- **`MagnetronInjectionGeometry`** — a saved, version-controlled description
  of one gun (one file per design, e.g. `geometries/mig/<name>.toml`):
  emitter radius, length and slant angle; electrode outlines (cathode nose,
  anode(s), extender) as (r, z) point lists; gun type (diode/triode);
  voltages; gun-coil settings. G1 uses only the emitter and field
  parameters; G3 uses the outlines.
- **`MagnetronInjectionReport`** — the same figures of merit from every level:
  α and its spread, energy spread, guiding-centre radius and spread at the
  cavity, peak electric field on the cathode (breakdown risk), and a
  trapping-risk flag [@pagonakis2016trapping]. It carries a `BeamState`
  (§2.6), so any result feeds the beam tunnel and cavity directly.
- **Sweeps** — batch runs over many geometries (EliteDesk), stored as result
  records and viewable in mugs-web.
- **Validation** — the TH1507 geometry is not public (§1.6), so synthetic
  geometries are scored against W7-X's published integral figures. A MIG whose
  geometry *is* published is the cleaner benchmark: the solver should
  reproduce that paper's α and spreads from its own outlines (MIT 170 GHz triode:
  outlines, EGUN and measured α in [@kimura1997phd], Fig. 3.11 and Sec. 4.2; also
  [@mig140ghz_jfe2010], if its outlines are given).

### 1.6 Sources and open questions

Sources:
- [@novarese2025integrated] — §3.1, Eq. 2, Fig. 4.
- [@badodi2021lumped] — lumped thermal + emission model; start-of-pulse power drop.
- [@antonione2025thermal] — benchmarked lumped MIG thermal model: node
  layout, material properties, fitted emission parameters, validation on
  361 FALCON pulses (read in full; summary in `research/MIG_REFERENCES.md`).
- [@introini_sensitivity_mig] — sensitivity analysis; temperature-limited emission.
- [@shinya2024automation] — closed-loop beam-current control (QST).
- [@lawson2004scl] — temperature-limited vs space-charge-limited guns.
- [@dammertz_w7x_kit; @dammertz2002tps] — W7-X gun type and cathode data.
- [@pagonakis2018overview; @thumm2018operational] — MIG theory and spread sources.
- Annotated reading list: `research/MIG_REFERENCES.md`.

Open questions:
- **Research task** ([issue #1](https://github.com/n8k/MUGS/issues/1), which
  also tracks the tunnel, cavity, Q.O., window and collector geometry):
  published TH1507 (W7-X) gun design values. Found so
  far: cathode half angle 21.8°, cathode–cavity distance 350 mm, diode-type
  gun (Dammertz et al.). Still needed: emitter
  radius and length, B at cathode, emitter temperature, work function (a
  diode gun has no modulation anode). Needed for G1/G2 benchmarking. (MUGS-0's
  invented magnet puts the emitter near 50 mm radius; not a real value.)
- **The TH1507's anode is at body potential (confirmed 2026-12-23).** The
  gun is "a diode type gun (without intermediate anode)"
  [@gantenbein_w7x_iaea], and it "operates at V_acc = 81 kV with respect to
  the body (beam tunnel, cavity, quasi-optical launcher and the first two
  mirrors)" [@fzk_ecrh_w7x_10mw]. Their circuit:
  - the collector, mirror box, window and third mirror are grounded;
  - the cathode is at about −50 to −54 kV;
  - the body is at +25 to +30 kV.

  So the cathode–anode gap carries the full accelerating voltage, as G1's
  diode case assumes. The measurements agreed: a grounded anode would have
  given the Maquette record (59 kV cathode, 25 kV body) α 1.55, well above
  the 1.39 that reproduces it; body potential gives 1.36.
  Gantenbein et al. also define U_acc as the voltage "between cavity and
  electron emitter corresponding to the energy of electrons in the cavity".
  That is the accelerating voltage MUGS's `voltage_v` uses.
- **The TH1507 electrode geometry is probably not public.** The annotated
  reading list `research/MIG_REFERENCES.md` (2026-12-14) found no source with
  cathode/anode contours or emitter radius and slant angle, and suggests Thales
  treats them as proprietary. Consequence for G1: start from a **synthetic
  gun geometry** and judge it against the published *integral* figures —
  α ≈ 1.3, velocity and guiding-centre spreads, and the beam radius set by
  flux compression — not against electrode dimensions. The same list confirms
  the MUGS-0 gun-end inputs (B_gun = 0.237 T, beam radius 10.1 mm, α = 1.3)
  agree with published values.
- **Variants as later benchmarks:** the TH1507U (1.5 MW, TE28,10) keeps the
  diode-gun family and emitter ring (reshaped electrodes, emitter shifted
  ~2 cm to suppress a beam halo, up to 60 A; designed with ARIADNE, checked
  with ESRAY); a 2 MW TE28,12 design study (Fusion Eng. Des. 2025) compares
  it with a triode MIG because of stronger space-charge depression. See
  `research/MIG_REFERENCES.md`.
- How many thermal nodes G2 needs. **Starting answer** [@antonione2025thermal]:
  a tested network of about 25 bodies (8 filament segments with coatings,
  7 shields, nosecone, prolongator, emitter in 3 layers) in two radiation
  enclosures, with oil and gyrotron-interior boundaries, and 9 fitted
  parameters. G2 can start there and merge nodes where the fit allows;
  Badodi et al. split the emitter into six sub-zones instead of three.
- Whether to model azimuthal emission non-uniformity (affects beam quality and
  mode competition) or defer it.
- Novarese's parasitic-wave input (E_p, B_p) needs a beam-tunnel model first;
  until then it is zero.

---

## 2. Beam Tunnel (B.T.)

### 2.1 Role

Carries the beam from the MIG to the cavity through the **compression zone**,
where the magnetic field rises by a factor of ~20–30 (W7-X: 0.237 T → 5.56 T).
Two jobs:

1. **Transport and compress** the beam: radius shrinks and α grows as B rises
   (this is where the pitch factor reaches its cavity value).
2. **Suppress parasitic oscillations**: the tunnel is a waveguide of
   alternating copper and lossy ceramic rings that absorbs parasitic waves so
   they neither degrade the beam's energy/velocity spread nor propagate back to
   the MIG [N].

### 2.2 Physics

Novarese Fig. 5 splits the tunnel into two coupled sub-models [N]:
**Electromagnetism** (E & B field from the MIG in; parasitic wave to the MIG
out; absorbed field out) and **Electrodynamics** (beam from the MIG in, beam to
the cavity out), exchanging e⁻ current density (up) and E, B fields (down).

**(a) Adiabatic transport and compression [std] — MUGS-0 has this.** With B
varying slowly over a Larmor orbit and no electric field, two invariants hold:

```
p⊥² / B = const            magnetic moment (first adiabatic invariant)
ψ(r_gc, z) = const          guiding centre stays on its flux surface
```

So p⊥ ∝ √B, p∥ = √(p² − p⊥²), α = p⊥/p∥ rises, and the guiding-centre radius
follows the field line (≈ r ∝ 1/√B near the axis). If p⊥ would exceed p the
electron is **reflected** (magnetic mirror): reflection sets in at
B_mirror = B_ref (1 + α_ref²)/α_ref². Reflected electrons travel back toward
the cathode, can be trapped between gun and mirror, and are a known source of
instability — which is why α cannot simply be pushed up for efficiency.

**(b) Velocity-spread amplification [std].** Compression does not just raise
α, it magnifies the relative spread. Differentiating α = β⊥/β∥ at fixed energy:

```
δα / α = (1 + α²) · δβ⊥ / β⊥
```

At α = 1.3 a 1 % spread in β⊥ becomes a 2.7 % spread in α. Electrons in the
high-α tail of the distribution are the first to be reflected.

**(c) Space-charge voltage depression [std].** A thin hollow beam of current
I_b and axial velocity v∥ at radius r_b inside a conducting wall of radius
r_w lowers the potential at the beam by

```
ΔV_sc ≈ I_b / (2π ε₀ v∥) · ln(r_w / r_b)
```

so electrons in the tunnel (and cavity) have less kinetic energy than
e·V_cathode, which also changes γ, α and the resonance. As ΔV_sc grows with
I_b and with α (smaller v∥), there is a **limiting current** above which the
beam cannot propagate. Worked estimate for W7-X **in the cavity** (r_w =
20.48 mm, r_b = 10.1 mm, 40 A, 81 keV, α = 1.3, using the undepressed v∥):
ΔV_sc ≈ 5.5 kV, i.e. ~7 % of the beam energy — not negligible. In the tunnel
the ratio r_w/r_b differs; to be computed once the tunnel radius is known.
(Self-consistently v∥ also drops with the depression, so this is a first
estimate.) **Published:** 5.7 kV in the series-tube design table
[@gantenbein_w7x_iaea] — the first-order estimate is within about 4 percent.
In long pulses ionised residual gas partly neutralises this space charge:
the TH1507U design assumes about **70 percent neutralisation**, which is why
it needs 82 kV of accelerating voltage for 80 keV electrons in the cavity
[@avramidis_towards15mw]. Neutralisation is a slow (seconds) effect and part
of the drift loop (§3.2e). **In the chain** (2026-12-25, chain 0.8.1) it is a
steady input, `neutralisation` (fraction of the depression removed, default 0
= a short pulse): `depression_v` and `alpha` describe the unneutralised beam,
the cavity energy rises by the neutralised part and α falls at constant p⊥
(`beam.neutralise`, [@kalaria2017phd] Sec. 4.2.1). The magnet, beam and orbit
stages keep the unneutralised α (the gun optics).

**(d) Parasitic oscillations [std, N].** In the compression zone the beam can
resonate with modes of the tunnel waveguide near their cutoff, at frequencies
below the main mode. The dominant mechanism identified in the literature is a
**gyro-backward-wave instability** (a gyro-BWO), whose backward-wave nature
makes it strongly dependent on velocity spread (Genoud et al. 2019;
EPFL thesis on advanced linear models). A mode oscillates when the beam
current exceeds its **start (starting) current**; lossy ceramics raise the
start currents. Consequences: increased energy and velocity spread of the
beam entering the cavity → lower efficiency [std]; possible waves escaping
toward the MIG [N]; power absorbed in the tunnel wall, P_abs [N]. This is not
academic for our benchmark tube: **parasitic beam-tunnel oscillations hampered
series production of the W7-X gyrotrons** until a specially corrugated beam
tunnel was introduced (Schmid et al., KIT).

**(e) Wall absorption [N].** Ohmic and dielectric losses in the copper and
ceramic rings convert parasitic-wave power into heat, P_abs = P_abs(x, u) [N].
Fig. 3 draws no coolant for the tunnel (see §0.4); real tunnels must reject
this heat somehow [unverified].

### 2.3 Novarese interface (Eq. 3, Fig. 5)

| | Variables [N] |
|---|---|
| **u** | ρ_e^IN, v_e^IN, E^IN, B^IN (from the MIG) |
| **x** | ρ_e, v_e, E, B |
| **y** | ρ_e, v_e, P_abs, E, B, with P_abs = P_abs(x_BT, u_BT) |

Notes:
- The text calls E^IN and B^IN "the electric and magnetic field computed
  through the MIG model" [N]. Physically, B in the tunnel is set mainly by the
  magnet system and E by electrode potentials and space charge; MUGS takes B
  from the magnet auxiliary model (§0.8) and computes E (space charge) locally.
- **Which E, B go where is ambiguous.** y_BT lists a single E, B, but Fig. 5
  sends the parasitic wave back to the MIG and the beam on to the cavity. MUGS
  reads y_BT's E, B as the **parasitic wave fields** (= the MIG's E_p, B_p,
  signal S3), and the beam fields as carried by the BeamState.
- No coolant in u or y (consistent with Fig. 3; see §0.4).
- Code cited: NESTOR, which assumes constant magnetic field and radius [N] — a
  real limitation, because the compression zone is exactly where B and radius
  change. Method reference: resonant modes of disk-loaded cylindrical
  structures with open boundaries [@chelis2015nestor]; KIT used it to design
  the 1.5 MW tube's beam tunnel [@avramidis_towards15mw]. Other codes in the literature: TWANGlinspec / TWANGlinspread
  (EPFL, linear spectral analysis of parasitic modes) and 2-D PIC.

### 2.4 Time scales [MUGS]

| Quantity | Time scale | MUGS treatment |
|---|---|---|
| Beam transport (transit gun → cavity) | ~ns | algebraic map: BeamState_in → BeamState_out |
| Space-charge depression | instantaneous | algebraic |
| Parasitic-mode start condition | — | algebraic (stable / unstable, margin) |
| Parasitic-mode growth and saturation | ns–µs | algebraic at T2; dynamic only at T3 |
| Wall temperature (if modelled) | s–min | ODE state, post-v1 |

In v1 the beam tunnel has **no ODE states**: it is a pure input → output map.

### 2.5 MUGS model — fidelity ladder

| Level | Model | Inputs → outputs | Status |
|---|---|---|---|
| T0 | Adiabatic transport | BeamState at gun exit + B(r, z) → α, r_gc at cavity; mirror check; Boris orbit as validation | **done** (MUGS-0 `beam`, `magnet`, `orbit`) |
| T1 | T0 + spread propagation + space-charge depression + reflected fraction | spreads, I_b, wall radius → Δα, ΔE at cavity; ΔV_sc; fraction of electrons reflected | partly built: the space-charge depression is applied to the BeamState before the interaction (M6), with a long-pulse `neutralisation` fraction (chain 0.8.1), and the velocity spread is a chain input (`velocity_spread`, chain 0.5.0; a Gaussian in α from 0.7.0, §3.5 C3). Not built: propagating spreads from the gun, the energy spread, the reflected fraction. Seed spreads (TH1507U gun design, same emitter ring as the TH1507): δβ⊥ 2 percent rms, energy 0.03 percent rms, guiding centre 3.6 percent **uniform** (not rms) [@avramidis_towards15mw] |
| T2 | Linear parasitic-mode screening | tunnel geometry, wall losses, BeamState(z) → start currents of candidate TE modes; "safe/at risk" margin vs I_b | post-v1 (good learning step after cavity theory); linear growth rates can be cross-checked against [@lashmoredavies1992unified]. Published benchmark (cold-cavity, 115–135 GHz, Q > 60): existing 1 MW W7-X beam tunnel 1135 modes, Q_max 267; alternative 1.5 MW design 419 modes, Q_max 170 [@avramidis_towards15mw] |
| T3 | Nonlinear / time-dependent parasitic interaction (or PIC) | → added spread, P_abs, wave to MIG | post-v1, possibly never |

T1 uses an **electron ensemble**: sample N electrons from the gun spreads,
push each through T0's invariants (or the Boris pusher), and read off the
distribution at the cavity. This is cheap and gives the spread and reflected
fraction directly.

### 2.6 The BeamState (settled here) [MUGS]

The object passed on signals S1, S4, S5, S7 (§0.3). SI units throughout.

| Field | Meaning | Unit |
|---|---|---|
| `z` | axial position where the state is defined | m |
| `b` | local field magnitude at the guiding centre | T |
| `kinetic_energy` | mean electron kinetic energy at `z` (after space-charge depression) | eV |
| `current` | beam current I_b | A |
| `r_gc` | mean guiding-centre radius | m |
| `alpha` | mean pitch factor v⊥/v∥ | – |
| `alpha_spread` | rms relative spread Δα/α | – |
| `energy_spread` | rms relative spread ΔE/E | – |
| `r_gc_spread` | rms guiding-centre radius spread | m |
| `reflected_fraction` | fraction of electrons mirrored before `z` | – |
| `ensemble` (optional) | N macro-electrons: (r_gc, p⊥, p∥, gyrophase, weight) | SI |

Derived quantities (γ, β⊥, β∥, Larmor radius, cyclotron frequency) are
computed from these, not stored. The ensemble is the bridge to the cavity
interaction models, which integrate many electrons anyway (MUGS-2/3).

### 2.7 Sources and open questions

Sources:
- [@novarese2025integrated] — §3.2, Eq. 3, Fig. 5.
- [@genoud2019parasitic; @epfl_gyro_bwi_thesis] — gyro-backward-wave instability, spread dependence.
- [@ioannidis2020parasitic; @avramidis2018lossy] — stacked / lossy-ceramic beam tunnels.
- [@schmid_recent_w7x] — W7-X series tubes, corrugated beam tunnel.
- [@pagonakis2016trapping] — electron trapping.
- [@chen_plasma] — adiabatic invariants, magnetic mirrors (ch. 2).
- [@avramidis_towards15mw] — TH1507U: gun-exit spreads, neutralisation, beam-tunnel design and parasitic-mode benchmark.
- [@chelis2015nestor] — NESTOR method.
- [@gantenbein2010parasitic] — W7-X beam-tunnel parasitics: TE0,p backward waves, corrugated-tunnel fix.

Open questions:
- W7-X beam-tunnel geometry (radius profile, ring layout, ceramic material),
  needed for ΔV_sc and any T2 screening. Add to the TH1507 research task.
- Gun-exit spreads to seed T1: **resolved** — Table 1 of
  [@avramidis_towards15mw] (read in full): δβ⊥ 2 percent rms, kinetic energy
  0.03 percent rms, guiding centre 3.6 percent uniform, for the TH1507U at
  80 keV, 55 A, α = 1.2. The emitter ring is identical to the TH1507's, so
  they are reasonable seeds for the TH1507 too, labelled as TH1507U values.
  Emitter roughness and non-uniform emission add to the spread
  [@thumm2018operational].
- NESTOR: method reference found [@chelis2015nestor]; not yet read.
- W7-X beam-tunnel parasitics: **mechanism known** [@gantenbein2010parasitic]
  (read in full): symmetric TE0,p gyro-backward waves at the tunnel exit,
  barely damped by the BeO rings; removed by irregular corrugations in the
  copper rings. A simplified periodic geometry is given (a 16.2 mm, period
  6.4 mm, BeO 1.9 mm, ε 25 − j1.0); the full tunnel profile is still
  unpublished (research/NOTES_GANTENBEIN_2010.md).
- Whether reflected/trapped electrons need their own model or only a flag.
  Starting point: Pagonakis et al., "Electron trapping mechanisms in
  magnetron injection guns", Phys. Plasmas 23, 023105 (2016) — the adiabatic
  trap and the magnetic potential well [@pagonakis2016trapping] (listed in
  `research/MIG_REFERENCES.md`). Whole-tube scale of the problem: for a TCV
  1 MW gyrotron, Marti et al. report trapping wells of ~27 kV for electrons
  between gun and launcher, and ~3.8 kV (cavity) and ~12 kV (mirror box) for
  positive ions [@marti2024overall].

---

## 3. Cavity

### 3.1 Role

The cavity is where the gyrotron happens: a short, slightly tapered section of
circular waveguide, operated close to the cutoff of one high-order TE mode
(W7-X: TE28,8 at 140 GHz), in which the gyrating electrons give part of their
transverse energy to the wave. Three sections [N]:

1. **Input downtaper** — narrows toward the gun so the operating mode is below
   cutoff there; reflects waves generated in the resonant region and blocks
   them from travelling back toward the gun.
2. **Uniform (straight) section** — the resonant interaction region, in the
   nearly uniform axial field of the superconducting magnet.
3. **Output uptaper** — widens toward the Q.O. system so the wave can leave
   (this partial transparency is what sets the diffractive Q).

With the correct beam radius and pitch factor α the desired TE mode is
excited; off-nominal beams can excite unwanted modes and mode competition [N].

**W7-X TH1507 cavity (published).** A standard tapered cavity: linear input
downtaper, cylindrical section of 40.96 mm diameter (R = 20.48 mm), and a
non-linear output uptaper, with smoothly rounded transitions between tapers
and the straight section to avoid mode conversion [@w7x_longpulse_osti].
Taper angles, lengths and rounding radii used by MUGS-1 are in
`src/mugs/reference.py` [@dammertz_w7x_kit; @gantenbein_w7x_iaea].

### 3.2 Physics

Novarese Fig. 6 splits the cavity into four coupled sub-models [N]:

- **Electromagnetism** — takes superconducting coil current(s) and the
  deformed geometry; exchanges E, B fields (down) and e⁻ current density (up)
  with Electrodynamics; sends mm-EM waves to the Q.O. system and **ohmic
  currents** (wall losses) to Thermo-Hydraulics.
- **Electrodynamics** — beam from the B.T. in, spent beam to the Q.O. out.
- **Thermo-Hydraulics** — coolant mass rate, temperature, pressure IN/OUT;
  passes **temperature** to Thermo-Mechanics.
- **Thermo-Mechanics** — passes **deformations** back to Electromagnetism.

This is the thermal drift loop L4 (§0.5) drawn inside one block.

**(a) Cold cavity: the mode without electrons [std].** Near cutoff the
transverse field of TE_{m,p} keeps its waveguide shape (Bessel profile
J_m(χ' r/R(z))), and only its axial profile f(z) has to be found. For a
slowly varying wall radius R(z) it obeys the non-uniform waveguide equation
(Vlasov et al.):

```
d²f/dz² + k_z²(z) · f = 0,        k_z²(z) = ω²/c² − (χ'_{m,p} / R(z))²
```

with boundary conditions: an evanescent (decaying) field at the input
downtaper, and an **outgoing wave** at the output, df/dz = −i k_z f. With an
outgoing boundary the problem is non-Hermitian, so the eigenfrequency is
complex, ω = ω' + iω'', and

```
f_res = ω' / 2π,        Q_diff = ω' / (2 |ω''|)      diffractive quality factor
```

Q measures how many cycles the stored energy lasts: high Q = long interaction,
but also high wall loading. Ohmic losses in the copper add a second Q [std]:

```
δ = √(2 / (ω μ₀ σ))                         skin depth
Q_ohm ≈ (R / δ) · (1 − m² / χ'²)            TE_{m,p} near cutoff
1/Q = 1/Q_diff + 1/Q_ohm                    (Q_diff dominates: ~10³ vs ~10⁵)
```

A more rigorous alternative puts the wall losses *inside* the profile
equation, via a surface-impedance term in k_z², so the loss shapes f(z) and
the ohmic power comes out of the same solve (§3.8, note P2).

Worked numbers for W7-X (my estimates; σ = conductivity of copper):

| Quantity | Value |
|---|---|
| Skin depth δ (σ = 5.8×10⁷ S/m, ideal Cu) | 0.18 µm |
| Q_ohm (ideal Cu) / (KIT practice: losses × 1.8) | ≈ 91 000 / ≈ 51 000 |
| Ohmic fraction Q/Q_ohm at Q = 1100 | 1.2 % / 2.2 % |
| Ohmic wall power at ~1.1 MW generated | ≈ 13 kW / ≈ 24 kW |
| Straight-section wall area 2πRL | ≈ 18.7 cm² |
| Rough estimate Q ≈ 4π(L/λ)² (L = 14.5 mm, λ = 2.14 mm) | ≈ 580 |
| Published: cold-cavity Q / self-consistent Q | **855 / 1100** (Dammertz et al.) |

Real copper at operating temperature, with surface roughness, loses more
than ideal room-temperature copper. KIT's design practice is a **correction
factor of 1.8** on the ideal-copper ohmic losses, and a design limit of
**about 2 kW/cm²** peak wall loading; the TH1507U cavity reaches 61 kW and
2.2 kW/cm² at 1.83 MW [@avramidis_towards15mw]. The right column above uses
that factor (an earlier draft assumed "σ halved", about × 1.4). **In the
chain** (2026-12-25, chain 0.8.1) the factor is an input, `wall_loss_factor`
(surface resistance against ideal copper, default 1 = ideal, the M6 inputs):
every ohmic Q (MUGS-2, MUGS-3, coaxial) uses σ = σ_Cu / factor², so the ohmic
Q falls by the factor. Real hot copper is about 1.6–1.8
(research/NOTES_M6_RELATIVISTIC.md).

The gap between the rough 4π(L/λ)² estimate (≈ 580) and the published cold
Q (855) is why the profile equation has to be solved: the tapers matter. The
gap between cold (855) and self-consistent (1100) Q is the beam modifying the
field profile — only a self-consistent model reproduces it.

**(b) Beam–wave interaction [std].** In the uniform section electrons gyrate
at Ω = eB/(γm) and the wave runs at ω slightly above sΩ (s = harmonic,
s = 1 for W7-X). Because γ depends on energy, electrons that lose energy speed
up their gyration and those that gain energy slow down — they **bunch in
gyration phase** into the phase where they give energy to the field [N].
For net gain, slightly more electrons must give energy than take it [N],
which needs the right detuning.

Standard single-mode, slowly-varying form (Nusinovich, ch. 4; Danly & Temkin
1986), using a normalised complex transverse momentum p (|p| = 1 at entry):

```
dp/dζ + i·p·(Δ + |p|² − 1) = i·F·f(ζ)

ζ = (β⊥0² / 2β∥0) · (ω/c) · z          normalised axial coordinate
Δ = (2 / β⊥0²) · (1 − sΩ₀/ω)            normalised detuning
F                                        normalised field amplitude
μ = π (β⊥0² / β∥0) (L / λ)               normalised interaction length
η⊥ = 1 − ⟨|p(ζ_out)|²⟩                  transverse (orbital) efficiency, averaged over entry phases
η_el = η⊥ · β⊥0² / (2 (1 − 1/γ₀))       electronic efficiency (fraction of beam power converted)
```

(Normalisation constants and sign conventions differ between references;
MUGS will fix one and test against a published η⊥(F, μ, Δ) map before use.)

**Definition trap: "transverse efficiency".** At least two definitions are in
use, and they differ by several percent:

```
η_el = η⊥ · β⊥0² / (2 (1 − 1/γ₀))     relativistic form above (Nusinovich) [to verify, ch. 4]
η_el = η⊥ · α² / (1 + α²)             fraction of momentum that is transverse
```

For the TH1507U design (80 keV, α = 1.2) EURIDICE gives 1.9 MW extracted from
a 4.4 MW beam, η_el = 43.2 percent, "corresponding to 73.2 percent transverse
interaction efficiency" [@avramidis_towards15mw]. The ratio 0.590 is exactly
α²/(1 + α²); the relativistic form would give 0.550, i.e. η_el = 40.3
percent. MUGS-2 must state which η⊥ it reports, and compare like with like.
The α²/(1 + α²) form goes back at least to Borie's review, where it is the
**maximum** efficiency, written as approximate: only transverse energy can be
given to the wave, so η_max ≃ α²/(1 + α²) [@borie1991review, p. 5]. It is the
non-relativistic form. Exact (u_z constant, all transverse momentum removed),
for 80 keV: 0.611 at α = 1.3 (W7-X) and 0.572 at α = 1.2 (TH1507U), between
α²/(1 + α²) (0.628 / 0.590) and the weakly relativistic Danly and Temkin
factor (0.586 / 0.550) [@danly1986generalized] (Claude's calculation,
2026-12-18; see `research/NOTES_BORIE_1991.md`).
KIT quotes the theoretical maximum of η⊥ as about 75 percent
[@avramidis_towards15mw].

- **Fixed-field model (MUGS-2):** prescribe f(ζ) (Gaussian, or the cold-cavity
  profile from (a)) and amplitude F; integrate an ensemble of electrons with
  uniformly spread entry phases; get η⊥(F, Δ, μ).
- **Self-consistent model (MUGS-3):** the beam current also shapes the field.
  The simplest closure is the **energy balance** in steady state:

  ```
  P_rf = η_el · P_beam = ω · W / Q        (power from beam = power leaving the cavity)
  ```

  which in normalised form reads F² = η⊥(F, Δ, μ) · I₀, where the normalised
  current I₀ ∝ Q · I_b · G_{m,p} · (geometry, β, γ factors) and G_{m,p} is the
  beam–wave coupling factor MUGS-0 already computes. For a Gaussian profile
  f(z) = exp(−(2z/L)²) Danly and Temkin give the constant (their Eq. 16)
  [@danly1986generalized]:

  ```
  I₀ = 0.238×10⁻³ · (Q_T I_b/γ₀) · β⊥0^(2(n−3)) · (λ/L) · (nⁿ/(2ⁿ n!))²
       · J²_{m±n}(k⊥Rₑ) / ((ν²_mp − m²) · J²_m(ν_mp))      (I_b in A)
  ```

  This is the same closure as Marti et al.'s amplitude rule V = √(ΔP_beam/G),
  P_gen = G·V² with G = (ω/(2μ₀c²))(1/Q)∫f dz [@marti2024overall], in
  normalised form: keep the field's shape, set its strength so that beam power
  lost = power leaving the cavity. Added to C2 it turns MUGS-2 from "η for a
  given field" into "operating point for a given current" at little cost.
  Marti et al. also note that convergence needs the amplitude ramped in over
  several iterations rather than switched on at once. The full
  self-consistent model solves the field-profile equation (a) with the beam's
  current as a source term, which is what codes like EURIDICE, SELFT and TWANG
  do [N]. A useful intermediate, and the closest published analogue of MUGS
  level C3 coupled to electron tracking, is the **fixed-profile,
  self-consistent** field used by Marti et al.: the axial profile, frequency
  and Q are taken from an interaction code and only the amplitude is made
  self-consistent with the tracked beam, iterating until the generated power
  converges [@marti2024overall].
- **Closest published method for C3: Phaedra** [@pagonakis2025phaedra]. In
  steady state the output spectrum consists of discrete frequencies, so the
  field is written as a sum over modes *and* frequencies, and for each
  frequency the axial profile obeys the profile equation of (a) with the beam
  current as a source term and frequency-dependent outgoing-wave boundary
  conditions at both ends. The beam and the profile are iterated to
  convergence, and the operating frequency is the root of an
  energy-conservation function. Method notes for MUGS: §3.8.
- **Space-charge depression** (§2.2c: 5.7 kV published for W7-X, 5.5 kV
  estimated) shifts γ₀ and β⊥0 in
  the cavity and must be applied to the BeamState before the interaction.
- **Start current and mode competition [std, N].** Every mode near resonance
  has a start current; the operating point must excite the wanted mode while
  neighbours (TE27,8, TE29,8, …) stay below theirs or are suppressed. This is
  time-dependent, multimode physics (MUGS-4, M8 P3: `timedep.run_modes`, §3.5 C4).
  Start currents of the neighbours are computed self-consistently in the
  linear limit (chain 0.9.0, `linear.py`).
- **After-cavity interaction (ACI) [N]:** electrons can keep interacting with
  the wave in the uptaper, statically or dynamically; post-v1.

**(c) Ohmic heating [std, N].** Wall currents dissipate P_ohm = P_rf · Q/Q_ohm,
distributed along z roughly as |f(z)|², peaked in the straight section. Ohmic
losses heat the copper wall, causing deformation and a frequency shift;
cooling must limit temperature and strain [N]. σ falls as copper heats, so
Q_ohm and P_ohm depend on wall temperature (a small internal loop).

**(d) Thermo-hydraulics [std].** Water flows past the outside of the cavity
wall. Lumped model: wall node(s) with conduction through the copper and
convection to the coolant, h·A·(T_wall − T_cool), plus coolant energy balance
(as for the MIG oil, §1.2b). The details of the cooling geometry (channels,
porous media) are what MUCCA studies [N].

**(e) Thermo-mechanics and frequency drift [std].** Heating expands the wall.
To first order, the resonance tracks the cutoff, f ∝ χ'/R, so

```
Δf / f ≈ −ΔR / R ≈ −α_th · ΔT_eff        (α_th ≈ 17×10⁻⁶ /K for copper)
```

Novarese's state is the strain ε and output the stress σ = σ(x, u) [N]; MUGS
starts with free thermal expansion (no stress) and adds stress only if needed.

**Observed on W7-X:** the frequency was 140.3 GHz in short pulses and shifts to
139.8 GHz in long pulses, attributed to thermal expansion (Dammertz et al.).
Δf/f = −3.6×10⁻³; if all of it were free expansion it would need ΔT_eff ≈
210 K. In reality the first seconds of a long pulse combine two effects:
thermo-mechanical expansion and a change of the effective electron energy as
residual gas is ionised and neutralises the beam's space charge (KIT study
separating their time constants). So space-charge neutralisation (§2.2c run
backwards: ΔV_sc shrinking over time) also belongs in the drift loop.

### 3.3 Novarese interface (Eq. 4, Fig. 6)

| | Variables [N] |
|---|---|
| **u** | ρ_e^IN, v_e^IN, I_SC (superconducting coil current(s)), Γ_cool^IN, T_cool^IN, p_cool^IN |
| **x** | ρ_e, v_e, E, B, T (cavity temperature profile), ε (strain), Γ_cool, T_cool, p_cool |
| **y** | ρ_e, v_e, E, B, T, σ (stress, σ = σ(x_cavity, u_cavity)), Γ_cool, T_cool, p_cool |

Codes cited [N]: EURIDICE, SELFT, TWANG (electron–field interaction); MUCCA
(multiphysics: electromagnetics, thermo-hydraulics, thermo-mechanics).

Notes:
- **One E, B for two things again.** y_cavity's E, B must carry both the
  outgoing wave (signal S6 to the Q.O.) and the fields acting on the spent
  beam (S5). MUGS splits them: WaveState (S6) and BeamState (S5).
- **I_SC** enters the cavity directly [N]; MUGS takes B from the magnet model,
  which takes I_SC as its input (§0.4 item 5). The cavity's sensitivity to B
  is strong: Δ depends on Ω ∝ B, so a 0.1 % change in B shifts Ω by 0.1 %.
- **Body voltage** is absent here too, but it sets the beam energy in the
  cavity in diode guns (§0.4 item 1).
- **Ohmic currents in Fig. 6 go to Thermo-Hydraulics**; physically they heat the
  copper (conduction) which then heats the coolant. MUGS keeps a wall node
  between them.

### 3.4 Time scales [MUGS]

| Quantity | Time scale (W7-X) | MUGS treatment |
|---|---|---|
| Electron transit through the 14.5 mm straight section | ~0.15 ns | inside the interaction integral |
| Cavity field build-up / decay, Q/ω | ≈ 1.25 ns | algebraic (steady state) in v1; dynamic state in MUGS-4 |
| Mode start-up and competition during voltage rise | µs–ms | MUGS-4 (time-dependent multimode) |
| Wall temperature, deformation | ~0.1–10 s | ODE states (post-v1, thermal drift loop) |
| Space-charge neutralisation by ionised gas | ~s | a prescribed fraction (`neutralisation`, chain 0.8.1); ODE state or ramp post-v1 |
| Coolant | ~s | ODE state (post-v1) |

In v1 the cavity is **steady state**: given BeamState + B + geometry, solve
for the field and efficiency. The thermal loop is the first slow dynamics to
add after v1.

### 3.5 MUGS model — fidelity ladder

| Level | Model | Inputs → outputs | Validation target | Status |
|---|---|---|---|---|
| C0 | Waveguide modes | mode, R → cutoff, caustic, coupling G | TE28,8 cutoff ≈ 140 GHz; beam on first coupling maximum | **done** (MUGS-0 `modes`) |
| C1 | Cold cavity | R(z) profile, mode → f(z), f_res, Q_diff, Q_ohm; start currents I_ST(V or B) (R18, built in M4) for the operating and neighbouring modes (§3.9 E2) | uniform-waveguide analytic case; W7-X cold Q **855**, f ≈ 140 GHz; Danly & Temkin Eq. 20 / Fig. 12 for I_ST | M2 — implemented in `src/mugs/cavity.py` (MUGS-1); Q_ohm (ideal copper) and start currents vs B added in M4 (`interaction.start_current_amps`, `research/NOTES_KERN_1996.md`); the operating mode's self-consistent start current vs B added in M6 (chain 0.4.1, `selfconsistent.start_current_curve`, `research/NOTES_MUGS3.md`); self-consistent linear start currents for any mode, cold beam (chain 0.9.0, `linear.py`, used for the competitors; `research/NOTES_LINEAR_START.md`); status in `TODO.md` |
| C2 | Fixed-field single mode | BeamState, f(z), F → η⊥, η_el, spent BeamState; optional closure F² = η⊥ I₀ (§3.2b) → operating point for a given current | Danly & Temkin 2nd-harmonic peak η⊥ = 0.72 at F = 0.22, μ = 16.0 [@danly1986generalized]; their I–μ maps for the closure | M4 — `src/mugs/interaction.py`: normalised core and physical mapping (2026-12-20); W7-X cold profile at 40 A: η_el 0.29 at 5.53 T, 0.26 at the nominal 5.56 T (soft-excited, I_ST 20 A); full-orbit Boris check (2026-12-20; travelling-wave Doppler sign fixed 2026-12-22, before which the numbers were 0.28 at 5.61 T, hard-excited at 5.56 T); chain stage and mugs-web (2026-12-21). Done |
| C3 | Self-consistent single mode, steady state | BeamState, R(z), B → field profile, f, P_rf, η_el, self-consistent Q; operating frequency from e_c(f) = 0 (§3.8 P3) | W7-X: self-consistent Q **1100**; P_rf consistent with ~1 MW output (§3.6) | M6 — `src/mugs/selfconsistent.py` (2026-12-22): shooting on real ω and the gun-end amplitude, beam as source, ohmic loss in k_z², energy balance built in. W7-X 5.56 T, 40 A: Q 1238, f 140.245 GHz, η_el 0.317, P_rf 0.955 MW (`research/NOTES_MUGS3.md`). At the branch maximum (5.537 T, chain 0.4.3+): Q 1110, η_el 0.352, P_rf 1.059 MW; Q rises steeply with B (1070 at 5.533 T, 1239 at 5.56 T), so the published 1100 is met at the operating point. M6 done 2026-12-23. Chain stage `selfconsistent` and mugs-web (chain 0.3.0, 2026-12-22; 4× faster in 0.3.1). Perpendicular velocity spread added 2026-12-23 (chain 0.5.0, `velocity_spread`): Gaussian at fixed energy, equal-probability classes, each electron with its own start |a| and axial velocity; the branch is found for the cold beam and continued in the spread. From chain 0.7.0 (2026-12-25) the classes are drawn as a Gaussian in the pitch factor (rms α spread (1 + α²) δv⊥/v⊥), as EURIDICE and TWANG do, 25 classes of 64 phases: on Kalaria's W7-X benchmark (kalaria2017phd App. A.5, 5.59 T) MUGS-3 loses 4.5 / 7.3 percent of output at 15 / 20 percent α spread against TWANG 4.3 / 7.1, TWANG-PIC 4.2 / 7.1, EURIDICE 6.1 / 10.4 (cold 1027 kW against 1006–1020); a Gaussian in v⊥ (`spread_distribution = "perp"`, the earlier form) loses 2.8 / 5.1 (`research/NOTES_SPREAD.md`). MIT 110 GHz (anderson2004psfc): cold beam 1.64 MW against MAGY about 1.73 MW; alpha 1.33 with 5 percent spread 1.53 MW against 1.4 MW measured (`research/NOTES_ANDERSON_2004.md`). Energy spread not modelled. Chain 0.9.1 (2026-12-26): the branch is followed along itself by pseudo-arclength continuation (`selfconsistent.trace`, B an unknown with frequency and amplitude), so the branch end no longer stops early at a fold; MIT TE22,6 at α 1.45, cold beam: fold at 4.3957 T, unchanged from 128 to 2048 electrons (research/NOTES_MUGS4.md, "The branch end in the chain") |
| C3r | Self-consistent single mode, relativistic electrons | as C3, with gyro-averaged equations for p⊥, p∥ and phase that keep the RF magnetic force and the change of axial velocity (the full set before §3.9 E3's simplifications) | full-orbit pusher (`fullorbit`) for β⊥ 0.15–0.45; MIT 1.5 MW branch end against MAGY (4.37 T) | M8 P1 (R24), built 2026-12-25 (`relativistic`, `GyrotronParams.electron_model`, chain 0.8.0): against the full orbit within 0.0004 on the plateau and 0.0001 in Δ at the edge for β⊥ 0.15–0.45; in MUGS-3 within 0.32 percent of the slow model at β⊥ 0.15, the gap growing as 0.14 β⊥²; W7-X P_rf +2.7 percent; MIT branch end 4.4034 → 4.3946 T (MAGY about 4.37 T), a quarter of the offset (research/NOTES_MUGS4.md) |
| C4 | Time-dependent single mode and multimode | + voltage, current, field ramps → field build-up, settling on C3, soft/hard excitation, mode competition, start-up scenarios | settles on C3 / C3r; MIT measured mode map (anderson2004psfc Fig. 3); EURIDICE start-up results; MAGY start-up in anderson2005phd | MUGS-4 = M8 P2 (single mode, R25) and P3 (multimode, R26), after M7; cheaper start-up variant: §3.8 P6; numerics: §3.9 E5. P2 built 2026-12-25 (`timedep`): envelope around a tracked carrier, BDF2 in time (Crank–Nicolson kept an undamped flicker), frozen-field electrons with entry phases relative to the field; from noise it settles on MUGS-3 within 0.6 percent in power and 2e-6 in frequency (W7-X 5.60 T, MIT 4.48 T, both electron models); the MIT downward sweep stops at about 4.3998 T, 1.5 mT below MUGS-3's fold, so time dependence does not explain MAGY's 4.37 T (research/NOTES_MUGS4.md). P3 step 2 (multimode core, 2026-12-25, `timedep.run_modes`): one envelope and carrier per mode, the beam split into beamlets at 7 or more guiding-centre angles so modes of different azimuthal index couple only through the electrons' energy and bunching, the beat between carriers kept in transit; W7-X at 5.60 T: from equal seeds TE28,8 suppresses the counter-rotating TE25,9 (which alone gives 0.55 MW), and an established TE25,9 holds off TE28,8 (hysteresis). P3 steps 3–4 (2026-12-26/27): voltage ramps with several modes through the diode gun, mode maps over cavity and cathode field (`modemap`, anchored on the adiabatic invariant), a noise floor per mode (`floor_w`, 10–100 W as in EURIDICE; without one a mode decayed early in a ramp can never start). Schlaich's EURIDICE start-up of W7-X SN6 (cold beam, 21 modes): TE28,8 alone at the end, 798 kW at 140.2875 GHz, against EVRIDIKI 753 kW and SELFT 763 kW. MIT mode map: 1 of 4 first points in the measured mode (no noise floor), shifted to higher field by the known TE22,6 fold offset; with a floor TE19,7 takes TE22,6's low-field edge, but in both V-2003 and V-2005 so far (research/NOTES_MUGS4.md). Off-centre beam (2027-01-02, `run_modes(shift_m=)`): a beam displaced parallel to the axis by d; each beamlet sees mode k at its own guiding centre, J_ℓ(k⊥ρ) e^{iℓφ} with ρ e^{iφ} = d + R_b e^{iψ}, relative to the centred J_ℓ(k⊥R_b); the source takes the conjugate, so energy is conserved. Equal to the Graf sum of dumbrajs1994eccentricity; the rise of the start currents agrees with gantenbein1995order Fig. 13 for three modes. A tilt is not modelled |
| C5 | Thermal drift loop | + coolant, materials → T(t), ΔR(t), f(t) | W7-X 140.3 → 139.8 GHz drift | post-v1 (thesis candidate). Key reference: numerical study of how cavity thermal expansion (a "bell-shaped" deformation) lowers Q and efficiency [@avramidis2018thermal]; the TH1507U anticipates a 300–500 MHz thermal down-shift [@avramidis_towards15mw] |

### 3.6 Benchmark targets — correction to PROJECT.md [MUGS]

Checking sources while writing this section changed two v1 targets:

1. **Efficiency.** W7-X's ~45–50 % is the **total efficiency with the
   depressed collector**. Without depression the tube efficiency was ≈ 30 %
   (Dammertz et al. 2002). MUGS-3 computes the cavity's **electronic**
   efficiency η_el, which is higher still than 30 %, because Q.O., stray and
   window losses come after the cavity. Consistent check: P_out ≈ 1 MW,
   P_beam = 81 kV × 40 A = 3.24 MW → η_out ≈ 31 %. So the MUGS-3 target is
   "P_rf slightly above 1 MW, η_el in the low-to-mid 30 %s", **not 45 %**.
   The series-tube design table confirms this: electronic efficiency about
   35 percent [@gantenbein_w7x_iaea] (`efficiency_electronic_design` in
   `reference.py`).
2. **Cavity Q.** The published Q = 1100 is **self-consistent**; the cold-cavity
   value is **855**. M2 (cold cavity) should target 855, M6 should reproduce
   1100.

Done before PROJECT.md's approval (2026-12-20): R3 and M2 target cold Q 855
(decision 2026-12-14), M6 the self-consistent 1100, and `reference.py` keeps
the 45 percent as `efficiency_total_with_depression`, apart from the 30 percent
without depression.

### 3.7 Sources and open questions

Sources:
- [@novarese2025integrated] — §3.3, Eq. 4, Fig. 6.
- [@dammertz_w7x_kit] — Q self-consistent 1100, cold 855; 140.3 → 139.8 GHz
  thermal shift; cathode half angle 21.8°.
- [@dammertz2002tps] — ~30 % without, ~50 % with depression.
- [@kit_thermal_neutralization] — frequency drop in the first seconds of long pulses.
- [@nusinovich2004introduction] ch. 2–4; [@kartikeyan2004gyrotrons];
  [@danly1986generalized] — interaction theory.
- [@avramides2012euridice; @wu2025rock] — interaction codes.
- [@marti2024overall] — fixed-profile self-consistent cavity field inside whole-tube electron tracking.
- [@w7x_longpulse_osti] — W7-X cavity type: linear downtaper, 40.96 mm straight section, non-linear uptaper, rounded transitions.
- [@pagonakis2025phaedra] — Phaedra: steady-state, frequency-domain self-consistent cavity model; method reference for C3 (§3.8).
- [@avramidis_towards15mw] — TH1507U cavity (TE28,10, R 22.83 mm); ohmic correction factor 1.8, 2 kW/cm² limit; efficiency definitions.
- [@avramidis2018thermal] — influence of cavity thermal expansion on performance (C5).
- [@thumm2019review] — review of high-power gyrotrons for ECH/ECCD.

Open questions:
- The W7-X cavity **wall profile**: taper angles, lengths and rounding radii
  are now published values in `src/mugs/reference.py`; only the *initial*
  angle of the non-linear uptaper is known, not its full shape
  ([issue #1](https://github.com/n8k/MUGS/issues/1)).
- Exact normalisation constants for I₀ and η_el (transcribe from Nusinovich
  when implementing C2/C3).
- Is the W7-X "frequency 140 GHz" in `reference.py` the cold, short-pulse
  (140.3 GHz) or long-pulse (139.8 GHz) value? Record all three.
- Copper conductivity at operating temperature and surface roughness factor
  for Q_ohm: now an input (`wall_loss_factor`); the value per tube is open
  (KIT practice 1.8).
- Whether MUGS-3 needs the rotating-frame or particle-less electron methods
  (§3.8 P5), or whether a plain integrator is fast enough in Python.

### 3.8 Method notes: Pagonakis & Barnes 2025 (Phaedra)

Source: [@pagonakis2025phaedra] — the numerical model behind the cavity code
Phaedra (ETH Zürich; C++), also used inside Ariadne by Marti et al.
[@marti2024overall]. Worked example: a 792 GHz, 1.5 kW TE15,6 gyrotron for
NMR/DNP (not a fusion tube); benchmarked against TWANG, including the ITER
cavity. Equation numbers below are the paper's.

**P1 — Same formulation as MUGS's cold cavity.** For each operating frequency
ω_n the axial profile a(z) satisfies d²a/dz² + k_z²(z) a = S(z), with
k_z² = ω_n²/c² − k⊥²(z) and outgoing-wave boundary conditions at *both* ends
that depend on ω_n (Eqs. 8, 9, 12). Without the source S this is exactly the
C1 problem `cavity.py` solves; with S from the beam current it is C3. Phaedra
solves it with high-order Lagrange finite elements (Sec. 2.2).
**Sign convention trap:** the paper writes the time dependence as e^{+iωt}
(Eq. 7); `cavity.py` uses e^{−iωt}. The boundary-condition signs (Eq. 12 vs
the docstring of `cavity.py`) and the sign of the imaginary ohmic term in
Eq. 20 flip between the two, so every formula taken from the paper is
converted before use, and a test checks that power flows *out* of both ends.

**P2 — Ohmic losses inside the solve.** Wall losses enter through a
surface-impedance correction to the axial wavenumber, k_z² → k_z² − (1 + i)
(δ/χ')(k⊥³ + m²/(χ'² − m²) · ω²/c² · k⊥) (Eq. 20), and the loss density and
total ohmic power follow from the profile (Eqs. 17, 19). This replaces the
separate Q_ohm estimate of §3.2a and gives the wall-heating profile the
thermal drift loop (C5) needs. For a perfect conductor it reduces to the
lossless case.

**P3 — The operating frequency is solved for, not assumed.** A self-consistent
iteration at an arbitrary frequency can converge to a field whose diffracted
power exceeds the beam's power loss — a solution that violates energy
conservation (their Fig. 10). The operating frequency is the root of the
energy-conservation function

```
e_c(f) = P_beam − P_diffracted − P_ohmic          (Eq. 88)
```

which changes sign across the interaction band (their Fig. 11). For MUGS-3
this means: wrap the self-consistent iteration in a 1-D root find over f.
It is also the cavity-level form of the whole-tube energy balance (§0.7, G6).

**P4 — Electron ensemble by entry time.** Instead of a beamlet of electrons
with artificially spread gyro-phases, all electrons of a beamlet share the
properties of one macro-particle and differ only in the time they enter the
cavity, spread uniformly over one RF period (Sec. 3.1). Because the steady
state is periodic, this samples every field phase without inventing beam
properties. The static space-charge field is included in the electron
equations (Sec. 3.2). Both map onto the BeamState ensemble (§2.6) and the
space-charge depression (§2.2c).

**P5 — Fast electron integration.** Integrating the deviation from a
reference electron in a frame rotating with it needs about 3–4 steps per
gyration instead of about 50 for direct integration, at the same accuracy
("long axial step", Sec. 3.3; Fig. 5). The "particle-less" method goes
further: it expands the beamlet's properties in a Fourier series over entry
time and integrates the coefficients (Sec. 3.4; after Antonsen & Levush
1987), giving a continuous electron flow and the source term for harmonics
too. MUGS-3 can start with direct integration and adopt the rotating frame if
Python is too slow; the Fourier method is post-v1.

**P6 — Start-up as a sequence of steady states.** Raising the voltage in small
steps and seeding each steady-state solve with the previous profile follows
the hysteresis of hard excitation, at ~10 iterations per step (Sec. 5). This
is a cheaper alternative to fully time-dependent simulation (C4) for start-up
scenarios, though not for genuinely non-stationary behaviour.

**P7 — Positioning.** The authors aim to integrate Ariadne and a quasi-optical
module into Phaedra, to unify gyrotron *design* tools in one code. This is
related to, but different from, MUGS's system-level multiphysics aim (§0.9).


### 3.9 Method notes: Avramides et al. 2012 (EURIDICE)

Source: [@avramides2012euridice] — overview of the NTUA code package behind
the TH1507U design numbers. Reading notes: `research/NOTES_AVRAMIDES_2012.md`.

**E1 — The same ladder, independently.** EURIDICE's codes map onto §3.5:
Coldcav ≈ C1, Self ≈ C3, Inter (fixed-field, time-dependent) contains C2,
Evridiki ≈ C4. Two have no MUGS level: **Design** (operating-mode selection
from Danly and Temkin's normalised variables) and **Istart** (start-current
curves vs voltage or B from the linearised equations).

**E2 — Gaps: start currents yes, mode selection later.** Start currents are a
small, linear calculation once C1 gives f(z) and C0 gives the coupling; they
show where the tube can oscillate at all (I_MIN), the soft/hard-excitation
boundary for the W7-X operating point, and which neighbouring modes could
start first — mode-competition insight without C4. Check: Danly and Temkin's
Gaussian-profile I_ST (Eq. 17) and the universal curve of their Eq. 20 /
Fig. 12 [@danly1986generalized]. Added to M4 as R18 (should), 2026-12-18.
Since chain 0.8.2 (M8 P3 step 1) the competitors are chosen by frequency
and coupling, in both rotations, not only TE_{m±1,p}
(research/NOTES_MUGS4.md, P3 step 1). Since chain 0.9.0 (2026-12-26) their
start currents, and the operating mode's for comparison, are the
**self-consistent linear** ones (`linear.py`): the field equation with the
beam's exact linear response as a source, each cold mode's eigenvalue
followed in current until it is undamped. The fixed-field balance (∫f* j over
∫|f|²) is exact only for a closed cavity; near cutoff the cold mode carries a
large travelling part, the beam reshapes the field at first order, and the
fixed-field balance put axial modes q ≥ 2 on the wrong (forward-wave) lobe
(research/NOTES_LINEAR_START.md). On W7-X the linear solver matches MUGS-3's
start current to 0.5 percent. MUGS-2's fixed-field I_ST stays the C2 quantity.
Mode selection matters for designing a *new* tube;
for W7-X the mode is given, so it is post-v1 (G7, other gyrotrons).

**E3 — Simplification ladder.** Full equations (their Eqs. 1–5) keep the axial
RF magnetic field (hₙ) and the transverse one (εₙ); dropping hₙ (weakly
relativistic), εₙ (near cutoff), then the change of u∥ and β∥ gives Danly and
Temkin's Eqs. 13–14 — the C2 model. Rough size for W7-X: hₙ ≈ β⊥² ≈ 0.16
(estimate, unverified effect on η).

**E4 — Assumptions differ from Phaedra.** EURIDICE neglects the static
electric field and space charge; Phaedra includes them (§3.8 P4). Where MUGS
results differ from published EURIDICE numbers by a few percent, this is a
candidate cause.

**E5 — Numerics for time dependence (C4).** Ordering T_cycl ≪ T_trans ≪
T_field ≪ T_param (cf. §3.4), with T_trans ≪ T_field critical; loop: freeze
fields → integrate electrons (second-order predictor–corrector) → average the
source → advance fields (Crank–Nicolson). Cost reference: 900 electrons,
60 modes, 10⁵ steps ≈ 24 h on 16 processors (FORTRAN/MPI).

---

## 4. Quasi-Optical (Q.O.) System

### 4.1 Role

Converts the cavity's rotating, high-order TE mode (TE28,8 for W7-X) into a
**linearly polarised Gaussian beam** that can leave the tube through the window
and travel down a transmission line [N]. It also **separates the wave from the
electron beam**: the wave is sent sideways to the window, while the spent beam
continues along the axis to the collector, passing the launcher without
touching its wall [N]. Two parts [N]:

1. **Launcher** — an oversized waveguide section that pre-shapes the mode with
   small wall perturbations and radiates it through a cut in the wall.
2. **Mirrors** — three in Novarese's description: two focusing, one
   phase-correcting. They are needed because the launcher's conversion
   efficiency alone is limited [N].

Modern fusion gyrotrons put this converter inside the tube ("internal Q.O.
mode converter"); W7-X's TH1507 has a "highly efficient internal quasi-optical
mode converter" (Dammertz et al.). Its layout matches the two-part scheme
above: a **rippled-wall waveguide launcher followed by a three-mirror system**,
converting TE28,8 to a Gaussian TEM₀₀ output beam [@w7x_longpulse_osti].

### 4.2 Physics

Novarese Fig. 7 splits the Q.O. system into three sub-models plus two
pass-through paths [N]:

- **Electromagnetism** — mm-EM waves from the cavity in, Gaussian wave beam to
  the window out, **ohmic currents** to Thermo-Hydraulics, and **stray
  radiation** that loops around the block (trapped inside the tube).
- **Thermo-Hydraulics** — coolant IN/OUT; passes **temperature** to
  Thermo-Mechanics.
- **Thermo-Mechanics** — deformation of launcher and mirrors.
- **Spent e⁻ beam** — drawn passing straight through from cavity to collector,
  not interacting with the other blocks.

**(a) The mode as rays [std].** Near cutoff a TE_{m,p} mode can be pictured as
a bundle of plane waves (rays) bouncing down the waveguide. Each ray makes the
**Brillouin angle** θ_B with the axis and touches the **caustic** circle:

```
sin θ_B = χ'_{m,p} / (k R)          k = ω / c,  R = local waveguide radius
R_c     = m R / χ'_{m,p}            caustic radius (no field inside it)
```

Between wall bounces a ray advances axially by the **Brillouin length** and
azimuthally by a fixed angle:

```
L_B  = 2 R √(1 − (m/χ')²) / tan θ_B
Δφ   = 2 arccos(m / χ')
```

A simple (Vlasov) launcher cuts the wall along one bounce so that the ray
bundle leaves as a beam. In the cavity itself (R = 20.48 mm, χ'_{28,8} ≈
60.10, and at the short-pulse frequency 140.3 GHz kR ≈ 60.22) the rays travel
almost transversely (θ_B ≈ 86°) and advance Δφ ≈ 124° around the axis per
bounce; the uptaper widens the guide so θ_B drops and the launcher becomes a
practical length. [W7-X launcher radius not yet known; numbers to be
computed when it is.]

**(b) Denisov-type launcher [std].** A plain cut leaves a lot of power in
side lobes. Modern launchers add small, carefully designed helical wall
deformations that mix the operating mode with neighbouring modes so that,
at the cut, the field on the wall is already a localised, Gaussian-like spot.
This is what "corrects phase via wall perturbations" means [N]. Synthesis
codes: **TWLDO** or **LOT**; final analysis: **SURF3D** or **KarLESS** [N].

**(c) Mirrors and the Gaussian beam [std].** The radiated field is propagated
from surface to surface with **physical optics** (surface-current / diffraction
integrals). Focusing mirrors shape the beam size; the phase-correcting mirror
(designed by iterative phase-retrieval methods) removes the remaining phase
errors. The result is described as a fundamental Gaussian beam:

```
w(z) = w₀ √(1 + (z/z_R)²),     z_R = π w₀² / λ          beam radius and Rayleigh range
q(z) = z + i z_R                                       complex beam parameter (ABCD optics)
```

plus a **Gaussian content** (fraction of power in the fundamental Gaussian
mode) and pointing errors (tilt, offset, ellipticity). Gaussian content is the
key quality figure for coupling into the transmission line.

**(d) Losses [N, std].**
- *Ohmic heating* of launcher and mirror surfaces by the incident waves; each
  element needs cooling [N]. Surface power density ∝ R_s · |H_tan|², with the
  same surface resistance as in the cavity (§3.2a).
- *Stray radiation*: power not captured in the Gaussian beam bounces around
  inside the tube and can build up, reducing efficiency [N]. Novarese
  describes it with a factor η_stray(x, u) [N]. W7-X's tube includes a
  stainless-steel absorbing surface and a relief window to extract stray
  radiation (Dammertz et al.).

**(e) Thermal deformation [N, std].** Heat from (d) raises mirror and launcher
temperature; deformation of the surfaces changes the phase of the reflected
field and therefore the output beam's shape and pointing.

**(f) The spent beam on its way through [std].** After the cavity the magnetic
field falls; the spent beam **decompresses adiabatically** — radius grows,
α falls — exactly the T0 physics of §2.2a in reverse. It must clear the
launcher wall. Because B is decreasing, there is no magnetic mirror here.

### 4.3 Novarese interface (Eq. 5, Fig. 7)

| | Variables [N] |
|---|---|
| **u** | E^IN, B^IN (wave fields from the cavity), ρ_e^IN, v_e^IN, Γ_cool^IN, T_cool^IN, p_cool^IN |
| **x** | E, B, ρ_e, v_e, T, ε, Γ_cool, T_cool, p_cool |
| **y** | E, B, ρ_e, v_e, η_stray, T, σ, Γ_cool, T_cool, p_cool |

with σ = σ(x_QO, u_QO) the stress and η_stray = η_stray(x_QO, u_QO) "a factor
determining the level of the stray radiation trapped" [N]. Here E, B are
explicitly the **wave** fields [N].

Notes:
- **Deformation does not feed back in Fig. 7.** In the cavity (Fig. 6)
  deformation returns to Electromagnetism; in Fig. 7 Thermo-Mechanics is a
  dead end. Physically, mirror deformation does change the output beam. MUGS
  keeps the arrow as optional feedback (post-v1).
- **Stray radiation has no destination.** η_stray is an output but no block
  receives it; MUGS books it as P_stray in the energy balance (§0.7) and,
  later, as a heat load on whatever absorbs it.
- **ρ_e, v_e as states** although the beam passes through unchanged in Fig. 7;
  MUGS treats the beam path as an algebraic transport map (T0 in reverse).

### 4.4 Time scales [MUGS]

| Quantity | Time scale | MUGS treatment |
|---|---|---|
| Wave propagation launcher → mirrors → window | sub-ns | algebraic |
| Spent-beam transit | ~ns | algebraic (adiabatic decompression) |
| Launcher / mirror temperature | ~s | ODE state (post-v1) |
| Mirror deformation | quasi-static with temperature | algebraic in T (post-v1) |

In v1 the Q.O. system is the Q0 ideal converter: a pure input → output map
with stated (assumed) conversion-efficiency and stray-fraction parameters.

### 4.5 MUGS model — fidelity ladder

| Level | Model | Inputs → outputs | Status |
|---|---|---|---|
| Q0 | Ideal converter | WaveState (mode, f, P) → Gaussian WaveState with fixed conversion efficiency and stray fraction (parameters); spent beam passed through with adiabatic decompression | **done** (M6, chain 0.4.0, `converter.py`; `research/NOTES_OUTPUT.md`). Default parameters from the TH1507U design: about 5 percent losses between uptaper and window, stray radiation 1.65 percent, Gaussian content 99 percent (measured at low power: above 97 percent) [@avramidis_towards15mw] |
| Q1 | Geometric-optics launcher | mode, launcher radius → Brillouin angle and length, caustic, cut geometry, beam direction | post-v1 (good learning step; small) |
| Q2 | Gaussian-beam optics through mirrors | launcher beam estimate, mirror curvatures and distances → waist size and position at the window; ohmic loading estimates | post-v1 |
| Q3 | Physical-optics launcher + mirrors | wall perturbation and mirror surfaces → full field, Gaussian content, stray fraction | post-v1, heavy (EliteDesk); possibly never |
| Q4 | Thermal deformation loop | + coolant → mirror temperature and deformation → beam distortion | post-v1 |

**WaveState after the Q.O. system** (extends §0.6): frequency, power,
polarisation, waist radii (w₀x, w₀y), waist positions, propagation direction,
Gaussian content.

### 4.6 Sources and open questions

Sources:
- [@novarese2025integrated] — §3.4, Eq. 5, Fig. 7.
- [@dammertz_progress; @dammertz_w7x_kit] — internal Q.O. converter;
  stainless-steel absorber and relief window for stray radiation.
- [@kartikeyan2004gyrotrons] — quasi-optical mode converters.
- [@w7x_longpulse_osti] — W7-X converter: rippled-wall launcher + three mirrors.
- Codes cited by Novarese: TWLDO, LOT (synthesis); SURF3D, KarLESS (analysis).
- [@avramidis_towards15mw] — TH1507U converter (mirror-line launcher + three quasi-quadratic mirrors, TWLDO + SURF3D): Gaussian content, stray radiation, beam waists at the window; Q0 defaults.

Open questions:
- W7-X launcher radius, cut geometry and mirror layout (add to the TH1507
  research task); measured Gaussian content and stray-radiation fraction.
- Whether MUGS ever goes beyond Q2: physical optics is a field of its own and
  not on the path to v1 or the thesis-candidate studies.
- Where stray radiation is absorbed and whether that heat load matters for
  the coupled model.

---

## 5. CVD Diamond Window (C.V.D.W.)

### 5.1 Role

*Naming:* Novarese uses "window", "CVD diamond window" and "C.V.D.W."
interchangeably; so does this document.

The output window separates the tube's vacuum from the outside and lets the
Gaussian beam out [N]. It must:

- **transmit** the beam with negligible reflection — its thickness is chosen
  for band-pass (resonant) behaviour at the design frequency [N];
- **withstand the pressure difference** across it [N];
- **survive the heat** from the small fraction of power absorbed in the disc:
  absorbed power heats the disc and produces thermal stresses, so cooling
  must limit the peak temperature and the gradients [N].

Chemical-vapour-deposited (CVD) diamond makes MW CW windows possible: very low
dielectric loss, very high thermal conductivity and high strength. W7-X's
TH1507 uses an **edge-cooled, single-disk CVD-diamond window**, disk diameter
106 mm, aperture 88 mm, thickness 1.80 mm (Dammertz et al.). The transmitted
beam is the gyrotron's useful output: it sets output power and mode purity of
the whole device [N].

### 5.2 Physics

Novarese Fig. 8 has three sub-models [N]: **Electromagnetism** (incident
Gaussian beam from the Q.O. system in; transmitted beam out; reflected beam
back toward the Q.O. system; absorbed EM field to Thermo-Hydraulics),
**Thermo-Hydraulics** (coolant IN/OUT; temperature to Thermo-Mechanics) and
**Thermo-Mechanics**.

**(a) The window as a resonant slab [std].** At normal incidence a disc of
thickness d and relative permittivity ε_r is transparent (reflection → 0) when
it is an integer number N of half-wavelengths thick in the material:

```
d = N · λ₀ / (2 √ε_r)        ⇔        f_N = N · c / (2 d √ε_r)
```

The full behaviour — reflection R, transmission T and absorption A versus
frequency — follows from the standard transfer-matrix (Fabry–Pérot) solution
for a slab with complex permittivity ε_r (1 − i tan δ), where tan δ is the
loss tangent. **Absorbed power ≈ A · P_incident.**

Worked numbers for W7-X (my calculation, normal incidence, plane wave;
assumed CVD-diamond values ε_r = 5.67, tan δ = 2×10⁻⁵):

| Quantity | Value |
|---|---|
| Resonance spacing c / (2 d √ε_r) for d = 1.80 mm | ≈ 35.0 GHz |
| N = 4 resonance | **≈ 139.9 GHz** |
| Reflection at 139.8 GHz (long pulse) / 140.3 GHz (short pulse) / 141 GHz | 6×10⁻⁵ / 1.3×10⁻³ / 9×10⁻³ |
| Absorbed fraction A | ≈ 3.5×10⁻⁴ (≈ 350 W per MW) |

So the 1.80 mm disc is a 4-half-wave window tuned to ≈ 139.9 GHz — between the
short-pulse (140.3 GHz) and long-pulse (139.8 GHz) frequencies, i.e. close to
the hot, long-pulse operating point (§3.2e). The four-half-wavelength design
is **published**: a single edge-cooled CVD-diamond disc, 106 mm outer
diameter, 88 mm aperture, 1.8 mm thick, "corresponding to four half
wavelengths" [@w7x_longpulse_osti]. That the resonance was placed near the
*long-pulse* frequency on purpose remains my reading of the numbers
[unverified].
The real absorption depends strongly on the actual tan δ of the disc, which
rises with temperature. **Cross-check:** KIT's worst case for the same disc at
1.5 MW, tan δ = 5.68×10⁻⁵, absorbs 1.5 kW, i.e. 0.1 percent
[@avramidis_towards15mw]. Scaling the table's 3.5×10⁻⁴ (at tan δ = 2×10⁻⁵) to
that loss tangent gives 9.9×10⁻⁴ — the same 0.1 percent, an independent check
of the slab calculation W1 will implement.

**(b) Heating and temperature profile [std].** The Gaussian beam deposits
most heat near the centre; the disc is cooled at its rim. For a thin disc of
conductivity κ with a Gaussian heat source of beam radius w and cooled edge
radius R_e, the steady centre-to-edge temperature rise is

```
ΔT ≈ P_abs / (4π κ d) · [ ln(2 R_e² / w²) + γ_E ]        γ_E ≈ 0.577
```

With P_abs ≈ 350 W, κ ≈ 1800 W/(m·K), d = 1.80 mm, R_e = 53 mm and an assumed
w = 20 mm: ΔT ≈ 28 K (≈ 26 K with the published beam radius at the window of
the TH1507U, about 22.5 mm [@avramidis_towards15mw]). For comparison, KIT's
full conjugate heat-transfer analysis of the 1.5 MW, oil-cooled window in the
worst case (1.5 kW absorbed) stays below 215 °C at the disc centre, against a
conservative 250 °C limit for diamond [@avramidis_towards15mw]. Diamond's conductivity falls and its tan δ rises with
temperature, which makes this a (weak, for diamond) positive feedback;
lossier materials can run away thermally, which is why diamond is used.

**(c) Stresses [std].** Two sources:
- *Thermal:* radial gradient → hoop/radial stress of order E α_th ΔT / 2 ≈
  15 MPa for diamond (E ≈ 1050 GPa, α_th ≈ 1×10⁻⁶ /K) — small, because
  diamond barely expands.
- *Pressure:* a disc of free radius a under pressure p bends; for a simply
  supported edge σ_max ≈ 3 (3 + ν) p a² / (8 d²) ≈ 70 MPa for 1 bar over the
  88 mm aperture. Clamped edges give lower values. This is the larger load
  and is set by geometry, not by the beam.

**(d) Reflection back into the tube [std].** Whatever the window reflects
travels back through the Q.O. system toward the cavity (loop L5, §0.5) and
can pull the frequency or destabilise the mode; it also adds stray radiation.
Reflection rises quickly as the frequency moves away from the window
resonance (table above).

### 5.3 Novarese interface (Eq. 6, Fig. 8)

| | Variables [N] |
|---|---|
| **u** | E^IN, B^IN (incident wave from the Q.O. system), Γ_cool^IN, T_cool^IN, p_cool^IN |
| **x** | E, B, T (temperature distribution), σ (stress), Γ_cool, T_cool, p_cool |
| **y** | E, B, E_refl, B_refl, ε (strain), Γ_cool, T_cool, p_cool |

with ε = ε(x_CVDW, u_CVDW), E_refl = E_refl(x, u), B_refl = B_refl(x, u) [N].
No code is named for the window ("e.g. optical model") [N].

Notes:
- **Strain and stress swap roles.** For the cavity and Q.O. system the strain
  ε is a state and the stress σ an output; for the window σ is the state and
  ε the output. Physically, in a quasi-static thermo-elastic model both are
  algebraic functions of temperature and loads, so MUGS treats both as
  algebraic outputs and keeps only T (and coolant) as states.
- **Reflected beam direction.** Fig. 8 sends the reflected beam back toward
  the Q.O. system; Fig. 3 draws it leaving the system; and Eq. 5 has no input
  for it. MUGS follows the physics of Fig. 8: an optional reflected WaveState
  returns to the Q.O. system and cavity (off in v1).
- **No feedback from temperature to the electromagnetics.** Fig. 8 has no
  arrow from Thermo-Hydraulics/Mechanics back to Electromagnetism, but tan δ
  (and slightly ε_r and d) depend on temperature. MUGS keeps this as an
  optional internal loop.
- Output **E, B** = the transmitted Gaussian beam (the tube's output).

### 5.4 Time scales [MUGS]

| Quantity | Time scale | MUGS treatment |
|---|---|---|
| Transmission / reflection / absorption | instantaneous | algebraic |
| Disc temperature profile | ≈ 0.5 s (diamond diffusivity ≈ 10⁻³ m²/s over a 53 mm radius) | ODE state(s) |
| Stress / strain | quasi-static | algebraic in T and p |
| Coolant | ~s | ODE state |

In v1 the window is W1: a pure input → output map (transmission, reflection,
absorption); its temperature and stresses (W2) come later.

### 5.5 MUGS model — fidelity ladder

| Level | Model | Inputs → outputs | Status |
|---|---|---|---|
| W0 | Ideal window | WaveState → same WaveState (T = 1) | post-v1 placeholder |
| W1 | Lossy dielectric slab (transfer matrix) | f, P, d, ε_r, tan δ → R, T, A; P_abs; reflected WaveState | **done** (M6, chain 0.4.0, `window.py`): reproduces §5.2a's worked numbers and KIT's 0.1 % worst case (`research/NOTES_OUTPUT.md`) |
| W2 | W1 + radial thermal model + analytic stresses | + coolant, beam radius, κ(T), tan δ(T) → T(r, t), ΔT, σ_thermal, σ_pressure | post-v1 |
| W3 | Finite-element thermo-mechanics, oblique / non-Gaussian beam | full geometry → detailed stress | post-v1, likely external tools; probably never |

### 5.6 Sources and open questions

Sources:
- [@novarese2025integrated] — §3.5, Eq. 6, Fig. 8.
- [@dammertz_w7x_kit] — disk diameter 106 mm, aperture 88 mm, thickness 1.80 mm.
- [@dammertz2001frequenz] — edge-cooled single-disk CVD-diamond window.
- [@w7x_longpulse_osti] — 1.8 mm disc = four half wavelengths (published).
- [@avramidis_towards15mw] — same disc in the TH1507U (1 mm copper cuffs, edge cooled; oil cooling planned); worst-case tan δ and absorption; beam radius at the window.
- [@pozar_microwave] — slab transmission; thin-disc heat conduction and plate
  bending: any heat-transfer and strength-of-materials text.

Open questions:
- Measured ε_r and tan δ of the W7-X window discs (the 2×10⁻⁵ used here is an
  assumed typical value); temperature dependence of κ and tan δ.
- Beam radius w at the window for the TH1507 itself (the TH1507U's is about
  22.5 mm [@avramidis_towards15mw]; the window disc is the same).
- Edge clamping condition and coolant parameters, for W2.
- Does the window sit at normal incidence to the beam in the TH1507, or
  tilted (which shifts the resonance and changes reflection)?

---

## 6. Depressed Collector

### 6.1 Role

The collector is the end of the beam path: a large hollow copper cylinder
that catches the spent electrons after the Q.O. system. The decaying magnetic
field lets the beam spread out until it hits the inner wall, where the
electrons' remaining kinetic energy becomes heat [N]. Two extra functions [N]:

- **Energy recovery ("depression")**: a decelerating potential between the
  tube body and the collector slows the electrons before they land, so part of
  their energy goes back to the power supply instead of into the wall. This
  raises overall efficiency and lowers the wall load.
- **Sweeping**: coils sweep the beam footprint across the wall so the
  time-averaged peak heat load stays acceptable; the time-varying field induces
  eddy currents in the copper wall.

Failure from heat that cannot be removed is the main concern, so the collector
is actively cooled [N]. W7-X's TH1507 has a **single-stage depressed
collector**; depression up to 33 kV was possible without reducing output
power (Dammertz et al. 2002).

### 6.2 Physics

Novarese Fig. 9 has four sub-models [N]: **Electrodynamics** (spent beam in;
exchanges e⁻ current density and E, B fields with Electromagnetism; sends e⁻
current density and eddy currents to Thermo-Hydraulics), **Electromagnetism**
(longitudinal + azimuthal sweeping coil currents in), **Thermo-Hydraulics**
(coolant IN/OUT; temperature to Thermo-Mechanics) and **Thermo-Mechanics**.
The electric field comes from the potential difference between the tube body,
taken as a model parameter, and the grounded collector [N]. This matches the
W7-X tube: its collector is at ground potential [@w7x_longpulse_osti], so the
depression voltage sits on the tube body rather than on the collector.

**(a) The spent-beam energy distribution [std].** The cavity does not take
the same energy from every electron: some lose a lot, a few even gain. The
collector receives a *distribution* of kinetic energies, and its lowest
energy E_min is what limits depression. This distribution is an output of the
cavity interaction model (§3.2b) — one of the clearest reasons to couple
cavity and collector.

**(b) Single-stage depression and energy bookkeeping [std].** With depression
voltage V_dep between body and collector, an electron of kinetic energy E
(before deceleration) lands with E − e·V_dep. Electrons with E < e·V_dep (more
precisely, too little energy *along the field* in the decelerating region)
are **reflected** back toward the cavity — unwanted (loop L7, §0.5). If no
electrons are reflected:

```
P_spent = P_beam − P_rf                       power in the spent beam
P_rec   = V_dep · I_b                         recovered to the supply
P_heat  = P_spent − P_rec                     deposited in the collector wall
η_total = P_out / (P_beam − P_rec)            (§0.7)
```

Worked check for W7-X (P_out ≈ 1 MW, 81 kV × 40 A = 3.24 MW, depression
26.3 kV as in the prototype's 970 kW measurement): η_out ≈ 31 %, η_total ≈
**46 %**; at 33 kV, η_total ≈ 52 %. This reproduces the published "~30 %
without, ~45–50 % with depression" — a useful consistency check on §0.7 and
on the corrected efficiency target in §3.6. With P_rf ≈ 1.1 MW: spent beam ≈
2.1 MW, recovered ≈ 1.05 MW, collector heat ≈ 1.1 MW.

Second check, on the Maquette short-pulse record (1.15 MW at 84 kV, 40 A,
49 percent total efficiency [@w7x_longpulse_osti]): P_beam = 3.36 MW, so
η_out ≈ 34 percent and, with **25 kV** depression, η_total = 1.15 /
(3.36 − 1.00) ≈ 49 percent — exactly the published value. The **26.3 kV**
in [@dammertz_w7x_kit] belongs to a different point, the prototype's 970 kW
at 41 A and 44 percent (resolved 2026-12-22, read in full; §6.6).

**(c) Where the beam lands [std].** In the collector the magnetic field falls
steeply; the guiding centres follow their flux surfaces ψ = const outward
(the same physics as §2.2a and the `field_line_radius` function in MUGS-0)
until they hit the wall. The footprint and the heat-flux profile along the
wall follow from where each flux surface meets the wall and how much power
each electron carries. The electrostatic depression field bends the
trajectories too, which is why high-fidelity design uses trajectory codes
(ARIADNE, ESRAY [N]; EGUN for heat load [N]).

**(d) Sweeping [std, N].** Without sweeping, a MW-level beam lands on a narrow
ring and overheats it. Modulating the solenoid field (longitudinal / axial
sweep) moves the footprint along z; a rotating transverse field (azimuthal
sweep) moves it around. The **time-averaged** heat flux sets the mean wall
temperature; the **cyclic** heating sets thermal fatigue. The AC field induces
eddy currents in the copper wall, which add heat and screen/delay the sweep
field [N]. KIT has studied both conventional and rotating-field sweeping
(KIT simulation overview). The W7-X tubes used both, by stage: the Maquette
swept **axially at 7 Hz** with additional normal-conducting coils
[@w7x_longpulse_osti]; the series tubes use a **50 Hz transverse-field**
sweep [@schmid_recent_w7x]. A MUGS collector model must say which stage it
represents.

**(e) Secondary and backscattered electrons [std].** Electrons hitting copper
release secondaries and some are backscattered; with a depressed collector a
fraction can be pushed back toward the body (body current) or the cavity.
Not in Novarese's model; noted for completeness.

**(f) Thermal and mechanical load [N].** Heat load → temperature, stress and
fatigue of the collector wall [N].

### 6.3 Novarese interface (Eq. 7, Fig. 9)

| | Variables [N] |
|---|---|
| **u** | ρ_e^IN, v_e^IN, I_z,collector, I_θ,collector (longitudinal and azimuthal sweeping coil currents), Γ_cool^IN, T_cool^IN, p_cool^IN |
| **x** | ρ_e, v_e, E, B, T, ε (strain profile), Γ_cool, T_cool, p_cool |
| **y** | T, σ (σ = σ(x_collector, u_collector)), Γ_cool, T_cool, p_cool |

Codes cited [N]: ARIADNE, ESRAY (electron tracking); EGUN (heat load).

Notes:
- **No electrical outputs.** y_collector has only thermal, mechanical and
  coolant quantities, but the point of a *depressed* collector is the
  recovered power. MUGS adds outputs: collector current, reflected (body)
  current, P_rec, P_heat, and the heat-flux profile.
- **Body / depression voltage is a parameter, not an input** [N]. MUGS makes
  V_dep an input from the power-supply model (§0.4 item 1), so it can be
  varied, e.g. for efficiency optimisation or modulation.
- **Eddy currents' source.** Fig. 9 draws eddy currents coming from
  Electrodynamics; physically they are induced in the wall by the time-varying
  sweep field (Electromagnetism). Same heat sink, different origin.
- **Reflected electrons have no return path** in Fig. 3 or Eq. 7. MUGS adds
  loop L7 (collector → Q.O. → cavity) as a flag/fraction, off in v1.
  Marti et al. find that electrons above ~12 keV can escape the potential
  well after several cavity passes in their whole-tube simulation, which shows
  that returning electrons are a real, quantifiable effect [@marti2024overall].
- **The magnetic field** again comes from the magnet model (main coil fringe
  field + collector/sweep coils).

### 6.4 Time scales [MUGS]

| Quantity | Time scale | MUGS treatment |
|---|---|---|
| Electron transit, deceleration, impact | ~ns | algebraic |
| Depression field, static B | instantaneous | algebraic |
| Sweep cycle | ~10–100 ms (e.g. 50 Hz) | prescribed time function; footprint averaged or resolved |
| Eddy-current response of the wall | ~ms (skin time of the copper wall at the sweep frequency) | algebraic (frequency-domain) at first |
| Wall temperature | ~s–min | ODE states |
| Fatigue | many cycles over the tube life | post-processing |

### 6.5 MUGS model — fidelity ladder

| Level | Model | Inputs → outputs | Status |
|---|---|---|---|
| K0 | Energy bookkeeping | spent-beam energy distribution (from the cavity ensemble), V_dep → P_rec, P_heat, reflected fraction, η_total; energies booked as **total** (kinetic + space-charge potential at each reference plane, §0.7) | **done** (M6, chain 0.4.0, `collector.py`): W7-X 5.56 T, 40 A, 26.3 kV: η_total 40.8 % (published 45–50 %), no reflected electron up to 43.5 kV (upper bound; published 33 kV) (`research/NOTES_OUTPUT.md`) |
| K1 | Flux-surface footprint | spent BeamState, magnet field, collector wall shape, sweep coil currents → impact positions, time-averaged heat-flux profile | post-v1 (reuses MUGS-0 `magnet`) |
| K2 | Trajectory tracking with depression field | + electrostatic solve (Laplace) → reflections, accurate footprint (Boris pusher from MUGS-0) | post-v1 |
| K3 | Thermal / fatigue model | + coolant → wall T(t), stress, fatigue estimate under sweeping | post-v1 |

### 6.6 Sources and open questions

Sources:
- [@novarese2025integrated] — §3.6, Eq. 7, Fig. 9.
- [@dammertz2002tps] — single-stage depressed collector; depression up to
  33 kV; ~30 % → ~50 % efficiency.
- [@dammertz_w7x_kit] — Maquette 1.15 MW at 84 kV, 40 A; prototype 970 kW at 41 A,
  44 percent with 26.3 kV depression; measured prototype power budget (Table 3).
- [@w7x_longpulse_osti] — Maquette: 1.15 MW at 84 kV with 25 kV depression, 49 percent;
  7 Hz axial sweep; depression voltage applied to cavity and first two mirrors (body).
- [@kit_gyrotron_simulation_overview] — conventional and rotating-field sweeping.
- [@schmid_recent_w7x] — 50 Hz transverse-field sweep system.
- [@w7x_longpulse_osti] — W7-X collector at ground potential.

Open questions:
- (Resolved 2026-12-22: the Maquette record is at 25 kV; the 26.3 kV of
  [@dammertz_w7x_kit] is the prototype's 970 kW point.)
- TH1507 collector geometry (radius, length, wall thickness) and sweep system
  parameters (add to the TH1507 research task).
- The spent-beam energy distribution's minimum energy at the W7-X operating
  point — comes out of MUGS-3 (C3) and decides the safe V_dep.
- (Resolved 2026-12-14: K0 energy bookkeeping is in v1, PROJECT.md R5a.)
