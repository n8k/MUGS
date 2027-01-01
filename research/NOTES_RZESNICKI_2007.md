# Notes on Rześnicki 2007

**Citation key:** `rzesnicki2007fzka7299`

T. Rześnicki, *Analyse eines neuartigen 1,5 MW, 170 GHz Prototyp-Gyrotrons
mit koaxialem Resonator* (Analysis of a prototype of a novel 1.5 MW, 170 GHz
coaxial-cavity gyrotron). Dr.-Ing. dissertation, Universität Karlsruhe (TH),
oral exam 23 January 2007; published as report FZKA 7299, Forschungszentrum
Karlsruhe, June 2007 (130 pages, German; supervisor M. Thumm;
urn:nbn:de:0005-072996). The report says "all rights reserved", so these
notes paraphrase and keep only numbers; figures must be redrawn, not copied.
Page numbers are the printed ones.

First pass: Nate uploaded 2026-12-21; review and MUGS checks by Claude the
same day. Text extracted from the PDF; the cavity figure (p. 27) was looked
at as an image. The other figures (mode sequences, power plots) were not
digitised.

## What it is

The thesis reports the short-pulse (< 10 ms) experiments at FZK on the
"pre-prototype" of the EU 2 MW, 170 GHz coaxial-cavity gyrotron for ITER.
The tube used the same gun, cavity and quasi-optical launcher as the first
industrial coaxial prototype (built with Thales). It is the 170 GHz
successor of the 140 GHz coaxial experiment in Kern 1996 (`fzk-coax-140`).

Chapters: fusion and ITER background (2); gyrotron basics and components
(3); measurements on the pre-prototype, including low-frequency parasitic
oscillations near 260 MHz and how they were suppressed (4); the
quasi-optical mode converter (5); a low-power mode generator and cold tests
of the launcher and mirrors (6); summary (7); appendices with the
competing-mode table (A.1) and the launcher design (A.2).

## Why it matters for MUGS

1. **A complete published cavity profile for a coaxial cavity** (Fig. 3.13,
   p. 27). Second full profile in the catalogue after Iatrou 1995, and the
   first coaxial one.
2. **A table of 45 competing modes** (App. A.1, p. 111) with eigenvalue,
   cold frequency, diffractive Q, and coupling for both rotations. Ready-made
   test data for the mode module.
3. **Measured mode sequence that disagrees with the simulation** (Sec.
   4.1.3). The TE33,19 neighbour appears in the experiment but not in the
   self-consistent multimode code. This is a real validation case for C4.
4. **Gun design numbers** from two codes (Tab. 3.2), the voltage
   depression, and the coaxial limiting-current formula (Eq. 3.44).
5. **Stray radiation measured** inside the tube (Sec. 4.1.4).

Not for MUGS now: Ch. 4.2 (the 260 MHz oscillations are a beam–structure
resonance of the insert and tube body, not a cyclotron interaction), and
Ch. 5–6 (launcher and mirrors; relevant much later for C5).

## Design and operating parameters

Beam requirements (Tab. 3.1) and the ITER-versus-FZK comparison (Tab. 4.1):

| Quantity | ITER tube | FZK pre-prototype |
|---|---|---|
| Pulse length | CW | < 10 ms |
| Mode | TE34,19 (TE−34,19, co-rotating) | same |
| Output power | 2 MW | 1.5 MW target |
| Beam current | 75 A | 75 A |
| Accelerating voltage | 90 kV | 80 kV |
| Total efficiency, depressed collector | ≥ 45 % | not used |
| Cavity field | 6.87 T | 6.66–6.7 T (magnet limit about 6.72 T) |
| Pitch factor α | 1.3 | 1.3 |
| Beam radius in the cavity | 10 mm | 10 mm |
| Beam thickness | 0.25 mm | 0.25 mm |
| Cavity Q (operating mode) | 1660 | 1660 |

The FZK magnet could not reach 6.87 T, so the voltage was lowered to 80 kV
to keep the cyclotron frequency at 170 GHz (Ω_c ∝ 1/γ).

**Gun (CMIG, coaxial magnetron injection gun), Tab. 3.2** at 75 A, 80 kV,
6.67 T. The insert, anode and cavity are at the same potential. The insert
is about 1.2 m long, water-cooled, and can be moved radially during
operation.

| Code | β⊥ | β∥ | α | rms spread of β⊥ | max spread of β⊥ |
|---|---|---|---|---|---|
| ESRAY | 0.392 | 0.299 | 1.31 | 2.1 % | 3.6 % |
| EPOSR | 0.407 | 0.287 | 1.42 | – | 3.2 % |

