# Torrezan 2010 — tunable second-harmonic 330 and 460 GHz gyrotrons (MIT PhD)

**Citation key:** `torrezan2010tunable`

A. C. Torrezan de Sousa, "Frequency-Tunable Second-Harmonic
Submillimeter-Wave Gyrotron Oscillators," PhD thesis, MIT EECS, September
2010 (supervisor R. J. Temkin). Read 2026-12-25: chapters 3–5 in full,
chapters 1–2 skimmed. © MIT, all rights reserved: paraphrased; table values
and dimensions used as data; figures not reproduced.

## Why it matters for MUGS

Two low-power CW DNP tubes at the **second harmonic**, each with a fully
dimensioned cavity profile and **measured start currents against B** for
several axial modes. That makes them the second R18 check (after Danly and
Temkin) and the first harmonic-2 cold-cavity and start-current test cases.
Both are now catalogue entries (`mit-330`, new `mit-460`); neither is a
chain preset, because MUGS presets are fundamental and co-rotating only.

## 330 GHz tube (chapters 3–4)

- TE−4,3 (counter-rotating), n = 2, beam radius 1.08 mm, design 10.1 kV,
  190 mA (CW supply limit 200 mA), α 1.8. Mode chosen for coupling and
  isolation from fundamental modes (TE5,1 at 166.6 GHz competes above
  about 6.03 T).
- **Profile (Fig. 3-3):** 1.0° downtaper; straight 35 mm at r = 1.834 mm;
  uptaper 0.5° × 15 mm, 1.2° × 15 mm, 2.1° × 15.66 mm to r = 2.85 mm. Long
  cavity (about 38 λ) to lower the start current and let high axial modes
  tune the frequency.
- Table 3.2: cold q = 1–7 at 329.96–331.13 GHz, Q_D = 81530/q². Ohmic Q
  10149 at half copper conductivity; η_RF about 11 percent (q = 1).
- Cold test (Vlasov antenna, TE0,1 and TE1,2): radius within tolerance;
  TE4,3 cold frequency 329.99 GHz.
- Bruker magnet 8 T (6 T operating), gun coil ±0.31 T; diode MIG, emitter
  radius 5.38 mm; EGUN α about 2.0, spread under 4 percent at 10.1 kV.
  Fused-silica window 2.090 mm.
- **Results:** start current 33 mA (Cryomagnetics magnet) and 21 mA
  (Bruker); measured frequencies 329.88–331.13 GHz across the start-current
  window, i.e. q = 1–6, matching linear theory (fit radius 1.833 mm).
  18–19 W at 190 mA (0.93 percent); 1.2 GHz tuning by B, voltage and
  cooling-water temperature (4.8 MHz/K). Hard-excitation region below the
  start-current window reached by lowering B. Extraction 7.4 percent
  (calorimetry). 110 h CW: 0.4 percent power, 3 ppm frequency. Gaussian
  content 91–92 percent.

## 460 GHz tube (chapter 5)

- TE11,2 (co-rotating), n = 2, beam radius 1.1 mm, 13 kV, 100 mA, 8.42 T.
- **Profile (Fig. 5-3):** 1.8° downtaper; straight 30 mm at r = 1.825 mm;
  uptaper 0.2° × 12.29 mm, 0.6° × 24.59 mm, 1.3° × 12.75 mm to 2.4 mm.
  Q_D = 90500/q², ohmic Q 8100 (half copper).
- 16 W (1.2 percent), start current 27 mA as linear theory (12.8 kV,
  α 1.85), 1 GHz tuning, ohmic loss 53 W at 5.2 W out (9 percent
  extraction, theory 8). Also excited TE−4,3 near 332 GHz.

## MUGS checks (2026-12-25)

Profiles built from the figure dimensions (downtaper start radius 1.70 mm
assumed, not labelled):

| | Thesis | MUGS-1 |
|---|---|---|
| 330, q = 1 | 329.96 GHz, Q_D 81530 | 329.958 GHz, 81591 |
| 330, q = 2–4 | 330.03/20379, 330.15/9053, 330.32/5081 | 330.031/20373, 330.152/9035, 330.323/5067 |
| 330 ohmic Q | 10149 | 10152 |
| 460, q = 1 | Q_D 90500 | 89923 |
| 460 ohmic Q | 8100 | 8073 |

Cold cavity: agreement to 0.01 GHz and under 1 percent in Q.

MUGS-2 start currents (n = 2, no spread, half copper conductivity; the
thesis does not say which conductivity its start currents used):

| | Thesis (design / measured) | MUGS-2 |
|---|---|---|
| 330 TE−4,3,1 | 31 mA / 33 and 21 mA | 25.1 mA at 6.001 T |
| 460 TE11,2,1 | 27 mA / 27 mA | 24.7 mA at 8.414 T |

**The lobe order of higher axial modes** (cause found 2026-12-26: the
fixed-field balance, not a sign; research/NOTES_LINEAR_START.md, not rerun on
this cavity). In the thesis (Fig. 3-5,
linear theory and MAGY) and in the experiment (Fig. 4-6: frequency rises
with B across the start-current window), modes q ≥ 2 start at successively
*higher* field, through backward-wave interaction; read off Fig. 3-5,
q = 2–4 have minima of about 28, 35 and 65 mA. MUGS-2 gives each q ≥ 2 two
lobes and puts the lower one at *lower* field (forward wave): q = 2 33.7 mA
at 5.993 T and 40.2 mA at 6.017 T; q = 3 45 mA (5.988 T) and 82 mA (6.026 T).
Taking the complex conjugate of the cold-cavity profile before coupling
swaps this: q = 2 28.3 mA at 6.018 T, q = 3 41 mA at 6.028 T, q = 4 59 mA at
6.038 T, close to the thesis. So either the phase convention between
cavity.py (e^{−iωt}) and interaction.py's complex profile is inconsistent,
or the pendulum equations miss physics that favours the backward lobe. Not
resolved here; q = 1 (nearly real profile) is hardly affected (25.1 vs
26.6 mA). The fundamental-harmonic presets run near q = 1, so their
results should not change much either way; to be checked.
