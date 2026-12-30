# Notes on Nusinovich, Thumm and Petelin 2014

**Citation key:** `nusinovich2014gyrotron50`

G. S. Nusinovich, M. K. A. Thumm, M. I. Petelin, "The gyrotron at 50: historical
overview", *Journal of Infrared, Millimeter, and Terahertz Waves* 35 (2014) 325–381,
doi:10.1007/s10762-014-0050-7 (invited review).
- **Licence:** Springer, all rights reserved. These notes paraphrase and keep only
  numbers; Fig. 23 is redrawn from its digitised data, not copied.
- **Read in full:** 57 pages, 2026-12-30.

## What it is

A history of gyrotrons for fusion, from the cyclotron-maser theory of the late 1950s to
2013. It covers:
- the first gyrotron, Gorky 1964;
- the Soviet, US, European and Japanese programmes;
- the MW-class long-pulse tubes, with quasi-optical converters, depressed collectors and
  diamond windows;
- coaxial cavities;
- step-tunable tubes;
- after-cavity interaction;
- THz gyrotrons.

Most of it is background. The state-of-the-art tables (Tables 4–7, to 2013) are
superseded by `thumm2025stateoftheart`.

## What MUGS uses

**1. The cavity field of the KIT 170 GHz coaxial record** (Sec. 7.4, pp. 361–363,
citing Rzesnicki et al. 2010, `rzesnicki2010record`).
- The short-pulse pre-prototype (TE34,19, MUGS's `fzk-coax-170`) gave 2.2 MW at
  **B = 6.87 T**, Ub = 93 kV and Ib = 80 A. That is about 30 percent with 1 ms pulses
  and no depressed collector, through a fused-silica window.
- With a diamond window it would have been 2.3 MW at 31 percent.
- Gaussian content almost 96 percent.
- `ruess2018kitcoaxial` gave only the magnet setting, 6.90 T. The validation row
  `rerun/fzk-coax-170` assumed 6.87 T, the cavity field of Ruess's 75 A sweep, and that
  assumption is now confirmed.

**2. Fig. 23:** the same tube's measured output power and efficiency against cathode
voltage at Ib = 80 A and 6.87 T, with KIT's multimode code SELFT.
- **SELFT's inputs:** 5 percent rms spread in v⊥. Agreement is "very good" if about 10
  percent of the generated power is lost inside the tube (stray radiation, ohmic loss,
  window absorption).
- **Digitised:** `data/reference/nusinovich2014_fig23.csv`, 20 measured points from the
  markers on the 300 ppi image. The top point, 2.22 MW and 29.6 percent at 93.8 kV, is
  the record.
- **The current:** the efficiency read off the plot is 0.2–1.2 points above
  P / (V × 80 A) between 77 and 93 kV, and equal at the top. So the current was nearer
  76 A in mid-sweep. Ruess's Fig. 2 sweep at "about 75 A" showed the same drift at lower
  voltage.
- **The text versus the figure:** the text says 93 kV for the record, but the figure's
  top point sits at 93.8 kV.
- **Mode loss:** SELFT's power collapses only at about 95 kV. The measured points end at
  93.8 kV, and the figure doesn't say why.

## MUGS against Fig. 23 (2026-12-30, chain 0.9.6)

**Set-up:** as for Ruess Fig. 2 (research/NOTES_RUESS_2018.md). The `fzk-coax-170` preset
at 6.87 T and 80 A, with only the voltage changed:
- α 1.3 at every voltage;
- the preset's 3.3 kV depression and 2.1 percent spread;
- slow electrons, ideal copper.

| Cathode voltage | Fig. 23 [MW] | MUGS [MW] | MUGS / measured |
|---|---|---|---|
| 80 kV | about 0.47 | no steady state | – |
| 84 kV | 0.90 | 0.23 | −75 % |
| 86 kV | 1.12 | 0.50 | −55 % |
| 88 kV | 1.37 | 0.89 | −35 % |
| 90 kV | 1.54 | 1.45 | −6 % |
| 92 kV | about 1.92 | 2.09 | +9 % |
| 93.8 kV (record) | 2.22 | 2.52 | +14 % |

- **The same pattern as the 75 A sweep, more clearly:** MUGS's power grows about twice
  as fast with voltage as the measured power.
  - It starts about 4 kV late: under 0.25 MW until 84 kV, where the tube gave 0.9 MW.
  - It crosses the measurements near 90 kV and ends 14 percent high at the record.
  - At 75 A (Ruess Fig. 2) the crossing was near 92 kV.
- **The fixed α is not the cause** (research/NOTES_RUESS_2018.md). A diode gun's α falls
  with the voltage, which would delay MUGS's onset further.
  - Neither is the current drift: about 76 A instead of 80 at 86–91 kV lowers MUGS's
    power there, which widens the gap rather than closing it.
- **Remaining suspects:** the cavity-field calibration, the depression (fixed at the
  preset's 3.3 kV), and the internal loss.
  - SELFT matches only with 10 percent lost inside the tube, and MUGS's output stage has
    no such loss for this tube.
  - With that loss, MUGS's top point would be about 2.27 MW, within 3 percent. Its onset
    would be later still.
- **The validation row** `rerun/fzk-coax-170` (93 kV, 80 A, 6.87 T, MUGS 2.37 MW,
  +7.6 percent) is unchanged. Its note now gives the field's source and this sweep.

## Other parts noted

- **CPI 140 GHz TE28,7 start-up (Sec. 7.7, Fig. 29, MAGY):**
  - 80 kV, 40 A, α 1.4, 5.52 T;
  - two triplets: TE27/28/29,7 co-rotating and TE−24/−25/−26,8 counter-rotating;
  - at 64–66 kV, 100 ns was not enough to settle; a 700 ns run at 64 kV ends in TE28,7.
  - A possible M8 P3 comparison for `cpi-140-te28-7`. It has no cavity profile and only
    an image, so it is noted, not used.
- **After-cavity interaction (Sec. 7.8):** it cost several percent in the CPI 110 GHz
  design (Fig. 31: 40 percent at the cavity exit, up to 45 in the uptaper, 36 at the
  launcher), and it widens the spent-beam energy spread, which hurts the depressed
  collector. Background for MODEL.md's uptaper and collector stages.
- **Single-stage depressed collector (Eq. 5):** η_total = η_int V_b / (V_b − V_dep). For
  example, 35 percent, 80 kV and 30 kV give 56 percent. MUGS's collector stage uses the
  same relation.
