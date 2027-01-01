# Notes on Correa and Barroso 1993: space-charge effects of gyrotron beams in coaxial cavities

**Citation key:** `correa1993coaxspacecharge`

R. A. Correa, J. J. Barroso (INPE, São José dos Campos), "Space charge effects of gyrotron electron beams in
coaxial cavities", *Int. J. Electron.* 74(1), 131–136 (1993), doi:10.1080/00207219308925820.
- **Licence:** Taylor & Francis, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (pp. 131–136; scan with OCR; the formulas were read for structure only).

## What it reports

- **Model:** annular beam of finite thickness between an inner conductor (radius R_in) and the outer wall (R_w);
  strong field, so perpendicular momentum is conserved; infinite-beam electrostatics far from the injection plane;
  steady, monoenergetic beam. Gives the potential in the three regions, the voltage depression across the beam
  (through a geometrical factor G(R_b, ΔR_b)), the axial velocity after depression, and the limiting current from
  dI/dN_b = 0. This is the source of Kern's Eqs. 2.26–2.27 and the FZK report's coaxial limiting current.
- **Results:** for a 280 GHz coaxial cavity with R_in/R_w = 0.45, a 90 kV beam with α = 2 has a potential drop to the
  wall within 3 percent of the voltage (Fig. 2a); a finite beam thickness can raise the limiting current by up to a
  factor 1.7 (Fig. 2c). For the MIT TE42,7, 280 GHz design (R_w 12.5 mm, beam at 7.5 mm on the first coupling peak,
  90 kV, 50 A): with α 1.6 the limiting current rises from 87 A without an insert to 240 A with a 5.7 mm insert,
  which leaves TE42,7 almost unperturbed (Barroso and Correa 1992); the depression and limiting current against R_in
  are in Fig. 3 (beams 2 Larmor radii thick).

## MUGS checks

- **Limiting current (thin beam, Ganguly–Chu form with the coaxial geometry factor
  G = 2 ln(R_w/R_b) ln(R_b/R_in)/ln(R_w/R_in)):** 85.5 A without the insert and 244.6 A with it, against 87 and
  240 A (the paper's beams are 2 R_L thick, which raises the value slightly). For α 2: 50.8 and 145.2 A.
- **Depression (`beam.space_charge_depression`, 90 kV, 50 A, α 1.6, 7.5 / 12.5 mm):** 5.63 kV without the insert,
  1.93 kV (2.1 percent of the voltage) with the 5.7 mm insert, consistent with the paper's "within 3 percent" for
  the coaxial case. MUGS's insert factor ln(R_b/R_in)/ln(R_w/R_in) is the same geometry as this paper's thin-beam
  limit.

## Status

Read in full: `mugs_status` fulltext.
