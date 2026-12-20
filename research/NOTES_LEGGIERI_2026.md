# Notes on Leggieri et al. 2026

**Citation key:** `leggieri2026th1511`

A. Leggieri, K. A. Avramidis, F. Bouquey, I. Chelis, L. Delpech et al.
(22 authors; Thales, NKUA, CEA, KIT), *THALES TH1511 105 GHz 1 MW CW
Industrial Gyrotron: A New ECRH Power Source for the WEST Fusion Reactor*,
27th IEEE IVEC, Monterey 2026, pp. 11–12. Read as the KITopen postprint
(2 pages). © IEEE, personal use only: these notes paraphrase. Catalogue
entry: `th1511` in `data/gyrotrons.toml`. Companion design paper:
`delpech2023west105`.

First pass: Nate uploaded 2026-12-20; notes by Claude the same day.

## What it adds

The first **measured** results for the TH1511, the design of which is in
Delpech et al. 2023 (Table 1 there).

- **Build and factory tests.** Prototype built late 2023 to early 2024 at
  Thales (Vélizy). Diode MIG; a superconducting magnet with separately
  controlled gun and cavity coils, used to tune beam radius and α. High-voltage
  conditioning to 90 kV cathode, 35 kV body.
- **Short-pulse tests at KIT FULGOR** (calorimetric power, heterodyne
  frequency, IR beam imaging):
  - 1 ms, collector not depressed: stable TE₋₂₀,₈ at **104.984 GHz**
    (design 104.92 GHz); about **1.2 MW at 50 A, 30 %**; about **35 % at
    40 A**. The gun-coil current (−9.73 to −8.73 A) was the main tuning
    knob, changing radius and α together.
  - 3 ms, depressed collector (to fit WEST's supply limits): body voltage
    26 kV, 40 A, main coil 59.77 A → **1.1 MW**; main coil 59.45 A →
    **about 46 % at 1 MW**.
  - Output beam: Gaussian purity above 96.6 %, waist about 20 mm.
- **Figures 2–4** are the benchmark data: output power and efficiency
  against accelerating voltage (about 74–86 kV) for several beam currents,
  with and without depression, and power and efficiency against main-coil
  current (59.45–59.67 A).
- Campaign continues at CEA towards long pulses and CW.

## Comments (Claude)

- **Inconsistencies.** The text gives 1.2 MW at 50 A and 30 %, and 35 % at
  40 A; the Fig. 2 legend lists 38, 43, 49 and 50 A, and the conclusions say
  "1.2 MW at 35 % without depression", which neither the text nor the
  figure shows at one operating point. 1.2 MW at 50 A and 30 % implies
  about 80 kV. The catalogue keeps the text's numbers with notes.
- **The tests ran above the design voltage**: Figs. 2–3 go to about
  85–86 kV accelerating voltage, against 78 kV in the WEST design (whose
  supply limits the cathode to −55 kV; with a 26 kV body that is 81 kV).
- **Still missing for MUGS:** cavity profile, beam radius, α (and its
  spread), gun geometry, the magnetic field per coil current. Without these
  MUGS can check only the cutoff/frequency and detuning. The TH1511 stays
  a "measured results, design unknown" tube; the EU 170 GHz 1995 design
  (`eu170-1995`) remains the most complete full-chain benchmark.
- **Useful later:** power and efficiency against voltage and current are
  what a calibrated MUGS-3/K0 run would be compared with, once the
  cavity and beam are known (perhaps from KIT/NKUA theses or a fuller
  journal paper).
- Its ref. 2 reports test results of the TH1507U (W7-X 1.5 MW), added to
  the inbox as `leggieri2025th1507u`.

## Gyrotron data in this source

`th1511`: measured frequency, power, efficiencies and Gaussian purity;
design operating point is in `delpech2023west105`.
