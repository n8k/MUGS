# Notes on Jia et al. 2024: a 250 GHz MW-level CW DEMO gyrotron with a realistic beam

**Citation key:** `jia2024demo250`

K. Jia, X. Niu, Y. Liu, J. Liu, T. Zhang, H. Li, Z. Sun (UESTC Chengdu), "Design and Nonlinear Theoretical
Investigations on a 250 GHz MW-Level CW Demo Gyrotron With Realistic Electron Beam", *IEEE Trans. Plasma Sci.* 52(8),
3103–3110 (2024), doi:10.1109/TPS.2024.3475012.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (8 pages; Tables I–II and the cavity figure checked on the page images).
- No catalogue tube (a design; see the TODO item on adding it).

## What it reports

- **Mode:** TE45,18 at 250 GHz (χ' = 116.0337), cavity radius about 22.14 mm, co-rotating coupling maximum at a
  guiding-centre radius of 8.94 mm. Within ±10 GHz the spectrum is dense; 21–22 competitors have relative coupling above
  60 percent.
- **Cavity (Fig. 3):** down-taper 2° over 24.62 mm, midsection 10.7 mm, up-taper 3° over 19.65 mm, smoothings
  S1 = S2 = 4 mm. Table I: cold frequencies and Qs of 17 modes, TE45,18 at 250.028 GHz, Q 1538.5 (neighbours from
  TE42,18 at 241.788 GHz, Q 1455 to TE48,18 at 258.218 GHz, Q 1622). Minimum start current of TE45,18 about 8.2 A
  (80 kV, α 1.3, 8.94 mm).
- **Gun:** single-anode (diode) MIG with a "curved gradient" electrode shape, designed in MAGIC (2-D) and CST (3-D).
  Table II: 80 kV, 35 A, emitter field 0.2366 T, cavity 9.9600 T, compression 42.10, maximum field 58.87 kV/cm; CST /
  MAGIC: α 1.292 / 1.301, guiding centre 8.937 / 8.943 mm, thickness 0.2757 / 0.2530 mm, transverse spread 3.5 /
  4.3 percent, longitudinal spread 5.23 / 5.97 percent.
- **Start-up:** voltage ramp 55 → 80 kV in 250 ns (scenario 1) or 2000 ns (scenario 2); current 31.29 → 35 A and α
  0.89 → 1.3 follow from a Richardson–Schottky and adiabatic model.
- **Multimode (22 modes, in-house time-dependent code):** TE+46,18 starts first, peaks and is suppressed, then TE+45,18
  settles: 1070 kW, 38.21 percent (ideal beam); 1041 kW, 37.17 percent (3.5 percent spread, 0.2757 mm thickness);
  1002 kW, 35.79 percent (6 percent). The slow ramp adds a TE+47,18 phase; the end state is the same. Peak wall loading
  computed with σ = 2.0e7 S/m (value in Fig. 16, not read here).

## MUGS checks

- **Cutoff and coupling:** TE45,18 cuts off at 250 GHz at 22.145 mm; the first co-rotating coupling maximum at
  22.14 mm is 8.944 mm (counter-rotating 9.334 mm): matches 8.94 mm.
- **Cold cavity (MUGS-1, `tapered_cavity` with the Fig. 3 dimensions, 2° in, 3° out, 4 mm roundings, 22.14 mm):**
  Q 1538.4 against 1538.5; frequency 250.255 GHz against 250.028 GHz (+0.09 percent). A radius of 22.160 mm would put the
  frequency on the paper's, so "about 22.14" is probably rounded. The figure's end radii (about 21.3 and 23.15 mm) fit
  the 2° and 3° tapers.
- **Gun:** 9.96 / 0.2366 = 42.10, as stated; the implied emitter radius is 8.94 × √42.1 = 58.0 mm (not given).
- **Efficiency:** 1070 kW / (80 kV × 35 A) = 38.21 percent, as stated (no depression assumed).
- **Single-mode MUGS-3 (chain, 80 kV, no depression, 35 A, α 1.3, 8.94 mm):** the branch folds at 10.0115 T
  (10.0027 T at 22.160 mm; 9.994 T with relativistic electrons) and has no steady state below it; best 30.4 percent,
  851 kW at 10.018 T. The fold does not move with the grid or the electron count. MUGS-4 with the paper's ramp (55 → 80 kV
  in 250 ns, diode gun with p⊥ ∝ V, which gives the paper's α 0.89 at 55 kV) starts the mode at 9.96–10.01 T, but loses it
  once the voltage passes MUGS-3's fold in voltage (75.1 kV at 9.96 T). So the paper's 1070 kW at 9.96 T lies outside
  MUGS's single-mode steady states: a MUGS-3 limit, 43 mT (0.43 percent) in field at the paper's frequency, and 8 points in
  efficiency. With the paper's 22 modes (MUGS-4, 250 ns ramp) TE+44,18 wins at 9.96-10.00 T (547-712 kW); TE+45,18
  rises only at 10.00 T and collapses at 80 kV, so competition does not close the gap (research/NOTES_MUGS4.md, "Hard excitation";
  `data/reference/jia2024_mugs3_branch.csv`; `tests/test_hard_excitation.py`).

## Status

Read in full: `mugs_status` fulltext (was abstract).
