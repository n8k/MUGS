# Notes on Ganguly and Chu 1984: limiting current in gyrotrons

**Citation key:** `ganguly1984limiting`

A. K. Ganguly and K. R. Chu (NRL), "Limiting current in gyrotrons", *Int. J. Infrared Millim. Waves* 5(1),
103–121 (1984), doi:10.1007/BF01014037.
- **Licence:** Springer (Plenum), all rights reserved. Paraphrased; equations in MUGS's terms; numbers only.
- **Read in full 2027-01-01** through Guy (a scan; the log-scale Figs. 4–11 not read off).

## What it reports

- Model: a uniform annular beam (mean radius r₀, thickness Δr) enters a grounded waveguide of radius r_w at the
  anode potential; far downstream the beam sits in a potential well ΔV = N_b e G / (4πε₀) with the geometric factor
  G (Eq. 2), which for Δr → 0 is 2 ln(r_w/r₀). Perpendicular momentum is conserved (checked by simulation), so
  the axial velocity falls as the electrons lose energy.
- **Limiting current** (Eq. 12–13): I_L = [G(r₀/r_w, 0)/G(r₀/r_w, Δr/r_w)] · I_L0 with
  I_L0 = 1.707e4 A · γ₀ [1 − (1 − β_z0²)^{1/3}]^{3/2} / G(r₀/r_w, 0). At the limit γ_L = γ₀ (1 − β_z0²)^{1/3} (exponent read from Eqs. 6 and 11; the scan of Eq. 10 is unclear)
  and v_zL = c [1 − (1 − β_z0²)^{1/3}]^{1/2}, independent of G.
- Differs from Drobot and Kim (constant v⊥ instead of constant p⊥): similar below about 50 keV, increasingly
  lower at higher energy (Fig. 11). A thicker beam raises the limit by a factor 1–1.4 (Fig. 3). A beam at
  r₀/r_w = 0.9 carries about ten times the current of one at 0.1. Figs. 4–10: I_L0 against voltage for
  α 0 to 3 and r₀/r_w 0.1–0.9.

## MUGS checks (2027-01-01)

- W7-X (`th1507`): r₀/r_w = 10.1/20.48, α 1.3. I_L0 = 81.1 A at 80 kV and 82.5 A at 81 kV (Kern's value via the
  same equation: about 79 A, NOTES_KERN_1996.md; the difference is in which voltage and α Kern used, not
  checked). So the nominal 40 A is about half the limit.
- The same thin-beam potential gives the space-charge depression: iterating ΔV = I G/(4πε₀ β_z c) at 81 kV, 40 A,
  α 1.3 converges to **5.67 kV**, against Table I of Dammertz 2002's 5.7 kV and the preset's 5.7 kV.

## For MUGS

- The formula MODEL.md §(c) already relies on (through Kern); this is its source. A limiting-current helper
  could be added to the beam stage with Fig. 3's thickness factor ignored (thin beam); not done.
