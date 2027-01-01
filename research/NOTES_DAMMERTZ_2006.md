# Notes on Dammertz et al. 2006: high-power gyrotron development at FZK (invited review)

**Citation key:** `dammertz2006fzk`

G. Dammertz, S. Alberti, A. Arnold, et al. (31 authors; FZK, CRPP, IPF Stuttgart, IPP, HUT, TED),
"High-power gyrotron development at Forschungszentrum Karlsruhe for fusion applications",
*IEEE Trans. Plasma Sci.* 34(2), 173–186 (2006), doi:10.1109/TPS.2006.872176. Invited paper.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only.
- **Read 2027-01-01:** text in full; pp. 2–5 and 7–8 as images (Tables I–II and IV, Figs. 3–7, 13–14).
  Table III (power dissipation per component) read from the PDF Nate uploaded, 2027-01-02.

## W7-X 140 GHz TE28,8 gyrotron (catalogue `th1507`)

- **Design (Table I):** 1 MW, 81 kV, 40 A, 140 GHz, TE28,8, cavity radius 20.48 mm (diameter 40.96 mm),
  14.5 mm long, linear input taper 2.5°, non-linear uptaper starting at 3°, smoothing 4 mm (input) and
  6 mm (output), mode purity 99.9 percent, beam radius 10.1 mm, cold Q 1100, α 1.3; dimpled-wall
  launcher (input radius 21.9 mm, taper 0.004 rad, perturbation 0.041 mm), three mirrors, calculated
  98 percent conversion. CVD-diamond window 106 mm across, 1.8 mm (4 half-wavelengths), aperture 88 mm,
  tan δ 4e-5 (about 700 W absorbed at 1 MW). Design depression: cathode −54 kV, body +27 kV (46 percent).
  All already in the catalogue from other sources; Table I's Q 1100 is the same value that Thumm 2019
  lists (the catalogue's cold MUGS-side value is 855; see its `q_diffractive` note).
- **Development tubes (Table II):** prototype 970 kW, 44 percent, 11.7 s (arcing); 890 kW, 42 percent,
  180 s (power supply); 539 kW, 939 s and 257 kW, 1300 s (pressure). Output saturated at 40–50 A,
  traced to non-uniform emission (SEM of the cathode); stray radiation 3 percent, about 1 percent
  absorbed inside; ion getter pumps above 260 °C, moved outside in the series tubes.
- **First series tube (SN1):** no saturation to 50 A: 1150 kW, 30 percent (5.53 T, beam radius
  10.36 mm held constant; Fig. 3, `data/reference/dammertz2006_fig3.csv`); below 30 A the mode was not
  excited at that radius. Gaussian content 97.5 percent with a 12 mm beam shift at the window. TE28,8
  only for beam radii 10.25–10.45 mm (arcing below, wrong mode above; Fig. 7). Best voltage follows
  B/γ = const (Fig. 6). Internal ohmic losses about 4 percent with a 1.8 factor; stray 3 percent
  (2 percent predicted). **920 kW for 180 s** at 40.6 A, 81 kV: 27.9 percent, **43.4 percent with
  28.5 kV depression**; **569 kW for 1893 s** (1.1 GJ) below 30 A.
- **Power budget of SN1 (Table III, kW and percent of generated):**

  | | 180 s (43.4 percent with depression) | 1893 s (36.5 percent) |
  |---|---|---|
  | Generated | 970 ± 50 (100) | 607 ± 30 (100) |
  | Ohmic losses | 40 ± 8 (4.2) | 26 ± 5 (4.2) |
  | Internal stray radiation | 9.6 ± 2 (1.0) | 7.5 ± 1.5 (1.2) |
  | Window losses | 1.5 (0.2) | 1.0 (0.2) |
  | Output | 920 ± 45 (95) | 569 ± 30 (93.8) |
  | External stray radiation | 14 ± 3 (1.4) | 12 ± 3 (1.9) |
  | Directed power | 906 ± 45 (93.5) | 557 ± 28 (91.8) |

  The rows close: 970 − 40 − 9.6 − 1.5 = 918.9 and 607 − 26 − 7.5 − 1.0 = 572.5 against 920 and 569 (within
  the quoted errors). Output / generated is 0.948 and 0.937, the same as the prototype's 0.948 in
  NOTES_VALIDATION.md (a different tube and table). The ohmic share (4.2 percent at both lengths) is where the
  text's "about 4 percent with a 1.8 factor" comes from; which components it covers is not stated. For
  comparison, MUGS's ideal-copper cavity loss for `th1507` is about 1.3 percent and 2.1–2.3 percent with a
  factor 1.6–1.8 (NOTES_DELIPRIMIS_2025.md), so about half of the 4.2 percent would be outside the cavity
  (uptaper, launcher, mirrors), if the 1.8-factor cavity figure is right. Not checked further.

## 170 GHz coaxial pre-prototype (catalogue `fzk-coax-170`)

- Industrial 2 MW design (Table IV): TE34,19, 170 GHz, 75 A, 90 kV, above 45 percent, 6.87 T, beam
  radius 10 mm, beam width 0.25 mm, cold Q 1660, α 1.3. FZK magnet limited to about 6.7 T, so below
  80 kV and about 1.5 MW in the short-pulse pre-prototype.
- Gun: coaxial MIG, 4.2 A/cm² at 75 A, α about 0.9 at 60 kV and 1.3 at 75 kV, 2–3 percent rms
  transverse spread; no trapped-electron regions (the 165 GHz tube's Penning discharge).
- **Cavity (Fig. 13): 18 mm cylindrical part**, parabolic smoothing "radius" 4 mm, insert down-tapered
  1° with **72 grooves 0.35 mm wide, 0.45 mm deep**; outer-wall loading below 2 kW/cm² (ideal copper),
  insert 5 percent of it; 13-mode start-up simulations. The catalogue has 16 mm and 75 grooves
  0.44 mm deep from Rześnicki 2007 (the later design); the 18 mm here may count the roundings
  differently, or be the earlier design. Noted in the catalogue, not changed. Piosczyk et al. 2004
  (`piosczyk2004coax170`, Fig. 1) draws 16 mm and 75 × 0.35 × 0.44 mm, agreeing with the catalogue.
- Quartz window, 100 mm aperture, 15 half-wavelengths at 170 GHz (the industrial tube: diamond, 5).
- Low-frequency parasitics at 68, 259, 328 MHz (cathode–insert–anode resonance, CST), cured by
  absorbers at the insert's base.
- **Measured (Fig. 14), 6.72 T:** TE34,19 at 63–73 kV (the figure labels 169.88 GHz, the text 170.0 GHz),
  1.15 MW and 20 percent at 73 kV; above 73 kV TE33,19 at 167.8 GHz, which the simulations did not
  predict. Mirrors designed for a different launcher by mistake: about 8 percent stray losses; four
  water-cooled absorber tubes take about 25 percent of the stray power.

## Step-tunable gyrotron

Brewster-window design for 105–143 GHz: diamond's Brewster angle 67.2° (εr 5.67); minimum beam radius
10.1 mm at 140 GHz and 11.6 mm at 105 GHz in a 50 mm × 150 mm window guide; a 140 mm Element Six disc
with two cracks, usable elliptical area, low loss tangent (Fig. 17; values not read).

## MUGS check

No new cavity: everything in the W7-X design is already in `th1507`. The Brewster angle of diamond,
arctan √5.67 = 67.2°, agrees. The SN1 power-against-current data are now a possible validation row at
5.53 T, 10.36 mm (voltage not stated, so α and energy would have to be taken from elsewhere).

## For MUGS

- `th1507` gains a `power_measured_max_w` note with the SN1 numbers; `fzk-coax-170`'s `cavity_length_m` note
  records the 18 mm / 72 × 0.45 mm drawing against the entry's 16 mm / 75 × 0.44 mm.
