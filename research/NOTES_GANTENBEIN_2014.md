# Notes on Gantenbein et al. 2014: the step-tunable D-band tube with a diamond Brewster window

**Citation key:** `gantenbein2014stepfrequency`

G. Gantenbein, A. Samartsev, G. Aiello, G. Dammertz, J. Jelonnek, M. Losert, A. Schlaich, T. A. Scherer,
D. Strauss, M. Thumm, D. Wagner (KIT IHM and IAM, IPP Garching), "First operation of a step-frequency tunable
1-MW gyrotron with a diamond Brewster angle output window", *IEEE Trans. Electron Devices* 61(6), 1806–1811
(2014), doi 10.1109/TED.2013.2294739.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-02 through Guy** (6 pages; Tables I–III read from page images).
- Tube: `kit-dband-140-te22-8`, with the 2002 cavity (Borie 2002, 17.96 mm), before the 2015 cavity of
  samartsev2015dband.

## What it reports

- The modular short-pulse D-band tube: built for TE22,6 at 140 GHz (Dammertz 1999), fast step tuning 132–147 GHz
  (Koppenburg 2001), cavity mode changed in 2002 (Borie 2002) for compatibility with the IAP development.
  **The gun is the diode MIG designed and made by IAP, ref. 15 = lygin1997diode.**
- **Table I:** TE22,8 at 140 GHz, 1 MW, 80 kV, 40 A, α 1.4, 5.54 T, 105–143 GHz, pulses under 10 ms. Beam
  currents up to 50 A (52 A for TE23,8) were used.
- **Window:** elliptical CVD-diamond disk 139 × 95 × 1.7 mm, laser cut from a round disk, brazed (Thales) to
  copper cuffs of 50 mm outer and 49 mm inner diameter, unit 206 mm long, uncooled. ε_r 5.67, Brewster angle
  67.2°; reflection below −30 dB for ±1.5°. FE stresses after brazing: up to 137.4 MPa in the diamond (1.4 times a
  round disk; allowed 150 MPa), 103–111 MPa peak in the cuffs.
- **Low power:** TE22,8 mode generator, beam waist target about 12 mm at the disk; TEM00 content 95 percent;
  transmission through the aperture above 99.5 percent.
- **Table II (TEM00 content, experiment / simulation):** ten modes TE19,6 111.6 GHz to TE27,9 165.7 GHz, 85–94
  percent measured, 90.4–93.4 percent simulated for the six design modes. Beam centre shifts at 760 mm:
  TE20,7 −5.9/−1.3 mm, TE23,8 −0.6/1.0 mm against TE22,8.
- **Table III (data/reference/gantenbein2014_table3.csv):** six modes at 90–93 kV cathode voltage and 40–52 A:
  900–1300 kW, 23.4–27.5 percent (cathode voltage, no depressed collector). TE23,8 1.3 MW at 52 A; its power
  rises about linearly from 100 kW at 10 A (Fig. 7).
- The abstract's "minimum output power of 830 kW" is not in Table III (lowest 900 kW); probably another mode.

## MUGS checks

- **Efficiency column:** P/(UI) reproduces all six values.
- **Frequencies against the 17.96 mm cutoffs:** +0.04 to +0.15 percent for most modes (TE22,8 +0.07, TE23,8
  +0.05 percent), lower than the 2002 design's 0.11–0.20 percent; TE21,8 at 137.0 GHz is +0.33 percent (design
  136.7 GHz), and TE26,9 (162.4) and TE27,9 (165.7) sit 0.01–0.02 percent below cutoff. Either the hot radius is a
  few µm larger or these are rounded; not settled.
- **Gun conflict resolved in part:** this paper, Koppenburg 2004 ("the electron gun ... will be re-used") and
  Borie 2002 all name the Lygin diode gun. samartsev2015dband's "triode run in diode mode" is the outlier; the
  new diode gun ordered in 2004 (piosczyk2005ec13) may have come later.
