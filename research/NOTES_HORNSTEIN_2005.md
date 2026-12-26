# Hornstein 2005 — CW second-harmonic gyrotron at 460 GHz (MIT PhD)

**Citation key:** `hornstein2005phd`

M. K. Hornstein, "A Continuous-Wave Second Harmonic Gyrotron Oscillator at
460 GHz," PhD thesis, MIT EECS, June 2005 (supervisor R. J. Temkin).
Read 2026-12-26: chapters 4–6 (design, short-pulse and CW results, 250 GHz
tube) with the figure and table pages; vacuum, transmission-line and
pattern-measurement chapters skimmed. © MIT, all rights reserved:
paraphrased, values as data. Journal version: Hornstein et al., IEEE TED
52(5), 798–807 (2005).

## The tube (the first MIT 460 GHz tube, before Torrezan's TE11,2 rebuild)

Design (Table 4.2): TE0,6,1, second harmonic, 460 GHz, 12 kV, 100 mA, α 2,
4 percent spread, beam radius 1 mm, cathode radius 5.4 mm, compression 28,
8.4 T; Q_D 31100, ohmic Q 19400, total 12000.

Cavity (Fig. 4-16, Table 4.4): 4.7° × 4 mm from R 1.7 mm; straight 20.5 mm
at R 2.035 mm design, 2.045 mm fabricated, **2.041 mm fitted** to the
short-pulse data; output tapers 0.25° × 12.3 mm, 0.56° × 24.6 mm, then 1.3°
(length not shown). Catalogue: `mit-460-te0-6`.

## Results

- CW: **8 W at 458.6 GHz in TE0,6,1**, 12.4 kV, 135 mA; over an hour stable
  under computer control.
- Short pulses: fundamental modes up to 70 W (TE0,3,1 at 237.91 GHz, TE2,3,1
  at 233.15 GHz); more than 2 GHz of field tuning through higher axial
  modes; TE2,3 excited with under 7 W beam power at under 3.5 kV.
- Table 5.2, minimum start currents, experiment against linear theory
  (EGUN beam): TE2,2,1 4 mA, 5.747 T, 156.90 GHz (theory 4 mA, 5.746 T);
  TE4,2,1 2 mA, 7.933 T, 217.10 GHz (4 mA, 7.926 T); TE2,6,1 58 mA, 8.346 T,
  456.15 GHz (58 mA, 8.345 T); TE0,6,1 67 mA, 8.388 T, 458.56 GHz.
- Table 5.12, cold test against cold-cavity code: TE0,2,1 164.121 GHz Q 2600
  (measured 163.938, Q 1425), TE0,2,2 164.459/630, TE2,2,1 156.891/2320,
  TE2,2,2 157.245/590 (measured 157.218, Q 786). Table 5.7: TE2,3,q cold
  233.148, 233.411, 233.844, 234.411, 235.250 GHz.
- Fig. 5-17: TE5,2,q start currents, linear theory minima about 8.92, 8.99,
  9.03 T for q = 1–3 (higher q at higher field); MAGY profiles grow towards
  the gun above the q = 1 frequency (backward-wave coupling).
- Chapter 6, MIT 250 GHz tube: second-harmonic start currents as low as
  12 mA, explained by an unintended iris raising Q_D about sevenfold (cavity
  not dimensioned).

## MUGS checks (2026-12-26)

At R 2.041 mm (last taper 10 mm assumed): TE0,2 164.121/2608 and
164.466/615; TE2,2 156.892/2397 and 157.245/574; TE4,2,1 217.092;
TE2,3,q 233.149, 233.412, 233.845; TE2,6,1 456.212 and TE0,6,1 458.619 cold
(measured 456.15, 458.56: beam pulling). TE0,6,1 Q_D 31709 (design 31100;
the design radius 2.035 mm gives 459.971 GHz). Ohmic Q at ideal copper
20947 (thesis 19400; its conductivity not stated). `find_modes` also returns
a few low-Q roots (Q 110–270) between real axial modes; the test keeps
Q > 500. Test: `tests/test_mugs1.py::test_hornstein_460ghz_cavity`.
