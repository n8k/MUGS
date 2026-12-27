# Notes on Yadav et al. 2013

**Citation key:** `yadav2013cavitygeometry`

V. Yadav, N. Kumar, U. Singh, S. C. Deorani, A. K. Sinha, "Effect of cavity geometry on
the performance of a gyrotron", *Infrared Physics & Technology* 60 (2013) 24–28,
doi:10.1016/j.infrared.2013.03.008.
- **Group:** Gyrotron Laboratory, CEERI Pilani, India.
- **Licence:** Elsevier, "all rights reserved". These notes paraphrase and keep only
  numbers.
- **Read in full:** 5 pages, 2026-12-27.

## What it is

The interaction cavity of a 42 GHz, 200 kW gyrotron, being developed for ECRH on the
Indian tokamak ADITYA.

**Design goals (Table 1):**
- TE0,3 at 42 GHz, at least 30 percent efficiency.
- Beam: 8–12 A at 62–67 kV.
- Diffractive Q of 700–1200, and a wall loading under 1 kW/cm² at room temperature.

**The paper's four parts:**
1. **Cold Q and axial field profile** for cavities with different geometry, measured and
   computed with the scattering-matrix code Cascade. **This is the part MUGS uses.**
2. **Start currents** (linear theory, their code GCOMS): TE0,3 with its competitors
   TE2,3 and TE5,2, as the taper angle and length change. Fig. 5; curves only.
3. **Efficiency** with MAGIC (particle-in-cell) and an in-house nonlinear code, at 65 kV,
   10 A, 1.61 T, α 1.4. Fig. 6.
4. **The chosen design:** input taper 2°, output taper 3°, middle section 44 mm.

## The measurements

- **Q:** a network analyser with two horn antennas illuminating the cavity's wide end,
  read from the resonance's 3 dB width (the non-destructive method).
- **Axial field profile:** a small dielectric bead moved along the axis (perturbation;
  the frequency shift goes as E²) while a probe in the midsection excites the mode.
- **Material:** "several cavities" were built; this paper does not name the material.
  The companion paper (Yadav et al. 2011, Infrared Phys. Technol. 54, 337–342) used
  brass.
  - A measured Q is the loaded Q, which includes the wall loss. The ideal-copper ohmic
    Q is about 36 000; brass (a quarter of the conductivity) about 18 000. Either costs a diffractive Q of
    about 1100 only 3–6 percent.
- **Field profiles (Fig. 4b):** measured and computed for 40, 42, 44 and 48 mm, as
  normalised curves. Not digitised.

## What the figures give

`data/reference/yadav2013_q.csv`, read from the 150 ppi rasters, about ±15 in Q.
- **Fig. 3a:** Q against the output taper angle (1–5°), for input tapers of 1–5°. All 25
  combinations were measured; there are five Cascade curves.
  - Q rises with the output taper (more reflection back into the midsection): from 780
    to 1440 measured.
  - Q falls with the input taper, but less.
- **Fig. 4a:** Q against the middle-section length, 36–54 mm. Measured: 746 to 1813,
  roughly as L².
- **Not stated:**
  - the radius;
  - the taper lengths ("they do not affect Q much");
  - the length used in the taper scan;
  - the taper angles used in the length scan.

  The resonance stays at 42 ± 0.2 GHz over all of them.

## MUGS-1 against them (2026-12-27, chain 0.9.1)

**Assumptions:**
- radius 11.557 mm, which gives 42 GHz in TE0,3 (MUGS: 42.06–42.11 GHz);
- a 20 mm downtaper and 40 mm uptaper (half or double these moves Q by 1.6 percent);
- 44 mm for the taper scan, and 2°/3° for the length scan, both the final design;
- sharp corners.

Test: `tests/test_yadav2013.py`.

**Taper scan, 25 cavities** (MUGS / measured − 1, percent):

| θ_in \ θ_out | 1° | 2° | 3° | 4° | 5° |
|---|---|---|---|---|---|
| 1° | +2.4 | +4.2 | +2.3 | +0.4 | +0.2 |
| 2° | −1.3 | −2.0 | +1.4 | −1.5 | −2.9 |
| 3° | +0.7 | −1.8 | −1.1 | −1.0 | −2.8 |
| 4° | −1.6 | −1.3 | −0.4 | −1.5 | −2.9 |
| 5° | −1.1 | −0.1 | +0.5 | +1.3 | +2.7 |

- **Against measurement:** mean −0.3 percent, rms 1.9, worst 4.2.
- **Against Cascade's curves:** +0.5 to +4.1 percent, MUGS always above, mean +1.7. Cascade
  itself sits about 2 percent below the measurements.

**Length scan** (θ 2°/3°):

| Length [mm] | 36 | 38 | 40 | 42 | 44 | 46 | 48 | 50 | 52 | 54 |
|---|---|---|---|---|---|---|---|---|---|---|
| Measured | 746 | 855 | 977 | 1018 | 1140 | 1221 | 1377 | 1484 | 1612 | 1813 |
| MUGS-1 | 716 | 806 | 904 | 1010 | 1125 | 1247 | 1378 | 1519 | 1668 | 1827 |
| Difference | −4.1 % | −5.7 % | −7.4 % | −0.7 % | −1.4 % | +2.1 % | +0.1 % | +2.3 % | +3.5 % | +0.8 % |

From 42 mm up, MUGS is within 3.5 percent. The short cavities measured high against both
codes: Cascade gives about 702 at 36 mm and 885 at 40 mm, 6–9 percent low, much like
MUGS.

**What this says.**
- **Taper-angle response:** MUGS-1's diffractive Q follows the measured response to
  both taper angles within the measurement scatter. Until now its Q had been checked
  only against other codes' design values (W7-X 855, Rześnicki's coaxial App. A.1, MIT,
  KIT 236 GHz) at one geometry each. This is a measured check over a 2× range of Q.
- **Assumed inputs:** the agreement does not depend much on them. The taper lengths move
  Q by under 2 percent. A wrong scan length would show as a common offset, and there is
  none (mean −0.3 percent).
- **Wall loss:** it would put measurements a few percent below a diffractive Q, but they
  come out slightly above Cascade. So either the cavities were copper, or the
  measurement reads a little high. The ±5 percent tolerance covers both.

## Not used

- **Efficiency, Fig. 6a:** 9 → 13 → 44 → 25 → 13 percent for output tapers of 1–5°, from
  both of their codes. Over that range Q changes smoothly from about 870 to 1280. A jump
  from 13 to 44 percent between 2° and 3° is not plausible for one operating point, so it
  is not a benchmark.
- **Fig. 6b:** 47 to 41 percent from 41 to 46 mm.
- **The equations:** Eq. 1, the wall-loss formula, is garbled in print, and the text
  credits "Q ∝ L²" to Eq. 2, the perturbation formula.
- **Start currents (Fig. 5):** curves only, linear theory, nothing measured.
