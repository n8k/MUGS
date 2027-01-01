# Notes on Dumbrajs and Zaginaylov 2004: ohmic losses in corrugated coaxial inserts

**Citation key:** `dumbrajs2004ohmic`

O. Dumbrajs (FZK, Helsinki University of Technology), G. I. Zaginaylov (Kharkov), "Ohmic losses
in coaxial gyrotron cavities with corrugated insert", *IEEE Trans. Plasma Sci.* 32(3), 861–866
(2004), doi:10.1109/TPS.2004.827591.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full:** 6 pages, 2027-01-01; pp. 4–5 read as images (Eqs. 27–33, Tables I–III,
  Figs. 2–3).

## What the paper does

- Ohmic-loss density on the insert's slot tops, bottoms and sides, averaged over a period
  (Eqs. 7–10), in terms of output power and Q_dif (Eqs. 1–6), computed two ways:
  - **SIM**, the surface-impedance model (one spatial harmonic; fields uniform in each slot;
    Eqs. 11–16), as in Iatrou 1996 and MUGS's `coax`;
  - **SIE**, a singular integral equation for the full field near the corrugated surface
    (all spatial harmonics, discrete-vortex method; Eqs. 17–26).
- Both reduce to the smooth-insert losses of Nusinovich et al. 1994 as d → 0 or slot width
  L → 0 (Eqs. 27–33).
- The point: even where SIM's validity condition holds, the local field at the corrugated
  surface carries higher spatial harmonics, so SIM's loss *density* can be off, in either
  direction.

## Numerical example: the FZK 165 GHz TE31,17 coaxial cavity

Q_dif 1866, 2.2 MW generated, σ 5.7e7 S/m (ideal room-temperature copper), insert radius
7.51 mm. Slot depth and width are not given in the text.

| kW/cm² | Middle (|f| = 1), SIM | SIE | Left, |f| = 0.5, SIM | SIE | Right, |f| = 0.5, SIM | SIE |
|---|---|---|---|---|---|---|
| top | about 0 | 0.007 | about 0 | 0.003 | about 0 | 0.004 |
| side | 0.027 | 0.015 | 0.012 | 0.007 | 0.002 | 0.001 |
| bottom | 0.053 | 0.026 | 0.024 | 0.012 | 0.004 | 0.002 |
| period average | 0.065 | 0.038 | 0.029 | 0.018 | 0.005 | 0.003 |

- SIE gives about 0.6 of SIM's average loading here. In general (Fig. 2) SIE is lower for
  shallow slots (d below 0.2 mm in this example), higher for d about 0.22–0.32 mm, and lower
  again near λ/4; it is much lower for narrow slots (Fig. 3).
- **Consequence claimed:** the insert radius could go from 7.51 to 7.71 mm: SIM would give
  0.065 → 0.142 kW/cm² (over the 0.1 kW/cm² limit), SIE 0.038 → 0.082 kW/cm². The thicker
  insert lowers Q of TE31,17 only from 1866 to 1799, but that of the parasitic TE30,18 from
  1731 to 1530.

## MUGS check (2027-01-01)

The paper gives only Q and insert radius, so the cavity is guessed: R_0 27.361 mm (χ'31,17 at
165 GHz), 18 mm midsection (the length in NOTES_AIRILA_2001.md), 3° tapers (15 mm in, 20 mm
out), 4 mm centred roundings, insert tapered −1° about the centre, 0.38 mm slots at fill 0.5
(Iatrou 1996's design values).

| | TE31,17 Q, R_i 7.51 → 7.71 mm | TE30,18 Q | Ratios |
|---|---|---|---|
| Paper | 1866 → 1799 | 1731 → 1530 | 0.964 / 0.884 |
| MUGS, 0.38 mm slots, 4 mm roundings | 1917 → 1768 | 1607 → 1352 | 0.922 / 0.841 |
| MUGS, sharp corners | 2284 → 2097 | 1900 → 1588 | 0.918 / 0.836 |
| MUGS, smooth insert | 2244 → 2436 | 3169 → 4378 | 1.086 / 1.381 |

- With the corrugated insert MUGS has the right direction and roughly the size: both modes
  lose Q as the insert thickens, TE30,18 about three times as much as TE31,17. MUGS's drops are
  a little larger (8 and 16 percent against 4 and 12). The absolute Q (1917 against 1866) is
  close, but that depends on the guessed tapers and roundings.
- With a smooth insert the trend reverses, which is Iatrou's point about corrugation.
- MUGS's label TE30,18 is assumed to be the paper's; with corrugation at C about 3.6 the labels
  can differ (NOTES_FEUERSTEIN_2023.md), not checked here.
- **Groove losses are not in MUGS:** `coax.ohmic_q` (Franck B.32) treats the insert as a smooth
  surface, so it has neither SIM's slot losses (Iatrou 1996 Eqs. 9–15) nor SIE's correction.

## For MUGS

- New TODO item: insert loading with the slot losses (SIM, Iatrou 1996 Eqs. 9–15, with
  Avramides 2004's correction), checked against Table I's SIM column (0.065 kW/cm² average at
  mid-cavity). SIE is a second step, or a stated factor (about 0.6 here) with its limits.
- The Q pair 1866 / 1799 (and 1731 / 1530) is a sensitivity check for `coax` once the real
  165 GHz cavity geometry is found (Piosczyk et al., IEEE TPS 32, June 2004, "165 GHz coaxial
  cavity gyrotron — last results", the paper's ref. 1).
