# Notes on Avramidis et al. 2019: studies towards an upgraded 1.5 MW gyrotron for W7-X

**Citation key:** `avramidis2019upgrade`

K. A. Avramidis, T. Ruess, F. Mentgen, J. Jin, D. Wagner, G. Gantenbein, S. Illy, Z. C. Ioannidis, H. P. Laqua,
I. Gr. Pagonakis, T. Rzesnicki, M. Thumm, R. C. Wolf, J. Jelonnek, "Studies towards an upgraded 1.5 MW gyrotron
for W7-X", *EPJ Web of Conferences* 203, 04003 (2019; EC20), doi:10.1051/epjconf/201920304003.
- **Licence: CC BY 4.0** (confirmed on p. 1): may be quoted with attribution.
- **Read in full 2027-01-01** through Guy (6 pages; figures not read as images).
- Tube: the upgrade path that became the TH1507U (`th1507u`).

## What it reports

- **Mode choice (Table 1):** starting from the W7-X TE28,8 tube, the pair TE28,10 (140 GHz, beam 10.0 mm) and
  TE36,12 (175 GHz, beam 10.2 mm): window reflection 0.10 percent, caustic radii 2.64 percent apart. From the
  ITER TE32,9 tube the pair would be TE32,9 / TE40,11 with an 11.4 mm beam (0.15 percent, 0.26 percent), needing
  a new cathode and tunnel. The W7-X route was chosen (same 10 mm beam, same power supplies: cathode up to
  65 kV, accelerating voltage 70–85 kV, about 3.3 MW of beam).
- **Cavity:** same total length and entrance radius as the TE28,8 cavity; midsection radius **22.83 mm**
  (2.35 mm larger). Non-linear uptaper transmits 99.87 percent (TE28,10) and 99.81 percent (TE36,12).
- **EURIDICE start-up** (diode, 35 to 85 kV, Schottky current, adiabatic α, 1 percent energy and 20 percent α
  spread, two Larmor radii of guiding-centre spread, a measured magnet profile): at 5.55 T, TE28,10 from about
  64 kV to the nominal point 78.5 kV, 56 A, α 1.3: 1.68 MW at the end of the uptaper, 39.5 percent, 2 kV margin.
- **Table 2 (140 / 175 GHz):** α 1.30 / 0.82 or 1.13; beam 10.0 / 10.2 or 10.3 mm; field 5.55 / 7.05 or 7.00 T;
  beam voltage 78.5 / 79.0 or 78.0 kV; accelerating voltage 82.1 / 81.8 or 81.0 kV (60 percent neutralisation);
  55.7 / 55.8 or 55.6 A; 140.4 / 175.8 GHz; 1.68 / 0.78 or 1.22 MW at the uptaper end; 39.5 / 17.6 or 28.0 percent;
  wall loading 1.8 / 1.1 or 2.0 kW/cm² (σ 1.73e7 S/m); 1.60 / 0.74 or 1.16 MW at the window (5 percent internal
  losses). The cavity is sized for 140.4 GHz to allow for thermal down-shift.
- **Launcher:** hybrid type; 97.4 percent Gaussian content at 140.0 GHz, 95.3 percent at 175.4 GHz.
- **Mode generator:** coaxial cavity with a perforated wall, excited from a network analyser: TE28,10 at
  140.155 GHz and TE36,12 at 175.992 GHz, measured diffractive Q 2600, counter-rotating content 0.88 and
  0.42 percent.

## MUGS checks (2027-01-01)

- Cutoffs at 22.83 mm: TE28,10 140.243 GHz, TE36,12 175.663 GHz; eigenvalue ratio 1.2526 (175/140 = 1.25).
  Caustic radii 9.526 and 9.778 mm: **2.64 percent apart, as Table 1 says.**
- `window.slab` (1.8 mm diamond, εr 5.67): 0.096 percent at the TE28,10 cutoff, 0.49 percent at TE36,12's
  (0.20 and 0.68 percent at 140.4 and 175.8 GHz). Table 1's single "0.10 percent" matches the 140 GHz value;
  what it means for 175 GHz is unclear.

## For MUGS

- Design numbers for `th1507u` (radius already catalogued as 22.83 mm); note added to its `b_cavity_t` key.
