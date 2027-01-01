# Notes on Piosczyk et al. 2004: the FZK 165 GHz coaxial cavity gyrotron, last results

**Citation key:** `piosczyk2004coax165`

B. Piosczyk, G. Dammertz, O. Dumbrajs, M. V. Kartikeyan, M. K. Thumm, X. Yang (FZK, Helsinki
University of Technology), "165-GHz coaxial cavity gyrotron", *IEEE Trans. Plasma Sci.* 32(3),
853–860 (2004), doi:10.1109/TPS.2004.827593. (Cited in Dumbrajs and Zaginaylov 2004 as "165 GHz
coaxial cavity gyrotron — last results".)
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read in full:** 8 pages, 2027-01-01; pp. 1–3 read as images (Figs. 1–3).
- Catalogue: `kit-coax-165`.
- **Stated purpose:** the last measurements on the FZK 165 GHz coaxial tube, completing the data
  for an industrial 2 MW CW 170 GHz coaxial gyrotron for ITER (the FZK/CRPP/HUT/Thales tube that
  followed; TE34,19, the catalogue's `fzk-coax-170` family).

**No cavity or insert geometry is given**, so this is not the source for the 165 GHz cavity that
Dumbrajs and Zaginaylov 2004 and Iatrou 1996 need. Their own ref. is Iatrou et al., IEEE TPS 25,
470–479 (1997), "Design and experimental operation of a 165-GHz, 1.5-MW, coaxial cavity gyrotron
with axial RF output".

## Tube and operation

- TE31,17 at very close to 165 GHz; modular short-pulse test tube; coaxial MIG (Piosczyk 2001);
  insert about 1 m long, supported from the gun end, alignable under operation to better than
  ±0.05 mm, water-cooled (about 10 l/min, enough for CW); smooth-wall launcher with one cut and
  two mirrors (quasi-elliptical and a non-quadratic phase corrector); insulated collector and body
  for a single-stage depressed collector; no collector sweeping.
- **Nominal:** 50 A, 90 kV, 1.5 MW. Run up to 84 A and 2.2 MW. At 1.5 MW, 30 percent without and
  48 percent with a 34 kV depressed collector (up to about 38 kV used). Pulses of 1 ms at 1 Hz,
  or longer at duty about 0.001. Collector peak loading about 10 kW/cm² at 50 A, about 450 °C rise
  in 20 ms.
- **Insert losses (Fig. 1):** measured about twice the calculation for ideal room-temperature
  copper (e.g. about 0.45–0.7 kW at 0.9 MW against a calculated band of roughly 0.2–0.35 kW at
  1 MW, read from the figure); part may be stray radiation and leakage current. Expected below
  0.1 percent of the output power even in CW; peak insert loading below 10 percent of the outer
  wall's.
- **Stray radiation:** 0.007 × P_out through each of two 100 mm relief windows; (0.09 ± 0.01) ×
  P_out in total inside the tube, partly from diffraction at the launcher cut.
- **Insert misalignment (Fig. 2):** insert losses grow with the square of the offset (measured
  about 0.05 percent of P_out at 0 to 0.16 percent at 0.55 mm; ideal-copper theory about 0.02 to
  0.09 percent at 0.8 mm); from 0.2 mm the single-mode range also shrinks. Tolerance ±0.15 mm;
  outer cavity concentric with the beam within 0.1 mm.
- **Hysteresis (Fig. 3), B = 6.66 T constant:** rising voltage gives TE32,17, then TE31,17, then
  TE30,17 (or TE29,17 at higher current); the TE31,17 range shifts with the direction of the
  voltage change, by more than 5 kV at 50 A, growing with current, as in the multimode start-up
  calculation (Kern's code, 50 A at 90 kV; calculated TE31,17 power up to about 1.5 MW).
- **Penning discharge in the gun:** pulses beyond about 10–30 ms ended in a sudden jump of the
  body current (almost all to the insert), once melting the insert midway between cathode and
  cavity. Trapped electrons between cathode and insert were found by simulation; a modified
  cathode–insert geometry removed the trap: 22 ms at about 1 MW (50 A), limited by collector
  heating, and over 100 ms at lower current.
- **Leakage current to the insert (Fig. 9):** about 2 mA without depression, rising roughly
  linearly to about 35 mA at 30 kV body voltage (42–54 A, 40–75 kV cathode voltage), stationary
  after 5–7 ms, not from the primary beam (its ionisation gives about 0.5 mA). Explained by an
  electron trap between cathode and collector in depressed operation, making a background plasma;
  it may change the space-charge neutralisation, even to a negative residual potential.
- **Next:** the 165 GHz tube redesigned for 170 GHz with the industrial cavity and a dimpled-wall
  launcher with three mirrors; magnet limit about 6.67 T, so 80 kV instead of 90 kV.

## MUGS check

None possible without the cavity. Two consistency points:
- The measured 30 percent at 1.5 MW, 50 A, 90 kV is what the catalogue already has from Thumm 2025.
- Dumbrajs and Zaginaylov 2004 (same tube, same year; research/NOTES_DUMBRAJS_2004.md) find the
  more rigorous integral-equation loss *lower* than the surface-impedance model for this cavity,
  while the measurement here is about twice the (surface-impedance-era) calculation. So the gap is
  not the groove model; stray radiation, leakage current and surface condition are the paper's own
  candidates.

## Catalogue

`kit-coax-165` gains: accelerating voltage 90 kV, current 50 A, output power 1.5 MW (nominal),
B 6.66 T, stray fraction 0.09, radial output with two internal mirrors, pulse length 0.1 s
(reduced current), has_startup, with notes on the pulse length, stray radiation and the
hysteresis field.
