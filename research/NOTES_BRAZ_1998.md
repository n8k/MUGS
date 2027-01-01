# Notes on Braz 1998: measurements on the RF output of high-power millimetre-wave gyrotrons

**Citation key:** `braz1998fzka6164`

O. Braz, "Meßtechnische Untersuchungen zur Hochfrequenzauskopplung an Millimeterwellengyrotrons
hoher Leistung" (Experimental investigations on the high-frequency output coupling of high-power
millimetre-wave gyrotrons), PhD thesis, Universität Karlsruhe; Forschungszentrum Karlsruhe report
FZKA 6164, October 1998, 146 pages, German. No DOI.
- **Licence:** FZK, all rights reserved ("Für diesen Bericht behalten wir uns alle Rechte vor").
  Paraphrased, numbers only; no figure copied.
- **Read 2027-01-01:** front matter, contents, Ch. 4 (windows, pp. 83–120) in full, Ch. 3.3 skimmed
  for numbers. Ch. 2 (low-power test bench, mode generators, network analyser) not read in
  detail. The text layer is good; figures were not read as images.
- Catalogue: entry `fzk-140-te22-6` (a preset since 2027-01-02, with assumed taper lengths and roundings).

## What the thesis covers

1. **Low-power test bench (Ch. 2):** quasi-optical mode generators for very high-order modes,
   mode-purity analysis in overmoded guides (resonator spectra, field scans, wavenumber
   spectrometer), and a new D-band vector network analyser (70–175 GHz).
2. **Quasi-optical converters (Ch. 3):** Vlasov and beam-shaping launchers, dual-beam output;
   low-power measurements on the TE22,6 systems at 118 and 140 GHz and the TE28,16 140 GHz dual-beam
   system of the FZK coaxial tube (`fzk-coax-140`). Mode purities of the test generators are
   reported (e.g. 93 percent TE22,6 at 140 GHz, Table 3.4; about 73 percent TE76,2, Table 3.5).
3. **Windows (Ch. 4):** the part most useful for MUGS, below.

## Windows (Ch. 4)

- **Slab model (Sect. 4.1):** plane-wave reflection, transmission and absorption of a lossy slab at
  any incidence angle and both polarisations (Eqs. 4.12–4.16), the low-loss absorption
  approximations for a resonant disc (Eqs. 4.20–4.21) and for a Brewster disc (Eq. 4.26), and the
  mechanical minimum thickness (Eq. 4.1; safety factor 5 for ECRH). Aperture about 1.677 w0 for a
  Gaussian beam (0.5 percent clipped); 80–100 mm for 1 MW.
- **Multi-bandpass disc (Sect. 4.2.1):** fused silica (εr 3.81, tan δ 5e-4 fitted), 6.58 mm, N = 12
  half-wavelengths at 140 GHz, with further minima every 11.67 GHz (128.3, 151.7 GHz). Designed so
  that 117.8 GHz (TE19,5) and 162.3 GHz (TE25,7) see about 4 percent reflection. Measured
  reflection around 140 GHz agrees with the calculation (Fig. 4.2).
- **Brewster windows (Sect. 4.2.2):** first gyrotron fitted with one.
  - Fused silica (Infrasil 301), 7.04 mm, 215 × 95 mm: Brewster angle 62.87° and an
    interference zero for both polarisations at 43.81°, both confirmed by measured angle scans at
    140 GHz (Fig. 4.5). Free aperture 85 mm.
  - Si3N4 (with NIFS), 3.162 mm, 320 × 120 mm racetrack: εr 7.85, tan δ 3.5e-4 fitted, Brewster
    70.35°, interference zero at 45.68° (Fig. 4.7). Resonator scans over the disc at 145.2 GHz found
    tan δ uniform within ±0.6e-4 (earlier batches varied 1e-4 to 7e-4). Edge-cooled housing.
  - Angular 5 percent reflection bandwidths per material in Table 4.3 (not read in detail).
