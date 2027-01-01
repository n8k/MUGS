# Notes on Oda et al. 2019: development of the first ITER gyrotron in QST

**Citation key:** `oda2019firstiter`

Y. Oda, R. Ikeda, K. Kajiwara, T. Kobayashi, K. Hayashi, K. Takahashi, S. Moriyama, K. Sakamoto (QST, NAT,
Setsunan), T. Eguchi, Y. Kawakami, Y. Mitsunaka (Canon Electron Tube Devices), C. Darbos, M. A. Henderson (ITER),
"Development of the first ITER gyrotron in QST", *Nucl. Fusion* 59, 086014 (2019), doi:10.1088/1741-4326/ab22c2.
- **Licence:** accepted manuscript © IAEA; CC BY-NC-ND 3.0 after the embargo. Paraphrased here.
- **Read in full 2027-01-01** through Guy (accepted manuscript, 8 PDF pages; figures described from the text).
- Tube: `qst-170-te31-11` (the ITER production tubes share the TE31,11 prototype design).

## What it reports

- **Background:** the TE31,8 prototype gave 1.0 MW at 55 percent for 800 s and 0.8 MW at 57 percent for 3600 s,
  5 kHz modulation by anode switching, 95 percent HE11 purity; its cavity was near its heat limit, hence TE31,11
  (1.5 kW/cm² at 1 MW, capable of 1.4 MW), which needs an anode-voltage start-up against counter-rotating modes;
  the prototype reached 1.24 MW.
- **ITER design:** 170 GHz, above 0.96 MW at the transmission-line input, up to 3600 s, 95 percent reliability;
  helium-free 7 T magnet with main and gun coils; launcher and four mirrors, 95 percent Gaussian with 2 percent
  loss; 1.86 mm edge-cooled diamond window. Two tubes finished in 2017 (Canon); short-pulse beam profiles and power
  against current match between them.
- **Test stand:** ITER-like main, anode and body supplies (anode supply with shortcut and feed switches, also used
  for modulation), 7 m of 63.5 mm corrugated line, two loads. Acceptance pulses limited to 300 s, which stabilises
  the temperatures like CW; conditioning took four weeks and 4.2 GJ.
- **Table 1, 300 s:** cathode −46 kV, anode −3 kV, CPD 29 kV, 46 A (52 A peak at 2.5 s, settling after 50 s),
  6.65 T, 169.85 GHz, 1.05 MW at the window, 51 percent electric efficiency, 31 percent CRM efficiency. Anode and
  body voltages start low and ramp into the hard-excitation region, which also keeps the peak current under the
  55 A supply limit; field also adjusted during the pulse. Frequency falls at the start (thermal expansion and the
  parameter ramps) and settles in a few seconds.
- **Table 2, power balance:** 1000 kW in the load, 20 kW line loss, 30 kW in the matching optics, so 1050 kW at the
  window; in-tube diffraction 20 kW, ohmic outside the cavity 22 kW, cavity 33 kW; input 46 kV × 46 A.
- **Modulation (Table 3):** 1, 3, 5 kHz for 200 s with flat-top powers 0.89, 0.87 and 0.90 MW.
- **Reliability (Table 4):** 20 shots of 300 s (five at 25 percent duty, 15 min intervals), 1.03–1.06 MW at 45–46 A;
  one mode jump at 91 s from a high-voltage disturbance, recovered with a 100 s pulse after a 200 s reset.

## MUGS checks

- **Efficiencies:** 1.05 MW / (46 kV × 46 A) = 49.6 percent, not the stated 51 percent; with the accelerating
  voltage 46 + 29 = 75 kV, window power / beam power = 30.4 percent, and generated power (1050 + 20 + 22 + 33 =
  1125 kW) / beam power = 32.6 percent, bracketing the stated 31 percent. The stated 51 percent would need about
  44.8 A or a different power; not resolved.
- **Cavity loss:** 33 kW of 1125 kW generated is 2.9 percent. Added to the `qst-170-te31-11` `status` note with
  the other numbers. No MUGS run: the QST cavity profile is not published.

## Status

Read in full: `mugs_status` fulltext (was abstract).
