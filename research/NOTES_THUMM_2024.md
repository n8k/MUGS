# Notes on Thumm 2024 (State-of-the-Art of High-Power Gyro-Devices)

**Citation key:** `thummStateoftheArtHighPowerGyroDevices2024`

M. Thumm, *State-of-the-Art of High-Power Gyro-Devices – Update of
Experimental Results 2023*. KIT Scientific Reports 7765, KIT Scientific
Publishing 2024, doi:10.5445/KSP/1000164947. 164 pages.

**Licence:** the text is CC BY-SA 4.0 (cover CC BY-ND), so tables may be
reproduced with attribution and must keep the same licence.

**How it was read (2026-12-21):**

- Tables 2–9 (gyrotron oscillators for plasma heating) were read from the
  extracted text.
- Table 4's page was checked as an image; the text matched.
- Prose near the tables was searched for named tubes.
- Tables 10–34 were not read: windows, technological and relativistic
  gyrotrons, CARMs, gyroklystrons, gyro-TWTs and gyro-BWOs.

## What it is and what it is not

An annual worldwide summary of measured gyrotron results. Each row gives
institution, frequency, cavity and output mode, power, efficiency (with or
without a single-stage depressed collector, SDC) and pulse length.

**It has no geometry, beam, voltage or field data.** For MUGS it is a
map of what exists and the measured performance to aim at, not a source of
benchmark inputs. Every tube it names still needs a primary paper for its
cavity and beam.

## Used in the catalogue (`data/gyrotrons.toml`)

Cross-checks and updates to existing entries:

- **`th1507`**: measured 1.0 MW at 50 % (SDC) for 12 s, and 0.92 MW at 44 %
  for 1800 s.
- **`th1507u`**: the report gives 1.7 MW and 1.5 MW (43 % and 45 %) for 1 ms
  in Table 4, but only 1.5 MW in Table 5. The 1.7 MW is not in Ponomarenko
  2024, so it is only noted.
- **`fzk-coax-170`**: later experiments on the same pre-prototype reached
  2.2 MW at 30 % (Table 9), and 2.1 MW at 48 % with an SDC (Table 5), all
  1 ms. 2.1 MW and 1.5 MW at 11 ms and 35 ms. This replaces the 2007 values
  of 1.15 MW and 20 %. Rześnicki et al. 2010 is the primary source.
- **`tcv-dual`**: 0.97 MW at 84 GHz and 1.03 MW at 126 GHz, both 31 %,
  1.1 s and 1.2 s. It confirms TE17,5 at 84 GHz.
- **`fzk-coax-140`**: agrees with Kern 1996.

New entries, all `basis = "measured"`, performance only:

| id | Tube | Best power | Longest pulse |
|---|---|---|---|
| `egyc-170-te32-9` | EGYC/Thales 170 GHz TE32,9 | 1.5 MW (1 ms) | 0.47 MW, 1570 s |
| `qst-170-te31-8` | QST/Canon 170 GHz TE31,8 (the report calls it the Japan 1 MW ITER gyrotron) | 1.3 MW (3 ms) | 0.8 MW at 57 %, 3600 s |
| `qst-170-te31-11` | QST four-frequency, 104/137/170/203 GHz | 1.23 MW | 0.6 MW, 1000–2000 s |
| `qst-3f-138` | QST three-frequency, 82/110/138 GHz | 1.9 MW (1 s) | 1.0 MW, 100 s |
| `gycom-170-te25-10` | GYCOM 170 GHz TE25,10 | 1.2 MW | 0.96 MW at 57 %, 1000 s |
| `gycom-170-te28-12` | GYCOM 170 GHz TE28,12 | 1.75 MW (0.1 s) | 1.2 MW, 500 s |
| `gycom-140-te22-8` | GYCOM 140 GHz TE22,8 | 1.7 MW (0.1 ms) | 0.7 MW, 1000 or 3000 s |
| `cpi-140-te28-7` | CPI 140 GHz | 0.92 MW | 0.9 MW, 1800 s |
| `cpi-170-te31-8` | CPI 170 GHz TE31,8 | 1.0 MW | 0.6 MW, 15 s |
| `kit-coax-165` | KIT 165 GHz coaxial TE31,17 | 2.2 MW (under 10 ms) | short pulses only |
| `nifs-154-te28-8` | NIFS 154 GHz TE28,8 | 1.25 MW | 0.35 MW, 1800 s |
| `mit-110-te22-6` | MIT 110 GHz TE22,6 (3 µs pulses) | 1.4 MW | – |

**What each tube is for is left out.** The report seldom says, apart from
the Japanese ITER tube. Purposes I believe but did not check here (for
example, which tubes are for ITER, JT-60SA, DIII-D or EAST) are not in the
catalogue.

## Inconsistencies inside the report

Recorded in the catalogue notes; check each against a primary source before
relying on it:

- **CPI 140.2 GHz tube:** TE28,7 in Table 4, TE27,8 in Table 5.
- **GYCOM 140 GHz TE22,8:** the longest pulse is 3000 s in Table 4 and
  1000 s in Table 5.
- **GYCOM 170 GHz TE28,12:** the middle pulse is 2.3 s in Table 4 and 2.5 s
  in Table 5. Two efficiencies are given for three powers.
- **QST TE31,11:** Table 4 gives 2, 300 and 1000 s; Table 8 gives 5, 300
  and 2000 s, with slightly different powers.
- **TH1507U:** 1.7 MW and 1.5 MW in Table 4, 1.5 MW only in Table 5.
- **EGYC 170 GHz coaxial (`fzk-coax-170`):** 2.2 MW at 30 % in Table 9, and
  2.1 MW at 48 % (SDC) in Table 5. Both may be right, as different shots.

## Next steps for MUGS

The new entries are candidate benchmarks only once a primary source gives
their cavity and beam. In rough order of usefulness:

- **QST 170 GHz TE31,8.** Long-pulse data, made near Tsukuba, and many
  papers by Sakamoto, Kajiwara and others. The report's reference list has
  them, for example Jpn. J. Appl. Phys. 40, L906 (2001) on the TE31,8 tube
  with a depressed collector.
- **EGYC 170 GHz TE32,9.** The European 1 MW tube; its mode converter is in
  IEEE TPS (ref. list).
- **KIT 165 GHz coaxial TE31,17.** Coaxial, with step tuning across 18
  modes. A good test for a future coaxial solver across many modes.
