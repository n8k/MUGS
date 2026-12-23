# Notes on Franck 2017

**Citation key:** `franck2017coaxdemo`

J. Franck, *Systematic Study of Key Components for a Coaxial-Cavity Gyrotron
for DEMO*. Dr.-Ing. dissertation, KIT, oral exam 21 February 2017
(supervisors J. Jelonnek and O. Dumbrajs). Published as Karlsruher
Forschungsberichte aus dem IHM, vol. 11, KIT Scientific Publishing 2017,
ISBN 978-3-7315-0652-2, doi:10.5445/KSP/1000068000. 274 pages, English.

**Licence:** the text is CC BY-SA 4.0. The cover, pictures and graphs are
excluded. Text and tables may be quoted with attribution, and copies or
adaptations must stay CC BY-SA. Figures must be redrawn from the numbers.
Page numbers are the printed ones.

First pass: Nate uploaded 2026-12-21; review and MUGS checks by Claude the
same day. Read from the extracted text. Pages with figures only were not
looked at as images. Chapters 1–2, the conclusion and Annexes B–C were read
in some depth; Chapter 3 (misalignment theory) was only skimmed.

## What it is

A design study, not a built tube: the physical design of the cavity and
the triode magnetron injection gun (MIG) for a 2 MW CW coaxial-cavity
gyrotron for DEMO. It covers:

- **Modes and frequencies.** Main mode TE49,29 at 237.5 GHz. The same tube
  also works at 203.75 GHz (TE42,25) and 170 GHz (TE35,21), each at a
  resonance of the output window.
- **Magnet.** Requirements for a 10.5 T superconducting magnet.
- **Insert.** Corrugation count, misalignment of the coaxial insert (the
  resulting mode deformation and stray radiation, and how the voltage
  depression changes), and inner modes.
- **Thermal effects.** How the cavity expands and deforms during operation.

Annexes A and B derive the theory from first principles:

- Annex A: voltage depression, plasma frequency, magnetic compression and
  Busch's theorem, the resonance condition, diffractive Q.
- Annex B: TE modes in coaxial cavities, the surface-impedance model for a
  corrugated insert, ohmic loading, mode–particle coupling.

Annex C describes the KIT codes: the CAVITY package, EURIDICE, and Franck's
own Design-o-mat, SCNCHIMP and WickedQueen.

## Why it matters for MUGS

1. **A third full cavity profile with operating point**, after Iatrou 1995
   and Rześnicki 2007. It includes the insert geometry and the beam from a
   simulated gun. New catalogue entry `kit-demo-238`.
2. **Annex B is the theory MUGS needs for a coaxial solver.** It gives:
   - the transverse field;
   - the impedance boundary condition for longitudinal corrugations, the
     surface-impedance model (SIM), with the effective impedance (Eq.
     B.17–B.19);
   - eigenvalue curves for a corrugated insert, normalisation, and ohmic
     loading.

   It is open-licensed, so the equations can be cited and followed closely.
   Together with Rześnicki's table of 45 competing modes (App. A.1), this is
   enough to build and check a coaxial eigenvalue solver.
3. **Design method and mode-selection rules.** These feed MUGS's design
   side:
   - Table 1.1 lists the main competitors of a co-rotating TE_m,p and their
     relative eigenvalues.
   - The p : m ≈ 0.57 rule (relative caustic radius ≈ 0.31) for coaxial
     modes.
   - A risk scale based on the eigenvalue (χ about 100, 150, 200).
4. **Survey of existing coaxial and multi-frequency designs** (Sec. 1.3.1).
   It gives a cross-check on two catalogue entries; see below.
5. **The code landscape.** Fig. 2.5 and Annex C show which KIT codes do
   what, and the known limits of the old ones. For example, SELFT cannot
   model a thick beam, does not compute ohmic loading, and exaggerates the
   effect of velocity spread. That is useful when comparing MUGS with them.

## Design numbers (TE49,29, 237.5 GHz)

Cavity (Tab. 2.2):

