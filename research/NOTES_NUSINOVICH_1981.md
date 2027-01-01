# Notes on Nusinovich 1981: mode interaction in gyrotrons

**Citation key:** `nusinovich1981modeinteraction`

G. S. Nusinovich (IAP Gorky), "Mode interaction in gyrotrons", *Int. J. Electron.* 51(4), 457–474 (1981),
doi:10.1080/00207218108901349.
- **Licence:** Taylor & Francis, all rights reserved. Paraphrased; no equations reproduced.
- **Read 2027-01-01** through Guy (pp. 457–474). The text layer is a poor OCR: the structure, conclusions and the
  printed coefficient values were read, the equations were not transcribed.

## What it does

- **Setting:** large interaction spaces need high-order modes, so several modes can be resonant at once; profiling the
  resonator selects axial modes, coaxial resonators radial ones, and the beam radius helps, but the selectivity is
  limited. The self-consistent multimode system (Moiseev and Nusinovich 1974): averaged equation of motion for the
  complex transverse momentum with each mode's axial profile, plus excitation equations for each mode's amplitude and
  phase with its Q. Thin hollow beam without velocity or radius spread.
- **Time scales:** transit time ≪ amplitude growth time, so the electron equation is integrated with fixed amplitudes
  and linearly advancing phases. When mode frequencies differ by more than the resonance width, or azimuthal indices
  differ, the amplitude dynamics does not depend on the phases.
- **Single-mode stability (Zarnitsyna and Nusinovich 1974):** stationary operation of one mode, then the start
  condition of a parasitic mode in its field. Soft-excitation operating modes are always stable against themselves;
  hard-excitation branches can be unstable.
- **Quasi-linear theory:** iterating the electron equation gives the mode interaction as a polynomial in the
  amplitudes, with linear-gain, self-saturation, cross-saturation and (for three equidistant modes) phase-coupling
  coefficients. Modes with equal axial structure and close frequencies behave like a Van der Pol oscillator.
- **Effects:** suppression of parasitic modes as the operating mode grows; non-linear excitation of passive modes
  (a negative cross-saturation coefficient over a band of transit angles lets the first mode's field excite the
  second, which is then hard-excited); at the second harmonic, fundamental-harmonic parasitics are dangerous because
  harmonic interaction saturates first (the quoted Soviet second-harmonic result: 30 percent, 0.5 MW at 12 mm); three
  synchronous modes couple the two side modes through the central one; all several-mode equilibria in the symmetric
  case are unstable, so competition dominates; with a higher-Q active central mode and passive side modes,
  self-modulation and stochastic regimes appear. Printed coefficient sets are given for a uniform axial profile at
  the optimal length.

## Relevance to MUGS

- Background for MUGS-4 multimode work (MODEL.md C4): which effects a multimode model must show (suppression,
  hard excitation of a competitor helped by the operating mode, phase locking of equidistant triplets,
  self-modulation). The free, longer account `nusinovich1986kfk4111` (already read) covers the same ground in more
  detail, so this paper adds the original source rather than new numbers.
- No numerical MUGS check.

## Status

Read (text; equations not transcribed): `mugs_status` fulltext.
