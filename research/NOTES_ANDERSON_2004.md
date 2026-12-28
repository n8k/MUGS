# Anderson et al. 2004 — MIT 1.5 MW 110 GHz gyrotron experiment

**Citation keys:** `anderson2004psfc`, `anderson2002gun`

Source: J. P. Anderson, M. A. Shapiro, R. J. Temkin, I. Mastovsky, S. Cauffman,
*Studies of the 1.5-MW, 110-GHz Gyrotron Experiment*, MIT PSFC report
PSFC/JA-04-8 (2004), preprint of the IEEE Trans. Plasma Sci. paper of the same
title (volume and DOI not checked). https://hdl.handle.net/1721.1/94064.
Not under an open licence: paraphrased below. Catalogue entry:
`mit-110-te22-6`.

## What it is

The short-pulse (3 microsecond) axial-output version of the MIT/CPI 1.5 MW,
110 GHz design: diode MIG, cavity, hollow copper collector as output
waveguide, fused-quartz window, no depressed collector, no internal
converter. The later internal-converter tube with a new cavity is in
Tax 2013 (`mit-dual-110-124`). A 2002 run with an older triode gun at 82 kV,
50 A gave just over 1 MW (25 percent).

## Usable for MUGS

| Item | Use |
|---|---|
| Table 1 design: 96 kV, 40 A, alpha 1.4, TE22,6, 4.3 T, 39 percent (50+ with depressed collector) | operating point |
| Perpendicular velocity spread 2.5 percent (gun optics) | resolves Tax's unspecified "velocity spread" |
| Fig. 2 cavity profile, Q 935, 110.08 GHz | **MUGS-1 benchmark** (digitised, tested) |
| Table 2: cold-cavity vs measured frequencies, nine modes | **MUGS-1 mode-spectrum benchmark** (tested for four) |
| Measured 1.4 MW, 37 percent at 4.36 T; alpha probe 1.33 there (EGUN 1.43) | MUGS-3 check (done, below) |
| Fig. 5 power vs field for TE21,6 / TE22,6 / TE23,6, with MAGY | shape check for MUGS-3 |
| Figs. 7a/b power vs current and vs voltage at 4.4 T, alpha 1.2; start at 75 kV measured, 68 kV MAGY | start-oscillation check |
| Fig. 3 mode map (cavity 4.35–4.5 T, cathode 0.17–0.22 T); Fig. 8 start-up contours vs alpha | qualitative MUGS-3/start-current check |

Points worth remembering:
- The gun coil sets the cathode field, and with it alpha and the beam radius
  (adiabatic compression). Lowering the cathode field raises alpha until
  electrons reflect; raising it makes the beam hit the wall (body current).
- Alpha could not be pushed to the design value: at lower cathode field the
  tube jumped to TE19,7. So the 37 percent versus 39 percent gap is put down to
  alpha 1.33 instead of 1.43 (theory gives 36.4 percent at 1.33), plus beam
  spreads and possible misalignment.
- At its best point the design mode was pure: no other frequencies.
- MAGY runs did not include velocity spread, radial spread or emission
  nonuniformity.

## Fig. 2 cavity, digitised (2026-12-23)

Vector figure rendered at 400 dpi; frame and tick marks give the scales
(188.6 px per cm in z, 1338.8 px per cm in R); the solid wall line traced
column by column. Shape: 19.39 mm entrance, linear downtaper (2.5 deg) from
z = 1.1 to 2.1 cm, straight section 19.81 mm read off from about 2.1 to
3.9 cm, then a gentle uptaper (about 1.2 deg to 5.5 cm, steeper to 7 cm)
flattening at 21.0 mm by 7.5 cm. The points (every 1 mm, lightly smoothed)
are in `tests/test_mugs1.py` (`ANDERSON_FIG2`).

### MUGS-1 against Table 2 (dense digitised profile)

