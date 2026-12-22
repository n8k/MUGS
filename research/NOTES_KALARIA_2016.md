# Notes on Kalaria et al. 2016

**Citation key:** `kalaria2016demo236`

P. C. Kalaria, K. A. Avramidis, J. Franck, G. Gantenbein, S. Illy,
I. Gr. Pagonakis, M. Thumm, J. Jelonnek (KIT), *Systematic cavity design
approach for a multi-frequency gyrotron for DEMO and study of its RF
behavior*. Physics of Plasmas 23(9), 2016.

**How it was read (2026-12-21):** from the submitted EUROfusion preprint
WPHCD-PR(16) 16023, 14 pages; the journal version may differ in detail. The
whole text was read, but not the figures. The copyright is EURATOM and the
preprint restricts extracts, so these notes paraphrase and give numbers only.

## What it is

A design study, not a built tube: a 1 MW-class **hollow-cavity** gyrotron at
236 GHz for EU DEMO, operating in TE43,15. Franck 2017 (`kit-demo-238`) is
the coaxial 2 MW counterpart from the same group. The paper covers:

- **Design goals for DEMO** (Table 1): 230–240 GHz, 1–2 MW, over 60 % total
  efficiency, over 35 % interaction efficiency, 2–3 GHz step tuning, and
  30–40 GHz steps between operating frequencies. Constraints:
  - peak wall loading at most 2 kW/cm²;
  - emitter current density at most 4 A/cm², cathode field at most 7 kV/mm;
  - beam width at most λ/5, emitter radius 50–70 mm.
- **Mode selection.** Modes must have an eigenvalue above about 95 to keep
  the wall loading down at this frequency. For multi-frequency operation,
  four modes share a relative caustic radius of about 0.417, so one beam
  radius and one launcher serve them all:
  - TE31,11 at 170 GHz;
  - TE37,13 at 203 GHz;
  - TE43,15 at 236 GHz;
  - TE49,17 at 269 GHz.

  It is the QST mode family (`qst-170-te31-11`) extended upwards; the paper
  credits JAEA for 170 and 203 GHz. A separate step-tuning series, TE40,15
  to TE45,15 and TE43,16 (227–244 GHz), would need a Brewster window.
- **A step-by-step cavity design method** (Table 6), worth copying for the
  MUGS design side:
  1. radius and beam radius from the mode;
  2. initial geometry from experience;
  3. scan the midsection length;
  4. optimise the taper angles;
  5. tune the input taper and smoothing for full reflection;
  6. tune the output taper and smoothing for full transmission.

## The cavity (Table 5): a complete profile

| Section | Value |
|---|---|
| Input taper | 16 mm at 2.5° |
| Midsection | 12 mm, radius 20.88 mm |
| Output taper | 16 mm at 2.0° |
| Smoothing | 4 mm (input corner), 5 mm (output corner), each extending equally either side of the corner |
| Total length | 44 mm |
| Diffractive Q | 1443 |
| Ohmic Q | 62937 |

**Operating point:**

| Quantity | Value |
|---|---|
| Cavity field | 9.165 T |
| Beam energy | 61 keV |
| Beam current | 43 A |
| Pitch factor | 1.25 (assumed) |
| Beam radius | 9.06 mm |
| Peak wall loading | 2.0 kW/cm² |

- **Ideal beam:** 960 kW at 38 % interaction efficiency.
- **Realistic beam** (6 % velocity spread, λ/4 beam width): 920 kW at 36 %.
- **Start-up:** a 99-mode EURIDICE simulation with a diode-gun voltage ramp
  from 20 to 61 keV reaches the nominal mode stably.
- **Stability margin:** 1.3 keV of beam energy at 9.165 T, or 2 keV at
  9.177 T with somewhat less power.

## MUGS-1 against this cavity (Claude, 2026-12-21)

`cavity.tapered_cavity(20.88e-3, 12e-3, 2.5, 16e-3, 2.0, 16e-3, 4e-3, 5e-3)`,
with smoothing centred on each corner, as the paper defines it:

| Mode | Paper f (GHz) | MUGS-1 f (GHz) | Paper Q | MUGS-1 Q |
|---|---|---|---|---|
| TE43,15 | 236.1 | 236.028 | 1443 | 1428 (−1.1 %) |
| TE31,11 | 170.0 | 170.040 | 820 | 820 (0.0 %) |
| TE37,13 | 203.0 | 203.033 | 1171 | 1171 (0.0 %) |
| TE49,17 | 269.1 | 269.021 | 1839 | 1839 (0.0 %) |

- **This is the closest match to a published cavity so far.** Three of four
  Q values agree to the last digit. The KIT authors used their CAVITY
  package, which solves the same kind of equation MUGS-1 does. The
  remaining 1 % for TE43,15 may come from rounding in the table or a small
  difference in the profile. The paper's frequencies are operating values,
  so cold-cavity differences of about 0.03 % are expected.
- **Without smoothing**, Q comes out 31–56 % high. Smoothing matters a lot
  at these short cavities.
- **This settled the Rześnicki gap.** With its published 4 mm smoothing, the
  Rześnicki 2007 cavity now gives Q 1673 against 1662. The earlier claim
  that MUGS cannot model smoothing was wrong: `tapered_cavity` always could.
  Iatrou 1995 does not close the same way (see its notes).
- New tests: `test_kalaria_236ghz_cavity` (four modes, Q within 2 %), and a
  tightened `test_rzesnicki_te34_19_cavity_hollow_approx`.

