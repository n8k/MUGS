# Notes on Saito et al. 1986: a gyrotron with a minimum Q cavity

**Citation key:** `kreischer1986minimumq`

H. Saito, K. E. Kreischer, B. G. Danly, T. M. Tran, R. J. Temkin (MIT Plasma Fusion Center), "A gyrotron with a
minimum Q cavity", *Int. J. Electron.* 61(6), 757–770 (1986), doi:10.1080/00207218608920921.
- **Licence:** Taylor & Francis, all rights reserved. Paraphrased, numbers only. The cavity drawing's dimensions are
  transcribed as data (data/reference/saito1986_cavity.csv).
- **Read in full 2027-01-01** through Guy (MIT preprint, 36 pages; Figs. 1–2 checked on the page images; the other
  figures described from captions).
- Tube: the MIT 140 GHz pulsed gyrotron, whose earlier cavity is `mit-140-te2-3`.

## What it reports

- **Idea:** the diffractive Q of an open resonator is about 4π(L/λ)²/(1 − R) for cavity length L and output
  reflectivity R; with R → 0 it reaches Q_min = 4π(L/λ)². For a fixed power and frequency, a lower Q lowers the
  stored energy and the wall loading. A Gaussian-profile efficiency map (Fig. 1, TE0,3, 140 GHz, 100 kW, σ = 5e7 S/m)
  puts the earlier Q 1515 cavity (point A, Q/Q_min 2.5) and the new one (point B, Q/Q_min 1) at similar efficiency
  but with 1.4 times lower field strength F at B, so half the wall loading.
- **Cavity (Fig. 2):** 1° down-taper over 10.87 mm from 6.58 mm diameter, 12.5 mm straight section of 6.96 mm diameter,
  45.0 mm cubic up-taper to 8.0 mm diameter, then 67.1 mm at 2° to the 12.7 mm output guide. Linear up-tapers reflect
  too much even below 1°; square, cubic and quartic tapers were tried. For TE0,3,1: cold 139.58 GHz, Q 1150; Gaussian
  fit of the cold profile gives μ ≈ 17, Q_min ≈ 1100, so Q/Q_min ≈ 1; point B gives η⊥ 70 percent, F 0.115 and
  1.4 kW/cm² at 100 kW.
- **Three models:** fixed Gaussian profile, cold-cavity profile, and self-consistent profile (the Fliflet code).
  Self-consistently the field peak moves upstream and the profile narrows (interaction with the backward wave, more so
  at higher field), so F rises by about 1.4 against the cold profile at the same current; the self-consistent
  frequency is always above the cold one and rises with field and current; a multi-stage interaction in the long
  up-taper raises the efficiency by over 10 percent against the Gaussian model. Maximum total efficiency 60 percent
  (η⊥ 87 percent) at 5 A, 5.37 T.
- **Table 1 (65 kV, α 1.5, TE0,3,1):** cold profile 3.1 A, 51 percent, 100 kW / 5.0 A, 56 percent, 180 kW (optimum);
  self-consistent 2.9 A, 54 percent, 100 kW / 5.0 A, 60 percent, 195 kW (optimum).
- **Experiment:** electroformed; cold test Q 1300 ± 100 against 1150 calculated. MIT gyrotron with a Bitter magnet,
  gun up to 10 A at 65 kV in 1–2 µs pulses, 12.7 mm waveguide as collector, moth-eye fused-quartz window (about
  98 percent at 138 GHz). TE0,3 could not be explored near its optimum because of competition from TE2,3, so the
  isolated TE4,2 at 127 GHz was used (same axial profile): 37 percent at 6.6 A and 62.3 kV, 195 kW maximum, peaking at
  about twice the current of the earlier cavity; theory for TE4,2 60 percent at 5.5 A (1.6 times the measurement;
  ohmic loss and beam thickness suspected). Measured start current of TE4,2 at 63.6 kV agrees with the self-consistent
  q = 1 curve on the high-field side (Fig. 10).

## MUGS checks

- **Cold cavity (MUGS-1, profile from the CSV):** TE0,3 at 139.581 GHz, Q 1136 (paper 139.58 GHz, 1150; measured
  1300 ± 100); TE4,2 at 127.368 GHz (measured 127 GHz; 127.3 GHz in `mit-140-te2-3`); TE2,3 at 136.78 GHz, Q 1099.
- **Q_min:** at 65 kV and α 1.5, μ = π(β⊥²/β∥)(L/λ) = 17 gives L/λ = 9.49 and Q_min = 4π(L/λ)² = 1132, so MUGS's
  1136 is Q/Q_min = 1.00, as designed.
- **The cubic taper:** a pure cubic r = 3.48 + 0.52 (s/45)³ mm starts flat and ends at 1.99°, so it joins the 2° taper
  smoothly as the paper says; the 1° and 2° sections also close on the drawn diameters.
- **Self-consistent (MUGS-3, 65 kV, α 1.5, beam radius 1.82 mm from `mit-140-te2-3`):** the efficient sheet,
  followed with 256 electrons, ends at a fold at 5.373 T: 60.4 percent, 196 kW at 5 A (paper 60 percent, 195 kW at
  5.37 T). At 2.9 A the chain gives 53.9 percent, 101.6 kW (paper 54 percent, 100 kW).
  - There is no state at exactly 5.37 T, the fold being 3 mT above.
  - A voltage ramp in MUGS-4 settles on the same sheet (192.6 kW at 5.375 T).
  - The chain reaches the fold on every platform checked since its dead-end batch (2027-01-02). Before it, under
    CI's Nix, it stopped at 5.386 T (46.5 percent), seeded by an isolated root.
  - An earlier hand calculation (`solve` + `follow`) had landed on a less efficient sheet (31–35 percent at
    5.40–5.42 T).
  - Sources: research/NOTES_MUGS4.md, "Hard excitation"; `data/reference/saito1986_mugs3_branch.csv`;
    `tests/test_hard_excitation.py`.

## Status

Read in full: `mugs_status` fulltext (was abstract).
