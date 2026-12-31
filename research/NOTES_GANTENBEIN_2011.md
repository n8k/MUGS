# Notes on Gantenbein et al. 2011: W7-X series tube SN3a

**Citation key:** `gantenbein2011w7xprogress`

G. Gantenbein, V. Erckmann, S. Illy, S. Kern, W. Kasparek, C. Lechte, W. Leonhardt,
C. Liévin, A. Samartsev, A. Schlaich, M. Schmid, M. Thumm (KIT, IPP, IPF Stuttgart,
Thales), "140 GHz, 1 MW CW gyrotron development for fusion applications — progress and
recent results", *J. Infrared Milli. Terahz. Waves* 32, 320–328 (2011),
doi:10.1007/s10762-010-9749-2.
- **Licence:** Springer, all rights reserved. These notes paraphrase and use the values as
  data. Values read off figures are approximate.
- **Read in full:** 9 pages, 2026-12-31. Fig. 4 was read as an image (the text layer swaps
  its two panel captions).

## Content

- **Table 1, design** (same as the preset `th1507`): TE28,8, 139.8 GHz, 81 kV, 40 A,
  collector depression 27 kV, 5.56 T, beam radius 10.1 mm, α 1.3, cavity radius 20.48 mm,
  self-consistent Q 1100, 1.13 MW, electronic efficiency 35 percent, overall 48 percent.
  Gun: diode MIG, temperature-limited, 2.5 A/cm², compression 23.5.
- **Window:** CVD diamond, 88 mm aperture, two wavelengths thick; 705 W absorbed at 1 MW.
  Cooling changed from water to silicone oil (+35 °C calculated at the centre).
- **SN3a, old beam tunnel:** parasitic oscillations at 120–130 GHz in the beam tunnel
  (1–5 kW by calorimetry) limited the usable power. Above the limit the power drops,
  stray radiation rises and the tunnel can overheat.
  - Reliable long pulses at about 700 kW, 40 A, 37 percent with the depressed collector;
    3 min pulses at KIT (13 pulses at 10 percent duty, 690–714 kW at 38.7–40.2 A), 28 min
    at IPP.
  - Losses: internal RF 7.5 percent, external 7 percent of the generated power.
  - TEM00 content 97 percent.
  - Frequency falls about 260 MHz in the first second (from 140.33 GHz) as the cavity
    warms.
- **Fig. 4, short pulses:**
  - power against accelerating voltage at 36–38 A for four magnet settings (field and
    beam radius differ); only two are labelled, 5.56 T and 5.59 T. The curves flatten at
    their maximum where the beam-tunnel oscillations start;
  - maximum power against current at 5.56–5.60 T: about 360 kW at 37 A rising to about
    790 kW at 38.7–39 A, one point at 900 kW at 40.5 A; above about 40 A not accessible.
  - Data: `data/reference/gantenbein2011_fig4.csv`.
- **Beam tunnel:** a new one with corrugated copper rings (breaking azimuthal symmetry and
  axial periodicity) was tested in short-pulse tubes (`gantenbein2010parasitic`) and goes
  into SN4a.
- **Not in the paper:** the neutralised fraction (the bibliography note hoped for it).

## Fig. 4 against MUGS (2026-12-31)

**Set-up:** MUGS-3, preset `th1507` with 37 A, α 1.3, beam radius 10.1 mm, no spread; the
depression from the thin-shell formula at each voltage (5.2–5.5 kV, short pulses, no
neutralisation); MUGS's generated power times 0.925 for the 7.5 percent internal loss.
Script `mugs_scratch/gant_sweep.py`, not committed.

| Va (kV) | Measured 5.56 T (two curves) | MUGS 5.56 T | Measured 5.59 T | MUGS 5.59 T |
|---|---|---|---|---|
| 74 | 435–490 kW | 437 | – | 279 |
| 76 | 530–550 | 556 | 415 (76.2) | 382 |
| 77.5 | 600–620 | 648 | 473 | 465 |
| 79.5 | 665–672 | 758 | 568 | 586 |
| 81 | 622–670 (flat) | 829 | 597 (flat) | 675 |

- **Below the flat tops MUGS agrees within about 8 percent:** at 5.56 T up to 77.5 kV (0 to
  +8 percent), at 5.59 T up to 79.5 kV (−6 to +3 percent). The drop of about 140 kW from
  5.56 to 5.59 T at 77.5 kV comes out at 183 kW in MUGS.
  - No late onset here, unlike the EGYC sweep (NOTES_PAGONAKIS_2017.md) and FZK.
- **From about 79.5 kV (5.56 T) and 80 kV (5.59 T) the measured power flattens and MUGS
  keeps rising** (+13 percent at 79.5 kV, 5.56 T). The paper puts
  the flat tops down to beam-tunnel oscillations, which MUGS does not model, so the gap
  there is expected.
- **Frequency:** MUGS gives 140.22–140.30 GHz at 5.56 T; the paper's 140.33 GHz is the
  long-pulse start, not a value for these points.
- **Caveats:**
  - α held at 1.3; in a diode gun α rises with voltage at fixed fields, which would steepen
    MUGS's curves;
  - which of the two curves near the 5.56 T label it means is unclear, and the beam radii
    of the four settings are not given;
  - the 0.925 factor assumes the internal loss includes the cavity Ohmic loss.

## For MUGS

- A second measured W7-X sweep, at a different current from the Thumm 2007 one
  (NOTES_THUMM_2007.md), and the first where MUGS's power matches at two fields. Worth
  validation rows for `th1507` once the field and radius of each curve are known
  (Schlaich's or Kern's thesis may have them).
- The beam-tunnel limit sets the measured maximum, so power above about 650–700 kW at this
  current is not a test of the cavity model.
