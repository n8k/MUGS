# Notes on Dammertz et al. 2002: the W7-X 140 GHz, 1 MW CW gyrotron prototype (Maquette)

**Citation key:** `dammertz2002tps`

G. Dammertz, S. Alberti, A. Arnold, E. Borie, V. Erckmann, G. Gantenbein, et al. (27 authors; FZK, CRPP,
IPP, IPF Stuttgart, TED, CEA), "Development of a 140-GHz 1-MW continuous wave gyrotron for the W7-X
stellarator", *IEEE Trans. Plasma Sci.* 30(3), 808–818 (2002), doi:10.1109/TPS.2002.801509.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (text of pp. 808–818; Table I, Fig. 12 and Table II as page images).
- Tube: the prototype ("Maquette") of `th1507`. Until now cited only for its abstract (about 30 percent
  without depression, diode gun).

## What it reports

- **Design (Table I):** 81 kV, 40 A, cathode–cavity distance 350 mm, 5.56 T in the cavity, 0.237 T at the
  gun (compression 23.5), beam radius 10.1 mm, α 1.3, **α spread 1.2 percent** (gun codes DAPHNE and BFCRAY),
  space-charge depression 5.7 kV, TE28,8 at 139.8 GHz (temperature stabilised), Q 855 cold and 1100
  self-consistent, peak loading 2 kW/cm², 1.130 MW RF, 35 percent electronic efficiency (soft excitation),
  diamond window, beam radius at window 23.3 mm (waist 22 mm), 98.8 percent mode purity at the window,
  27 kV depression, 48 percent overall.
- **Cavity:** roundings over 4 mm (input) and 6 mm (output), non-linear uptaper; mode purity 99.9 percent
  against 98.5 percent for sharp corners and a linear uptaper. Glidcop. Cold cavity designed at 140.2 GHz
  for 139.8 GHz after thermal expansion; neutralisation takes about 100 ms, radial expansion 400–500 ms.
- **Window:** CVD diamond 106 mm, 1.8 mm (4 half-wavelengths), aperture 88 mm; tan δ 4e-5 gives 705 W
  absorbed at 1 MW, 61 K rise at the centre; loss tangent mapped at 145 GHz.
- **Gun and tunnel:** temperature-limited diode MIG; energy spread from beam-tunnel instabilities kept
  small by a short cathode–cavity distance (up to 3 percent is said to matter little); stacked copper and
  AlN–SiC rings in the beam tunnel. Collector 450 mm across, 1300 mm long, swept at 10 Hz.
- **Short pulses (Fig. 12, 40 A, 5.56 T):** power rises linearly with voltage to 1 MW at 82 kV without
  depression (then the mode is lost), and to **1.15 MW at 84 kV, 49 percent, with 25 kV depression** (the
  higher limit with depression is "not understood"). Efficiency 32 percent without depression to
  49 percent at 33 kV (Fig. 13); body current under 10 mA. Undirected power under 3 percent (Fig. 14).
  35 mrad beam tilt from a converter design error.
- **Long pulses (Table II):** 0.47 MW for 180 s (39 A, 77 kV, 27.7 kV), 0.64 MW for 140 s (90 MJ), then
  after a new load mirror 0.74 MW for 100 s (40.7 A, 82 kV, 24.5 kV, 32 percent with SDC), 0.86 MW for 40 s,
  0.98 MW for 10 s (29 / 47 percent), 1.05 MW for 5 s (32 / 50 percent), 1.15 MW for 1.5 ms (34 / 49
  percent). Load reflections 10–20 percent made calorimetry read low; the diode signal was used instead.
  Gun and cavity fields had to be changed between short and long pulses (neutralisation). Frequency falls
  about 220 MHz at 420 kW during a pulse (500 MHz expected at 1 MW); cathode cooling drops the current by
  about 3 A with a 20 s time constant.

## MUGS checks (2027-01-01)

- **Fig. 12 against the chain** (chain 0.9.7, preset `th1507` as catalogued, only the voltage changed):

  | U (kV) | measured (MW) | MUGS out_power (MW) |
  |---|---|---|
  | 74 | 0.48 | 0.453 |
  | 76 | 0.625 | 0.582 |
  | 78 | 0.715 | 0.718 |
  | 80 | 0.865 | 0.854 |
  | 82 | 1.005 | 0.965 |
  | 84 (25 kV dep.) | 1.175 | 1.025 |

  Within 7 percent from 74 to 82 kV, with the preset's fixed α 1.3 (a diode gun's α rises with voltage,
  which would steepen the MUGS curve). MUGS is single-mode, so it does not show the loss of the mode at
  83 kV; the 84 kV point with depression is 13 percent above MUGS. Data: `data/reference/dammertz2002_fig12.csv`.
  This is the first measured power-against-voltage curve for the benchmark tube in the repo.
- Table I's α spread (1.2 percent) is much smaller than later estimates for the series tubes (Avramidis
  2021: 3.5–5 percent rms at the cavity). Recorded in the catalogue's `alpha` note.

## For MUGS

- **Validation rows (2027-01-01):** `w7x-fixed/fig12/*` in `src/mugs/validation.py`, the five points without
  depression compared (all green in the w7x-fixed class, −6.8 to +0.5 percent); 83 kV (mode lost) and 84 kV with
  25 kV depression shown as not comparable. Values in `reference.DAMMERTZ_2002_FIG12_*`.
- `mugs_status` should become fulltext (Extra block in the PR).

## Checked on the page image (2027-01-01)

- Fig. 12's points agree with the data file within the reading error.
- **The wrong mode above 82 kV is printed as TE22,7** (p. 813). In the 20.48 mm cavity TE22,7 is at
  114.6 GHz, far from the beam's resonance. TE27,8 (137.2 GHz) is the mode seen in SN6, so this is
  probably a misprint; the paper gives no frequency to settle it.
- The authors do not understand why 25 kV depression moved the limit from 82 to 84 kV. So a mode-loss
  voltage from this figure is uncertain by about 2 kV.
