# Notes on Pagonakis et al. 2017: magnetic field profiles for gyrotron experiments

**Citation key:** `pagonakis2017magnetic`

I. Gr. Pagonakis, K. A. Avramidis, G. Gantenbein, T. Rzesnicki, A. Samartsev, J. Jelonnek
(KIT), "Magnetic field profile analysis for gyrotron experimental investigation", *Phys.
Plasmas* 24, 033102 (2017), doi:10.1063/1.4977460.
- **Licence:** AIP, all rights reserved. These notes paraphrase and use the values as
  data.
- **Read in full:** 10 pages, 2026-12-31. Figs. 5, 6 and 7 were read as images.

## Why it was wanted

To see how KIT works out the field in the cavity from the coil currents, for the
field-offset questions at MIT, FZK and W7-X. **It does not calibrate the field against
measurement.** It takes the field from the coils and their currents (on-axis expressions,
Eqs. 1–6) and is about choosing profiles.

## Content

- **Fields from coils:**
  - the on-axis field of a solenoid (Eqs. 2–3);
  - off-axis components and flux by series expansion in its derivatives (Eqs. 4–6);
  - coils wired to power supplies through a connectivity matrix (Eqs. 7–9; Oxford
    Instruments magnet: two main coils, a backing coil, two gun coils, four supplies).
- **Profiles by constraint (Eqs. 10–17).** Fix three beam quantities and solve for the
  supply currents:
  - the cavity field;
  - the beam radius in the cavity, by flux conservation from the emitter;
  - the field angle φB at the emitter.
  With four supplies one degree of freedom is left, so equivalent profiles exist.
- **Depression in short pulses (Eqs. 21–22):** V_d = I/(2π ε0 v∥) ln(rc/rb), the same
  formula MUGS uses.
- **The EU 170 GHz short-pulse prototype at the low-voltage point** (6.69 T, 9.5 mm,
  φB −2°):
  - Two equivalent profiles (Table I: very different supply currents) give the same beam
    by Ariadne (Table II) and the same measured power, frequency and efficiency against
    voltage (Fig. 7).
  - One profile forms a 5 kV potential well behind the gun, with poor voltage stand-off;
    the other does not.
- **Beam by Ariadne at 76.6 kV, 45 A (Table II):**

  | | Unneutralised (start-up) | Neutralised |
  |---|---|---|
  | α | 1.54 / 1.59 | 1.31 / 1.34 |
  | Spread δβ⊥ | 1.92 / 1.86 % | 1.65 / 1.60 % |
  | Beam voltage | 69.27 / 69.08 kV | 76.60 kV |
  | Thickness | 0.30 mm | 0.30 mm |

- **Operational maps (Figs. 9–11)** over beam radius 9.3–9.7 mm and φB −3 to 2°:
  - Above φB −1°, TE33,9 cuts the voltage short before the nominal value.
  - The best power, about 1 MW and 29 percent, is where stray radiation is lowest.

## Fig. 7 against MUGS (2026-12-31)

**Data:** `data/reference/pagonakis2017_fig7.csv`, read by eye from Fig. 7, both profiles.
- Accelerating voltage 65–78 kV.
- Current rising from about 43 to 47 A with voltage (Schottky effect).
- Output 0.3–1.05 MW; frequency 170.186 falling to 170.069 GHz.

**Set-up:** MUGS-3, slow electrons, the cavity of `jelonnek2013ppps` (digitised), uniform
6.69 T, beam radius 9.5 mm, spread 1.8 percent.
- The current follows the fitted line.
- The depression is from Eq. 21 at each point: 6.8 kV with α 1.31, 7.6 kV with α 1.55.
- The output is taken as 0.9 times the generated power, KIT's 10 percent internal loss.
- Script: `mugs_scratch/egyc_sweep.py`, not committed.

| Va (kV) | Measured (approx., A and B) | MUGS, α 1.31 | MUGS, α 1.55 | Measured f (GHz) | MUGS f, α 1.31 |
|---|---|---|---|---|---|
| 66 | about 325 kW | 240 | none | 170.184 | 170.409 |
| 68 | about 400 | 339 | none | 170.176 | 170.382 |
| 70 | about 505 | 467 | none | 170.172 | 170.355 |
| 72 | about 640 | 626 | 300 | 170.157 | 170.330 |
| 74 | about 830 | 791 | 533 | 170.130 | 170.305 |
| 76 | about 950 | 948 | not converged | 170.095 | 170.279 |
| 77.8 | about 1030 | 1086 | 1090 | 170.069 | 170.257 |

- **Power, α 1.31** (KIT's neutralised value; the design α is 1.3):
  - MUGS is within about 6 percent from 70 to 78 kV;
  - 15 percent low at 68 kV and 26 percent low at 66 kV.
  - This is the late-onset pattern again, but much milder than at the FZK coaxial tube
    (NOTES_RZESNICKI_2010.md).
- **Power, α 1.55** (Ariadne's value for an unneutralised beam, which a short pulse should
  have):
  - MUGS-3 finds no oscillation at 6.69 T below 72 kV.
  - At 76 kV the self-consistent solve did not converge, although the branch runs down to
    6.642 T with up to 1.42 MW at its end.
  - So with the gun-code α, MUGS starts late; with α near 1.3 it follows the measurement.
    That fits either a lower real α or MUGS's late onset with correct inputs.
    - KIT's own comparison (`pagonakis2015egyc` Fig. 9) used the Ariadne beam and matched.
- **Frequency:**
  - MUGS is 170–225 MHz above the measurement throughout.
  - It falls by 152 MHz over the sweep against about 115 MHz measured.
  - A 0.02 mm change in the digitised radius moves the frequency by 0.2 GHz. But the cold
    frequency matches KIT's 170.23 GHz within 12 MHz, so the offset is between design and
    tube, not only digitising. KIT's short-pulse tests also ran below the design frequency
    (170.17 GHz at the nominal point, `pagonakis2015egyc`).

## For MUGS

- **The EGYC short-pulse sweep is a new validation case** once the preset has its cavity
  (`jelonnek2013ppps`): six to eight points with current, voltage, power and frequency.
- **What the α question needs:** KIT's α against voltage, or EURIDICE's curve in
  `pagonakis2015egyc` Fig. 9. That would show whether KIT matches with α about 1.55.
