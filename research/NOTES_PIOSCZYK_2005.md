# Notes on Piosczyk et al. 2005 (EC-13): advanced high-power gyrotrons at FZK

**Citation key:** `piosczyk2005ec13`

B. Piosczyk, A. Arnold, E. Borie, G. Dammertz, O. Dumbrajs, R. Heidinger, S. Illy, J. Jin, K. Koppenburg,
G. Michel, T. Rzesnicki, M. Thumm, X. Yang (FZK IHM, Univ. Karlsruhe IHE, HUT Espoo, IPP Greifswald),
"Development of advanced high power gyrotrons for EC H&CD applications in fusion plasmas", in A. Litvak (ed.),
*Electron Cyclotron Emission and Electron Cyclotron Heating: Proceedings of the 13th Joint Workshop*
(Nizhny Novgorod, 2004), Institute of Applied Physics, Nizhny Novgorod, 2005, pp. 377–382.
- Venue, editor, year and pages from the MPG.PuRe record (hdl 11858/00-001M-0000-0027-16FF-8); the PDF Nate
  uploaded (6 pages) has no header. The text mentions operation from May 2004, and cites Hogge and Dammertz as
  "this conference".
- FZK also has a shorter abstract of this paper (fzk.bibliothek.kit.edu/zb/veroeff/56821.htm, "expected to start
  in spring 2004"). fzk.bibliothek.kit.edu/zb/veroeff/56818.pdf is a different paper: Thumm et al.'s one-page
  abstract for ICOPS 2004 (Baltimore), with a similar title.
- **Licence:** not stated; treated as all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-02.** Pages 3 and 6 carry the gun and window drawings; numbers taken from the text.
- Tubes: `fzk-coax-170` (the short-pulse test tube) and `kit-dband-140-te22-8` (the multi-frequency tube).

## What it reports

- **170 GHz coaxial (Table 1):** TE34,19, 75 A, α about 1.3, beam radius 10.0 mm. ITER prototype: 2 MW,
  90 kV, about −34 kV collector, at least 45 percent, 6.87 T. FZK short-pulse tube: about 1.5 MW, about 80 kV,
  about −30 kV, about 6.68 T (the magnet's maximum). CMIG with about 4.2 A/cm² emission at 75 A, water-cooled
  insert adjustable in operation, geometry chosen against electron trapping (Penning discharge). Outer wall
  loading within 1 kW/cm² (ideal copper, 273 K); insert below 0.1 kW/cm². Multimode start-up simulations
  predict single-mode TE34,19 at the reduced field near 80 kV. Launcher: the 165 GHz tube's smooth helical-cut
  launcher lost about 9 percent of output as internal stray radiation. A dimpled-wall launcher and three mirrors
  are expected to bring that to 5–6 percent, though a cavity-to-caustic radius ratio of about 3 (about 2 for the
  W7-X TE28,8) limits the Gaussian conversion. Operation started in May 2004.
- **Multi-frequency tube:** an existing tube rebuilt, reusing the beam tunnel, collector and housing. New cavity,
  dimpled-wall launcher and three mirrors; a new **diode** gun on order. **Table 2:** nine modes TE17,6–TE23,8
  with frequency, Q, beam radius and cavity field (e.g. TE17,6 105.0 GHz, Q 551, 8.21 mm, 4.17 T; TE22,8
  140.0 GHz, Q 881, 7.93 mm, 5.56 T). **Cavity radius 17.96 mm, length 14 mm** (citing borie2002possibilities,
  which gives no length). Low-power mode-generator tests of TE22,8 agree with the calculated launcher pattern.
- **Brewster window:** CVD diamond, ε_r 5.67, Brewster angle 67.22°; a 140 mm disk (Element Six) gives only a
  50 mm aperture, and the unit is about 150 mm long. The output beam moves up to about ±6 mm at the window
  because the caustic radius changes from mode to mode, so a 7 mm beam waist at the window centre is needed to
  keep aperture reflection to a few per mille. A fused-silica Brewster window of the same size is being made to
  test the QO system first.

## MUGS checks

- **Table 2 against Bessel roots (R = 17.96 mm):** every beam radius matches the co-rotating coupling maximum
  within 0.01 mm. Every frequency is 0.05–0.24 percent above cutoff. f/B is 25.15–25.19 GHz/T for all nine modes,
  i.e. the same detuning and beam energy throughout. The rows are Borie 2002 Table III's 17.96 mm rows with the
  cavity fields added; all nine are the modes of Borie's Table IV launcher.
- **Brewster angle:** arctan √5.67 = 67.22°. Matches.
- **Caustic ratio:** χ(34,19)/34 = 3.09 for the outer wall (without the insert's effect on χ), against "about 3".
- **Cavity Q (inference):** MUGS-1 with R 17.96 mm, 4 and 6 mm roundings (Borie 2002) and the tapers of the
  `kit-dband-140-te22-8` preset (2.77° over 16.55 mm down, 3.11° over 16.0 mm up, inferred from Samartsev 2015):
  - a **14 mm** midsection gives Q 491 / 757 / 796 for TE17,6 / TE22,8 / TE23,8, about 14 percent below Table 2
    (551 / 881 / 915); the frequencies are 105.067 / 140.100 / 143.424 GHz;
  - a **15 mm** midsection gives Q 561 / 877 / 923, within 2 percent of all three rows.
  So the Table 2 cavity behaves like a 15 mm midsection with these tapers. Either the "14 mm" is measured
  differently (e.g. without part of the roundings), or the tapers differ. Borie's "slightly longer midsection
  than the W7-X pre-prototype" fits either. The 2015 tube's 17.5 mm midsection gives Q 1235 with the same
  tapers, as the preset records.
- **Gun:** a "new diode gun" on order in 2004, not the Lygin 1997 gun, is a second data point for the
  `kit-dband-140-te22-8` gun_type conflict (Samartsev 2015: triode LaB6 MIG run in diode mode).
