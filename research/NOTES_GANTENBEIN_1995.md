# Notes on Gantenbein et al. 1995: design of a TE22,p cavity for 1 MW at 140 GHz

**Citation key:** `gantenbein1995order`

Int. J. Electronics 78(4), 771–787. Read in full 2027-01-02 (scan; Figs. 1, 3, 7, 13 on the page image). Numbers
only. The design paper behind `fzk-140-te22-6` [@braz1998fzka6164, Table 4.1].

- **It does not give the built cavity.** It compares several: input taper 1.25, 2.5 or 5 degrees, output 3 degrees, lengths
  14–22 / 14–18.5 / 12–16 mm.
- **Roundings:** 4 mm (D) for the TE22,6 efficiency study (p. 774), 6 mm in one TE22,4 case; D is centred on the corner,
  and L2 runs corner to corner (Fig. 1), as in `cavity.tapered_cavity`.
- **MUGS:** the thesis cavity (15.57 mm, 15 mm, 2.5 and 3 degrees) with D = 4 mm gives 140.001 GHz and Q 1042 against the
  thesis's 1000. Sharp corners give 1279, 6 mm gives 830. So 4 mm is likely, not stated.
- **Check of MUGS:** the paper's sharp-cornered cavities (5/0/3 degrees): Q 980 against about 1000 (L2 14 mm) and 1316 against
  about 1300 (16 mm, given for TE22,5).
- **Competitor TE19,7 (counter-rotating):** it starts first along the best-efficiency path at 5.52 T (Fig. 8b); a diode
  start that raises voltage and α together avoids it (Fig. 9).
- **Off-centre beam (Sec. 6, Fig. 13):** starting currents for TE22,6, TE19,7 and TE17,8 with the beam shifted 0, 5, 10 and 15
  percent of the cavity radius. All rise, by different amounts, so the order of modes can change. Shifts of this kind
  hurt TE22,5 more than TE22,6. A published curve to test an eccentric-beam option against.
- **Preset `fzk-140-te22-6` (2027-01-02):** with these corners, MUGS gives 1.42 MW out at the measurement's 5.49 T, 81.2 kV and
  47 A, against "about 1 MW" (+42 percent). α 1.4 is the design value and no spread is published.
