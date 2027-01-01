# Notes on Pagonakis et al. 2016: electron trapping mechanisms in magnetron injection guns

**Citation key:** `pagonakis2016trapping`

I. Gr. Pagonakis, B. Piosczyk, J. Zhang, S. Illy, T. Rzesnicki, J.-P. Hogge, K. Avramidis, G. Gantenbein,
M. Thumm, J. Jelonnek, "Electron trapping mechanisms in magnetron injection guns", *Phys. Plasmas* 23, 023105
(2016), doi:10.1063/1.4941705.
- **Licence:** AIP, all rights reserved. Paraphrased, numbers only; figures not reproduced.
- **Read in full 2027-01-01** through Guy (11 pages; Eqs. 3–5 and Fig. 5 checked on the page images).
- Tubes discussed: EU 170 GHz, 2 MW coaxial prototype and its refurbished version (`fzk-coax-170` family in
  the catalogue), EU 170 GHz, 1 MW cylindrical short-pulse prototype.

## What it reports

- **Two traps.** (i) The adiabatic trap between cathode and cavity: magnetic mirror on the cavity side, the
  cathode's retarding field on the other. Secondary electrons from the cathode surface (molybdenum, yield can
  exceed 2 at grazing incidence) feed it and build a halo along the field lines that leave the "critical" part
  of the cathode. ESPIC PIC runs of the 2 MW coaxial prototype show the halo forming within about 1–4 µs (a week
  on 4 cores). (ii) The magnetic potential well (Penning type): a field line crossing equipotentials; electrons
  oscillate in it, ionise residual gas and eventually discharge. One is inherent between cathode and depressed
  collector but harmless when few electrons are reflected.
- **Design criterion 1 (adiabatic trap).** No secondary electron from the critical cathode area may be trapped.
  95 percent of true secondaries have an azimuthal initial energy below 5 eV, 99 percent below 10 eV. With
  compression κ_b = (r_e/r_b)² and Eq. 3, a zero-energy secondary must have a cavity pitch factor below
  α_max(E), Eq. 5, which depends only on κ_b and the accelerating voltage; the paper takes E = 10 eV and finds
  α_max about 3 for its tubes.
- **Criterion 2:** no potential well anywhere in the gun. Ariadne gained subroutines for both checks. A simple
  ionisation model gives the accumulation time to about 100 mA: 0.15 ms at 1e-4 mbar, 17 ms at 1e-6, 1.9 s
  at 1e-8, 3.6 min at 1e-10 mbar (Table I).
- **Experiments.** 2 MW coaxial first prototype: well about 35 kV deep at the rear of the cathode, periodic
  discharges near 60 kV with a cold emitter, beam operation unstable above 80–82 kV (nominal 90 kV).
  Refurbished gun: well and trap removed, but rear-part secondaries reach α0 7.5 (12 at low current) against
  α_max about 3 (90 kV, κ_b about 35); 2 MW was reached, with a few mA body current and start currents above
  theory, possibly from trapped electrons. 1 MW cylindrical prototype (78 kV, κ_b about 32), three field
  profiles with similar main-beam parameters: A (well, nose α up to 2.4) poor cold stand-off but above 1 MW and
  34 percent in 1 ms; B (no well, α just over 3) good; C (no well, nose α above 4) nominal mode lost above
  72 kV, 600 kW, low-frequency parasitics and twice the stray radiation.
- **Design principles:** keep E × B at the cathode small, and shape electrodes so no field line crosses
  equipotentials into a well.

## MUGS checks

- **Eq. 5 as printed** (exact β of Eq. 4, E = 10 eV): α_max = 2.76 at 90 kV and κ_b 35, 2.71 at 78 kV and κ_b
  32, against the text's "about 3". Fig. 5 read off the page image gives higher values, about 3.2–3.3 for those
  two points and about 2.4 for 20 kV at κ_b 40, where Eq. 5 gives 1.68; Eq. 5 reproduces Fig. 5 only if κ_b E
  is smaller by a factor of about 2.5–3.3, which is not a single factor. Unresolved: my reading of the figure
  is coarse, and the figure may use different inputs (for example a depressed beam voltage). Recorded as a
  discrepancy, not as a check.
- **TH1507 by Eq. 5:** emitter radius 50 mm (`dammertz2001frequenz`, PR #199) and 10.1 mm beam give
  κ_b 24.5, so α_max is about 2.95 at 81 kV (2.89 at the 75.3 kV beam voltage). MUGS has no gun-trajectory
  model, so it cannot check the cathode-surface pitch factors the criterion needs.

## Status

Read in full: `mugs_status` fulltext.
