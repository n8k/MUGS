# Notes on Avramidis et al. 2021: towards a 1.5 MW, 140 GHz gyrotron for W7-X

**Citation key:** `avramidis_towards15mw`

K. A. Avramidis, Z. C. Ioannidis, G. Aiello, P. Bénin, I. Chelis, A. Dinklage, G. Gantenbein, S. Illy,
J. Jelonnek, J. Jin, H. P. Laqua, A. Leggieri, F. Legrand, A. Marek, S. Marsen, I. Gr. Pagonakis, T. Ruess,
T. Rzesnicki, T. Scherer, D. Strauss, M. Thumm, I. Tigelis, D. Wagner, J. Weggen, R. C. Wolf and the W7-X
Team, "Towards a 1.5 MW, 140 GHz gyrotron for the upgraded ECRH system at W7-X", accepted manuscript
(Fusion Eng. Des., 2021), KITopen doi:10.5445/IR/1000130349.
- **Licence:** Elsevier accepted manuscript, all rights reserved for the published version. Paraphrased,
  numbers only.
- **Read in full 2027-01-01** through Guy (8 PDF pages; figures described from captions and text).
- Tube: `th1507u`. Not to be confused with `avramidis2021multifaceted` (the pre-prototype experiments).

## What it reports

- **Constraints from the W7-X supplies:** cathode below 65 kV, current below 60 A, body below 35 kV, DC power
  below 3.3 MW, so 1.5 MW needs above 46 percent overall; operating point about 80 kV accelerating, 55 A.
- **Cavity:** TE28,10 (same m, so the same 10.1 mm beam radius), radius 20.48 → 22.83 mm, cold resonance
  140.35 GHz anticipating a 300–500 MHz thermal down-shift; longer midsection for higher Q. Ideal beam at
  5.560 T, 80 keV, 55 A, α 1.2, 10.1 mm: 1.9 MW extracted at 43.2 percent (EURIDICE), 73.2 percent transverse
  efficiency. Non-linear uptaper passes 99.95 percent of TE28,10 into the launcher.
- **Table 1 (45-mode EURIDICE with Ariadne beam):** 80 keV, 55 A, 5.56 T, α 1.2, 10.1 mm, accelerating 82 kV
  (about 70 percent neutralisation), 2 percent rms transverse spread, 0.03 percent energy spread, 3.6 percent
  uniform guiding-centre spread; 1.83 MW at the end of the uptaper, 140.36 GHz, 61 kW Ohmic loss and 2.2 kW/cm²
  peak (factor 1.8 on ideal room-temperature copper), about 38.5 percent without depression (with about
  5 percent more loss to the window). All already in the catalogue.
- **Gun:** same emitter ring as the 1 MW tube; nose and extender reshaped for misalignment tolerance; emitter
  moved about 2 cm axially to remove the rear-cathode halo risk of Pagonakis 2016 (which the 1 MW tube does not
  have at its lower current and smaller cavity); below 2 percent rms transverse spread (Ariadne, ESRAY).
- **Beam tunnel:** baseline (NESTOR-optimised geometry, same BeO/SiC) about 25 percent better than the 1 MW
  tunnel in number and Q of parasitic modes at 115–135 GHz; alternative (different BeO/SiC mix) about
  50 percent better: 419 modes with Q above 60 and Q_max 170, against 1135 and 267 in the 1 MW tunnel.
- **Quasi-optics (Table 2):** 99.0 percent Gaussian content, 1.65 percent stray, 0.53 kW/cm² launcher peak,
  waists 21.67 / 21.69 mm at 190 / 202 mm after the window, beam radius about 22.5 mm at the window; low-power
  test of the full system above 97 percent (140.02 GHz, 88 mm aperture).
- **Window:** 1 MW design kept, now oil-cooled; worst case 1.5 kW absorbed (loss tangent 5.68e-5, 0.1 percent
  at 1.5 MW) gives below 215 °C at the centre, limit 250 °C. Collector unchanged, sweeping improved.
- **Short-pulse pre-prototype:** 1.5 MW reached in 0.5–1.0 ms pulses in September 2020, with and without
  depression (details in `avramidis2021multifaceted`). CW prototype due from Thales in August 2021.

## MUGS checks

- **Cutoff:** TE28,10 at 22.83 mm cuts off at 140.24 GHz; the 140.35 GHz cold resonance is 0.11 GHz higher, a
  plausible axial-mode shift for this cavity length, but the profile is not published, so `th1507u` is still
  not a preset and MUGS cannot test the 1.9 MW / 73 percent point.
- **Window:** MUGS W1 (normal incidence, ε_r 5.67, 1.8 mm, 140.35 GHz, tan δ 5.68e-5) absorbs 0.100 percent,
  i.e. 1.50 kW at 1.5 MW, and reflects 0.16 percent: matches the paper's worst case. Added to the `th1507u`
  `window_thickness_m` note.

## Status

Read in full: `mugs_status` fulltext.