| Quantity | Value |
|---|---|
| Beam radius | 10.24 ± 0.143 mm |
| Cavity radius | 31.78 mm (pure standing wave would be 31.754 mm; cutoff 237.30 GHz) |
| Down-taper | 10 mm, 3.5° |
| Smoothing, down-taper to straight section | 2 mm |
| Straight section | 15 mm |
| Smoothing, straight section to up-taper | 4 mm |
| Up-taper | 20 mm, 3.0° (non-linear in the final design, not given) |

Insert (Tab. 2.3):

| Quantity | Value |
|---|---|
| Radius, upstream part | 8.66 mm |
| Upstream part | 10 mm, 0° |
| Smoothing | 2 mm |
| Downstream part | 35 mm, −1° |
| Corrugation depth (SIM parameter, groove ratio s/t = 0.5) | 0.3 mm |
| Recommended number of corrugations (Sec. 3.2) | about 100, about 0.3 × 0.3 mm |

The beam sits 20 Larmor radii from the insert, the same margin as the EU
2 MW ITER coaxial tube.

Operating point (Tab. 2.4, self-consistent multimode, EVRIDIKI):

| Quantity | Value |
|---|---|
| Cavity field | 9.58 T |
| Electron energy at cavity entry | 85.6 keV |
| Voltage margin to mode loss | 2 kV |
| Beam current | 69.3 A |
| Pitch factor at cavity entry | 1.22 |
| rms spread of v⊥ | 6 % |
| Peak wall loading: wall / insert | 2.0 / 0.2 kW/cm² |
| Output power | 1.9 MW |
| Electronic efficiency | 33 % |

Gun (Tab. 2.7, ESRAY, no interaction):

| Quantity | Value |
|---|---|
| Electrode potentials | anode and insert 0, cathode −87.43 kV, modulation anode −37.45 kV |
| At the cavity | 85.61 keV, α 1.22 (8.6 % spread), β_z 0.327, β⊥ 0.398, r_b 10.24 mm |
| Field at the emitter | 0.1909 T |
| Compression | 50.2 from the fields, 40.3 from the beam radii (non-adiabatic electrons near the emitter) |
| Emitter slant angle | fixed at 25° |

Multi-frequency results (Tab. 2.1, 2.9, 2.10):

| Mode | f (GHz) | B (T) | Output (MW) | Electronic efficiency | Peak wall loading (kW/cm²) |
|---|---|---|---|---|---|
| TE35,21 | 170.00 | 6.82 | 1.8 | 31 % | 1.3 |
| TE42,25 | 203.75 | 8.22 | 1.9 | 32 % | 1.7 |
| TE49,29 | 237.50 | 9.58 | 1.9 | 33 % | 2.0 |

The ohmic loading on the insert rises as the frequency falls. That is the
main argument in the thesis against coaxial tubes running at several
frequencies.

Alternative mode TE49,22 (Tab. 2.5): cavity radius 27.10 mm, same tapers,
insert about 8.55 mm, 9.26 T, 63.8 keV, 59.3 A, α 1.24, about 1.5 MW.

Magnet requirements (Tab. 2.6):

- peak field at least 10.5 T, flat to 0.1 % over ±5 mm;
- at the emitter, 2–5 % of the peak field;
- bore at least 270 mm.

**MUGS-1 against the published cavity** (Claude, 2026-12-21). Hollow solve
without the insert and without smoothing:

- TE49,29: 237.42 GHz, Q 3608.
- TE49,22 in its own cavity: 237.30 GHz, Q 3570.
- The thesis gives no Q, so there is nothing to compare. I added no test
  for this cavity.
- The insert matters more here than in Rześnicki's tube: the caustic is
  9.85 mm, only 1.2 mm outside the insert.
- The thesis's eigenvalues match the hollow Bessel roots to the printed
  precision, for example 158.058 for TE49,29. That is expected for an
  aligned insert well inside the caustic: Sec. 3.3 says coaxial and hollow
  modes "basically coincide" when aligned.

## SIM against COMSOL (Table 3.1)

