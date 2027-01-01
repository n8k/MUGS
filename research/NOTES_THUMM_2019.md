# Notes on Thumm, Denisov, Sakamoto and Tran 2019: high-power gyrotrons for ECH&CD (review)

**Citation key:** `thumm2019review`

M. K. A. Thumm (KIT), G. G. Denisov (IAP), K. Sakamoto (QST), M. Q. Tran (SPC/EPFL),
"High-power gyrotrons for electron cyclotron heating and current drive", *Nucl. Fusion*
59, 073001 (2019), doi:10.1088/1741-4326/ab2005.
- **Licence:** read from the accepted manuscript, © EURATOM 2019, CC BY-NC-ND 3.0 after
  the 12-month embargo. These notes paraphrase and use values as data; figures reproduced
  from other publishers keep their own copyright.
- **Read in full:** 50 pages, 2026-12-31, from the text layer; the tables are in the text.
  Figures were not needed for values (none gives numbers beyond the text).

## What it is

A review of megawatt fusion gyrotrons to 2018: interaction principle, components (MIG,
beam tunnel, cavity, launcher, diamond window, single-stage depressed collector, sweeping,
magnets, loads), the ITER, W7-X, LHD, EAST, KSTAR, JT-60SA, AUG, DIII-D, TCV and GAMMA 10
tubes, and future work (DEMO frequencies, multi-frequency and step-tunable tubes, coaxial
cavities, injection locking, multi-stage collectors, fast mode recovery, RAMI). Its
successor, `thumm2025stateoftheart`, is already the catalogue's main survey source.

## Values used or checked

- **Velocity spread (§3.1):** measured spreads δv⊥ = (v⊥max − v⊥min)/2v⊥ of 15–30 percent,
  equivalent to 6–12 percent rms (Kuftin 1999). So the half range is about 2.5 times the
  rms. This is a third convention next to MUGS's rms and IAP's 1/e full width
  (NOTES_ZAVOLSKY_2006.md: rms = 0.354 times it).
  Kuftin 1999 read 2027-01-01 (NOTES_KUFTIN_1999.md): its δv⊥ is the 10–90 percent width
  over the median (2.56 times rms for a Gaussian), which is where the 2.5 comes from.
- **Cavity:** the exact frequency is about 250 MHz above cutoff for Q about 1000 at
  170 GHz; diffractive Q of modern tubes 1000–1500; peak wall loading 2–2.5 kW/cm², with
  0.1–0.25 percent frequency down-chirp from thermal expansion. Beam thickness should be
  below about λ/5.
- **Table 1, ITER tubes:**

  | | JA | RF | EU |
  |---|---|---|---|
  | Mode | TE31,8 / TE31,11 | TE25,10 | TE32,9 |
  | Cavity radius | 17.9 / 20.87 mm | 17.77 mm | 19.24 mm |
  | Beam radius | 9.13 mm | 7.4 mm | 9.5 mm |
  | Gun | triode | diode | diode |
  | "Beam energy" | 72 keV | 70 keV | 72 keV |
  | Depression | 30 kV | 27.5 kV | 25 kV |
  | Current | 43 A | 42 A | 45 A |
  | Emitter radius | 46.5 mm | 41.5 mm | 53.5 mm |
  | Result | 1 MW 800 s 55 percent (0.8 MW 3600 s 57) / 1 MW 300 s 46 percent | 1 MW 1000 s 54 percent (1.2 MW 100 s 53) | 0.8 MW 180 s 38 percent |

  The eigenvalues it lists give 170.02 GHz (TE25,10 at 17.77 mm) and 170.03 GHz (TE32,9
  at 19.24 mm) cutoffs (MUGS check).
- **Table 2, W7-X:** EU (TH1507 type) cavity radius 20.48 mm, straight section 14.5 mm,
  beam radius 10.1 mm, "diffractive Q" 1100, TE28,8, 81 keV, 40 A, depression 27–30 kV,
  0.92 MW for 1800 s at 44 percent, 1.02 MW for 360 s at 43 percent. CPI: TE28,7, cavity
  radius 19.26 mm, straight section 16.46 mm, beam radius 10.1 mm, Q 1200, 80 keV, 40 A,
  depression 20 kV, 0.9 MW for 1800 s at 36 percent; internal diffraction loss 4 percent.
- **QST TE31,8 hard excitation (Fig. 11):** reducing the field from the operating point the
  tube stays in TE31,8 down to 6.642 T, then jumps to TE30,8; raising the field again,
  TE30,8 holds to 6.7 T. The best point lies deep in the hard-excitation zone, reached by
  controlling field and anode voltage (Fig. 12, 72.5 kV, 30 A).
- **Other tables:** TCV dual-frequency design (Table 3: TE17,5 83.91 GHz and TE26,7
  126.16 GHz, 78 keV, 40 A, α 1.3, 3.31 and 4.98 T, 35 and 41 percent electronic); IAP
  250 GHz TE19,8 (Table 5: radius 9.34 mm, length 10 mm, beam radius 3.93 mm, 55 kV,
  12 A, 9.6–9.7 T; 200 kW at 249.74 GHz, 12.5 A, 9.625 T); QST four-frequency tube
  (Table 6: TE37,13/31,11/25,9/19,7, beam radius 9.10–9.25 mm, α 1.32–1.35); KIT step-
  tunable D-band tube (Table 7: 11 modes 111.6–169.2 GHz, 0.83–1.21 MW, 24–41 percent
  without SDC, 3 ms).
- **KIT 170 GHz 2 MW coaxial (Fig. 36):** KIT's self-consistent multimode code with 6
  percent rms spread matches the measured power against voltage when about 5 percent of
  the generated power is taken as lost inside the tube.

## Catalogue changes (2026-12-31)

- `cpi-140-te28-7`: beam radius 10.1 mm, straight section 16.46 mm, Q 1200 (Table 2).
- `gycom-170-te25-10`: 70 kV, 42 A, body voltage 27.5 kV, beam radius 7.4 mm, diode gun,
  emitter radius 41.5 mm, cavity radius 17.77 mm (Table 1 and §4.1.3).
- `egyc-170-te32-9`: cavity radius 19.24 mm, emitter radius 53.5 mm (Table 1).
- `th1507` note: the review's "diffractive Q 1100" is the self-consistent Q in
  `gantenbein2011w7xprogress`; the preset's 855 is cold.
- Table 1's "electron beam energy" is taken as the accelerating voltage: the review lists
  W7-X's 81 kV accelerating voltage the same way.

## For MUGS

- Nothing new in physics. The spread conventions (half range, 1/e full width, rms) are the
  main thing to keep straight when reading catalogue spreads.
- The QST TE31,8 hard-excitation hysteresis (6.642 to 6.7 T) would be a MUGS-4 test if a
  cavity profile for that tube turns up.
