# Choi et al. 2005 — MIT 110 GHz results and a 120 GHz design for ITER start-up

**Citation key:** `choi2005iter120`

E. M. Choi, C. Marchewka, I. Mastovsky, M. A. Shapiro, J. R. Sirigiri,
R. J. Temkin, "Megawatt Power Level 120 GHz Gyrotrons for ITER Start-Up,"
*J. Phys.: Conf. Ser.* 25, 1–7 (2005), doi 10.1088/1742-6596/25/1/001 (Third
IAEA Technical Meeting on ECRH Physics and Technology in ITER). Read in full
2026-12-26. © IOP Publishing 2005; licence not confirmed, so paraphrased and
figures redrawn only; the digitised data below are measured values.

## 110 GHz: V-2003 against V-2005

- Table 1: V-2003 input/output taper 2.5°/1.2°, length 1.79 cm,
  110.09 GHz, total Q 934, peak ohmic 1.1 kW/cm², μ 15.5; V-2005 2.5°/0.7°,
  1.80 cm, 110.07 GHz, Q 837, 0.8 kW/cm², μ 16.1. V-2005 electroformed to
  0.4 mil.
- MAGY taper study (Figs. 1–2, triplet TE21,6/TE22,6/TE23,6, 96 kV, 40 A,
  α 1.43, L 1.8 cm): efficiency stays near 0.40–0.42 over a wide range of
  taper angles while peak ohmic loading falls with the output angle.
- Measured, axial output (Fig. 3): **1.43 MW, 37 percent (V-2003)** and
  **1.67 MW, 42 percent (V-2005)**. Both curves have the hard low-field edge
  at about 4.36 T and fall with field above it.
- Capacitive probe: alpha about 1.3 near the high-efficiency point (error
  10–15 percent), against the gun's design 1.43.
- MAGY had not predicted the efficiency rise; Choi suggests the
  counter-rotating TE19,7, present near the TE22,6 optimum in V-2003
  (Fig. 5) and absent in V-2005 (Fig. 4), lets V-2005 reach a higher-efficiency
  part of the TE22,6 region.

## Digitised (data/reference/, 2026-12-26, from the PDF's vector paths)

- `choi2005_fig3.csv`: power against field, both cavities. V-2003 peak
  1.405 MW at 4.3643 T (the text says 1.43 MW), first point 4.3604 T at
  zero; V-2005 peak 1.668 MW at 4.3647 T, 1.50 MW at 4.3628 T.
- `choi2005_fig5_v2003_modemap.csv`: V-2003 mode boundaries per mode
  (TE19,7, TE20,7, TE21,6, TE22,6, TE23,6) and the two stars (TE22,6 best at
  4.3615 T, 0.1852 T; TE23,6 best at 4.4765 T, 0.2001 T).
- `choi2005_fig4_v2005_modemap.csv`: V-2005 boundaries (unlabelled lines)
  and markers per mode (TE21,6, TE20,7, TE22,6, TE23,6, TE24,5); TE22,6 best
  at 4.3597 T, 0.1807 T.

These are the mode maps MUGS-4 P3 step 3 waited for (TODO).

## 120 GHz design for ITER start-up (Table 2, Fig. 6)

TE24,6, 1.15 MW, 70 kV, 40 A, power-supply voltage 50 kV, α 1.2, 4.65 T,
perpendicular velocity spread 5.5 percent, beam radius 1.01 cm, cavity radius
1.91 cm, length 1.9 cm, Q_D 1300, peak wall loading 1.1 kW/cm²; 40 percent
without depression (MAGY: 1.15 MW, 41 percent), depression up to 25 kV, total
57.5 percent at 20 kV. Alpha 1.2 was chosen from MAGY spent-beam analysis to
allow 25 kV of depression. Catalogue: `mit-120-te24-6` (design).

MUGS check: TE24,6 (χ′ 48.053) cuts off at 120.04 GHz in a 1.91 cm cavity,
consistent with the 120 GHz design (a q = 1 mode sits slightly above cutoff).
