# Notes on Leggieri et al. 2024 and 2025: the Thales TH1507U 1.5 MW gyrotron (status and test results)

**Citation key:** `leggieri2025th1507u`

Covers two short Thales conference papers on the same tube:

- `leggieri2025th1507u`: A. Leggieri, J. Gontard, F. Legrand, … (Thales MIS), K. A. Avramidis, I. Chelis,
  I. Tigelis, Z. Ioannidis (NKUA), B. Ell, L. Feuerstein, G. Gantenbein, S. Illy, J. Jelonnek, J. Jin,
  T. Rzesnicki, S. Stanculovic, M. Thumm (KIT), F. Hollmann, L. Krier, H. P. Laqua, … R. C. Wolf (IPP),
  R. Difonzo, L. Savoldi, E. Gajetti (PoliTO), "Breaking the Megawatt Barrier in the Millimeter Wave Band for
  Continuous Wave Devices: Test Results of the THALES TH1507U 140 GHz 1.5 MW CW Industrial Gyrotron", IVEC 2025,
  Rotterdam, pp. 1–2, doi:10.1109/IVEC63678.2025.11115460.
- `kit_th1507u_a`: A. Leggieri et al., "Thales TH1507U 140 GHz 1.5 MW CW Industrial Gyrotron for W7-X ECRH System
  Upgrade", IVEC + IVESC 2024, Monterey, pp. 1–2, doi:10.1109/IVECIVESC60838.2024.10694887.

- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (2 + 2 pages).
- Tube: `th1507u`.

## What they report

- **Family:** all current Thales gyrotrons derive from the TH1507: TH1509 (EU 170 GHz ITER/DTT), TH1510 (TCV
  126/84 GHz, the only one with a non-depressed collector and a triode gun), TH1511 (WEST), TH1512 (DIII-D).
  The TH1507 itself: diode MIG, single-stage depressed collector to 35 kV at the body and 85 kV accelerating,
  TE28,8 at about 5.55 T, KIT beam tunnel, Raschig-ring cavity cooling, dimpled-wall launcher, three mirrors,
  diamond window; nine units at W7-X give over 900 kW each.
- **TH1507U:** TE28,10 in a slightly larger cavity at the same 5.55 T and beam radius, so the existing electron
  optics and magnet profile are kept; diode MIG up to 60 A; improved cavity cooling; mirror-line launcher;
  adjustable third mirror; advanced beam tunnel; collector depression scheme from the TH1509U. Built 2022.
  Factory test: stand-off to 35 kV depression, coolant flows, filament, vacuum.
- **Pre-prototype at KIT:** 1.6 MW up to 500 µs.
- **Tests at W7-X (2025 paper):** mode identified at 0.5 ms and up to 40 A; 1.1–1.6 MW in short pulses up to 5 ms
  (the 2024 paper says "up to 5 µs", which is probably a typo for ms); first long pulse about 1.3 MW for 180 s
  (1.27 MW average, highest in the last 75 s; Fig. 2 at 83.5 kV, 53 A), 45.9 percent total efficiency with the
  depressed collector; saturation at 1.3 MW blamed on parasitic oscillations, as in the TH1507, being addressed
  in production; 1.2 MW for 580 s at 83 kV, 46.5 A, main coil 86 A, gun coil 3.6 A.
- **Series plans (2024):** new emitter structure for better heat transfer from the filament and a gun layout for
  better control of the velocity ratio.

## MUGS checks

- These numbers are already in the `th1507u` entry from Ponomarenko 2024 and Thumm 2025 (1.2 MW for 580 s,
  45.9 percent, main and gun coil currents). Added a short `general` note naming this source and the 5 µs / 5 ms
  discrepancy. No MUGS computation: the cavity profile is still unpublished.

## Status

Both read in full: `mugs_status` fulltext for `leggieri2025th1507u` and `kit_th1507u_a`.
