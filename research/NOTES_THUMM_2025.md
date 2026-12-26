# Notes on Thumm 2025 (State-of-the-Art of High-Power Gyro-Devices)

**Citation key:** `thumm2025stateoftheart`

M. Thumm, "State-of-the-Art of High-Power Gyro-Devices: 2025 Update of
Experimental Results," *J. Infrared Millim. Terahertz Waves* 46, 35 (2025),
doi 10.1007/s10762-025-01042-y. 154 pages; received 27 February 2025,
published 23 May 2025.

**Licence:** CC BY 4.0, so tables may be reproduced with attribution. The
2023 KIT report it replaces was CC BY-SA 4.0.

**Replaces** the 2023 KIT report (`thummStateoftheArtHighPowerGyroDevices2024`,
KIT Scientific Reports 7765) and the 1995 update (`thumm1996stateoftheart`,
FZKA 5728). Every catalogue value cited to the 2023 report was checked
against this one (2026-12-26), and the citations were moved to it.

**How it was read (2026-12-26):**

- The abstract.
- Tables 3–9 (gyrotron oscillators for plasma heating, coaxial, SDC,
  step-tunable and multi-frequency tubes), read as page images. The tables
  are rotated, so the extracted text is not usable.
- Table 14 (second harmonic).
- Not read: Table 2 (5–95 GHz), Tables 10–13 (windows), Tables 15–34
  (high-harmonic, technological, relativistic and quasi-optical gyrotrons,
  CARMs, amplifiers, gyro-BWOs), and most of the prose.

Table numbering follows the 2025 update. Table 5 is short-pulse coaxial
tubes and Table 6 is tubes with a single-stage depressed collector (SDC).

## What it is and what it is not

A worldwide summary of measured gyrotron results. Each row gives
institution, frequency, cavity and output mode, power, efficiency (with or
without an SDC) and pulse length.

**It has no geometry, beam, voltage or field data.** For MUGS it is a map
of what exists and of the measured performance to aim at, not a source of
benchmark inputs.

## Changes against the 2023 update (catalogue updated)

- **`egyc-170-te32-9`:** the longest pulse is 1580 s, up from 1570 s. The
  long-pulse powers are 1.02, 0.96 and 0.70 MW for 100, 1000 and 1580 s, at
  41/38/41 percent with SDC (Tables 4 and 6). The 2023 update had 0.96, 0.56
  and 0.47 MW for 1000, 485 and 1570 s.
- **`qst-170-te31-11`:** the longest pulse is now 1000 s in both Table 4
  (1.23/1.05 MW, 2/1000 s) and Table 8 (1.2/1.0 MW, 5/1000 s). The 2023
  update had 2000 s in Table 8. `pulse_length_measured_max_s` goes from 2000
  to 1000.
- **`th1507u`** (140.3 GHz TE28,10, IPP-KIT-Thales): 1.6, 1.3 and 1.2 MW at
  47/46/45 percent (SDC) for 1 ms, 180 s and 580 s (Tables 4 and 6). The
  abstract gives 1.3 MW for 3 min and 1.2 MW for 6 min, so the 1.2 MW pulse
  is 580 s in the tables and 360 s in the abstract. The catalogue takes the
  tables' 580 s, with the disagreement noted. The 2023 update had 1.7/1.5 MW
  at 1 ms.

Checked and unchanged:

| Entries | Table |
|---|---|
| `th1507`, `cpi-140-te28-7`, `cpi-170-te31-8`, `qst-170-te31-8`, `qst-170-te31-12`, `nifs-154-te28-8`, `gycom-140-te22-8`, `gycom-170-te25-10`, `gycom-170-te28-12` | 4 and 6 |
| `qst-110-te22-6` | 3 |
| `qst-3f-138`, `tcv-dual` | 8 |
| `fzk-coax-170`, `kit-coax-165`, `fzk-coax-140` | 5 and 9 |

## Inconsistencies inside the report (still there)

- **CPI 140.2 GHz tube:** TE28,7 in Table 4, TE27,8 in Table 6. Settled as
  TE28,7 by the design radius (`tests/test_mugs0.py`).
- **GYCOM 140 GHz TE22,8:** the longest pulse is 3000 s in Table 4 and
  1000 s in Table 6.
- **GYCOM 170 GHz TE28,12:** the middle pulse is 2.3 s in Table 4 and 2.5 s
  in Table 6.
- **GYCOM 170 GHz TE25,10:** 57 percent (Tables 4 and 6) against 58 percent
  (Table 8) at 0.96 MW, 1000 s.
- **TH1507U:** 1.2 MW for 580 s (tables) against 6 min (abstract).
- **KIT/EGYC 170 GHz coaxial (`fzk-coax-170`):** the abstract gives 2.2 MW
  at 48 percent; the tables give 2.2 MW at 30 percent without depression
  (Table 9) and 2.1 MW at 48 percent with SDC (Table 5), both in 1 ms.
- **KIT 165 GHz coaxial:** Table 5's "(dual-beam output)" and "(single-beam
  output)" labels sit between rows. Which rows they belong to is read as in
  the catalogue notes, but it is not certain.

## Highlights from the abstract

- **IPP-KIT-Thales 140 GHz (W7-X):** 1.3 MW for 3 min at 97.5 percent
  Gaussian purity and 47 percent. The 1 MW version runs up to 30 min, with
  PLL frequency stabilisation.
- **QST-Canon 170 GHz ITER prototype:** 1 MW, 800 s at 55 percent; energy
  record 2.88 GJ (0.8 MW, 60 min, 57 percent).
- **Russian 170 GHz ITER gyrotron:** 0.99 MW for 1000 s at 57 percent
  (1.2 MW, 100 s, 53 percent). First injection locking of a very-high-order
  170 GHz, 1 MW gyrotron by a 20 kW PLL-stabilised master gyrotron, in short
  pulses.
- **SPbSTU 74.2 GHz, 100 kW:** a 4-stage depressed collector at 72 percent.
- **KIT 2 MW, 170 GHz coaxial prototype:** 2.2 MW at 48 percent and 96
  percent Gaussian purity in 1 ms; up to 50 ms.

## Next steps for MUGS

The same as for the 2023 update: the tubes listed here become benchmarks
only once a primary paper gives their cavity and beam. The SPbSTU
multi-stage collector (72 percent) is a reference point for a future
multi-stage collector model; its primary source is not yet in the
bibliography.
