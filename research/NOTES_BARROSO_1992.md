# Notes on Barroso and Correa 1992: design of a TE42,7 coaxial cavity for a 1 MW, 280 GHz gyrotron

**Citation key:** `barroso1992te427`

J. J. Barroso, R. A. Correa (INPE, São José dos Campos), "Design of a TE42,7 coaxial cavity for a 1 MW, 280 GHz
gyrotron", *Int. J. Infrared Millim. Waves* 13(4), 443–455 (1992), doi:10.1007/BF01010704.
- **Licence:** Springer (Plenum), all rights reserved. Paraphrased, numbers only.
- **Read 2027-01-01** through Guy (pp. 443–452 of 455; scan with OCR; Table 1 and Fig. 4 not read as images).

## What it reports

- **Aim:** rarefy the spectrum of the MIT TE42,7, 280 GHz hollow cavity with a coaxial insert, using both the
  electrodynamic effect (eigenvalue against C = b/a) and ohmic selection by a low-conductivity insert.
- **Equivalent hollow resonator:** an insert taper θ_c turns into an equivalent outer-wall taper proportional to
  (C/X)(dX/dC); with dX/dC < 0 and the insert widening towards the output the equivalent midsection is
  down-tapered (higher Q), with θ_c < 0 the opposite; a suitable input section stops some modes from being reflected at
  all (example: θ_c 4°, θ_1 1°, C 2.2 stop p ≥ 11 modes).
- **Ohmic selection:** a SiC-like insert of 2.0e5 S/m (as printed: "2.0 x 10^5"; σ/ωε ≈ 26) leaves TE42,7 almost
  unchanged at C = 2.2 but lowers the ohmic Q of e.g. TE33,10 by two orders of magnitude. With P = 1 MW, Q_D 500 and
  L = 0.45 cm: 2.1 kW/cm² on the outer and 0.18 kW/cm² on the inner wall (limit 4 kW/cm²).
- **Cavity:** copper hollow cavity b = 12.5 mm, input 11.4 mm at 1°, straight 3.4 mm, output 5.7 mm at 3°, Q_D about 500
  for TE42,7,1; 61 modes with 1 ≤ p ≤ 23 in 274–286 GHz. With C < 2.5, p ≥ 15 modes move away (TE20,15 is 9.2 percent
  from TE42,7 at C = 2.5 against 0.35 percent in the hollow cavity). C = 1.8 with θ_c = −2° would give Q_D about 1200
  for p = 7 and below 380 for others but 14 kW/cm² on a copper insert, so C = 2.2 and θ_c = +4° were chosen; with the
  lossy insert the spectrum in the band drops from 43 to 11 modes.

## MUGS checks

- **Hollow cavity (MUGS-1, `tapered_cavity` 12.5 mm, 3.4 mm straight, 1° over 11.4 mm, 3° over 5.7 mm, no
  rounding):** TE42,7,1 at 279.91 GHz, Q 509 (paper: about 500); cutoff 279.32 GHz.
- **Coaxial eigenvalues (`coax.eigenvalue`):** χ42,7 = 72.60 / 72.76 / 73.18 at C = 1.7 / 1.8 / 2.2; its minimum lies
  near C = 1.72 (slope −3.5 at 1.7, +4.2 at 1.8), matching the paper's C_M = 1.7; TE20,15 at C = 2.5 is 79.95 against
  73.18, a 9.26 percent separation (paper 9.2), and 0.35 percent in the hollow cavity (73.437 / 73.177), as stated.
- **Q_min for L = 0.45 cm:** 4π(L/λ)² = 222, so Q_D 500 is about 2.3 Q_min: not a minimum-Q cavity.

## Status

Read (pp. 443–452; the last pages hold Table 1, the spectrum figure and references): `mugs_status` fulltext.
