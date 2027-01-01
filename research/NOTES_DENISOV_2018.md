# Notes on Denisov et al. 2018: first tests of the IAP/GYCOM 250 GHz TE19,8 gyrotron

**Citation key:** `denisov2018first250ghz`

G. G. Denisov, M. Yu. Glyavin, A. P. Fokin, A. N. Kuftin, A. I. Tsvetkov, A. S. Sedov,
E. A. Soluyanova, M. I. Bakulin, E. V. Sokolov, E. M. Tai, M. V. Morozkin, M. D. Proyavin,
V. E. Zapevalov (IAP RAS, GYCOM), "First experimental tests of powerful 250 GHz gyrotron for
future fusion research and collective Thomson scattering diagnostics", *Rev. Sci. Instrum.*
89, 084702 (2018), doi:10.1063/1.5040242.
- **Licence:** AIP, all rights reserved. Paraphrased, numbers only.
- **Read in full:** 4 pages, 2027-01-01; Fig. 2 read as an image.
- The journal paper for the tube in Fokin's thesis ([@fokin2018phd],
  NOTES_FOKIN_2018.md), which named it as the place to look for the cavity wall.

## What it says

- **Purpose (stated):** prototype source for ECRH/ECCD on DEMO-class reactors and for
  collective Thomson scattering; about 200 kW CW by design.
- **Tube:** TE19,8, cavity radius "about 9.3 mm", sized by the 100 mm warm bore of a
  cryogen-free 10 T JASTEC JMTD-10T100 magnet. Field for maximum efficiency about 9.62 T.
  Diode MIG with LaB6 emitter; internal quasi-optical converter (shaped waveguide,
  quadratic mirror, four flat mirrors, synthesised mirror); BN window 66 mm across, about
  3.1 mm thick for this test (CVD diamond planned for CW). Depressed collector, nominal
  30 kV on the body, **not used** in these tests. An extra gun coil for fine tuning.
- **Design stage:** stable TE19,8 over a wide field range; the counter-rotating TE16,9 is
  the most dangerous competitor, but where start currents are comparable TE19,8 is much
  more efficient, so it wins during the voltage rise. Chosen point 50–60 kV, about 12.5 A
  (IAP self-consistent codes).
- **Measurements (pulses about 45 µs, 10 Hz):**
  - 249.74 GHz at 55 kV, 12.5 A, 9.625 T (wave meter).
  - Power against current at 55 kV (Fig. 2, field not stated): about 200 kW at 12.5 A,
    330 kW at 20 A, efficiency about 30 percent above 10 A.
  - TEM00 content of the output beam at least 98.6 percent (IR camera).

Fig. 2 is the same data as Fokin's Fig. 2.1.12 (`data/reference/fokin2018_fig2-1-12_current.csv`);
read again here, every point agrees with that file within the reading error, so no new CSV.

## MUGS check (2027-01-01)

Hollow eigenvalues at R 9.34 mm, beam 3.93 mm (Fokin's values):

| Mode | χ | cutoff | coupling, relative to TE19,8 |
|---|---|---|---|
| TE19,8 | 48.870 | 249.66 GHz | 1 |
| TE16,9 counter-rotating | 48.371 | 247.11 GHz | 0.72 |
| TE20,8 | 50.139 | 256.14 GHz | 0.98 |
| TE18,8 | 47.595 | 243.15 GHz | 0.90 |

TE16,9 (counter) is the nearest well-coupled mode below the operating one, which fits the
paper's choice of main competitor.

## For MUGS

- **Does not settle the Fokin question.** No wall profile, no field map or field calibration,
  no converter or window loss: the wall/field mismatch in NOTES_FOKIN_2018.md stays open and
  the tube stays out of the catalogue as a benchmark.
- What it adds: the window dimensions (BN, 66 mm, about 3.1 mm), the pulse length and duty,
  the unused 30 kV depression, the competitor, and the "field for best efficiency about
  9.62 T" (Fokin's measured best power is at 9.605 T).
- Remaining source for the wall: EPJ Web Conf. 187, 01006 (2018) was already read and has no
  drawing; a later IAP paper on the CW tests may.
