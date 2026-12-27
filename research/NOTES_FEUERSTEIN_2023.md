# Notes on Feuerstein et al. 2023

**Citation key:** `feuerstein2023secondharmonic`

L. Feuerstein, A. Marek, C. Wu, S. Illy, M. Thumm, J. Jelonnek, "Design of a second
harmonic MW-level coaxial gyrotron cavity", 24th International Vacuum Electronics
Conference (IVEC), Chengdu, April 2023, doi:10.1109/IVEC56627.2023.10156958.

- **Copy read:** the KITopen postprint (doi:10.5445/IR/1000160175), 2 pages, read in full
  2026-12-27.
- **Licence:** KITopen licence, not Creative Commons. These notes paraphrase and keep only
  numbers; the figures are redrawn from their digitised data, not copied.

## What it is

A design for a 170 GHz cavity that runs at the **second** cyclotron harmonic, in TE34,19,
at 1.3 MW.
- **Why the second harmonic:** it needs half the magnetic field (3.5 T here, against
  6.87 T for the same mode at the fundamental). That matters for DEMO frequencies above
  200 GHz.
- **Why the cavity fits the KIT tube:** it is the operating mode, outer radius, gun and
  launcher of the KIT 2 MW coaxial gyrotron (ruess2018kitcoaxial, MUGS's `fzk-coax-170`).
  In principle it can be installed in that tube.
- **The problem:** at s = 2 there are always fundamental (s = 1) modes near half the
  frequency. They have low start currents and couple to the beam more strongly, and if
  one of them starts, it takes over.
- **The solution:** no external signal is injected. A corrugated, down-tapered insert
  makes the fundamental competitors' cutoff fall where the beam interacts, which lowers
  their diffractive Q and raises their start currents.

## The mechanism (Section II, Fig. 1)

- **Corrugations as an impedance:** grooves narrower than half the cutoff wavelength
  act as a surface impedance (the SIM model MUGS's `coax` uses, Iatrou, Kern and Pavelyev
  1996).
- **Depth:** with a depth of 0.3–0.5 λc of the operating mode (here 0.4 λc, 0.705 mm at
  170 GHz), the fundamental competitors' cutoff falls steeply as R_out/R_in rises.
- **Insert design:** radius and taper are chosen so that the steepest fall lies in the
  midsection, where the beam interacts.
- **Fig. 1 itself:** cutoff against R_out/R_in for TE34,19 and the three critical
  fundamentals TE16,10, TE17,10 and TE18,10, at an outer radius of 29.55 mm.
  - The cavity section spans R_out/R_in 2.94–4.33. With the 29.55 mm outer radius,
    that is an insert of 10.05 mm narrowing to 6.82 mm.
  - Digitised from the vector paths as `data/reference/feuerstein2023_fig1.csv`.

## The design result (Section III, Fig. 2)

**Competitors and code**
- **Modes considered:** every fundamental with more than half the operating mode's
  coupling factor. The critical ones were found from linear start currents.
- **Interaction length:** made longer than for fundamental operation, because the
  second-harmonic coupling is weaker. The length itself is not given.
- **Code:** EURIDICE, self-consistent and time-dependent with several modes.

**The operating point:**
- **Beam:** kinetic entry energy 91.5 keV, 75 A, α 1.2, magnetic field 3.5 T.
- **Spreads:** 0.3 percent in energy, 5.0 percent in α, 2.0 percent in guiding centre.
- **Output:** 1.33 MW at 169.96 GHz, an electronic efficiency of 19.4 percent
  (0.194 × 91.5 kV × 75 A = 1.33 MW). The maximum electronic efficiency is 21.96
  percent.
- **Margin:** the operating point is 1.5 keV below the mode loss.
- **Wall loading:** below 250 W/cm² on the insert and 2 kW/cm² on the outer wall.
- **Collector:** over 50 percent total efficiency is expected with a multistage
  depressed collector.

**Fig. 2, a start-up against the beam energy (80–95.5 keV; read from the vector
paths, not stored):**
- TE34,19 rises roughly linearly to 1.30 MW at 91.5 keV, 1.52 MW at 93.0 keV and a peak
  of 1.59 MW at 93.9 keV.
- It collapses just above 94 keV, to 0.44 MW at the end of the ramp.
- TE18,10 (89.93 GHz) and TE16,10 (80.01 GHz) appear only then, at 0.13 and 0.10 MW.
- In the ramp, then, the mode is lost near 94 keV, not at the 93.0 keV the text implies
  (91.5 + 1.5). Ramp hysteresis could account for about 1 keV; the paper does not say.

## MUGS against Fig. 1 (2026-12-27, chain 0.9.1)

`coax.eigenvalues` at an outer radius of 29.55 mm and depth 0.705 mm. The groove width
is not stated; I used 0.5, grooves as wide as the lands. The 2026 follow-up gives 0.3 mm
grooves on a 0.6 mm period, which is also 0.5. Test: `tests/test_feuerstein2023.py`.

**Operating mode TE34,19:** the same label in both. MUGS is 0.36–0.55 GHz (0.3 percent)
below the figure for R_out/R_in from 1.8 to 2.94.

**The fundamentals TE16,10, TE17,10 and TE18,10:**

| R_out/R_in | 2.0 | 2.5 | 2.94 | 3.5 | 4.0 | 4.33 | 5.0 |
|---|---|---|---|---|---|---|---|
| Paper TE16,10 [GHz] | 94.98 | 84.14 | 80.36 | 78.66 | 78.31 | 78.83 | 83.44 |
| MUGS TE16,9 | 94.52 | 83.84 | 80.14 | 78.50 | 78.18 | 78.13 | – |
| MUGS TE16,10 | 103.30 | 91.00 | 86.44 | 84.15 | 83.59 | 83.50 | 83.46 |

TE17,10 and TE18,10 behave the same way, within 0.1–0.8 GHz.

- **The physics agrees.** Every point of the figure is a root of MUGS's characteristic
  equation, within 0.8 GHz.
  - In the cavity section, the corrugation pulls each competitor about 5 GHz below its
    cutoff with a thin insert (78.2 against 83.5 GHz for TE16).
  - Groove widths from 0.4 to 0.7 give the same roots within 0.6 GHz from R_out/R_in
    2.94 on. 0.3 does not fit at 2.0.
- **The radial labels differ.**
  - Up to R_out/R_in of about 4.3, KIT's TE_{m,10} is MUGS's TE_{m,9}. From about 5,
    where the insert is thin, the two agree.
  - In between, KIT's curve rises smoothly from 78.8 to 83.4 GHz. MUGS's roots stay
    flat, and the label jumps.
  - This is where a surface wave appears on the insert. MUGS finds it from about 4.0
    (73.1 GHz), rising to 80.1 GHz at 5.0.
  - KIT labels a mode by following it from the thin-insert limit through the avoided
    crossing with the surface wave. MUGS counts the roots in each cross section and
    takes the surface waves out.
- **Effect on MUGS:** this changes only the names. MUGS's cavity solver (`coax.chi`)
  follows a mode along z by continuity from the midsection, so a profile does not jump.
  But a competitor that MUGS names TE16,9 in such a cavity is KIT's TE16,10.
  - Fundamental-harmonic presets are unaffected so far: their operating mode has the
    same label in both, as here.
  - The chain's competitor list is chosen by frequency and coupling, not by name.
  - The labels matter only when comparing with published competitor names. That is in
    TODO.

## Follow-ups found (2026-12-27)

The same KIT/NKUA group has more on second-harmonic coaxial cavities:
- **feuerstein 2026, J. Infrared Millim. Terahertz Waves 47:21** (CC BY 4.0,
  doi:10.1007/s10762-026-01128-1), "Enhanced suppression of first harmonic competing
  modes in harmonic coaxial gyrotron cavities with tapered corrugation depth". The same
  TE34,19 cavity, nearly in full:
  - outer radius 29.55 mm, 3.0° downtaper, 2.5° uptaper, 20 mm midsection, 6 mm
    roundings;
  - insert 8.5 mm, down-tapered at 2.5°, grooves 0.3 mm on a 0.6 mm period;
  - constant depth 0.4 λ, or a depth tapered from 0.5 to 0.71 mm;
  - beam 90 keV, 70 A, α 1.3 (8 percent spread), guiding centre 9.62 mm, 3.5 T;
  - 1.3 MW at 21 percent;
  - the competing TE17,10's Q: 957 hollow, 495 and 297 with the two inserts.

  **The candidate for a preset** and for a P3 multimode test (codes ROCK and
  simpleRick).
- **Chelis et al., IEEE Trans. Electron Devices 71(3) 2140–2146 (2024)** (CC BY 4.0,
  doi:10.1109/TED.2024.3356472): second-harmonic coaxial cavities, 2 MW at 170 GHz and
  0.7 MW at 280 GHz. Geometry not checked.
- Further KIT conference papers: a 280 GHz variable-depth cavity, a TE37,18 cavity with
  mode-converting outer corrugations, and a TE34,19 update with the insert reduced from
  8.0 to 7.5 mm.

  Titles only (KITopen 1000176071, 1000164953, 1000182035); not read.
