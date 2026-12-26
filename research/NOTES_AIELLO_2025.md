# Aiello et al. 2025 — W7-X gyrotron diamond window, oil against water cooling at 1.5 MW

**Citation key:** `aiello2025w7xwindow`

G. Aiello, G. Gantenbein, B. Gorr, J. Jelonnek, H. P. Laqua, A. Meier,
T. Scherer, S. Schreck, D. Strauss, M. Thumm, "The W7-X ECRH gyrotron diamond
output window: Oil and water cooled window performance at 1.5 MW operation,"
*Fusion Eng. Des.* 211, 114814 (2025), doi 10.1016/j.fusengdes.2025.114814.
Open access, CC BY-NC-ND 4.0: paraphrased, no adapted figures. Read in full
2026-12-26.

## Content

- TH1507U window: CVD diamond disc 1.8 mm thick, 106 mm diameter, brazed to
  two copper cuffs (1 mm wall), edge-cooled by silicone oil (DC200, 5 cSt)
  to protect the braze from corrosion.
- CFD conjugate heat transfer (ANSYS CFX) with temperature-dependent
  diamond and copper; Gaussian beam of 20 mm radius; coolant 0.2 kg/s at
  25 °C inlet. Coolant data (Table 1): water 997 kg/m³, 8.9e-4 Pa s,
  4182 J/(kg K), 0.607 W/(m K); DC200 915, 4.6e-3, 1639, 0.142.
- Absorbed power from P_abs = P_beam π f t tan δ (1 + ε_r)/c with 1.5 MW,
  140 GHz, ε_r 5.67, t 1.8 mm (Table 2): tan δ 5.68e-5 (conservative) →
  1500 W; 4.55e-5 (disc 89DB1) → 1200 W; 3.49e-5 (D90 average of 25 W7-X
  discs) → 921 W; 2.10e-5 (D50 average) → 555 W.
- Peak disc temperature (Table 4): water 173, 137, 108, 73 °C; oil 278, 213,
  159, 101 °C for the four powers. Design limit 250 °C. Constant properties
  underestimate by more than 50 °C (diamond conductivity falls about
  42 percent from room temperature to 200 °C; copper about 3 percent).
- At 1.5 kW: pressure drop 0.15 bar (water) against 0.20 bar (oil); cuff
  maximum 57 against 128 °C; edge-to-edge asymmetry 12 against 22 °C; power
  removed through diamond and copper 58/42 against 48/52 percent.
- Stresses: diamond 38–49 MPa (water, 1.2 kW), 51–66 MPa (oil), 43–56 MPa
  (water, 1.5 kW), all below the 150 MPa allowable (bending strength 280 MPa
  on the growth side, 690 MPa on the nucleation side of 1.89 mm samples).
- Conclusion: both coolants work up to about 1.2 kW absorbed; only water
  keeps margin at 1.5 kW. The paper recommends water; it does not say the
  tube was changed.

## MUGS check (2026-12-26)

`window.slab(140e9, 1.8e-3, tan_delta=5.68e-5)` absorbs 0.1000 percent, the
paper's 1500 W at 1.5 MW; at MUGS's default tan δ 2e-5, 0.0352 percent
(528 W), consistent with the paper's 555 W at 2.10e-5.

## What MUGS takes from it

- The window model's absorption agrees with the paper's formula; the
  measured tan δ range (2.1e-5 to 4.55e-5) brackets MUGS's default.
- A benchmark set for a thermal window model (W2), if MUGS builds one:
  geometry, beam size, coolant data, absorbed powers and peak temperatures.
