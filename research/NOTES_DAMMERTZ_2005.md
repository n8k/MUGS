# Notes on Dammertz et al. 2005: 140 GHz high-power gyrotron development for W7-X

**Citation key:** `w7x_gyrotron_fed2005`

G. Dammertz, S. Alberti, D. Bariou, P. Brand, H. Braune, V. Erckmann, G. Gantenbein, E. Giguet, R. Heidinger,
J. P. Hogge, W. Kasparek, H. P. Laqua, C. Lievin, W. Leonhardt, G. Michel, G. Müller, G. Neffe, B. Piosczyk,
M. Schmid, M. Thumm, "140 GHz high-power gyrotron development for the stellarator W7-X", *Fusion Eng. Des.*
74, 217–221 (2005), doi:10.1016/j.fusengdes.2005.06.067.
- **Licence:** Elsevier, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (5 pages).
- Tube: `th1507` (pre-prototype "Maquette" and prototype).

## What it reports

- **Table 1, design:** TE28,8, 1 MW, 80 kV, 40 A, beam radius 10.1 mm, cavity field 5.55 T, **gun field
  0.221 T**, cavity radius 20.48 mm, cathode–cavity distance 350 mm, launcher efficiency 98 percent, launcher
  taper 4 mrad, RF beam radius 23.3 mm at the window, waist 22 mm (250 mm outside the window).
- **Cavity:** smooth transitions 4 mm at the input and 6 mm at the output, and a non-linear uptaper: 99.9 percent
  mode purity instead of 98.5 percent without them (the catalogue's rounding values).
- **Launcher:** TE28,8 has a caustic-to-wall ratio of about 0.5, for which m = 3 dimples focus azimuthally;
  input radius 21.9 mm, 4 mrad uptaper, perturbation amplitude 0.041 mm, the two bunching perturbations offset
  by 17 mm; quasi-elliptical mirror and two toroidal mirrors. Window: 106 mm CVD diamond disc, 1.8 mm, 88 mm
  aperture. Body at 25–30 kV, collector grounded, sweeping magnets.
- **Maquette:** 1.15 MW in 1.5 ms at 34 percent without and 49 percent with depression; long pulses limited to
  100 s at 0.74 MW by pressure rise.
- **Prototype (Table 2):** 970 kW, 44 percent, 11.7 s (arcing); 890 kW, 42 percent, 180 s (supply limit);
  539 kW, 42 percent, 939 s at 27 A (pressure); 257 kW, 1300 s (pressure). Power saturated between 30 and 50 A,
  attributed to uneven emission (rough or porous patches seen on the emitter by electron microscope, uneven
  recrystallisation traces on the collector). Stray radiation measured 3 percent against about 2 percent
  calculated, about half absorbed inside; internal ion-pump parts heated to 220–260 °C or more, causing the
  pressure rise. Remedies for the series: emitter inspection, external ion pumps.

## MUGS checks

- **Gun field and compression:** 5.55 / 0.221 T is a compression of 25.1, which with a 10.1 mm beam puts the
  emitter at 50.6 mm, consistent with the 50 mm emitter radius of `dammertz2001frequenz` (PR #199). The
  catalogue's `b_gun_t` is 0.237 T (from `dammertz_w7x_kit`), which gives 23.5 and 48.9 mm. Both are published
  values, perhaps at different gun-coil settings; the value is left unchanged and the difference is recorded in
  a `b_gun_t` note. Which one MUGS-0 should use is Nate's call.
- The cavity rounding (4 and 6 mm), cathode–cavity distance and window values already match the catalogue.

## Status

Read in full: `mugs_status` fulltext.