## Used as MUGS-3's code benchmark (2026-12-22)

The thesis's Table 2.8 (σ 1.9e7 S/m, 9.165 T, 61 keV, 43 A, α 1.25: 960 kW,
38 %) and Fig. 2.6 (σ 1.4e7, 9.130 T, 58 keV, 39 A: 828 kW, 38.0 %) are the
code benchmark in `reference.KALARIA_236GHZ` and `mugs validate`:
MUGS-3 gives 960.3 kW and 812.5 kW. Details in `research/NOTES_VALIDATION.md`.

## Other useful material

- **Table 4: power and efficiency against midsection length**, 10–14 mm, at
  fixed 2 kW/cm² wall loading. Field, current, energy, Q, power and
  efficiency for each length. A clean target for MUGS-2 (self-consistent
  interaction) once it exists.
- **Table 7: sensitivity to each geometry parameter.** The midsection length
  matters most (about 26 % in power, 41 % in efficiency over 10–15 mm), then
  the taper angles, then the smoothing.
- **Table 8: more power needs more wall loading.** 1.07 MW at 2.18 kW/cm²,
  1.2 MW at 2.43 kW/cm². Power scales roughly with the allowed loading.
- **Wall conductivity.** An effective conductivity for hot, rough Glidcop
  falls from 2.12e7 to 1.82e7 S/m between 170 and 269 GHz (Table 9 and
  Appendix 1). A useful default for MUGS's ohmic-loss estimates.

## Follow-ups

- [x] Kalaria's PhD thesis (`kalaria2017phd`): read, see below.
- [ ] Table 4 as a MUGS-2 validation case.
- [ ] Use this paper's frequency-dependent conductivity in MUGS's
      wall-loading estimate (C1 add-ons).

## The PhD thesis (`kalaria2017phd`)

P. C. Kalaria, *Feasibility and Operational Limits for a 236 GHz
Hollow-Cavity Gyrotron for DEMO*, KIT Scientific Publishing 2017 (Karlsruher
Forschungsberichte aus dem IHM, vol. 12), doi:10.5445/KSP/1000073581;
Dr.-Ing. thesis, KIT, oral exam 29 June 2017. 270 pages.

**Licence:** the text is CC BY-SA 4.0; figures are excluded. Read
2026-12-21: Chapters 2, 5 and 7 and Appendix A.1 in depth; Chapters 3, 4
and 6 skimmed through their tables.

What it adds to the paper:

- **The same cavity, confirmed** (Table 2.4), with Q 1443 and the same
  operating point (Table 2.8).
- **The smoothing convention.** Table 2.4 and the Chapter 4 text give the
  smoothing lengths as 4 mm and 5 mm. Tables 5.7 and 7.1 give "2 / 2.5 mm"
  for the same cavity, which must be half-lengths (one side of the corner).
  MUGS's centred 4 mm and 5 mm smoothing matches the published Q, so the
  full lengths are 4 mm and 5 mm.
- **A 1.5 MW variant** (Table 5.7):

  | Quantity | Value |
  |---|---|
  | Mode | TE52,18 (eigenvalue 124.87) |
  | Cavity radius | 25.26 mm |
  | Midsection | 11.5 mm; other tapers and smoothing as before |
  | Beam radius | 10.93 mm |
  | Current, energy, field | 63 A, 74 keV, 9.355 T |
  | Output (realistic beam) | 1.53 MW at 34 % |

  MUGS-1 (Claude): 236.051 GHz, Q 1390. The thesis gives no Q to compare,
  so there is no test.
- **An eigenvalue limit of about 125 for hollow cavities** (Chapter 5).
  Above it, multi-mode simulations lose the mode before single-mode ones
  do, so mode competition, not detuning, sets the limit (Table 5.5). It is
  backed by start-current plots and mode-spectrum density (Section 5.6). A
  good rule of thumb for MUGS's mode-selection tools.
- **Mode classes by relative caustic radius** (Table 5.1). Classic hollow
  modes sit at about 0.47–0.48 (TE22,6 0.482, TE28,8 0.466); the
  multi-frequency family here is about 0.417.
- **Beam-quality effects** (Tables 2.6–2.7, at a slightly different
  operating point):

  | rms spread of v⊥ | rms spread of α | Output | Efficiency |
  |---|---|---|---|
  | 0 % | 0 % | 828 kW | 38.0 % |
  | 6 % | 15.4 % | 780 kW | 36.0 % |
  | 8 % | 20.5 % | 744 kW | 34.7 % |

  These are targets for MUGS-2 once it models spreads. The conversion from
  v⊥ spread to α spread is Eq. 1.12.
- **Beam misalignment tolerance:** about 0.3 mm for the 1 MW design, 0.225 mm
  for 1.5 MW (Table 7.1).
- **Effective wall conductivity** (Appendix A.1):
  - Glidcop's temperature dependence is a quadratic fit to Thales
    measurements (coefficients not in the text extracted here);
  - surface roughness uses the Hammerstad–Bekkadal factor
    1 + (2/π)·arctan(2(h/δ)²), with h about 0.1 µm rms;
  - the result is about 1.9e7 S/m at 236 GHz.

  A model MUGS could adopt for ohmic Q and wall loading.
- **Other chapters,** not used here: triode-type start-up for mode
  selectivity (Ch. 6), space-charge neutralisation in long pulses
  (Section 4.2), launcher design for step tuning (Section 3.3), and the
  in-house VISTAR code (Appendix A.4).