| Mode | MUGS-1 f [GHz] | Q | Paper cold-cavity | Measured |
|---|---|---|---|---|
| TE17,7 | 103.526 | 821 | 103.55 | 103.64 |
| TE18,7 | 106.568 | 878 | 106.60 | 106.70 |
| TE21,6 | 107.109 | 887 | 107.14 | 107.15 |
| TE19,7 | 109.595 | 930 | 109.63 | 109.70 |
| TE22,6 | 110.049 | 938 | 110.08 (Q 935) | 110.08 |
| TE20,7 | 112.608 | 978 | 112.64 | 112.65 |
| TE23,6 | 112.978 | 984 | 113.01 | 113.01 |
| TE21,7 | 115.607 | 1026 | 115.64 | 115.65 |
| TE22,7 | 118.594 | 1078 | 118.63 | 118.64 |

- Every mode is 0.024–0.032 percent below the paper's cold-cavity value: a
  common offset, i.e. the read-off radius is 0.03 percent (6 micrometres)
  too large. Scaling R to 19.80 mm gives 110.082 GHz for TE22,6.
- TE22,6 Q: 938 against 935. But Q depends on digitisation detail: 970 with
  the raw pixel trace, 936 smoothed at 0.5 mm, 925 at 1 mm, 880 at 2.5 mm
  sampling. So Q is a benchmark at about 5 percent, not better.
