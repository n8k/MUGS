# Gyrotron magnet field profiles

**Citation keys:** `jagielski2023dmag`, `pradhan2017magnets42`, `nam2021gyromagnet`; also `tax2013phd` (see NOTES_TAX_2013.md).

Why: MUGS-2 and MUGS-3 hold the static field uniform over the modelled
cavity (TODO: z-dependent B(z)). These sources give real field shapes near the
cavity and, where possible, coil geometry for MUGS's `magnet` module.

## Summary

| Source | Magnet | What is usable | Licence |
|---|---|---|---|
| Jagielski 2023 (D-Mag) | Oxford Instruments 140 GHz gyrotron cryomagnet (manual dated 1995) | measured B on axis, 0–20 cm (Fig. 4a), digitised below; single-solenoid fit | CC BY 4.0 |
| Nam, Lee & Jang 2021 | Korean 170 GHz, 7.2 T, conduction-cooled NbTi (design) | full coil table; reconstructed in MUGS (test) | poster, all rights reserved: paraphrased |
| Pradhan et al. 2017 | IPR 42 GHz, 1.64 T: warm gun coil, NbTi cavity solenoid + two notch coils, three collector coils | coil radii, heights, turns; measured vs FEM profiles (Figs. 5, 7–9), only as plots | CC BY 4.0 |
| Tax 2013 | Cryomagnetics, MIT 110 GHz | digitised B(z) (NOTES_TAX_2013.md) | all rights reserved |

Flat-top widths (field within 1 percent of the peak): Tax about ±2.4 cm,
D-Mag about ±2 cm, Korean design about ±1.9 cm (reconstruction),
IPR 42 GHz ±2 cm (stated). A gyrotron cavity's straight section is 1–2 cm, so
the field drops a few percent by the end of a typical uptaper.

## Jagielski et al. 2023 — D-Mag (CC BY 4.0)

- The magnet was part of a 140 GHz gyrotron, made by Oxford Instruments;
  the operating manual cited is "140 GHz Gyrotron Magnet", project 39640.1,
  1995. Now a diagnostics test stand at IPP Greifswald (since 2016).
- **Not a W7-X magnet, probably.** The W7-X gyrotron magnets came later
  (eight from Cryomagnetics, one from Oxford Instruments/Accel, per KIT
  reports); a 1995 manual points to an earlier 140 GHz system. Unconfirmed.
- Stated: 20 cm high solenoid, 10500 turns NbTi, 5.9 T at 92 A (0.06367 T/A),
  48 H, 203 kJ, non-persistent. Field is quoted as homogeneous over ±3 cm
  (text) or ±5 cm, 5.9 to 5.5 T (Fig. 4 caption).
- The measured field versus current deviates from linear by up to 25 percent
  between 30 and 60 A (vessel steel magnetisation, per the authors).
- The profile was measured in the "vertical direction" from the centre; on
  axis is assumed. Only one side was measured; symmetry is assumed below.

Digitised from Fig. 4a (embedded raster, 149 ppi; gridlines give the scale;
dot centroids, about ±0.015 T):

| y [cm] | B [T] | B / B(0) |
|---|---|---|
| 0.23 | 5.891 | 1.0000 |
| 0.51 | 5.891 | 1.0000 |
| 0.81 | 5.891 | 1.0000 |
| 1.02 | 5.891 | 1.0000 |
| 1.32 | 5.864 | 0.9954 |
| 1.62 | 5.864 | 0.9954 |
| 1.91 | 5.836 | 0.9907 |
| 2.21 | 5.809 | 0.9861 |
| 2.43 | 5.809 | 0.9861 |
| 2.64 | 5.782 | 0.9815 |
| 2.80 | 5.755 | 0.9769 |
| 3.02 | 5.755 | 0.9769 |
| 3.99 | 5.618 | 0.9537 |
| 5.01 | 5.482 | 0.9306 |
| 6.04 | 5.264 | 0.8935 |
| 7.01 | 5.045 | 0.8565 |
| 8.03 | 4.800 | 0.8148 |
| 9.00 | 4.527 | 0.7685 |
| 10.03 | 4.227 | 0.7176 |
| 11.00 | 3.927 | 0.6667 |
| 12.02 | 3.600 | 0.6111 |
| 12.99 | 3.273 | 0.5556 |
| 14.02 | 2.973 | 0.5046 |
| 14.99 | 2.673 | 0.4537 |
| 16.01 | 2.400 | 0.4074 |
| 16.98 | 2.155 | 0.3657 |
| 18.01 | 1.936 | 0.3287 |
| 19.03 | 1.718 | 0.2917 |
| 20.00 | 1.527 | 0.2593 |