- Voltage depression in the cavity: about 3.3 kV at 80 kV, giving
  β0 = 0.493. Electrons would reflect only for a β⊥ spread above about
  25 %, so a spread under 4 % leaves a wide margin.
- Two gun coils set the electron flow from laminar (χ = 0) to non-laminar
  (χ = 1) at fixed compression (Eq. 3.47): I_gc1 ≈ (1 − χ)·78.675 A and
  I_gc2 ≈ χ·79.6 A. The gun was designed for χ = 0.75. Measured best power
  was at χ ≈ 0.8 (Fig. 4.13).
- This χ is a flow parameter, not a mode eigenvalue.

## Cavity profile (Fig. 3.13, p. 27)

| Part | Value |
|---|---|
| Outer radius, straight section | 29.55 mm |
| Down-taper (towards the gun) | 22 mm long, 3° |
| Straight section | 16 mm |
| Up-taper | 30 mm long, 2.5° |
| Parabolic smoothing at both corners | 4 mm |
| Insert radius at the cavity input | 7.86 mm |
| Insert taper | 1°, radius decreasing towards the collector |
| Insert corrugation | 75 longitudinal grooves, 0.35 mm wide, 0.44 mm deep |

- The corrugation acts as a surface impedance. Its depth is chosen to lower
  the Q of the nearest neighbours TE31,20 and TE32,20.
- With that, the main competitors left are TE−33,19 and TE−35,19 (p. 27).
- Peak wall loading: 1 kW/cm² on the outer wall for ideal room-temperature
  copper. That is about 2 kW/cm² in practice, allowing for temperature and
  roughness. The insert stays below 0.1 kW/cm².

Quick numbers (Claude):

- Caustic radius of TE34,19: 29.55·34/105.19 = 9.55 mm. The beam at 10 mm
  sits just outside it.
- Q_min = 4π(L/λ)² = 1034 for L = 16 mm, λ = 1.763 mm.

**MUGS-1 against the published cavity** (Claude, 2026-12-21; test
`test_rzesnicki_te34_19_cavity`). MUGS-1 has no coaxial insert, so the outer
wall was solved as a hollow cavity:

| Mode | Thesis f (GHz) | MUGS-1 f (GHz) | Thesis Q | MUGS-1 Q |
|---|---|---|---|---|
| TE34,19 | 170.024 | 169.979 (−0.03 %) | 1662 | 1986 (+19 %) |
| TE33,19 | 167.905 | 167.858 | 1584 | 1946 (+23 %) |
| TE35,19 | 172.134 | 172.094 | 1718 | 2029 (+18 %) |

- **The frequency is close because the insert hardly matters for these
  modes.** Their caustic (about 9.5 mm) lies outside the insert (7.86 mm), so
  the field barely reaches it. The coaxial eigenvalue in App. A.1 (105.18997)
  differs from the hollow Bessel root χ′34,19 = 105.19296 by only 0.003 %.
  For modes with a small caustic the insert matters much more, which is the
  point of the corrugation.
- **Q is too high, as with Iatrou** (+10 %), but more so here. Two
  candidate causes, not yet separated:
  - MUGS has no 4 mm parabolic smoothing.
  - MUGS has no insert. The tapered insert changes the field along z, and
    the corrugated wall loads the field.
- To settle it: add corner smoothing to `CavityProfile` (already a TODO from
  Iatrou) and see how much of the gap is left.

**Update 2026-12-21: settled, and a correction.** MUGS already models corner
smoothing: `cavity.tapered_cavity` takes `rounding_in` / `rounding_out` (a
parabola centred on each corner, as used for W7-X). The table above used
`CavityProfile.from_angles`, which has sharp corners, and the statement that
"MUGS has no 4 mm parabolic smoothing" was wrong (Claude). With 4 mm at both
corners, TE34,19 gives 169.983 GHz and **Q 1673 vs 1662 (+0.7 %)**. So the
gap was the smoothing, and the hollow approximation (no insert) is good for
this mode. The test now uses the smoothed profile with a 2 percent tolerance.

## Competing modes (App. A.1, p. 111)

46 modes (the table has 46 rows) from TE15,24 to TE36,19 between 162.5 and 179.9 GHz. Columns:

- coaxial eigenvalue, cold frequency and diffractive Q;
- relative coupling for the right-hand-rotating (−) and left-hand-rotating
  (+) modes, normalised to TE−34,19 = 1.

The thesis's "rechtsdrehend (−)" is the same convention as Kern: TE− is
co-rotating with the electrons. The column with the 1 for the operating mode
is the "−" column.

Use for MUGS:

