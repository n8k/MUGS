# Notes on Leggieri et al. 2019: the Thales TH1507 140 GHz, 1 MW CW gyrotron for W7-X

**Citation key:** `thales_th1507`

A. Leggieri, S. Alberti, K. A. Avramidis, G. Dammertz, V. Erckmann, G. Gantenbein, J.-P. Hogge, S. Illy,
Z. Ioannidis, J. Jelonnek, J. Jin, H. Laqua, F. Legrand, C. Lievin, R. Marchesin, I. Gr. Pagonakis,
T. Rzesnicki, P. Thouvenin, M. Thumm, R. Wolf, "THALES TH1507 140 GHz 1 MW CW Gyrotron for W7-X Stellarator",
IRMMW-THz 2019, Paris, pp. 1–3, doi:10.1109/IRMMW-THz.2019.8874589.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (3 pages).
- Tube: `th1507`.

## What it reports

- **Design (Thales's description):** single-stage depressed collector; 80 keV, 40 A from a diode MIG; emitter
  current density 2.5 A/cm²; velocity ratio about 1.3 with about 1.2 percent spread; cathode −55 kV and body
  +25 kV nominal. Superconducting magnet with two main coils and a reversed gun coil. TE28,8, **"diffractive
  quality factor of 1100"**, 99.9 percent mode purity, 5.56 T, peak wall loading below 2 kW/cm², Glidcop
  cavity cooled by Raschig rings. Patented beam tunnel of BeO–SiC and copper rings (EP 2 454 748), introduced
  from SN4. Slightly tapered helical Denisov launcher, one quasi-elliptical and two shaping mirrors, 97 percent
  Gaussian beam at the diamond window; relief sapphire window; oil-cooled windows.
- **History:** Maquette at KIT: 23 percent at 0.92 MW, 55 s pulses. Prototype: 0.85 MW for 1800 s at
  40 percent, 0.90 MW in short pulses. Series from 2005; the third tube became SN1; SN1–SN6 with evolutions.
  Nine Thales tubes (ten in all) at W7-X, up to 7 MW absorbed; the best reach up to 44 percent; 100 s plasma
  pulses. Frequency settles after about 600 ms, shifting 300–400 MHz meanwhile.
- **Prototype autopsy after more than 10 years:** outgassing traces on mirrors and launcher, no arcing traces;
  ion pumps fine; cathode oxidation traces; collector still tight but deformed by up to about 5 mm in radius.
  Metrology: **cavity–injector misaligned by 0.239 mm, gun by 0.836 mm** from the nominal axis, without loss of
  power over years of operation.

## MUGS checks

- **Q:** the paper calls 1100 the diffractive Q; `thumm2008w7xech` and `gantenbein2011w7xprogress` call it the
  self-consistent ("hot") Q. MUGS's cold-cavity Q for the catalogue profile is 855. The catalogue keeps 855 as a
  cold calculation. To add to the `q_diffractive` note once #198 and #200 are merged (it sits between lines
  they change, so editing it now would conflict).
- **Emitter:** 40 A at 2.5 A/cm² on a 50 mm mean radius gives an emitter width of about 5.1 mm (16 cm² of
  emitter).
- **Misalignment:** by the Dumbrajs 1994 factor (TE28,8, 10.1 mm beam), a 0.239 mm offset keeps about
  98 percent of the coupling, consistent with no power loss; the 0.836 mm gun offset is at the cathode, where
  it maps to a much smaller offset at the cavity after compression (not computed: MUGS has no gun model).
- Maquette figures differ from `w7x_gyrotron_fed2005` (23 percent at 0.92 MW and 55 s here; 34 percent
  without depression at 1.15 MW in short pulses and 100 s at 0.74 MW there): likely different operating points,
  not resolved.

## Status

Read in full: `mugs_status` fulltext.
