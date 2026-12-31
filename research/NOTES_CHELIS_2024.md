# Notes on Chelis et al. 2024: MW-class second-harmonic coaxial cavities

**Citation key:** `chelis2024secondharmonic`

I. G. Chelis, K. A. Avramidis, D. V. Peponis, Z. C. Ioannidis, G. P. Latsas, S. Illy,
J. Jelonnek, I. G. Tigelis (University of Athens, KIT IHM), "High-frequency MW-class
coaxial gyrotron cavities operating at the second cyclotron harmonic", *IEEE Trans.
Electron Devices* (2024), doi:10.1109/TED.2024.3356472.
- **Licence:** CC BY 4.0 (© 2024 the authors). Short quotations with attribution are
  allowed; these notes mostly paraphrase.
- **Read in full:** 7 pages of the accepted version (no volume or pages printed),
  2026-12-31; Figs. 2–3 and Tables I–III read as images.

## Content

- **Why second harmonic:** half the field (3.5 T for 170 GHz, 5.7 T for 280 GHz), so NbTi
  magnets suffice above 250 GHz. The price is a weaker interaction (22 percent at 170 GHz,
  15 percent at 280 GHz, before a multistage collector) and strong competition from
  first-harmonic modes.
- **Limits:** outer wall 2.2 kW/cm² (effective conductivity 1.73 × 10⁷ S/m, 1.8 times worse
  than ideal copper); insert 0.39 kW/cm² (Kalaria 2019; 0.22 is the usual 10 percent
  rule) with 2.77 × 10⁷ S/m for the cooler insert.
- **Spreads in EURIDICE:** 5 percent rms in α, 0.01 percent rms in energy, uniform
  guiding-centre spread of two Larmor radii.
- **Generalised coupling factor (Eq. 1):** the coaxial coupling factor times the mode's
  normalisation C²mp, times s², times the harmonic factor from Danly and Temkin's start-
  current formula; a figure of merit to compare modes of different harmonics.
- **Insert design, TE32,20 at 170 GHz** (eigenvalue 105.9, Rout 29.71 mm, caustic
  8.98 mm; 20 mm midsection, 4 mm parabolic smoothing; Bmax 3.505 T, α 1.3, 97 A at 95 kV,
  μ about 20; 45 modes, diode start-up 60 to 100 kV):
  - without an insert TE15,11 (caustic 8.31 mm) wins; a −1° insert removes it, then
    TE16,10 and TE17,10 (caustics 9.20 and 9.53 mm, larger than the operating mode's) win;
  - **key point (Fig. 3):** the first-harmonic competitors have twice the wavelength, so
    the insert changes their eigenvalue from about 8.0 mm radius, before it touches
    TE32,20. The insert can thus suppress competitors with larger caustic radii;
  - steeper insert taper lowers their Q; beyond −4 to −5° the smaller local insert radius
    raises their coupling and competition gets worse again (and beyond −6° mode
    conversion);
  - **beam below the optimum radius:** at 9.03 mm instead of 9.13 the second-harmonic
    coupling drops little but the first-harmonic competitors' drops a lot (their
    J_{m−s} peaks at a larger radius);
  - best (Table II): insert 8.10 mm at −5°, beam 9.03 mm: 2.03 MW, 22 percent, outer
    2.05 and insert 0.19 kW/cm² (Fig. 4).
- **Other modes (Table III):** TE31,20, TE29,21 and TE34,19 at the same point give the same
  2.0 MW and 22 percent; all hold to 15 percent rms α spread (about 7 percent less power)
  and to guiding-centre spreads of 4.5–6 Larmor radii, TE29,21 only to 3.
- **280 GHz:** TE35,20 (caustic 6.0 mm), midsection 13.5 mm (μ about 21), Rcav 18.70 mm,
  insert 5.55 mm at −5°, beam 6.02 mm (0.48 mm, about 3.5 Larmor radii, from the insert),
  Bmax 5.66 T, 64 A, α 1.33, 78 kV: 0.7 MW, 15 percent, outer 2.15 and insert
  0.33 kW/cm²; 54 modes; holds to 20 percent rms α spread (−50 kW) but only 2.4 Larmor
  radii of guiding-centre spread.

## MUGS check (2026-12-31)

MUGS's coaxial solver (`coax.eigenvalue`, corrugation depth 0.4 × 1.763 mm = 0.705 mm,
groove fill 0.5) for Rout 29.71 mm against insert radius; relative change of χ from the
hollow value:

| Insert radius | 6 mm | 7 | 7.5 | 8 | 8.5 | 9 |
|---|---|---|---|---|---|---|
| TE32,20 (s = 2) | 0.00 percent | 0.00 | 0.00 | −0.01 | −0.02 | +0.08 |
| TE16,10 (s = 1) | 0.01 | 0.06 | 0.18 | 0.43 | 0.85 | 1.47 |
| TE17,10 (s = 1) | 0.00 | 0.02 | 0.08 | 0.21 | 0.49 | 0.95 |
| TE15,11 (s = 1) | 0.03 | 0.27 | 0.61 | 1.15 | 1.91 | 2.89 |

- The first-harmonic modes' eigenvalues rise from about 7.5–8 mm (their eigenvalue falls
  with the radius ratio, the negative slope the paper uses), while TE32,20 stays put until
  about 9 mm, with a small negative dip first (the "small positive slope" region in the
  paper's ratio variable). Same picture as Fig. 3. Hollow values: TE32,20 cutoff
  170.01 GHz, caustic 8.98 mm; caustics 9.20, 9.53 and 8.31 mm, as in Fig. 2.
- The chain couples at the fundamental only (`interaction.couple` with the default n = 1 in
  `chain.py`), so the second-harmonic multimode results were not checked.

## For MUGS

- Belongs with the second-harmonic coaxial preset TODO (`feuerstein2023secondharmonic`):
  the same idea (corrugated insert against first-harmonic competitors) with full designs.
  The 280 GHz and 170 GHz TE32,20 cavities are given completely enough to be presets
  (radii, lengths, smoothing, insert radius and angle, operating point), except for the
  taper angles of the outer wall.
- A check of `coax.coupling_factor(..., s=2)` against Fig. 2's normalised coupling
  factors would test the harmonic coupling.