- once a coaxial eigenvalue solver exists, check it against all 46
  eigenvalues;
- in the meantime, the hollow solver on the modes whose caustic lies
  outside the insert;
- the coupling columns are a check for the coupling-factor code.

The table is short and numeric; a CSV copy for tests is fine with a
citation. Transcribed 2026-12-23: `data/reference/rzesnicki2007_a1.csv`
(checked by `tests/test_coax_reference.py`). For m ≥ 33 the eigenvalue is the
hollow root j′_mp to within 1e-3 (2e-5 for the largest caustics); the low-m
modes lie up to 7 % above it, which is the insert's effect.

## Measurements (Sec. 4.1.3–4.1.4)

- **Single-mode operation.** After the parasitic oscillations were
  suppressed, TE34,19 at 170 GHz ran stably and single-mode over a wide
  parameter range. Frequencies were measured through a filter bank with
  2 GHz channels, about the spacing of the neighbours.
- **Mode sequence.** As the voltage rose, TE34,19 was followed by TE33,19
  (167.9 GHz), then TE32,19 (165.7 GHz). The multimode code predicted that
  TE32,19 would follow directly and that TE34,19 would oscillate up to more
  than 80 kV. In the test, TE34,19 stopped at about 74 kV, where α was only
  about 1.1. The author says the cause is not known.
- **Best result.** 1.15 MW at 170 GHz, about 20 % output efficiency with no
  depressed collector, at B = 6.716 T. Best efficiency was at about 60 A
  (Fig. 4.12). The simulations had expected more than 30 %.
- **Upper limit of TE34,19.** Measured against voltage for several currents
  at 6.716 T (Fig. 4.10). TE33,19 always takes over.
- **Stray radiation** (Tab. 4.2):
  - about 8 % of output power for TE34,19 at 169.9 GHz;
  - about 22 % for TE33,19 at 167.85 GHz, mostly from a 9 % stronger
    window reflection at that frequency.
  - The design had estimated 5–6 %. These measurements were made with a
    mirror later found to be wrongly optimised.
- **Simulated mode sequence** (Fig. 3.15) at 6.667 T and 6.716 T, 75 A,
  α 1.3, beam radius 10 mm. Up to about 2.6 MW was predicted in TE34,19.
  Digitising these curves against Figs. 4.8–4.9 would give a simulation and
  a measurement of the same tube side by side.

## Limiting current (Eq. 3.44–3.45)

- **Coaxial form** (after [Cor93]). Kern's hollow-cavity limiting current,
  with the factor 2 ln(R_a/R_B) replaced by
  2 ln(R_a/R_B)·ln(R_B/R_i)/ln(R_a/R_i).
- **Hollow limit.** As R_i → 0 this reduces to Kern's expression,
  17070 A·γ0(β0/√3)³ / (2 ln(R_a/R_B)).
- **Worked example.** β0 = 0.28, α = 1.3:
  - coaxial (R_a/R_B = 3, R_B/R_i = 1.2): about 350 A;
  - hollow (R_a/R_B = 2): about 80 A.
- **Interpretation.** A 2 MW coaxial tube at about 80 A is far from its
  limit; a 1 MW hollow tube at about 40 A is not. That is the space-charge
  argument for coaxial cavities.

## Follow-ups

- [x] Corner smoothing: already in `tapered_cavity`; with it, Q is within
      0.7 percent here (see the update above). Iatrou does not close the same
      way (`NOTES_IATROU_1995.md`).
- [ ] A coaxial eigenvalue solver (insert radius, optional surface
      impedance). Check it against App. A.1. This belongs to a later MUGS
      stage; worth a TODO, not a priority.
- [ ] Add the coaxial limiting current (Eq. 3.44) to the C1 add-ons next to
      Kern's hollow formula.
- [ ] Digitise Figs. 3.15, 4.8, 4.9 and 4.10 (simulated against measured
      mode sequence and power), as a later C4 validation case.
- Sources from the thesis bibliography, added to the inbox:
  - `piosczyk2006cmig`: the gun design paper [Pio06];
  - `dumbrajs2001coaxmode`: the cavity mode selection [Dum01] (Dumbrajs, Piosczyk, Iatrou, IRMMW 2001 proc., Toulouse, publ. 2003;
    only the abstract is online at the KIT library; its outcome, TE34,19, is in `piosczyk2004coax170`);
  - `correa1993coaxspacecharge`: the source of Eq. 3.44 [Cor93].
  - Piosczyk et al. 2004 (165 GHz coaxial gyrotron, IEEE TPS 32(3)
    853–860) is the predecessor tube; not added yet.
