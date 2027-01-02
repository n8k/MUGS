# Notes on Koppenburg et al. 2001: fast step tuning of the FZK TE22,6 tube with a hybrid magnet

**Citation key:** `koppenburg2001fast`

K. Koppenburg, G. Dammertz, M. Kuntze, B. Piosczyk, M. Thumm (FZK IHM, Univ. Karlsruhe IHE), "Fast
frequency-step-tunable high-power gyrotron with hybrid-magnet-system", *IEEE Trans. Electron Devices* 48(1),
101–107 (2001), doi 10.1109/16.892175.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-02 through Guy** (7 pages; Tables I–III read from page images).
- Tube: `fzk-140-te22-6`.

## What it reports

- The TE22,6 1 MW tube (114–166 GHz by slow sc-field changes, ref. 2 Dammertz et al. 1999) fitted with two
  water-cooled copper solenoids in the warm bore: a main nc coil at the cavity and a small nc gun coil to keep
  the beam radius at the coupling maximum. The sc magnets limit slow tuning to a small rate near 5 T.
- **Table I:** five co-rotating modes TE20,6–TE24,6 (132.6–147.5 GHz), calculated beam radius (best coupling)
  7.64 / 7.79 / 7.94 / 8.07 / 8.21 mm and measured optimum 7.75 / 7.88 / 7.94 / 8.09 / 8.23 mm (Fig. 3).
- **Table II (nc magnets):** ΔB −0.326 / −0.155 / 0 / 0.179 / 0.326 T, current density up to 720 A/cm² (not CW
  for the outer modes), axial force under 23 N, nc power up to 6.35 kW.
- **Magnetic coupling** to the sc coils makes the cavity field settle in about 20 s without regulation, about
  5 s with proportional and about 1 s with proportional plus delayed-derivative regulation of the nc current
  (which needs 20–30 percent current overshoot). 1 Hz cycling of ±60 A for 100 cycles: about 15 W ac loss, no quench.
- **Table III (measured optimum, data/reference/koppenburg2001_table3.csv):** TE20,6 75 kV, 34.7 A, 0.48 MW,
  18.4 percent, 132.804 GHz; TE21,6 84 kV, 39.6 A, 0.98 MW; TE22,6 86 kV, 44 A, 1.1 MW, 140.081 GHz; TE23,6
  87 kV, 42 A, 1.35 MW, 36.9 percent; TE24,6 86 kV, 42 A, 1.2 MW. 20 MHz parasitic oscillations (beam
  instability, matched to a supply resonance) forced a lower α, which cost the two lowest modes most.
- **Fast tuning (Fig. 10):** 1 ms pulses every 1 s, steps of nearly 15 GHz (TE20,6 to TE24,6) within 1 s; 77
  percent of the stationary average power over an 11-pulse series, over 95 percent for smaller steps (nc supply
  current limit). Voltage tuning of about 100 MHz in one mode at 40 A (Fig. 11).
- The converter output of TE22,6 matches TE19,5 (117.8 GHz) and TE25,7 (162.3 GHz) (ref. 13).

## MUGS checks

- **Efficiency and Δf columns of Table III:** P/(UI) and f − f(TE22,6) reproduce every printed value.
- **Radius:** the "calculated" beam radii of Table I are j'(m−1),1 R/χ(m,6) for R = 15.57 mm (15.563–15.579 mm
  from the five rows), the value braz1998fzka6164 Table 4.1 prints as the "Resonatordurchmesser". The measured
  frequencies are then 0.19 percent above the TE22,6 cutoff of 15.57 mm (139.81 GHz), the usual offset of a
  low-Q cavity (Borie 2002, Piosczyk 2005: 0.05–0.24 percent). So 15.57 mm is the radius, and the
  catalogue note that reads the frequencies as a "cutoff radius of 15.52–15.54 mm" is revised.
- **Field steps:** ΔB/B (5.49 T for TE22,6) is about 1.12 times Δf/f for both outer modes. Not explained in the
  paper; partly the voltage changes (75–87 kV) between modes.
