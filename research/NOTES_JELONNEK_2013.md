# Notes on Jelonnek et al. 2013: from W7-X towards the EU 1 MW ITER gyrotron

**Citation key:** `jelonnek2013ppps`

J. Jelonnek, G. Gantenbein, K. Hesch, et al. (KIT, CRPP, IPP, Thales, NTUA, NKUA, F4E),
"From series production of gyrotrons for W7-X towards EU-1 MW gyrotrons for ITER",
IEEE Pulsed Power & Plasma Science Conference (PPPS 2013), San Francisco,
doi:10.1109/PPC.2013.6627710.
- **Which paper this is:** the conference paper. The journal version, cited as ref. 5 of
  `pagonakis2015egyc`, is *IEEE Trans. Plasma Sci.* 42, 1135–1144 (2014).
- **Licence:** © 2013 European Union. These notes paraphrase and use values as data; the
  digitised profile is data.
- **Read in full:** 6 pages, 2026-12-31. All pages have a text layer; Figs. 2 and 3 were
  read as images.

## What it is

The final scientific design of the EGYC 170 GHz, 1 MW TE32,9 tube (`egyc-170-te32-9`):
gun, beam tunnel, cavity, converter and collector, and the plan for the short-pulse
prototype.

## Values

- **Gun (Table 1, at the cavity):**

  | | Start-up | Neutralised |
  |---|---|---|
  | Beam radius | 9.44 mm | 9.44 mm |
  | Beam thickness | 0.326 mm | 0.326 mm |
  | α | 1.46 | 1.29 |
  | Spread in v⊥ | 1.3 % | 1.1 % |
  | Beam voltage | 73.3 kV | 79.5 kV |

- **Cavity and performance (Table 2):** 6.78 T, 79.5 kV, 40 A, beam radius 9.44 mm, α 1.3.
  - Cold-cavity frequency 170.23 GHz.
  - 1.12 MW generated (35 percent electronic efficiency); 1.02 MW at the window,
    31.4 percent without the depressed collector.
  - Peak wall loading 2.4 kW/cm² at σ = 1.4e7 S/m.
  - 1.14 MW at the window at 45 A.
  - Computed with SELFT, EURIDICE and COAXIAL.
- **Start-up (Figs. 3 and 4):**
  - The accelerating voltage rises in about 1.6 µs.
  - Depression holds the beam at about 73 kV, while TE33,9 is excited first.
  - TE32,9 takes over above about 73 kV.
  - Through neutralisation (shortened in the simulation, a linear model) the beam voltage
    rises to 79.5 kV. The power rises from about 600 kW to the nominal value, and the
    electronic efficiency from about 20 to 34 percent.
- **Converter:**
  - Mirror-line launcher and three mirrors.
  - Gaussian content 98.6 percent at the window; stray 1.75 percent (SURF3D).
- **Collector:** the W7-X geometry, with axial (under 10 Hz) and transverse (50 Hz)
  sweeping.

## The cavity profile (Fig. 2, digitised)

`data/reference/jelonnek2013_fig2.csv`: wall radius and the magnet field along 107 mm,
read from the embedded image with the axis ticks calibrated. That is about 0.006 mm and
0.002 T per pixel; the line is about 3 pixels wide.

- **Input taper:** from 17.95 mm at z = 0, rising at about 2.3° to about 29 mm.
- **Straight section:** 19.24 mm, from about 31 to 41 mm, with rounded joins.
- **Nonlinear uptaper:** about 1.7° at first, flattening to 20.60 mm at 107 mm.
- **Field:** peaks at 6.78 T at about z = 37 mm, and falls to 6.61 T at z = 0 and 6.21 T at
  107 mm.
- **Check:** the TE32,9 cutoff of 19.24 mm is 170.03 GHz. With the axial mode, MUGS-1 puts
  the cold mode higher (below).

## MUGS checks (2026-12-31, chain 0.9.6)

**Cold cavity (MUGS-1)** on the digitised profile, smoothed over 7 points:
- TE32,9 at 170.218 GHz, against 170.23 GHz here and 170.204 GHz in
  `avramidis2015interaction`;
- diffractive Q 989.

**KIT's code benchmark (MUGS-3, single mode, uniform 6.78 T).** Inputs: 79.5 kV beam
voltage, 40 A, α 1.3, 9.44 mm, no spread (`avramidis2015interaction`).

| | Generated | Diffracted | Frequency | η_el |
|---|---|---|---|---|
| KIT, EURIDICE (floating carrier) and PIC | about 1087 kW | | 170.232 GHz | |
| MUGS-3, slow electrons | 1085 kW | 1062 kW (Ohmic 24 kW) | 170.245 GHz | 34.1 % |
| MUGS-3, relativistic electrons | 1126 kW | 1102 kW | 170.254 GHz | 35.4 % |
| KIT design (Table 2, 1.1 % spread) | 1.12 MW | | | 35 % |

- **Agreement:** MUGS-3 with slow electrons matches KIT's benchmark to 0.2 percent in
  power and 13 MHz in frequency. The relativistic option is 3.6 percent higher, close to
  KIT's design figure.
- **What the benchmark's 1087 kW means** (generated, or diffracted after Ohmic loss) is
  not stated in `avramidis2015interaction`. Either way MUGS is within 2.5 percent.
- **The best field** at this voltage is 6.780 T (slow) and 6.762 T (relativistic). So the
  benchmark point is MUGS's optimum as well.
- **Test:** `tests/test_jelonnek2013.py` (cold mode within 0.1 percent of 170.23 GHz; MUGS-3
  power within 3 percent of 1087 kW, frequency within 0.02 percent).

## For MUGS

- **The EGYC benchmark (TODO, PR #172) is done**, with the digitised cavity.
- **The `egyc-170-te32-9` preset can become complete** with this profile (as
  `cavity_profile_m`). That adds validation rows against the measured 811 kW at 36
  percent and the operating map. Left for a decision: it adds the tube to validation.
- **Start-up check for MUGS-4:** TE33,9 first, then TE32,9 above about 73 kV beam voltage
  (Fig. 4).