- **High-power test (Sect. 4.2.3) on the FZK 140 GHz TE22,6 tube:**
  - Design (Table 4.1, after Gantenbein et al. 1995): 80 kV, 40 A, 3.6 A/cm², emitter radius
    45.2 mm, cathode angle 21.48°, B_gun 0.187 T; 1 MW, 30 percent, 5.5 T, α 1.4, beam radius
    7.93 mm, beam thickness 0.53 mm, compression 36; cavity 15.57 mm, length 15 mm, tapers 2.5° and
    3°, Q 1000; real wall loading 3.5 kW/cm².
  - Step tuning at 47 A (Table 4.2, `data/reference/braz1998_table4-2.csv`): TE18,5 to TE26,7,
    114.2–166.0 GHz, 4.43–6.48 T, 75–89 kV, with the last column the relative caustic radius m/χ.
  - With the 6.58 mm disc, about 1 MW only near its reflection minima; with either Brewster window
    about 1 MW almost independently of frequency, dipping only near 127 and 151 GHz where the radial
    index changes (Fig. 4.9). Correcting the disc results for the reflected power does not close the
    gap (Fig. 4.10), so the reflected power disturbed the interaction itself. TE22,7 (151.12 GHz)
    could not be excited clearly with the disc at only 1.5 percent reflection.
- **Materials (Sect. 4.3, Table 4.4 at 145 GHz):** fused silica εr 3.81, Si3N4 7.85, sapphire
  9.3–9.9 (the table is partly garbled in the text layer), CVD diamond 5.67; diamond's thermal
  conductivity about 1900 W/(m K) at room temperature. Cryogenic sapphire (TTE 118 GHz tube:
  530 kW for 5 s) as the alternative.
- **Diamond disc with JAERI (Sect. 4.3.1):** 96 mm, 2.23 mm PACVD disc on a 170 GHz JAERI/Toshiba
  tube. Temperature-rise fits give k 1800 W/(m K) and tan δ 1.3e-4 (110 kW, 1 s). Brazed,
  edge water-cooled as the tube's window: 0.5 MW for 5 s (stopped by vacuum, not the window); the
  calculated steady rise is 155 K after about 7 s ("155 K" in the text, read as a rise). With
  discs below 1e-5 tan δ, a 1 MW CW window is called solved.

## MUGS check (2027-01-01)

- **`window.slab` on the 6.58 mm fused-silica disc (εr 3.81, tan δ 5e-4):** N = 12 resonance at
  140.05 GHz; R = 4.09 percent at 117.8 GHz and 4.07 percent at 162.3 GHz (thesis: about 4 percent);
  1.30 percent at 151.12 GHz (thesis: 1.5 percent, TE22,7); R below 0.05 percent at 128.3, 140 and
  151.7 GHz; largest R in 110–170 GHz 33.7 percent (Fig. 4.2a peaks near 35 percent). Absorption
  about 2 percent, which MUGS would report for a fused-silica window.
- **Diamond disc:** 2.23 mm, εr 5.67, tan δ 1.3e-4 at 170 GHz: R 0.46 percent (N = 6 resonance at
  169.37 GHz), A 0.34 percent, so about 1.7 kW absorbed at 500 kW. No temperature model in MUGS.
- **Brewster angles:** arctan √εr gives 62.87° (εr 3.81) and 70.35° (εr 7.85), as the thesis.
  `window.slab` is normal incidence only.
- **TE22,6 cavity radius:** χ'22,6 gives 15.539 mm at 140.1 GHz; all 17 step-tuning frequencies give
  cutoff radii of 15.52–15.54 mm, so the cavity is one radius of about 15.55 mm, and Table 4.1's
  "diameter 15.57 mm" must be the radius.

## For MUGS

- `window.slab` agrees with the thesis's disc calculations; this adds a second material (fused
  silica) and the 6.58 mm disc as a check against a published curve.
- Oblique incidence (Brewster windows) is not in `window`: TODO item, low priority (the Eqs. 4.12–4.14
  are the formulas to add).
- The TE22,6 tube's step tuning is a cold-cavity check for `cavity` once the taper lengths are found
  (Gantenbein et al. 1995, the design, is the source to look for).
- Window reflections changing the operating mode (Fig. 4.10, TE22,7) are outside MUGS, which treats
  the window after the interaction.
