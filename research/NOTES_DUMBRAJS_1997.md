# Notes on Dumbrajs and Pavelyev 1997: insert misalignment in coaxial cavities

**Citation key:** `dumbrajs1997insert`

O. Dumbrajs and A. B. Pavelyev, "Insert misalignment in coaxial cavities and its influence on gyrotron
operation", *Int. J. Electronics* 82(3), 261–268 (1997), doi:10.1080/002072197136084.
- **Licence:** Taylor & Francis; research use. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (text layer; Figs. 1–5 not read as images).
- Tube: the IAP/FZK 140 GHz TE28,16 coaxial gyrotron (`fzk-coax-140`), in its 1995 design.

## What it reports

- Theory of a coaxial cavity whose corrugated insert is displaced by δ from the axis: the field in the insert's
  frame (Bessel expansion with the corrugation impedance W = (l/s) tan(2π d/λ)) is moved into the cavity frame
  with Graf's theorem; the wall condition gives a coupled system over azimuthal harmonics m − l weighted by
  J_{m−l}(2π χ δ/(χ₀ λ₀)). From it: the frequency shift, Q, the amplitude factor for the Moiseev–Nusinovich
  multimode equations, and ohmic losses on wall and insert (means and azimuthal distributions), with an
  ohmic-Q formula (Eq. 20).
- **Example:** W = 10; displacement δ/λ₀ = 0, 0.2 (0.43 mm) and 0.4 (0.86 mm). All frequencies rise and all Q
  fall, strongly for TE+26,17 and TE+25,17, noticeably for the TE−29,16 / TE−28,16 / TE−27,16 triplet,
  negligibly for TE−31,15 and TE−30,15. Working mode TE−28,16: 139.974, 139.984, 140.021 GHz; Q 2399, 2304, 2031.
- **Mode competition:** at 0.43 mm nothing changes (TE28,16 at 85 kV, 36 percent; TE27,16 above 90 kV,
  23 percent); at 0.85 mm the tube jumps to TE30,15 at 90 kV (33 percent), bad for the converter.
- Losses: mean wall loss barely changes; mean insert loss grows with displacement, and both become
  azimuthally uneven; ohmic Q falls. Tilt is argued to matter little (cavity much shorter than the insert).

## MUGS checks (2027-01-01)

- MUGS cold cavity with the `fzk-coax-140` preset (Kern's geometry, chain 0.9.7): 139.954 GHz, Q 1648, against
  the paper's aligned 139.974 GHz, Q 2399. Frequency within 0.014 percent; Q 31 percent lower. The paper uses
  the 1995 design (Piosczyk et al., IRMMW 1995 digest) without giving its profile, so the Q gap is probably
  a different cavity, not a solver error. Not resolved.
- The shifts themselves (0.4 percent of Q per 0.1 of δ/λ₀ at small δ, then faster) can't be checked: MUGS
  has no eccentric coaxial solver.

## For MUGS

- Reference numbers for a future eccentric-insert option (TODO on asymmetric cavities, with
  NOTES_DUMBRAJS_2013.md). `mugs_status` can become fulltext.
