# Notes on Gantenbein et al. 2019: new trends of gyrotron development at KIT

**Citation key:** `gantenbein2019kittrends`

G. Gantenbein, K. Avramidis, S. Illy, Z. C. Ioannidis, J. Jin, J. Jelonnek, P. Kalaria,
I. Gr. Pagonakis, S. Ruess, T. Ruess, T. Rzesnicki, M. Thumm, C. Wu (KIT), "New trends of
gyrotron development at KIT: an overview on recent investigations", *Fusion Eng. Des.*
(2019), doi:10.1016/j.fusengdes.2018.12.063 (read as the article-in-press version; volume
and pages not on it).
- **Licence:** Elsevier, all rights reserved. These notes paraphrase; values read off
  figures are approximate.
- **Read in full:** 4 pages, 2026-12-31; Fig. 2 read as an image.

## Content

- **170 GHz 2 MW coaxial pre-prototype (`fzk-coax-170`), refurbished for pulses up to
  100 ms** (cooled beam tunnel, cavity, mirrors, diamond window and collector), first with
  the old diode gun: TE34,19 at 169.9 GHz, about 2.1 MW and just over 30 percent at the
  nominal parameters (Table 1: 90 kV, 75 A, α about 1.3, 6.87 T); 2.2 MW and about
  33 percent after optimising the field and raising the current to 80 A. A triode gun with
  an edge-coated emitter (to stop high-α edge electrons) is being tested.
- **Fig. 2:** power and efficiency against accelerating voltage, 65–86 kV: TE35,19 at
  65 kV, TE34,19 from 67 kV rising almost linearly to 2.07 MW at 84.8–85.0 kV (30 percent),
  then TE33,19 at 85.4 kV. Field and current not given here. Digitised in
  `data/reference/gantenbein2019_fig2.csv`.
  - `thumm2019review` Fig. 36 shows apparently the same data with KIT's multimode
    simulation (6 percent rms spread, 5 percent internal loss) and gives 6.77 T and 75 A in
    its caption, 81 A in its text. The efficiencies here imply 78–81 A from 80 kV up.
  - The short-pulse tube (`ruess2018kitcoaxial` Fig. 2, 6.87 T, about 75 A) reached
    2.0 MW only at 92 kV; this curve reaches it 8 kV lower, consistent with the lower field.
- **W7-X 1.5 MW upgrade:** TE28,10 at 140 GHz and TE36,12 at 175 GHz (CTS); nonlinear
  uptaper with 99.87 and 99.81 percent transmission; EURIDICE with realistic α, field
  profile and spreads: 1.68 MW at the uptaper end, 39.5 percent at 78.5 kV, 56 A, α 1.3,
  5.55 T maximum field (1.6 MW at the window with 5 percent loss); 1.16 MW at 175 GHz,
  7.05 T. Hybrid launcher 97.4 / 95.3 percent Gaussian; mode generator measured
  140.155 GHz (TE28,10) and 175.992 GHz (TE36,12).
- **DEMO multi-frequency coaxial study (Table 2):** TE34,19 170.0 GHz, TE40,23
  204.179 GHz, TE48,26 237.242 GHz, TE46,27 238.351 GHz with caustic-radius differences
  of 0–3.62 percent; 204 GHz start-up in a shortened cavity at 8.23 T, 86.5 keV, 75 A:
  2.06 MW, 32.3 percent. Mirror-line launcher 97.2 / 96.6 percent at 170 / 204 GHz.
- **Multistage collector:** E×B drift concept, about 77 percent collector efficiency in
  one design.

## MUGS check (2026-12-31)

Preset `fzk-coax-170` (its own cavity, α 1.3, spread 2.1 percent, depression 3.3 kV
unchanged), field 6.77 T, MUGS-3 generated power times 0.95 (KIT's 5 percent internal
loss). Script `mugs_scratch/coax_sweep.py`, not committed.

| Va (kV) | Measured | MUGS, 75 A | MUGS, 80 A |
|---|---|---|---|
| 70 | 225 kW | – | 0 |
| 72 | about 420 | 0 | – |
| 74 | about 650 | – | 0 |
| 76 | about 870 | 349 | – |
| 78 | about 1180 | – | 597 |
| 80 | about 1470 | 1158 | – |
| 82 | about 1750 | – | 1717 |
| 84 | 2000 | 2215 | – |
| 85 | 2070 | – | 2509 |

- **Late onset again:** MUGS starts 4–6 kV above the tube and then rises faster, ending
  10–20 percent above the measurement near the top, where the tube switches to TE33,19
  (MUGS runs one mode). The same pattern as the short-pulse curve (NOTES_RUESS_2018.md:
  "the peak is right, the onset is late").
- **Caveats:** the field (6.77 T) comes from the review's caption, not this paper; the
  fixed 3.3 kV depression ignores its rise with current and its fall with voltage; α held
  at 1.3. A lower field or higher α would move MUGS's onset down.

## For MUGS

- A second measured coaxial sweep, at a lower field than the short-pulse one, with KIT's
  own simulation in `thumm2019review` Fig. 36 to compare against once its curve is read.
- The late onset now shows in coaxial (FZK 2010, KIT 2019), EGYC and MIT cases but not in
  the W7-X SN3a sweep (NOTES_GANTENBEIN_2011.md).
