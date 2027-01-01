# Notes on Ikeda et al. 2018: the QST 170 GHz, 1 MW TE31,11 gyrotron for ITER

**Citation key:** `ikeda2018fed`

R. Ikeda, Y. Oda, T. Kobayashi, M. Terakado, K. Kajiwara, K. Takahashi, S. Moriyama, K. Sakamoto (QST),
"Development of 170 GHz, 1 MW gyrotron with high-order TE31,11 mode oscillation for ITER EC system",
*Fusion Eng. Des.* 128, 23–27 (2018), doi:10.1016/j.fusengdes.2017.12.042.
- **Licence:** Elsevier, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (5 pages; figures described from the text).
- Tube: `qst-170-te31-11`.

## What it reports

- **Cavity:** the TE31,8 tube's 17.90 mm radius raised to **20.87 mm** for TE31,11; wall loading at 1 MW from
  2 to 1.45 kW/cm², allowing up to 1.4 MW. Triode MIG.
- **Competition:** the neighbours of TE31,11 are further apart in χ than those of TE31,8, so TE28,12 and TE29,12
  oscillate strongly on their own. Counter-rotating modes are scattered by the converter (designed for
  co-TE31,11) and cause arcs. Counter-TE29,12 appears during the voltage rise: cured by a low anode–cathode
  voltage during the rise (active anode control). Counter-TE28,12 appears near peak TE31,11 power.
- **Coupling peaks** (co / counter): TE31,11 9.13 / 9.70 mm, TE28,12 8.31 / 8.89 mm, TE30,11 8.99 / 9.58 mm.
  At 9.13 mm the tube jumps from 170.0 GHz (co-TE31,11) to 169.2 GHz (counter-TE28,12) with an arc; at
  9.25 mm it goes to 167.3 GHz (co-TE30,11) without an arc; at 9.35 mm counter-TE30,11 becomes a risk.
  9.25 mm chosen.
- **Hard excitation (Fig. 3):** TE31,11 starts at about 6.65 T; lowering the field raises the power until
  TE30,11 takes over at 6.617 T (0.61 MW, 29.4 percent output efficiency); TE31,11 returns at 6.631 T (0.59 MW,
  28.3 percent). Fig. 4: 71.5 kV, V_ak 42.5 → 43.5 kV, 27.1 kV CPD, field 6.627 → 6.612 T: 585 → 600 kW, output
  efficiency 29.5 → 31 percent, total 48 → 50 percent.
- **Long pulse (Fig. 5):** 80.4 kV, V_ak 45.0 kV, CPD 33.8 kV; current falls 60 → 45 A (cathode cooling); field
  6.69 → 6.679 T at 35 s; 1.0 → 1.06 MW, total 43 → 47 percent, 169.9 GHz; mean **1.03 MW, 46 percent, 230 s**,
  stopped by vacuum (stray RF heating the ion pumps; 37 kW of stray through relief windows and DC break against
  24 kW for the TE31,8 tube).
- **Above 1 MW, 2 s pulses (Fig. 6):** 72 kV, 29 kV CPD, V_ak 41 kV, 54 A: TE31,11 from 6.585 to 6.695 T,
  **1.13 MW, 29 percent output, 49 percent total**; **1.24 MW** at 80 kV, 55.5 A (28 and 45 percent).
  Output efficiency = P/(V I); total = P/((V − V_CPD) I).

## MUGS checks (2027-01-01)

- Cutoffs at 20.87 mm: TE31,11 169.925 GHz, TE28,12 169.071, TE30,11 167.052; the measured 170.0, 169.2 and
  167.3 GHz sit 0.08, 0.13 and 0.25 GHz above them.
- Coupling peaks from J_{m∓1}²(χ r/R) (first maximum outside the caustic): 9.14 / 9.71, 8.31 / 8.89,
  9.00 / 9.59 mm against the paper's 9.13 / 9.70, 8.31 / 8.89, 8.99 / 9.58: all within 0.01 mm.

## For MUGS

- A measured case of a counter-rotating competitor winning at the nominal beam radius and losing 0.12 mm
  further out: a good mode-competition test once MUGS has multimode start-up. Catalogue note added.
