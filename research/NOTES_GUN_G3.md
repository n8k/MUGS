# The gun by electron trajectories (G3): MIT 170 GHz triode

**Citation key:** `kimura1997phd` (thesis Figs. 3.11-3.15, 4.11-4.13, Table 3.5)

**Code:** `src/mugs/gunoptics.py`, `geometries/mig/mit-170-te28-8.toml`, `tools/gun_trajectories.py`, `tests/test_gunoptics.py` (2026-12-31, PROJECT.md M9)

## The method

Axisymmetric. The electrodes' field comes from ring charges on their outlines (boundary elements, 454 panels, 0.15 mm at the emitter). The beam's own
charge is solved on a 0.25 mm grid, and the electrodes' charges make up for it. Electrons start at rest on the emitter; relativistic Boris steps, 80 a
gyration. Beyond 160 mm p⊥²/B is taken as constant up to the cavity. The magnet is three coils fitted to the published field on the axis (within 0.5
percent). It gives 0.189 T at the emitter, as the thesis states; that was not used in the fit. **Nothing is fitted to the pitch factor.**

## Design point (83 kV, 19 kV, 38 A)

| | MUGS | Thesis (EGUN) |
|---|---|---|
| α | 1.61 | 1.6 (Table 3.5); 1.49 and 1.73 read from its Figs. 3.14 and 3.13 |
| Spread of v⊥ (rms) | 1.7 % | 2.1 % |
| Voltage depression | 6.1 kV | 6 kV |

- **Converged to 0.5 percent** in α (1.605-1.613) for 12 to 32 rays, 80 to 320 steps a gyration, 0.18 to 0.35 mm grid. The spread is less certain:
  1.5 to 2.0 percent.
- **The close match in α is partly luck.** The outline is read to about 0.1 mm, and 0.1 mm on the modulation anode's radius moves α by 0.11 to 0.14;
  0.2 mm along the axis by 0.03 (anode) or 0.06 (modulation anode).

## The published curves (`research/figures/gun_g3_mit170_2026-12-31.csv`)

| Figure | Against | rms in α | rms in p⊥ | Within the error bar / twice |
|---|---|---|---|---|
| 3.13, gun field (gun moved) | EGUN | 0.11 | 3.3 % | |
| 3.14, modulation-anode voltage | EGUN | 0.17 | 2.3 % | |
| 3.15, cathode voltage | EGUN | 0.09 | 2.7 % | |
| 4.11, cathode voltage, ratio 0.236 | probe | 0.16 | 6.2 % (both ratios) | 8 / 12 of 13 |
| 4.11, ratio 0.258 | probe | 0.37 | | 3 / 6 of 11 |
| 4.12, modulation-anode voltage | probe | 0.16 | 3.4 % | 3 / 7 of 7 |

![Pitch factor against cathode voltage](figures/gun_g3_mit170.png)

- **MUGS gives the rise, peak and fall of α with cathode voltage,** which adiabatic theory cannot. G1's p⊥ from the gap is 31 percent low for this gun.
- **Weak spots.** The peak comes about 3 kV early against EGUN. α rises too slowly with the modulation-anode voltage (1.43 to 1.91 against
  1.30 to 2.19). At the ratio 0.258 the peak is 2.99 against 2.07 measured; EGUN is high there too (about 2.2). Reflected electrons are not modelled. The thesis
  puts the highest α before reflection at 1.8 at 38 A and 2.3 at 21 A (p. 106), so the points above that are outside MUGS's model.
- **Fig. 4.13 (gun field, measured): how the field is changed decides the trend.** Moving the gun gives α rising from 1.59 to 1.94 between 0.184 and 0.194 T,
  while the measured α falls from 2.27 to 1.65. The experiment used a gun coil (thesis p. 106). With a coil centred on the emitter MUGS gives 1.89,
  1.75, 1.67, 1.63: the right direction. The real coil's place and size are not known, so this is no quantitative test.
- 38 A is assumed for Fig. 4.11, which gives no current.

## A table for the website: made, tested, not used (2026-12-31)

**Code:** `tools/gun_table.py`; 255 points in `research/figures/gun_g3_mit170_table_2026-12-31.csv` (60-100 kV, modulation-anode ratio 0.21-0.27, 20-50 A)

The idea was that of `gun.carry`: from one known point, scale the table's p⊥ and read α elsewhere. The test is whether that beats leaving α as it is.
Rms error in α from 72 to 97.5 kV, over every choice of the known point (α capped at 4):

| Scan | Points | α held constant | Table |
|---|---|---|---|
| Cathode voltage, probe, ratio 0.236 (Fig. 4.11) | 8 | **0.13** | 0.22 |
| Cathode voltage, probe, ratio 0.258 (Fig. 4.11) | 6 | **0.26** | 1.01 |
| Modulation-anode voltage, probe (Fig. 4.12) | 5 | 0.22 | **0.14** |
| Cathode voltage, EGUN (Fig. 3.15) | 6 | 0.30 | **0.13** |
| Modulation-anode voltage, EGUN (Fig. 3.14) | 5 | 0.45 | **0.23** |

- **Against EGUN the table is better, against the measured cathode-voltage scans it is worse than doing nothing.** So it is not offered on the website or in sweeps.
- **p⊥ is not far off:** measured over table is 0.96 to 1.06 between 70 and 97 kV. But dα/α = (1+α²) dp⊥/p⊥, so 4 percent in p⊥ is 13 percent in α at 1.5
  and 26 percent at 2.3. This gun works there; the 110 GHz scan stayed below α 1.25.
- The current of Fig. 4.11 is not stated (38 A assumed). Between 20 and 48 A the table's error is 0.17 to 0.26 and 0.70 to 1.16: it does not decide the result.
- p⊥ ∝ V^0.5 does as well as a constant α (0.09 and 0.26), but that power was read from the same figure, so it is no evidence.
- What would change this: a sharper drawing of the gun, reflected electrons in the model, or the modulation-anode voltage at the preset's
  own point (86.5 kV, 48.8 A), which the thesis does not give.

## Mistakes caught on the way

The beam's-charge iteration first stopped as soon as one pass changed p⊥²/B by less than 0.1 percent. The first pass happens to land on the zero-current
answer, so some runs stopped there with α 1.89. It now has to settle twice in a row.

## What this allows, and what not

- A gun's α and spread can be calculated where its outline is published. The W7-X gun's outline is not public. A second gun, the MIT 110 GHz diode, is in
  NOTES_MARCHEWKA_2006.md: there the published magnetic field, not the outline, is the limit. A third, MIT's inverted gun, is in NOTES_ADVANI_1999.md.
- **Over the three guns:** the trends come out well; the absolute α needs one known point. The cathode field had to be set 4 to 7 percent above the
  published one for the MIT 110 GHz gun and about 6 percent below for the inverted gun, so this is no constant error that could be corrected.
- With outlines read to 0.1 mm, α is good to about 0.1 to 0.15. That is worth 5 to 10 percent in this tube's power (NOTES_GUN_G1.md).
- Not included: thermal and roughness spread at the emitter, uneven emission, reflected electrons, the beam tunnel's space charge beyond 200 mm.
