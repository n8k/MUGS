# Notes on Avramidis et al. 2023: parasitic backward waves in the cavity

**Citation key:** `avramidis2023backward`

K. A. Avramidis, A. Marek, I. Chelis, Z. C. Ioannidis, L. Feuerstein, J. Jelonnek,
M. Thumm, I. Tigelis (University of Athens, KIT IHM), "Simulation of parasitic
backward-wave excitation in high-power gyrotron cavities", *IEEE Trans. Electron Devices*
70(4), 1898–1905 (April 2023), doi:10.1109/TED.2023.3242216.
- **Postprint on KITopen**, doi:10.5445/IR/1000156180 (KITopen licence, published
  14.05.2024). These notes paraphrase and use the values as data.
- **Read in full:** 8 pages, 2026-12-31; Figs. 1–5 and Tables I–IV read as images.

## Content

- **Claim:** RF parasitics 5–15 percent below the operating frequency can come from
  backward waves excited in the cavity itself, besides the beam tunnel and after-cavity
  interaction. The three-wave effect cannot explain them in high-order modes (the lower
  satellite is only 2–3 percent below).
- **Method:** EURIDICE multimode, time-dependent, trajectory approach with a floating
  carrier (`avramidis2015interaction`), all field components, simulating spacer plus
  three-section cavity; 161 and 202 TE modes with cold frequencies 75–105 percent of
  nominal and coupling at least 70–75 percent of the operating mode's.
- **W7-X 1 MW TE28,8** (78 keV, 46 A, 5.56 T, beam radius 10.1 mm, 3 percent guiding-
  centre spread, 5 percent rms α spread ≈ 3 percent in v⊥; cavity radius 20.48 mm,
  midsection 14.5 mm):
  - α 1.1–1.3: single mode, as the single-mode run (about 1.3 MW);
  - α 1.4 and 1.5: TE23,7 at 125.8 and 126.1 GHz, 10 and 18 kW, costing 9 and 22 percent
    of the operating mode's power;
  - Table I: cyclotron frequency 132.3–135.0 GHz along the geometry; cutoff at the input /
    midsection 197.8 / 140.0 GHz (TE28,8) and 165.9 / 117.4 GHz (TE23,7); cold frequencies
    140.2 and 117.6 GHz.
- **W7-X 1.5 MW TE28,10** (80 keV, 55 A, 5.56 T, 10.1 mm, nominal α 1.2, 3.6 percent
  guiding-centre spread, 5 percent rms α spread): counter-rotating TE−24,10 at
  131.9–132.1 GHz from α 1.2 (2.5 kW, −8 percent), at α 1.3 and 1.4 (6–7 kW, −29 and
  −39 percent), with the satellites TE27,10 and TE29,10. Consistent with the tests, which
  needed α below 1.2 and saw parasitics at 130–134 GHz.
- **Mechanism (Fig. 3):** the backward wave oscillates about 7 (TE23,7) or 2 percent
  (TE−24,10) above its midsection cutoff, so it reaches into the downtaper and spacer,
  where it reflects at cutoff (standing wave). It works on the beam before the operating
  mode does and leaves about 2.5 percent rms energy spread by the start of the main
  interaction, against design values of 0.01–0.1 percent. That costs 3.5 points of
  efficiency (9 percent) at under 1 percent of the operating power.
- **Velocity spread (Figs. 4–5):** 10 percent rms in α (6–7 percent in v⊥) leaves only weak
  parasitics at α 1.5; 20 percent rms (12–14 percent in v⊥) removes them in the 1 MW tube,
  at the cost of some efficiency. A deliberately larger spread could be a remedy.
- **Modelling requirements (§III.A):** a much wider mode list; the spacer in the domain;
  fine axial steps; the transverse RF magnetic field (the backward waves are far from
  cutoff); a carrier near the actual frequency (EURIDICE's floating carrier); the single
  Graf term after gyro-averaging may be in error when ω differs from Ω_c by up to 7
  percent; and the envelope may change during the transit over the longer domain.
- **Validation (Tables III–IV):** two-mode runs against simpleRick (3-D PIC electrons,
  slow-variable field):

  | Tube, α | Operating power, EURIDICE / simpleRick | Parasitic power | Parasitic frequency |
  |---|---|---|---|
  | 1 MW, 1.3 | 1308 / 1274 kW | 0 / 0 | – |
  | 1 MW, 1.4 | 1280 / 1033 | 8 / 10 | 125.9 / 125.7 GHz |
  | 1 MW, 1.5 | 1151 / 1078 | 14 / 15 | 126.1 / 126.0 |
  | 1.5 MW, 1.2 | 1817 / 1824 | 2 / 2 | 131.9 / 131.9 |
  | 1.5 MW, 1.3 | 1384 / 1498 | 7 / 6 | 132.0 / 131.9 |
  | 1.5 MW, 1.4 | 1152 / 1309 | 8 / 8 | 132.1 / 132.1 |

  Frequencies within 0.2 percent, powers within about 20 percent.

## MUGS check (2026-12-31)

MUGS-1 on the `th1507` cavity (20.48 mm, 14.5 mm midsection, 2.5° downtaper; the spacer
is not in the preset): TE28,8 140.201 GHz, Q 854; TE23,7 117.640 GHz, Q 652; midsection
cutoffs 140.02 and 117.44 GHz. All match Table I (140.2, 117.6; 140.0, 117.4).

## For MUGS

- **MUGS-4 would miss this as set up:** its competitors are at most 8 modes within
  3 percent in cutoff eigenvalue (`chain.competitor_candidates`, COMP_BAND 0.03; TE23,7 is
  16 percent below), the domain has no spacer, and it uses the single Graf term and no transverse
  RF magnetic field. The floating carrier is already there (NOTES_MUGS4.md).
- **A test case:** the `th1507` cavity has TE23,7 right (above). With the spacer and a
  two-mode run at α 1.4–1.5, MUGS-4 could be compared with Table III.
- **Another reading of high-α losses:** at α 1.4–1.5, which ESRAY gives for the W7-X
  experiments (`samartsev2011beamtunnel`), part of the measured shortfall could come from
  energy spread put on the beam by a weak backward wave, not from the cavity interaction.
