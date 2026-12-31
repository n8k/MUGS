# Notes on Advani 1999: MIT 140 GHz TE21,13 coaxial tube

**Citation key:** `advani1999phd`

R. N. Advani, "Experimental investigation of a coaxial gyrotron oscillator", PhD
thesis, MIT, July 1999. All rights reserved: paraphrased, numbers only. Read
2026-12-28 from Nate's PDF: chapter 4 to the gun tables, chapter 5, Sec. 6.3; the gun (Sec. 4.3) 2026-12-31. Not read:
the ferroelectric cathodes (chapters 2-3 in full), the converter design.

**Verdict: good for the coaxial mode solver, not for power. Not a catalogue tube.** The beam was
badly uneven in azimuth; about 1 MW was reached against a 3 MW design, and the author puts much of
that down to the beam.

## Cavity

- **Coaxial mode frequencies (Fig. 4.8):** nine modes against the radius of a smooth insert.
  `coax.eigenvalue` agrees within 0.002 up to 7.2 mm (test `test_advani_coaxial_mode_frequencies`);
  the insert built is 6.02 mm. Near 7.7 mm the gap grows to 0.013, on steep curves read by eye.
- **Wall radius:** the drawing (Fig. 4.2) gives 0.965 in, whose cutoff is 133 GHz. The twelve calculated
  frequencies of Fig. 5.7a all give 23.26 mm (spread 0.012 mm), 0.916 in: probably a misprint for 0.915.
- **Q:** 1386 from the drawing's lengths with 23.258 mm, against 1467 in Table 4.1. The drawing and
  the field plot (Fig. 4.4) show different tapers.
- The design mode rotates against the electrons. A preset holds only co-rotating modes, so the runs
  below used the co-rotating beam radius of equal coupling.

## Empty cavity, 85 kV, 65 A, 5.46 T (Fig. 5.10)

MUGS-3, cold beam, depression 14-17 kV: TE21,13 at 2.11, 2.11 and 1.90 MW for alpha 1.31, 1.43 and
1.55; no state found at 1.71. Measured
0.62 to 0.96 MW; the author's single-mode code 1.44 MW.

- **Open:** the design curves (Fig. 4.7, 95 kV, alpha 1.5) are best near 5.725 T; MUGS is best at 5.618 T
  without depression.
- **Field offset:** this tube does not settle it. No shift is needed, and 36 mT is not excluded: a 10
  percent error in the 15 kV depression moves the field by about 15 mT.

## The inverted gun by electron trajectories (2026-12-31, PROJECT.md M9)

**Code:** `geometries/mig/mit-140-coax.toml`, `tools/gun_mit140_coax.py`, `data/reference/advani1999_gun_curves.csv`, `tests/test_gunoptics.py`

The cathode is outside, the anode inside it, 8 mm from the beam. Outline from Fig. 4.19 (p. 101): 0.07 mm a pixel in radius, 0.29 mm along the axis, the best
drawing of the three guns so far. Checks not used in the reading: the emitter's slope is 24.5 degrees (stated 25); the field on the inner anode opposite the emitter is
62.8 kV/cm at 95 kV (Table 4.2: 62).

**With the field curve drawn in the same figure α is 0.84, not 1.5** (0.154 T at the emitter). The beam's path agrees with the drawn one (0.5 mm rms), and the drawn
ripple is no larger than MUGS's. So the drawing probably shows another setting of the gun coils than the α curves: by Fig. 4.24 the coils alone move α from 0.9 to 1.8. Their
settings, sizes and places are not given.

**So the cathode field is set once,** by a coil centred on the emitter, for α 1.53 at 95 kV and 76 A, where Figs. 4.20 and 4.21 meet: 0.1427 T.

![Pitch factor along four scans](figures/gun_g3_mit140coax.png)

| Scan | Points | rms in α | Largest |
|---|---|---|---|
| Voltage, 80-100 kV (Fig. 4.20) | 6 | 0.06 | 0.15 at 100 kV (α 2.36); 0.02 for the rest |
| Current, 40-88 A (Fig. 4.21) | 7 | 0.015 | 0.03 |
| Inner anode moved by −0.8 to +1 mm (Fig. 4.22) | 10 | 0.024 | 0.04 |

- **This is the hard test of G3, and it passes.** p⊥ goes as V^2.2 and, near the working point, as B^−3.5; adiabatic theory gives 1 and −1.5.
- **A second choice, smaller:** Fig. 4.22 states no current. Its α at 0 mm, 1.42, is what Fig. 4.21 gives near 93 A, so 93 A is used.
- **The cathode field itself is off.** Against Fig. 5.11 MUGS needs a field 5 to 8 percent lower for the same α (0.143 against 0.152 T at α 1.5). The thesis states no voltage or current for that figure, so this
  is only indicative.
- **Spread:** 3.5 percent at the design point against 4.6. Along the voltage it is much too low at first (0.7 against 3.9 percent at 80 kV), 4.2 against 4.6 at 100 kV. Not explained.
- Converged: α 1.529 to 1.534 for 16 or 24 rays, 80 or 160 steps a gyration, 0.2 to 0.35 mm grid.
- Not compared: Fig. 4.23 (radial shift), Fig. 4.24 (coil currents), Fig. 5.12 (voltage scan with the probe; EGUN's α rises there below 60 kV, conditions not stated).