- The TEm,7 modes were measured about 0.1 percent above the cold-cavity value
  (both MUGS and the paper's code); the TEm,6 modes within 0.04 percent.

`test_anderson_cavity` checks TE22,6 (frequency within 0.1 percent, Q within
5 percent) and the frequencies of TE21,6, TE19,7, TE23,6.

## Power check, MUGS-3 (2026-12-23, scratch code)

Inputs: the digitised Fig. 2 cavity with R scaled to 19.80 mm (110.083 GHz,
Q 926), 96 kV, 40 A, beam radius 10.24 mm (Tax 2013 Table 3-1, same gun:
compression 22.13 in both), space-charge depression from MUGS's formula
(5.15 kV at alpha 1.4). The chain's cavity stage was pointed at the digitised
profile by a monkeypatch; nothing in `src/` changed. MUGS-3 power is RF
generated before wall loss; copper wall loss is about 1–2 percent here
(Q 926 against an ideal ohmic Q of about 76 000, less for real copper).

### Best point

| Case | MUGS-3 | Reference |
|---|---|---|
| alpha 1.40, uniform B | 1.64 MW, eta_el 0.452, at 4.409 T | MAGY (Fig. 5, read by eye): about 1.73 MW, efficiency about 0.45, at about 4.37 T |
| alpha 1.40, Tax magnet shape B(z) | 1.64 MW | same |
| alpha 1.33, uniform B | 1.57 MW, 0.432 | measured: slightly over 1.4 MW, 0.37, at 4.36 T |
| alpha 1.33, Tax B(z) | 1.56 MW, 0.429 | paper's theory at 1.33: 36.4 percent |

- **Against MAGY** (both cold beam, no spreads): power 5 percent lower,
  efficiency the same. A good agreement for two independent codes.
- **Against the experiment**: about 10 percent high in power and 6 points
  high in efficiency. Expected: MUGS has no velocity spread, and the gun paper
  predicts about 5 percent total perpendicular spread (2.5 from optics, 4.2
  surface roughness, 0.9 machining, 0.6 thermal). MAGY, also without
  spreads, overshoots the measurement by more.
- **B(z) makes no difference here** (under 1 percent): the uptaper is gentle,
  so little interaction happens beyond the straight section. The Tax 2013
  dependence on modelled uptaper length came from his cavity's short linear
  section and the truncation.
- **Field offset**: MUGS's TE22,6 branch starts at 4.403 T, MAGY's and the
  experiment's at about 4.365 T: MUGS needs 0.9 percent more field for the
  same point. Not explained. Dropping the space-charge depression moves MUGS
  further up (4.435 T), so it is not depression. Candidates: the paper's
  field axis (magnet centre from a current calibration versus field at the
  cavity), placement of the cavity in the magnet, or code conventions.

### Fixed-field scans at "4.4 T"

The paper's 4.4 T mapped to 4.438 T in MUGS by the branch-start ratio.

| Scan | MUGS-3 | Paper |
|---|---|---|
| Power vs current, 96 kV, alpha 1.4 | starts between 25 and 27 A; 1.12 MW at 30 A, 1.41 MW at 40 A | MAGY (Fig. 7a, by eye): jump between 25 and 30 A, about 1.07 MW at 30 A, 1.37 MW at 40 A |
| Power vs voltage, 40 A, alpha following Fig. 8 (0.95 at 75 kV to 1.2 at 96 kV) | starts at 75 kV (0.08 MW); 0.58 MW at 85 kV; 1.32 MW at 96 kV | measured (Fig. 7b): starts at 75 kV, about 1.0 MW at 96 kV; MAGY starts at 68 kV |

- The current scan follows MAGY within about 5 percent.
- With the measured alpha, MUGS reproduces the measured start voltage
  (75 kV), and MAGY's earlier start (68 kV) is explained by MAGY's higher
  alpha, as the authors suggested. Power at 96 kV is 30 percent above the
  measurement (spreads; alpha probe accuracy is plus or minus 10 percent).
- Several fixed-field points return no state (for example alpha 1.2 below
  40 A, or alpha 1.4 at 85–90 kV): the field lies outside the branch MUGS-3
  follows from soft excitation. The experiment reached those points by a
  start-up path (hard excitation), which MUGS-3 does not model. Not a bug,
  but worth a line in the MUGS-3 docs.

### Verdict

Usable as a MUGS-3 benchmark against MAGY: best power within 5 percent,
efficiency equal, current dependence within 5 percent. Against the
measurement MUGS is 10 percent high, as a cold-beam code should be. To turn
this into a test, the chain needs to accept a cavity from points (a small
change: an optional profile input next to the tapered parameters).

## Gun paper: Anderson, Korbly et al. 2002 (`anderson2002gun`)

PSFC/JA-03-1, preprint of the IEEE Trans. Plasma Sci. 2002 paper (30(6),
2117–2123, per the reference list of the 2004 paper). Paraphrased:

- 96 kV, 40 A diode MIG designed with EGUN from the CPI 1 MW cathode
  geometry. Table I: 110 GHz, 1.5 MW, TE22,6, alpha 1.4, velocity spread
  2.5 (percent), cavity field 4.3 T, compression 22.13.
- Fig. 3 shows the gun geometry, trajectories, equipotentials and the axial
  magnetic field (0 to 50 cm) only as a plot; no dimensions in the text.
  Digitising it would give the electrode shapes roughly; not done.
- Perpendicular velocity spread budget: 2.5 percent from beam optics (EGUN),
  4.2 from cathode surface roughness, 0.9 from machining and misalignment,
  0.6 from thermal spread and nonuniform emission; about 5 percent in total.
  This is the number to use when MUGS gets velocity spread.
- Emission uniformity: work function 1.6 eV, total spread 0.07 eV, of which
  0.04 eV azimuthal (global) and 0.06 eV local. The azimuthal current scan
  varies by a factor of up to 5.2, which needs work-function variation, not
  temperature (that would need 84 C; measured uniformity was within 5 C).
- Background: emission nonuniformity causes mode competition and collector
  hot spots (Nusinovich et al. 2001, Advani et al.).

## In the chain (2026-12-23, chain 0.5.0)

`GyrotronParams.cavity_profile_m` now takes the digitised wall directly
(`reference.ANDERSON_2004_FIG2`), and `velocity_spread` adds a perpendicular
velocity spread to MUGS-3. Results through `run_chain` (stages cavity,
interaction, selfconsistent; 96 kV, 40 A, R scaled to 19.80 mm):

| Alpha | Spread (rms) | Best MUGS-3 power | eta_el |
|---|---|---|---|
| 1.40 | 0 | 1.640 MW | 0.451 |
| 1.40 | 2.5 percent | 1.622 MW | |
| 1.40 | 5 percent | 1.605 MW | |
| 1.33 | 0 | 1.565 MW | 0.430 |
| 1.33 | 5 percent | 1.526 MW | |

- A 5 percent spread costs only 2–3 percent of power here. So spread
  alone does not close the gap to the measured 1.4 MW (still 9 percent);
  alpha (probe accuracy ±10 percent), emission nonuniformity, the beam radius
  and the field offset remain.
- First attempt: following the branch directly with the spread lost the
  efficient lower end of the branch (1.19 MW at 5 percent). Fixed-field
  continuation in the spread showed the efficient states still exist
  (eta_el 0.41–0.43 at 4.405–4.42 T with 5–6 percent spread), so the chain
  now finds the branch for the cold beam and carries it to the spread in three
  batched solves.
- Tests: `test_cavity_from_points_anderson_power_against_magy`,
  `test_velocity_spread_lowers_anderson_power` (test_chain.py),
  `test_velocity_spread_limits_and_balance` (test_mugs3.py).

## Sensitivity to the remaining suspects (2026-12-23, chain 0.5.0)

All at 96 kV, 40 A, 5 percent spread unless stated; best MUGS-3 power.

| Pitch factor | 1.20 | 1.25 | 1.30 | 1.33 | 1.40 | 1.46 |
|---|---|---|---|---|---|---|
| Power [MW] | 1.338 | 1.419 | 1.483 | 1.526 | 1.605 | 1.670 |

| Beam radius [mm] (alpha 1.33) | 9.6 | 9.9 | 10.1 | 10.24 | 10.4 | 10.6 |
|---|---|---|---|---|---|---|
| Power [MW] | 1.018 (*) | 1.519 | 1.543 | 1.526 | 1.469 | 1.388 |

(*) A jump this large between 9.6 and 9.9 mm looks like the branch losing its
lower end again, not physics; not checked.

- **Pitch factor:** the measured 1.4 MW needs alpha about 1.24, 7 percent
  below the probe's 1.33 and inside its stated ±10 percent. Alpha alone can
  explain the whole gap.
- **Beam radius:** the power is flat near 10.1–10.24 mm (the coupling
  maximum); ±0.2 mm changes it by up to 4 percent. To reach 1.4 MW by radius
  alone needs about 10.6 mm. A minor contributor at most.
- **Cavity position in the magnet (field offset):** with the Tax magnet shape
  through a scratch B(z) patch, cold beam, alpha 1.4: field peak at the
  cavity centre 4.409 T (uniform 4.411 T); cavity 20 mm downstream of the peak
  4.430 T; 20 mm upstream 4.448 T. Moving the cavity off the peak raises the
  peak field MUGS needs, so it makes the 0.9 percent offset worse. Cavity
  placement is ruled out.
- **Field offset, what is left:** (a) the experiment's field axis comes from
  a current calibration (Tax 2013: 0.095276 T/A; Choi's thesis has 0.0976, see
  research/NOTES_CHOI_2007_PHD.md); a 1 percent calibration
  error is plausible (D-Mag found its maker's T/A off by up to 25 percent at
  mid currents); but MAGY's curve sits at the same field as the experiment,
  which points to (b) a model difference: MUGS's weakly relativistic
  equations without the RF magnetic force or a Doppler term. Needs the MAGY
  inputs to settle.
- **Uneven emission:** cannot be modelled in a single-mode, axisymmetric
  MUGS-3. Its main effect in the literature cited by both MIT papers
  (Nusinovich et al. 2001) is to excite competing modes; not read yet.

## Pitch-factor convention (2026-12-24, chain 0.6.1)

Neither paper says whether alpha 1.4 (design) or 1.33 (probe) is the cavity
value after space-charge depression (MUGS's convention) or the gun's value at
full voltage. Read as the latter, the perpendicular momentum stays as the gun
set it and the depression (about 5.5 kV, MUGS formula) comes out of the
parallel motion, so alpha in the cavity rises:

| Published | Read as | Cavity alpha | MUGS-3 power | eta_el |
|---|---|---|---|---|
| 1.40 | after depression | 1.40 | 1.64 MW | 0.45 |
| 1.40 | before depression | 1.55 | 1.82 MW | 0.50 |
| 1.33 | after | 1.33 | 1.57 MW | 0.43 |
| 1.33 | before | 1.46 | 1.72 MW | 0.47 |

(Chain 0.6.2's seeding changes move the 1.40 row to 1.65 MW.) MAGY (about
1.73 MW at 1.4) sits between the readings. The measurement
(just over 1.4 MW at probe 1.33) is 12 percent below "after" and 23 percent
below "before", so it leans to "after". Decision 2026-12-24 (PROJECT.md):
the preset assumes "after" and shows the other reading's power.

The alpha scan for this table found two MUGS-3 branch failures, fixed in the
same change (TODO.md).

## Next

- Anderson's PhD thesis (MIT 2005, https://hdl.handle.net/1721.1/30158,
  open) should hold the promised MAGY runs with measured beam parameters and
  MAGY's field convention: the best source for the field offset.
- Nusinovich et al. 2001 (Phys. Plasmas 8, 3473) for emission nonuniformity.
- The 0.9 percent field offset (TODO).

## Figs. 3, 6 and 8 digitised (2026-12-26, for M8 P3)

Read from the report's vector drawing (`tools/digitise_anderson2004.py`, needs
the PDF; numbers only). Each axis is fitted to its tick marks, and the marker
centres are mapped through the fit. Residuals: 1e-4 T (Fig. 3), 5e-5 T and
6e-4 in α (Fig. 6), 0.03 keV and 1e-3 in α (Fig. 8).

