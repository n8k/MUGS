# Notes on Nusinovich et al. 1994: theory of gyrotrons with coaxial resonators

**Citation key:** `nusinovich1994coaxial`

G. S. Nusinovich, M. E. Read, O. Dumbrajs, K. E. Kreischer, "Theory of Gyrotrons with Coaxial Resonators",
*IEEE Trans. Electron Devices* 41(3), 433–438 (1994), doi:10.1109/16.275231.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (6 pages, scan with OCR; equations read for structure only).

## What it reports

- **Why coax:** beam-radius selection works for whispering-gallery modes with small p; at high p the competitors
  have larger p and similar eigenvalues. An inner conductor reshapes the spectrum, can spoil parasites whose caustic
  lies near it without touching the operating mode, and cuts the space-charge depression.
- **Selectivity (Sec. II):** the coaxial eigenvalue X_{m,p}(C), C = b/a, has a minimum for every mode. With a tapered
  insert, a mode behaves like a mode of an equivalent empty resonator whose taper depends on dX/dC: with a
  down-tapered insert and a straight outer wall, modes with dX/dC > 0 see a down-tapered (high-Q) equivalent and modes
  with dX/dC < 0 an up-tapered (low-Q) one. Example: TE23,16 and TE21,17 have X ≈ 81; at C = 3.5, dX/dC ≈ 0 for
  TE23,16 and about −4 for TE21,17; with L = 7λ an insert taper of about 0.9° separates their Qs strongly.
- **Ohmic loss (Sec. III):** ohmic Q and peak loss density on the outer and inner conductors; for TE23,16 at 1 MW and
  280 GHz (Fig. 3; the Q and conductivity in the scan are garbled, so not recorded) the C where dX/dC = 0 gives too high a loss on the insert, so
  C must be raised; selection by a down-tapered insert works fully only for C below a limit C2 where the parasite's
  slope turns positive.
- **Start-up (Sec. IV):** quasi-stationary cold-cavity, cold-beam multimode runs for a 280 GHz, 1 MW tube in
  TE23,16,1: beam radius 4.5 mm, α 1.6 at 80 kV (diode, α from the adiabatic gun formula), 30 A (temperature
  limited from 30–40 kV), Gaussian axial profiles; insert down-tapered by 0.1 mm over 5.3 mm, mean radius 3.3 mm.
  Sequence: at 50 kV TE23,17 and TE23,16 coexist, at 55–60 kV TE24,16 takes over, at 65 kV nothing oscillates (a gap
  in the pulse), from 70 kV the desired TE23,16,1 runs and stays to 80 kV, 48 percent electronic efficiency.

## MUGS checks

- **Coaxial eigenvalues (`coax.eigenvalue`, smooth insert):** X23,16 = 80.21 and X21,17 = 81.29 at C = 3.5, with
  dX/dC = +0.13 and −2.97 (paper: ≈ 81, ≈ 0 and ≈ −4). At C = 4.0–4.2 both slopes are positive (0.5 / 0.9 and
  0.16 / 0.93), i.e. above the paper's C2 the parasite's slope exceeds the operating mode's, as the paper says.
- **The start-up insert:** with X ≈ 80.7 the outer radius at 280 GHz is about 13.75 mm, so the 3.3 mm insert gives
  C ≈ 4.2, in the range where the slope criterion no longer favours TE23,16; the paper relies there on low coupling of
  the rival modes instead (it names TE22,17, TE20,18, TE22,18). Inferred from the numbers, not stated by the paper.

## Status

Read in full: `mugs_status` fulltext.
