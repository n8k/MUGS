# Notes on Rzesnicki et al. 2010: the 2.2 MW record of the FZK coaxial pre-prototype

**Citation key:** `rzesnicki2010record`

T. Rzesnicki, B. Piosczyk, S. Kern, S. Illy, J. Jin, A. Samartsev, A. Schlaich, M. Thumm
(KIT), "2.2-MW Record Power of the 170-GHz European Preprototype Coaxial-Cavity Gyrotron
for ITER", *IEEE Trans. Plasma Sci.* 38(6), 1141–1149 (2010),
doi:10.1109/TPS.2010.2040842.
- **Licence:** IEEE, all rights reserved. These notes paraphrase, use the values as data,
  and do not reproduce figures. Values read off figures are marked approximate.
- **Read in full:** 9 pages, 2026-12-31.

## What it is

The primary source for the record behind `fzk-coax-170`'s measured maximum: 2.2 MW,
30 percent, 1 ms, at 93 kV and 80 A, in TE34,19 at 170 GHz.
- **Fig. 6 is the sweep** that `nusinovich2014gyrotron50` Fig. 23 reproduces
  (`data/reference/nusinovich2014_fig23.csv`). It is the same red points.
- **What this paper adds:** KIT's simulated curve, the internal-loss budget behind
  "10 percent lost", the 6.72 T campaign, and the parasitic oscillations and their fixes.

## Design and set-up (Table I, Secs. I–III)

- **Design:** TE34,19, 170 GHz, 2 MW, 75 A, 90 kV, α about 1.3, 6.87 T, over 50 percent
  with a depressed collector.
- **Same RF parts as the industrial prototype:** the cavity, uptaper, launcher and
  mirrors. The gun and beam tunnel are similar.
- **Magnet:** the FZK superconducting magnet reaches only about 6.7 T. A normal-conducting
  coil wound on the tube around the cavity raises the cavity field to 6.87 T.
- **Gun:** the anode was reshaped to give α 1.3 at 90 kV, 75 A and 6.87 T.
- **Beam tunnel:** a new conical one, with longitudinal slots in the copper rings.
- **Launcher:** new, optimised with a scalar-diffraction method. Gaussian content about
  96 percent, measured both cold and hot.
- **Window:** quartz (the absorption in Table II); later a silicon-nitride Brewster window.

## Measurements

| Case | Values |
|---|---|
| 6.87 T, 80 A, short pulses (Fig. 6) | up to 2.2 MW at 93.8 kV, about 30 percent, no depression; same points as Nusinovich 2014 Fig. 23. TE34,19 kept over the whole sweep; no parasitics near nominal |
| 6.72 T, 71 A, October 2008 (Fig. 4, approximate) | 0.73, 0.83, 0.96, 1.00, 1.08 MW at 69.0, 69.7, 70.3, 71.7, 72.3 kV, then 0.86 MW at 73.7 kV once the beam-tunnel parasitic (152–160 GHz) starts at about 72 kV; efficiency 15–21 percent |
| 6.72 T, 71 A, July 2008 | 1.31–1.36 MW at 74.0 kV, 1.31 MW at 75.7 kV (about 25 percent); the parasitic started about 2 kV later than in October |
| TE28,16 at 141.3 GHz / TE29,16 at 143.3 GHz (Fig. 7) | 1.8 MW at 26 percent / 1.25 MW at 23 percent; limited by conditioning, not by the modes |
| Low-frequency parasitics | 265 and about 332 MHz from a radial step on the insert near the cathode end, removed by smoothing the step and an Eccosorb absorber round the gun; a separate 112 MHz oscillation at about 60 kV and over 50 A, harmless, origin unknown |

**Losses calculated for the nominal mode (Table II):**

| Loss | Percent |
|---|---|
| Ohmic, cavity and uptaper | 2.2 |
| Uptaper mode conversion | 0.2 |
| Launcher: Ohmic | 1.8 |
| Launcher: reflection | 0.3 |
| Launcher: stray | 0.7 |
| Mirrors: Ohmic | 0.5 |
| Mirrors: diffraction | 1.1 |
| Quartz window: absorption | 3.3 |
| Quartz window: reflection | 0.4 |
| **Total** | **10.5** |

- **Stray radiation in the tube:** 5.7 percent calculated. 3 percent of it is from
  competing cavity modes (TE36, 35, 33, 32,19), which are excited alongside TE34,19 in the
  multimode runs. About 7 percent was measured (±2).

## KIT's simulation in Fig. 6 (approximate)

- **What it is:** the KIT multimode self-consistent code (SELFT), "with the experimental
  data as input", a 5 percent transverse velocity spread, and 10 percent of the
  generated power taken as lost inside the tube.
- **Its curve (green), with that loss applied:**
  - starts at about 76 kV;
  - about 0.6 MW at 80 kV, 0.9 at 84, 1.3 at 88, 1.45 at 90, 1.8 at 92, 1.95 at 93.8;
  - drops to about 1.7 MW near 94.3 kV;
  - TE34,19 is lost near 95.6 kV.
- **It follows the measurements over the whole sweep,** including 75–88 kV.

## MUGS check (2026-12-31, chain 0.9.6)

**Set-up:** the `fzk-coax-170` preset at 6.87 T and 80 A, α 1.3, single mode
(`mugs_scratch/fzk_spread.py`).

| Cathode voltage | Measured | KIT sim. | MUGS, 2.1 % spread (preset) | MUGS, 5 % spread |
|---|---|---|---|---|
| 84 kV | 0.90 | about 0.9 | 0.23 | 0.28 |
| 88 kV | 1.37 | about 1.3 | 0.89 | 0.88 |
| 93.8 kV | 2.22 | about 1.95 | 2.52 | 2.40 |

All in MW at the output.

- **KIT's spread is not why MUGS starts late.** At 5 percent MUGS gains 0.05 MW at 84 kV
  and loses 0.12 MW at the top.
- **So the late onset is MUGS's alone, not the physics model's.** KIT's code, which also
  uses the slow-variable model, reproduces the low-voltage part, and MUGS-3 does not.
- **What still differs between the two runs:**
  - **Multimode against single mode.** KIT's 3 percent stray from competing modes shows
    neighbours oscillating alongside TE34,19.
  - **α and depression.** KIT's run takes them "from the experiment" (probably from the
    gun code at each voltage). MUGS holds α 1.3 and 3.3 kV.
    - A diode gun's falling α would make MUGS later still (NOTES_RUESS_2018.md).
    - This is a triode, and its α against voltage is not given.
  - **Loss.** KIT's 10 percent inside the tube. MUGS takes 3.8 percent from TH1507 for
    the converter and nothing for the window. Table II gives 4.4 percent for launcher
    and mirrors, plus 3.7 for the window.
    - With Table II's losses the MUGS top point would be about 2.4 MW (+9 percent).
    - Loss cannot move the onset.
- **Link to MIT.** At the MIT tube, MAGY's single-mode, no-spread run agrees with
  MUGS-3, and only its triplet run reaches the measured edge (NOTES_CHOI_2004.md). Here
  too the code that matches is multimode. The P3 triplet tests in the TODO (MIT, and this
  sweep) are the way to see whether competition is the common factor.

## For MUGS

- **No catalogue values changed.**
- **Possible later change:** adopt Table II's launcher-and-mirror loss for
  `fzk-coax-170` as `converter_efficiency = 0.956`, and a window loss (quartz; thickness
  not given). That would move the validation row's +7.6 percent to about +3. Left for a
  decision, because it changes a validation row.
- **TODO:** the FZK P3 item gains KIT's curve as the multimode reference.
