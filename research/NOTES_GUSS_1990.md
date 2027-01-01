# Notes on Guss et al. 1990: velocity-ratio measurements of a gyrotron electron beam (MIT)

**Citation key:** `guss1990pfcja9013`

W. C. Guss, T. L. Grimm, K. E. Kreischer, J. T. Polevoy, R. J. Temkin, "Velocity ratio measurements of a
gyrotron electron beam", MIT Plasma Fusion Center report PFC/JA-90-13 (April 1990), 25 pp.; MIT DSpace
hdl:1721.1/95076. Journal version: *J. Appl. Phys.* 69(7), 3789–3795 (1991), doi:10.1063/1.348479 (not
read; the report is the preprint).
- **Licence:** none stated (MIT report); treated as all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01:** text from the text layer, figures (pp. 18–24) as images.
- Tube: the MIT 140 GHz megawatt gyrotron, catalogue `mit-148-te16-2` (Kreischer et al. 1990).

## What it reports

- **Tube and gun:** Varian-designed MIG in a 14 T Bitter magnet; design 80 kV, 35 A, α 1.93 at 25.2 kV
  control-anode voltage, computed spread ±4 percent (δv⊥/v⊥); operated up to 120 kV and 45 A. Cavity
  radius 7.5 mm, length 12.8 mm (6.0 free-space wavelengths from a Gaussian fit), beam radius 5.3 mm,
  TE15,2,1 at 140 GHz (also TE16,2,1 at 148 GHz). 1–3 µs pulses. Limiting current about 69 A.
- **Efficiency problem:** below about 15–20 A the measured efficiency follows theory; at 80 kV and 35 A,
  645 kW (23 percent) against a predicted 1.3 MW (46 percent); 925 kW at 120 kV and 40 A (19 percent).
  Several cavity lengths gave the same result, pointing to the beam.
- **Capacitive probe:** the second beam scraper before the cavity turned into a floating cylinder; the
  induced voltage gives the line charge, hence ⟨v∥⟩ = I/λ, and ⟨v⊥⟩ from the energy with a
  voltage-depression correction (typically under 5 kV). Calibrated with a biased metal tube on axis and
  with a low-α run (agreement about 7 percent). Error about 10 percent in α above 2, about 20 percent
  near 1. Probe signal 25–35 V at about 30 A.
- **Results (TE15,2, 80 kV):** α is about 1.9–2.0 up to 20 A and falls linearly to 1.33 at 40 A (Fig. 8);
  from 20 to 40 A, β∥ rises 34 percent and β⊥ falls 13 percent (Fig. 7). Digitised in
  `data/reference/guss1990_fig7-8.csv`. Against cathode field (80 kV, 5.60 T) α saturates at low cathode
  field, at lower values for higher current, and depends on cathode field much more steeply than
  adiabatic theory (Fig. 9); raising the control-anode voltage does not lift the saturated value
  (Fig. 12). An EGUN-type trajectory code with space charge matches at 20 A for cathode fields above
  about 2.1 kG and does not saturate (Fig. 10).
- **Efficiency with measured α (Fig. 6):** the gap to experiment at 35 A falls from about 26 to 15 points
  (difference in efficiency percent), and to about 10 with an estimated spread. Fig. 11: at α 1.93, 80 kV,
  35 A, ±7.5 percent spread costs up to about 10 points near 5.7–5.8 T (Gaussian spread, self-consistent
  code).
- **Spread bound:** energy conservation gives δv⊥/v⊥ = (δv∥/v∥)/α²; taking δv∥/v∥ ≤ 1/2 for electrons close
  to reflection gives δv⊥/v⊥ ≤ 1/(2α²): the report quotes about ±12 percent at α 1.93 and ±27 percent at
  α 1.35.
- **Interpretation:** space charge in the gun (lower cathode–anode field seen by the beam) is suspected;
  depression at the cavity would raise α, which is not seen.

## MUGS checks (2027-01-01)

- Fig. 7's components are consistent with the beam energy: β = 0.497 at 10 A (γ 1.152, about 78 kV) and
  0.483 at 40 A (γ 1.142, about 72.6 kV), so the analysis takes about 2–7 kV of depression, in line with the
  text's "under 5 kV" at lower current. α = β⊥/β∥ from Fig. 7 agrees with Fig. 8 within 0.01.
- Spread bound: 1/(2α²) = 13.4 percent at α 1.93 (report: about 12) and 27.4 percent at α 1.35 (report:
  about 27). The small difference at 1.93 is unexplained (rounding, or a γ factor left out here).

## For MUGS

- A measured α(I) curve for a catalogued tube: a natural input for an efficiency-against-current
  comparison on `mit-148-te16-2` (the chain takes α as a parameter; no gun model). Noted in the
  catalogue's `alpha` note.
- The δv⊥/v⊥ ≤ 1/(2α²) bound is a quick sanity check for spread inputs at high α.