**Single-solenoid fit** (MUGS `magnet.Coil`, all parameters free): inner
radius 98 mm, winding thickness 51 mm, length 225 mm, 1570 kA-turns; rms
error 0.008 T. With the stated 20 cm and 10500 x 92 A = 966 kA-turns the fit
fails (rms 1.1 T): a 20 cm solenoid with 966 kA-turns cannot give 5.9 T at a
radius that also gives this fall-off. One of the stated numbers (most likely
the turn count) is wrong or refers to something else. The fitted bore
(about 196 mm) is plausible for a gyrotron magnet.

## Nam, Lee & Jang 2021 — Korean 170 GHz magnet (paraphrased)

- Design by genetic-algorithm optimisation, NbTi, 150 A, cooled by one
  GM cryocooler (1.5 W at 4 K). Constraints: centre field above 7.2 T, bore at
  least 200 mm, uniformity under 0.1 percent on a 10 mm diameter sphere, axial
  tolerance under 0.1 percent within 15 mm and under 3 percent beyond, height
  under 270 mm.
- Coils: one solenoid, inner radius 100 mm, outer 147.7 mm, 53 radial x 174
  axial turns; two "Helmholtz" coils, 100.7–133.3 mm, 37 x 50 turns, 5.3 mm
  from the solenoid; height 257.2 mm; 23.8 H.
- Axial positions are not printed, but a 0.9 mm turn pitch reproduces every
  dimension (174 x 0.9 + 2 x (5.3 + 50 x 0.9) = 257.2 mm; radial pitches
  0.90 and 0.88 mm), so the end coils sit at both ends of the solenoid.

**MUGS reconstruction** (`test_magnet_reconstructs_korean_170ghz_design`):
centre field 7.18 T against 7.2 T; worst deviation on the 10 mm sphere
0.073 percent against 0.07 percent. On axis the field is 0.29 percent down at
10 mm, 0.66 at 15 mm, 1.2 at 20 mm, 7.2 at 50 mm. The poster's "under
0.08 percent for z below 15 mm" does not match (0.66 percent at 15 mm); the
meaning of z there (radius, diameter, or a different reference) is unclear.

## Pradhan et al. 2017 — IPR 42 GHz magnet system (CC BY 4.0)

- 42 GHz, 200 kW, TE0,3, 65 kV / 10 A MIG. Cavity field 1.64 ± 0.04 T,
  flat to ±1 percent over ±20 mm; ±5 percent elsewhere.
- Gun coil: copper, inner radius 135 mm, height 120 mm, about 1120 turns,
  0.03 T at 6.67 A. Cavity magnet: NbTi, inner radius 105 mm, height 130 mm,
  solenoid about 6000 turns in 24 layers plus two notch coils of about 630
  turns (15 layers) each, strand 0.75 mm. Collector: three copper coils
  (2100 and 1000 turns).
- Measured: flat region from z = 331 to 371 mm, magnet centre at 353 mm
  (design 351 mm); measured against FEM within 1 percent near the cavity,
  5 percent elsewhere (0.3–0.7 percent in the interaction region).
- Coil axial positions are not given, so the system cannot be rebuilt
  exactly; the profiles exist only as plots.

## Effect on MUGS (prototype, scratch code)

The z-dependent detuning prototype (NOTES_TAX_2013.md) on the W7-X preset
(15 mm uptaper), field peak at the centre of the straight section:

| Field shape | MUGS-3 best power | Field at best |
|---|---|---|
| uniform (current MUGS) | 1.059 MW | 5.537 T |
| Tax (Cryomagnetics) | 1.050 MW | 5.542 T |
| D-Mag (Oxford 140 GHz) | 1.048 MW | 5.530 T |

So the W7-X result moves by only 1 percent: its modelled uptaper is short.
The uniform-field assumption matters for long uptapers (Tax case), not for
the current W7-X benchmark.