- `data/reference/anderson2004_fig3_modemap.csv`: the mode map at 96 kV and
  40 A. For each mode (TE19,7, TE20,7, TE21,6, TE22,6, TE23,6), the measured
  lower and upper cathode-field limit at each cavity field: 84 points, plus
  the two highest-efficiency points. TE22,6's is (4.3638 T, 0.1852 T), the
  text's "B = 4.36 T". The regions' curves in the figure are splines through
  these points. Choi et al. 2005 Fig. 5 reproduces the same V-2003 map,
  digitised as boundary lines in `choi2005_fig5_v2003_modemap.csv`. The
  markers lie on those lines to within 0.1–0.5 mT (median per mode), and 2 mT
  at most, so the two digitisations confirm each other. The markers are the
  measured points; for V-2005 only Choi's map exists. Unlabelled areas are unstable or oscillating between modes;
  below the band the beam reflects, above it the body current rises.
- `anderson2004_fig6_alpha.csv`: α along the TE22,6 field sweep. Probe:
  1.33 at 4.36 T, falling to 1.04 at 4.46 T. EGUN: 1.47 to 1.20. The probe
  reads about 10 percent below EGUN throughout; the text gives 1.33 against
  1.45 at the best point.
- `anderson2004_fig8_voltage.csv`: mode and probe α against beam energy at
  4.4 T. TE23,6 from 66 to 77 keV (α 0.84–0.95), TE22,6 from 81 to 96 keV
  (0.99–1.20), TE21,6 at 99.6 keV (1.24). The cathode field for this scan is
  not given.

**Cathode field to α and beam radius** (for running the map). Eq. 2 of the
report, at fixed voltage: β⊥ ∝ B_cav^{1/2} B_cath^{−3/2}, and the beam radius
goes as (B_cath/B_cav)^{1/2}. Anchored at the best TE22,6 point (EGUN α 1.47),
the middle of the TE22,6 band at 4.46 T (0.198 T) gives α 1.16; Fig. 6's
EGUN curve gives 1.20 there. So the scaling holds along the band.

The gun paper's design numbers (compression 22.13 at 4.3 T, α 1.4) do not fit
this anchor: scaled the same way they would give α 1.86 at the best point. The
map's cathode field also includes the gun coil, so only the anchor is used.

**Physics in the map.**
- The TE_{m,6} modes lie along a rising band, with TE19,7 and TE20,7 below
  it: lower cathode field means higher α and a smaller beam radius.
- The highest efficiencies sit at each mode's low-field edge.
- The discussion (p. 14) says α could not be raised towards the design value
  by lowering the cathode field, because the tube then moved to TE19,7. That
  is Choi's V-2003 result, and why M8 P3 step 3 asks MUGS for it.
- "Very little evidence was found for multi-moding": at its optimum, TE22,6
  ran pure.

