# Notes on Genoud et al. 2019: parasitic oscillations in smooth-wall circular beam ducts

**Citation key:** `genoud2019parasitic`

J. Genoud, S. Alberti, T. M. Tran, G. Le Bars, P. Kaminski, J.-Ph. Hogge, K. A. Avramidis, M. Q. Tran (EPFL SPC,
KIT IHM), "Parasitic Oscillations in Smooth-Wall Circular Symmetric Gyrotron Beam Ducts", *J. Infrared Millim.
Terahertz Waves* 40(2), 131–149 (2019), doi:10.1007/s10762-018-0548-5.
- **Licence:** Springer, all rights reserved. Paraphrased, numbers only.
- **Read 2027-01-01** through Guy (published version pp. 131–147; figures from captions).
- Tube: `tcv-dual` (the SPC 84/126 GHz dual-frequency gyrotron).

## What it reports

- **Method:** TWANGlinspec (linear, spectral, self-consistent; NOTES_GENOUD_2016.md) extended to the whole region
  beam duct + spacer + cavity, with a hybrid finite-element scheme (test functions one order lower for the two
  electron equations) because the finite differences failed on a conical duct; MPI-parallel scans over many modes;
  the stacked-ring duct of the SPC tube as a smooth-wall envelope, spacer and cavity exact.
- **Parametric studies:** the taper angles of the duct and the spacer are the pivotal parameters; moving the
  magnetic field profile axially changes which mode is unstable; raising one mode's start current lowers another's.
- **SPC tube, 126 GHz point (Table 1):** field maximum 4.98 T, cathode 78 kV, α 1.3 without spread, wall 1.45e7 S/m,
  beam radius 10.48 mm, modes with |m| ≤ 35. Of over 1400 transverse modes, 328 start below the 40 A operating current;
  91 percent are backward waves and about 70 percent peak in the spacer. Examples TE16,4 (100.7 GHz, I_start 7.5 A)
  and TE19,4 (102.7 GHz, 22.4 A): TE16,4 is above its cutoff at the duct's minimum radius (100.3 GHz) and propagates
  into the duct; TE19,4 is below its (111.8 GHz) and is reflected back. Damage on the last rings near the spacer seen
  experimentally fits.
- **Nonlinear (TWANG-PIC):** such parasites would reach over 50 kW without spread, never seen; with 3.8 percent rms
  pitch-factor spread TE16,4 is no longer excited while TE26,7 loses only 3 percent (Fig. 12). EURIDICE multimode runs
  also show only one parasite surviving beside the operating mode. So the spread-free linear start currents are lower
  bounds.
- **Distributed losses:** raising the resistivity in the spacer raises TE16,4's start current much more than in the
  duct, but only to about 21 A at the highest resistivity modelled, where the surface-impedance model is no longer
  valid; lossy dielectric ducts need HE/EH modes (future work).

## MUGS checks

- **Label typo:** the text calls the second example "TE20,4" in its start current and cutoff. TE16,4 at 100.3 GHz
  and TE19,4 at 111.8 GHz both give a minimum duct radius of 14.80 mm, while TE20,4 would give 15.31 mm; so it is
  TE19,4 throughout (as in its first mention and the figure).
- **Operating mode:** TE26,7 cuts off at 126 GHz for a 20.48 mm wall; the co-rotating coupling maximum is 10.37 mm
  there and 10.40 mm for the catalogue's 20.54 mm, against 10.48 mm used here and 10.6 mm in the catalogue (from
  hogge2019tcvmw). Added to the `tcv-dual` `beam_radius_m` note.
- MUGS has no beam-duct model; the spread sensitivity matches `samartsev2011beamtunnel`'s PIC result for the W7-X
  tunnel (2.5 percent halves, 5 percent removes the parasite).

## Status

Read in full: `mugs_status` fulltext.