Ten modes, TE49,27 to TE45,30, with the surface-impedance model's eigenfrequency
(f_SIM) against COMSOL's eigenfrequency solver on the full corrugated insert
(f_360). They agree to 1e-4 or better; the gap grows as the caustic ratio m/χ
falls (the field reaches further in to the corrugation). This is R19's
corrugated-insert check: MUGS's SIM must reproduce f_SIM to 0.1 %.

Transcribed 2026-12-23 to `data/reference/franck2017_t31.csv`
(`tests/test_coax_reference.py`). Two f_360 values are misprinted, the
hundreds digit wrong; the ratio column fixes them:

| Mode | printed f_360 | ratio × f_SIM |
|---|---|---|
| TE50,29 | 227.2891 | 239.2891 |
| TE49,29 | 227.3125 | 237.3125 |

The CSV keeps both the printed value and the corrected one.

## Mode selection (Sec. 1.2, 2.1.3)

- **Competitors** (Tab. 1.1, for high m, p and p/m ≈ 0.6). For a co-rotating
  TE_m,p the nearest are:
  - TE_m,p−2 (relative χ 0.96) and TE_m,p−1 (0.98);
  - counter-rotating TE_m−4,p+1 (0.988) and TE_m−3,p+1 (0.996);
  - co-rotating TE_m−1,p (0.992).

  The coaxial insert mainly suppresses TE_m−3,p+1; a rippled outer wall
  suppresses TE_m−1,p. Modes coupling below about 60 % of the main mode
  rarely take part.
- **Rule from existing coaxial designs.** Four existing coaxial designs lie
  on p : m ≈ 0.57, a relative caustic radius of about 0.31. There the main
  mode sits midway between its two main competitors (relative eigenvalues
  0.996 and 1.004).
- **Multi-frequency series.** Modes whose frequencies fall on the window's
  resonances and have the same relative caustic radius, so one beam radius
  serves all of them. The method is published separately as
  `franck2015modeselection`.
- **Risk scale** by eigenvalue: χ about 100 low risk, about 150 medium,
  about 200 high. Rześnicki's TE34,19 is 105.2. A 4 MW design with χ 168.6
  was dropped.

## Cross-checks with the catalogue

- **TCV dual-frequency gyrotron.** Sec. 1.3.1 names its intended modes as
  TE17,5 (84 GHz) and TE26,7 (126 GHz), citing Alberti et al. 2015. That
  supports the abstract of Alberti 2019 (TE17,5) over its Table 1 (TE17,6).
  Settled by Hogge et al. 2019 (`hogge2019tcvmw`): TE17,5 in both its table and abstract.
  Franck also notes that by his selection rule the upper mode should have
  been TE25,7.
- **FZK/EU 170 GHz coaxial pre-prototype** (`fzk-coax-170`). The thesis
  cites Rześnicki et al. 2010 (IEEE TPS 38(6)) for **2.2 MW record power**
  from the same pre-prototype, against 1.15 MW in Rześnicki 2007. Added to
  the inbox as high priority. It should replace the measured values in the
  catalogue once read.
- **Power budget for a 2 MW tube with a multi-stage depressed collector**
  (Tab. 3.2). It is a useful template for MUGS's efficiency bookkeeping,
  not data.

## Follow-ups

- [ ] Coaxial eigenvalue solver following Annex B (B.1–B.4, SIM boundary
      condition). Check it against Rześnicki App. A.1 and Franck Tab. 3.1
      (SIM versus COMSOL eigenfrequencies of 10 modes near TE49,29).
      Later stage, not now.
- [ ] Read `rzesnicki2010record` and update `fzk-coax-170`.
- [x] TE17,5 versus TE17,6 for TCV at 84 GHz: TE17,5 (Hogge et al. 2019).
- [ ] Consider the competitor rules of Tab. 1.1 and the p : m ≈ 0.57 rule
      for C1/mugs-web: "main competitors of this mode" as a quick output.
- Not followed up: insert misalignment (Sec. 3.3), inner modes (3.4), and
  thermal deformation (3.5). These are design-tolerance topics, far beyond
  MUGS's current scope.
