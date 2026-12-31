# Notes on Kreischer et al. 1990: the MIT megawatt gyrotron

**Citation key:** `kreischer1990megawatt`

K. E. Kreischer, T. L. Grimm, W. C. Guss, A. W. Möbius, R. J. Temkin (MIT PFC),
"Experimental study of a high-frequency megawatt gyrotron oscillator", *Phys. Fluids B*
2(3), 640–646 (1990), doi:10.1063/1.859298.
- **Licence:** AIP, all rights reserved. These notes paraphrase and use the values as
  data. Values read off figures are marked approximate.
- **Read in full:** a scan, 7 pages, 2026-12-31. The text layer has only the
  download stamp, so the pages were read as images.

## What it is

MIT's megawatt experiment in surface (whispering-gallery) modes TE(m,2,1). It is now the
catalogue entry `mit-148-te16-2`.
- **Design:** TE15,2,1 at 140 GHz, 80 kV, 35 A, 38 percent.
- **Best results:** TE16,2,1 at 148.0 GHz.
- **Set-up:** a superconducting magnet up to 6.5 T, the Varian gun of the earlier
  Bitter-magnet experiments, 3 µs pulses at 4 Hz, and axial output through a fused-quartz
  window.

## Design (Table I)

- 35 A, 80 kV, design total efficiency 38 percent (theory 48 percent).
- α 1.93, spread in β⊥ 4 percent.
- Beam radius 0.53 cm, beam thickness 3.85 Larmor radii.
- Cavity radius 0.75 cm.
- Length 6.0 λ (long) or 4.2 λ (short), from a Gaussian fit to the field. Diffractive Q
  420 or 300, near the minimum 4π(L/λ)².
- Compression 30, voltage depression 3.3 kV, limiting current 85 A.
- Start current 1.5 or 6.4 A.
- The cavities are straight sections with linear tapers. The output taper is 4° (long)
  or 6° (short). The straight lengths and the input taper are not given.

## Results

| Case | Values |
|---|---|
| Long cavity, 80 kV | 30 percent peak at 20 A (480 kW); 20–30 percent from 5 to 30 A; 645 kW at 35 A (23 percent); the best field falls as the current rises (Fig. 2, best fields about 5.75 T at 5 A to 5.65 T at 30 A, approximate) |
| Long cavity, higher voltage | 765 kW at 96 kV, 36 A (22 percent) |
| Short cavity | peak 26 percent at 15 A, 20–26 percent above; 0.815 MW at 90 kV, 44 A (21 percent); 0.925 MW at 120 kV, 40 A (19 percent); minimum start current 4.6 A measured, 6.4 A in theory |
| Theory (self-consistent, Fliflet et al. 1982) | 35–40 percent above 20 A for α 1.9, after 12 percent losses (7 percent Ohmic, 5 percent window) |
| Probed α | 2.0 at 5 A falling to 1.55 at 35 A (Fig. 4); theory with the probed α still sits above the measurement |
| Magnetic taper ±1.5 percent | efficiency about 10 percent lower either way |
| Step tuning, 4.6–6.3 T | TE12,2,1 (119.5 GHz) to TE18,2,1 (162.1 GHz); TE16,2,1 highest |
| Operating region, TE15,2,1 at 80 kV, 35 A (Fig. 7) | in the (cavity field, cathode field) plane, beside TE14,2,1 and TE11,3,1; arcing at low cathode field (large α); highest powers along the boundary with TE11,3,1 |

**Rotation (Table II).** Measured with two Vlasov couplers, compared with the coupling
factors S± = J²(k⊥Re)/((ν² − m²)J²m(ν)):

| m | B0 (kG) | S+ (×10³) | S− (×10³) | Observed rotation |
|---|---|---|---|---|
| 12 | 46.0 | 8.49 | 0.80 | positive |
| 13 | 48.6 | 7.78 | 1.67 | positive |
| 14 | 51.2 | 6.06 | 4.24 | positive |
| 15 | 53.8 | 4.41 | 6.56 | negative |
| 16 | 56.5 | 3.30 | 6.59 | negative |

The observed rotation follows the larger factor in every case.

**The authors' explanation for the saturation.**
- They hold the beam responsible: α falls with current, and arcing or instability
  appears at higher α.
- The tube runs at 41 percent of the limiting current, against 10 percent in their
  100 kW experiments.
- They argue mode competition is unlikely. TE16,2,1 is 2.9 percent from TE12,3,1, as in
  the 100 kW tube that reached 30 percent, and step tuning shows flat power.

## MUGS checks (2026-12-31)

- **Cavity radius.** Every TE(m,2) frequency quoted (119.5, 133.6, 140.8, 148.0,
  162.1 GHz) gives a cutoff radius of 7.48–7.51 mm, consistent with 0.75 cm.
- **The coupling factors in Table II do not fit the design beam radius.**
  - With 5.3 mm neither rotation matches.
  - Solving for the radius that reproduces both factors of each mode: 6.04, 6.00, 5.62
    and 5.56 mm for TE12, 13, 15 and 16,2. These match to the printed digits.
  - In each case "positive" is J² of order m+1, which is counter-rotating in MUGS terms
    (Nusinovich's m + n). "Negative" is order m−1, co-rotating.
  - TE14,2 has no radius that fits both (best 5.82 mm gives 6.45 and 4.41 against 6.06
    and 4.24), perhaps a misprint.
  - The radius falls as B0 rises, as the paper says, by a factor 1.09. Flux conservation
    at a fixed cathode field would give 1.11 between 46.0 and 56.5 kG.
  - So the paper's beam was about 5.6 mm at TE15/16,2, not the 5.3 mm of Table I. The
    catalogue keeps the design value and notes this.
- **Not run:** the interaction. There is no straight-section length or input taper, so
  MUGS cannot build the cavity. With Q 420 and a 4° output taper one could fit a straight
  length, but that would be a guess.

## For MUGS

- **Catalogue:** new entry `mit-148-te16-2` (not a preset: the cavity is incomplete).
- **A known pattern for the late-onset and efficiency questions:** measured efficiency
  saturates at 20–25 percent above about 20 A, against 35–40 percent in single-mode
  theory.
  - The authors attribute part of it to α falling with current, which they probed.
  - That is the kind of input MUGS holds fixed (α per current or voltage), as at FZK
    and MIT 110 GHz.
- **Rotation check:** a possible test of MUGS's coupling and rotation choice, if the
  radii above are accepted.
- **The cited mode-competition studies** (Dumbrajs, Nusinovich and Pavelyev 1988;
  Manheimer, Antonsen and Levush 1988) are not in the bibliography.
