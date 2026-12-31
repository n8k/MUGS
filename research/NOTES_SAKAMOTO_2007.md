# Notes on Sakamoto et al. 2007: 1 MW in the hard-excitation region (JAEA 170 GHz TE31,8)

**Citation key:** `sakamoto2007hardexcitation`

K. Sakamoto, A. Kasugai, K. Takahashi, R. Minami, N. Kobayashi, K. Kajiwara (JAEA),
"Achievement of robust high-efficiency 1 MW oscillation in the hard-self-excitation region
by a 170 GHz continuous-wave gyrotron", *Nature Physics* 3, 411–414 (2007),
doi:10.1038/nphys599. Catalogue entry `qst-170-te31-8`.
- **Licence:** Nature Publishing Group, all rights reserved. These notes paraphrase;
  values read off figures are approximate.
- **Read in full:** 4 pages with figures, 2026-12-31 (the Supplementary Information was not
  available).

## Content

- **Tube:** TE31,8, cavity radius 17.9 mm, beam radius 9.13 mm, triode gun (anode voltage
  sets α), quasi-optical converter, diamond window, depressed collector. Output about 0.92
  of the generated power.
- **Field scan in CW (Fig. 1a):** 72.5 kV, 30 A, collector depression 25.5 kV, scan
  0.027 T/min from 6.72 T down. Power rises as the field falls; maximum 0.8 MW at 6.63 T;
  TE31,8 jumps to TE30,8 (167 GHz) at 6.625 T. Scanning back, TE30,8 holds to 6.66 T, then
  TE31,8 returns. No counter-rotating modes (TE−28,9, TE−27,9) seen.
- **Single-mode simulation (Fig. 1b):** self-consistent (Fliflet 1982), 68.5 kV (so about
  4.0 kV depression), 30 A, α 1.35 with 5 percent α spread. Hard-excitation region
  6.625–6.68 T; the power matches the measurement and TE31,8 ends at 6.625 T by its own
  limit, not by competition. A gun simulation gives α 1.4 and about 4.5 kV depression,
  so little neutralisation.
- **The 0.02 T gap:** single-mode theory needs 6.68 T for TE31,8 to start, but it came back
  at 6.66 T (0.03 T at identical beam energy, since ions raise the energy on the up-scan).
  A two-mode simulation at 6.67 T (Fig. 2): TE30,8 saturates in about 10 ns; once it
  passes about 10 kW, TE31,8 grows as its parasite because the bunching TE30,8 makes also
  suits TE31,8; when TE31,8 passes its own threshold it takes over and suppresses TE30,8
  (about 300 ns). So the neighbour widens TE31,8's soft-excitation region.
- **Power map (Fig. 3):** field 6.62–6.72 T against anode voltage 39–43 kV (gun simulation:
  α 1.25, 1.4, 1.6 at 40, 42, 44 kV); 0.82 MW maximum, 36.2 percent output efficiency,
  56 percent with the collector; anode leakage from collector-reflected electrons at high
  α. With 21.5 kV collector voltage, about 0.85 MW and 39.1 percent (oscillation efficiency
  42.5 percent; perpendicular efficiency about 60 percent).
- **Long pulse (Fig. 4):** 38 A, field lowered from 6.70 to 6.625 T during the pulse; over
  1.0 MW for 800 s of 1100 s, 36.5 percent, 55 percent with 24.5 kV collector (57 percent
  at 26.5 kV); 170.0 GHz.
- **Field scan side effects:** over 6.62–6.70 T the beam radius changes about 0.01 mm and α
  about 0.01.

## For MUGS

- **Measured case of "competition extends a mode":** the nonlinear excitation that
  `nusinovich1986kfk4111` describes (NOTES_NUSINOVICH_1986.md), here between TE30,8 and
  TE31,8 (not a triplet). Against the MUGS-4 statement that competition only ends a mode
  earlier, which holds for amplitude coupling only. Belongs with the MIT triplet TODO item.
- **MUGS-4 benchmark if a cavity profile turns up:** hysteresis 6.625 / 6.66 T at 72.5 kV,
  30 A, depression about 4 kV, α 1.35; single-mode re-excitation at 6.68 T. The catalogue
  entry has no profile (`has_cavity_profile = false`).
- The best point lies in the hard-excitation region and is reached by moving field and α
  slowly during the pulse, a start-up path MUGS-4 could try.
