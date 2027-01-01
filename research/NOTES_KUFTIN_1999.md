# Notes on Kuftin et al. 1999: measured and simulated velocity spread of IAP gyrotron beams

**Citation key:** `kuftin1999helical`

A. N. Kuftin, V. K. Lygin, V. N. Manuilov, A. S. Postnikova, V. E. Zapevalov (IAP RAS),
"Advanced numerical and experimental investigation for gyrotrons helical electron beams",
*Int. J. Infrared Millim. Waves* 20(3), 361–382 (1999), doi:10.1023/A:1021757213511.
- **Licence:** Plenum (now Springer), all rights reserved. Paraphrased, numbers only; no
  figures copied.
- **Read in full:** 22 pages, 2027-01-01; pp. 5–17 read as images (the spread definition
  on p. 5 is garbled in the text layer).
- Thumm 2019 cites this paper for "15–30 percent measured spread, 6–12 percent rms"
  (NOTES_THUMM_2019.md). This is the check of that conversion.

## What the paper does

- **Simulation (EPOS-V):** the MIG trajectory code gets an initial azimuthal velocity
  distribution at the cathode (close to Gaussian, width set so δv⊥ ≈ 20 percent at zero
  current), standing in for thermal velocities and cathode roughness. Static, axisymmetric,
  temperature-limited emission; reflected (trapped) electrons optional.
- **Measurement:** retarding-field analyser in scaled regimes (voltage scaling factor 10):
  the collector current against grid voltage (the cut-off curve) gives the distribution
  of v∥, and v⊥ follows from energy. An automated CAMAC system takes a whole current sweep
  in one pulse (up to 8 T, 100 kV, 70 A, 10–1000 µs). A second diaphragm in the rising
  field removes electrons reflected by the magnetic mirror ("primary" beam); without it
  the beam is "resulting".
- **Definitions (p. 5):** with U_g^{0.1,0.5,0.9} the grid voltages where the collector
  current is 0.1, 0.5 and 0.9 of its maximum,
  - t⊥ = (U0 − U_g^{0.5})/U0, the transverse share of the energy;
  - δv⊥ ≈ (U_g^{0.1} − U_g^{0.9}) / (2 (U0 − U_g^{0.5})).
- **Guns studied (83 GHz, compression 19):** four topologies by the angle between cathode
  and field: mixed trajectories (7°), regularly intersecting (12°), boundary (17°),
  quasi-laminar (27°). Then boundary and quasi-laminar guns at 110 GHz (compression 22.5)
  and 140 GHz (28).

## Numbers (read from Figs. 3–6, 11–14, about ±0.01)

| Gun | δv⊥ near 0 A | δv⊥ at 40 A (50 A at 140 GHz) | t⊥ range (experiment) |
|---|---|---|---|
| 83 GHz mixed, 7° | 0.20 | 0.34 | about 0.70 to 0.58 |
| 83 GHz regular, 12° | 0.20 | 0.23 | 0.84 to 0.70 |
| 83 GHz boundary, 17° | 0.20 | 0.25 | 0.80 to 0.71 |
| 83 GHz quasi-laminar, 27° | 0.21 | 0.24 | 0.82 to 0.68 |
| 110 GHz boundary | 0.16 | 0.27 | 0.70 to 0.59 |
| 110 GHz quasi-laminar | 0.20 | 0.25 | 0.69 to 0.57 |
| 140 GHz boundary | 0.19 | 0.30 | 0.72 to 0.62 |
| 140 GHz quasi-laminar | 0.21 | 0.37 | 0.59 to 0.46 |

(Experimental primary beam. t⊥ = α²/(1 + α²), so t⊥ 0.70 is α 1.53 and 0.60 is α 1.22.)

- With the zero-initial-velocity model (EPOSR), spread starts near 0.05 and grows 1.5–2
  times faster with current than with initial velocities included; EPOS-V follows the
  experiment up to I/I_Langmuir about 0.1 (about 20 A), worse above, and worse for
  laminar guns at higher compression (trapped electrons).
- Calculated f(v⊥) widens and moves to lower v⊥ as current grows; for the 7° and 12° guns
  (and boundary guns above about 50 A) it becomes double-peaked, which the authors link
  to beams that were unstable in operation. Boundary and laminar guns were the efficient
  ones. Including reflected electrons changes δv⊥ little but breaks the single peak of
  f(v⊥) already at I/I_L about 0.1.

## The spread convention (the point for MUGS)

With U_g = U0(1 − v⊥²) (v⊥ normalised to the total velocity), the definition is
δv⊥ = (v_a² − v_b²)/(2 v_m²), where v_a and v_b are the v⊥ at the 10 and 90 percent points of
the cumulative distribution and v_m the median. For a symmetric distribution
(v_a + v_b = 2 v_m) this is exactly (v_a − v_b)/v_m: **the 10–90 percent width over the
median.** For a Gaussian that is 2 × 1.2816 σ, so

- **δv⊥ (IAP measured) = 2.56 × rms**; 20 percent is 7.8 percent rms, 30 percent is 11.7.
- This is what gives Thumm's "15–30 percent ≙ 6–12 percent rms" (ratio 2.5). The paper
  itself does not state an rms value; the conversion follows from its definition.
- It nearly coincides with the half-range convention of Dumbrajs 1999 and Thumm 2019
  (2.55 × rms), but **not** with the 1/e full width used in IAP's theory (Zavolsky 2006,
  2.83 × rms): an IAP measured 20 percent and an IAP theoretical 20 percent differ by
  about 10 percent in rms.
- For a skewed or double-peaked f(v⊥) (high current) the 10–90 width is not 2.56 σ.

## For MUGS

- Adds the measured-spread convention to the spread-convention audit (TODO): rms =
  δv⊥ / 2.56 for IAP retarding-field measurements, rms = δv⊥ / 2.83 for IAP theory.
- Typical measured IAP beams: 16–21 percent (6–8 percent rms) at low current, 23–37
  percent (9–14 percent rms) at 40–50 A. MUGS's preset spreads can be compared with these.
- Double-peaked f(v⊥) at high current is outside MUGS-3's single Gaussian; not needed now.
