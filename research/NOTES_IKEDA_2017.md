# Notes on Ikeda et al. 2017: a multi-frequency MW triode gyrotron with a uniform beam direction

**Citation key:** `ikeda2017jimtw`

R. Ikeda, Y. Oda, T. Kobayashi, K. Kajiwara, M. Terakado, K. Takahashi, S. Moriyama, K. Sakamoto (QST),
"Multi-Frequency, MW-Power Triode Gyrotron Having a Uniform Directional Beam", *J. Infrared Millim. Terahertz
Waves* 38, 531–537 (2017; online December 2016), doi:10.1007/s10762-016-0348-8.
- **Licence:** Springer, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (7 pages), in place of `thumm2018operational`, which Guy does not hold.
- Tube: `qst-170-te31-11`.

## What it reports

- **Mode group:** TE19,7 – TE25,9 – TE31,11 – TE37,13 have almost the same m/χ, so the launcher's transverse
  radiation angle, N_r arccos(m/χ), is nearly the same for all four (65.30, 65.32, 65.35, 65.37 degrees) and the
  beam leaves the window in the same direction at each frequency. TE31,11 also eases the cavity heat load. The
  TE31,8 tube's triode MIG is kept (same beam radius).
- **Cavity and window:** radius 20.87 mm, beam radius 9.13 mm for TE31,11; diamond window 1.853 mm (5 half-waves
  at 170 GHz), transparent at 102, 136, 170 and 204 GHz; beam radii 9.25 (TE19,7), 9.19 (TE25,9), 9.10 mm
  (TE37,13) in the text. **Table 1 lists the radii in the reverse order** (9.10 for TE19,7 … 9.25 for TE37,13).
- **Table 2 (design, 72 kV, 40 A, α about 1.35):** cavity fields 4.08 / 5.32 / 6.63 / 7.98 T, gun fields
  0.17 / 0.21 / 0.28 / 0.31 T, anode–cathode voltage 28 / 36 / 42 / 50 kV, 1.12 / 1.26 / 1.30 / 1.30 MW at
  39 / 44 / 45 / 45 percent.
- **Launcher design:** window aperture 80 mm; transmission from launcher to window 98.5 (170), 97.6 (203), 96.9
  (137) and 95.5 percent (104 GHz). Measured frequencies 202.97, 169.98, 137.04, 104.05 GHz; beam profiles as
  designed; the −20 dB skirts miss the aperture at 137 and 104 GHz.
- **Table 3 (measured):** TE19,7 1.03 MW, 4.04 T, 76 kV, 53 A, CPD 27.5 kV, V_ak 25 kV, 25.5 / 40.0 percent
  (output / total); TE25,9 1.00 MW, 5.34 T, 76 kV, 52 A, 29.5 kV, 34.5 kV, 25.4 / 41.3; TE31,11 1.21 MW, 6.66 T,
  80 kV, 55 A, 31.5 kV, 44 kV, 27.5 / 45.0; TE37,13 0.42 MW for 5 s (30 A supply), 7.94 T, 72 kV, 23.5 A, 25 kV,
  45 kV, 25.1 / 38.5, and 0.9 MW in 0.3 ms. 2 s pulses otherwise. Also 1 MW, 46 percent for 230 s on the ITER
  tube at the time.
- **Table 4 (stray):** DC break 5.9 / 3.9 / 2.4 / 2.6 percent and relief windows 3.5 / 2.1 / 1.0 / 1.0 percent
  (totals 9.4, 6.0, 3.4, 3.6) against calculated transmission losses 4.5 / 3.1 / 1.5 / 2.4 percent. Ohmic loss in
  the converter and mirrors about 2–3 percent at each frequency. TE43,15 at 236 GHz would follow with a stronger
  magnet.

## MUGS checks

- **Cutoffs at 20.87 mm:** 103.88, 136.90, 169.93, 202.95 GHz (and TE43,15 at 235.97 GHz), each just below the
  measured frequency.
- **Beam radii:** first co-rotating coupling maxima 9.253, 9.186, 9.135, 9.096 mm, matching the text order; so
  Table 1's order is the typo. The catalogue already carries the text values (from `oda2017qst`) with a test.
- **Radiation angle:** arccos(m/χ) gives 65.281, 65.324, 65.349, 65.367 degrees, matching Table 1 within 0.02
  degree (the paper's formula has a factor N_r that must cancel here, so these are per-bounce angles).
- **Window (MUGS W1, 1.853 mm):** reflection 3.56 percent at 104.05 GHz, 1.07 at 137.04, 0.01 at 169.98, 0.61 at
  202.97 GHz. Part of the extra stray at 104 and 137 GHz could be window reflection, on top of the aperture
  spill-over the paper gives.
- **Efficiencies in Table 3** recompute from the listed voltages and currents to within 0.4 point.
- Added a `general` note to `qst-170-te31-11`.

## Status

Read in full: `mugs_status` fulltext.
