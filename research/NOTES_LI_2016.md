# Li et al. 2016 — 0.33 THz second-harmonic frequency-tunable gyrotron (simulation)

**Citation key:** `li2016thz330`

Z.-D. Li, C.-H. Du, X.-B. Qi, L. Luo, P.-K. Liu, "A 0.33-THz second-harmonic
frequency-tunable gyrotron," *Chin. Phys. B* 25(2), 029401 (2016),
doi 10.1088/1674-1056/25/2/029401. Read in full 2026-12-26. IOP / Chinese
Physical Society, no open licence found: paraphrased, values as data.

## Design

TE−3,4 (counter-rotating), second harmonic, 12 kV, 150 mA, α 1.75, guiding
centre 0.93 mm, about 6.0–6.1 T; a design close to Torrezan's 330 GHz tube.
Cavity: 3° × 7.5 mm, straight 35.5 mm at R 2.109 mm (about 39 λ), 0.7° ×
21.5 mm, 2.1° × 23 mm.

Table 1, cold TE−3,4,q (q = 1–7): 330.01, 330.08, 330.20, 330.37, 330.59,
330.86, 331.18 GHz; Q_D 88034, 21992, 9751, 5455, 3463, 2398, 1784.

Time-domain self-consistent code (field written as A(z,t) e_mn exp(+iω0 t),
forward wave A+ e^(−ik_z z), radiation boundary conditions): 0.85 GHz
tuning by field (329.92–330.73 GHz, six axial modes, 0.12–15 percent),
0.6 GHz by voltage (8–12 kV, five modes). Highest efficiency in q = 1;
**higher axial modes at higher field**, the interaction moving from
forward-wave to backward-wave as B rises (Figs. 4–6, 11). A dip at the q = 1
→ 2 hand-over from axial-mode competition, self-modulation near 0.1 GHz.

## MUGS checks (2026-12-26)

- MUGS-1 matches Table 1 to 0.005 GHz and 0.3 percent in Q for q = 1–7
  (87864, 21951, 9738, 5456, 3473, 2405, 1779). Test:
  `tests/test_mugs1.py::test_li2016_thz330_cavity` (q = 1–4).
- MUGS-2 start currents (n = 2, counter-rotating, half copper conductivity,
  no spread): q = 1 22.2 mA at 6.0230 T. q = 2–4 put their lowest lobe at
  lower field (30.6 mA 6.0137 T, 42.7 mA 6.0072 T, 59.9 mA 6.0025 T), against
  the paper's higher-field order. With the cold profile conjugated: 25.7 mA
  6.0410 T, 38.8 mA 6.0520 T, 56.6 mA 6.0633 T, the paper's order (TODO,
  axial-mode lobes).

- Self-consistent linear start currents (2026-12-26, chain 0.9.0, `linear.py`):
  q = 2–4 at 21.6, 31.8, 42.7 mA, 6.039, 6.051, 6.062 T, the paper's order
  (test: `tests/test_linear.py`). The fixed-field balance misses the beam's
  reshaping of the field (research/NOTES_LINEAR_START.md).