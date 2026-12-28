# Notes on Kimura 1997: MIT 170 GHz TE28,8, five measured operating points

**Citation key:** `kimura1997phd`

T. Kimura, "Experimental study of a 1 MW, 170 GHz gyrotron oscillator", PhD
thesis, MIT, September 1997 (hdl:1721.1/43935; also on core.ac.uk). All rights
reserved: paraphrased, numbers only. Read 2026-12-28 from Nate's PDF: chapter 3
(cavity and gun design) and Secs. 4.1-4.2 (measurements). Not read: the theory
chapter, the mode converter.

Catalogue entry `mit-170-te28-8`, now a preset. The tube is a 3 microsecond
experiment with a triode gun and axial output, no converter.

## Why it matters

The thesis gives cavity, voltage, current, field, **alpha and beam radius at
each of five measured points**, in three modes. No other megawatt tube in the
catalogue has all of these together, so nothing in the beam has to be assumed.
It is also a second MIT tube to test the 110 GHz tube's field offset on.

## Cavity: the drawing, not the text

Fig. 3.3 dimensions everything. The text gives a 0.05 mm iris; the drawing gives
2.8 deg over 0.76 mm, which is 0.037 mm.

| | thesis | MUGS, drawing | MUGS, text |
|---|---|---|---|
| Cold frequency, TE28,8 | 170.066 GHz | 170.062 | 170.070 |
| Q, first axial mode | 1383 | 1383 | 1738 |
| Q, second axial mode | 285 | 281 | 324 |

The drawing is used. The text also has the uptaper end at 1.875 cm; the drawing
(1.807 cm) and Fig. 3.4 agree with each other, and the two arcs only fit 1.807.

Eleven of the twelve cold frequencies of Table 4.1 come out 3 to 5 MHz below
the thesis's. TE30,8 is 42 MHz off: probably a misprint. This is an independent
check of MUGS-1; the Q is not, since it chose the iris depth.

Measured frequencies are about 60 MHz above cold; the thesis puts that down to a
6 micrometre error in the wall radius.

## Which alpha

Table 4.2 lists the detuning 2/beta_perp^2 (1 - omega_c/omega). It is reproduced
within 0.01 at all five points with alpha at the **depressed** energy (depression
from `beam.space_charge_depression`, 5.0 to 8.2 kV), and is 0.06 to 0.12 too high
at the full energy. So the thesis's alpha is MUGS's.

## Power at the five points

`python tools/kimura_points.py`. Measured power divided by 0.89 (Sec. 3.8: wall
2.2, copper guide 4.4, silica window 3.9 percent). MUGS-3, one mode, at the
measured field, nothing adjusted:

| Mode | I [A] | B [T] | alpha | Measured, cavity [MW] | MUGS cold | MUGS, 8 % spread |
|---|---|---|---|---|---|---|
| TE27,8 | 36.5 | 6.580 | 1.41 | 1.22 | 1.10 (-10 %) | 1.00 (-18 %) |
| TE27,8 | 54.7 | 6.532 | 1.43 | 1.75 | 1.88 (+7 %) | 1.73 (-1 %) |
| TE28,8 | 36.4 | 6.717 | 1.59 | 1.20 | 1.24 (+3 %) | 1.13 (-6 %) |
| TE28,8 | 48.8 | 6.701 | 1.53 | 1.69 | 1.79 (+6 %) | 1.65 (-2 %) |
| TE29,8 | 35.2 | 6.850 | 1.41 | 1.24 | no steady state | no steady state |

The power is measured to 5 percent and alpha to about 0.13.

TE29,8: MUGS's branch ends 17 mT above the measured field (22 mT with spread).
With alpha 1.54, the top of the error bar, the gap is 2 mT.

## The 110 GHz tube's field offset

On `mit-110-te22-6` the measured low-field ends lie 37 to 53 mT below MUGS's
(alpha 1.4). Here:

| Test | Measured minus MUGS |
|---|---|
| Field of best measured efficiency, TE27,8 (two points) | +6, +7 mT |
| the same, TE28,8 (two points) | +23, +21 mT |
| the same, TE29,8 | -30 mT |
| TE28,8 lost on the voltage scan at 6.77 T (87.2 kV, alpha 1.67) | end at 6.756 T, inside |
| TE29,8 lost on the same scan (79 kV, alpha 1.96) | end at 6.791 T, -21 mT |

(Cold beam; with 6 to 8 percent spread the numbers move by 4 to 14 mT.)

**There is no common shift of -37 to -53 mT on this tube.** TE27,8 and TE28,8 show none;
TE29,8 shows about half of it, in both tests, and there the alpha error is large
enough to explain it. That speaks against a general field error in MUGS-3 and
for something specific to the 110 GHz experiment: its alpha, its field
calibration, or both. It does not prove it: these points were tuned for
efficiency, not to find the end of the branch, and the thesis says competition
stopped TE28,8 short of its best field.

The mode map (Fig. 4.9, `kimura1997_fig4-9_modemap.csv`) is weaker evidence, as
the mod-anode voltage and so alpha are not given for it. At 82.3 kV, 25 A, with
alpha read from Fig. 4.13 at the same compression (2.4 at most), MUGS can hold TE27,8, TE28,8
and TE29,8 at their lowest mapped fields at one or more of the mapped cathode
fields, but TE26,8 ends 12 to 44 mT and TE25,8 58 mT too high. Those two are
farthest from the window's match at 170 GHz. The thesis puts the reflection at
about 25 percent at TE27,8 and TE29,8 and says that it raises Q; MUGS has no
window reflection.

## Codes

At the design point (77 keV, 38 A, alpha 1.6, 8.28 mm, 10 percent spread) the
thesis's single-mode code gives 1.32 MW at 6.672 T and MAGY 1.20 MW at 6.70 T.
MUGS gives 1.14 MW at both; cold, 1.37 MW at 6.672 T. The single-mode difference
(-13 percent) is not explained; the thesis's Gaussian has 2 dv in the
denominator, so its "10 percent" may not be MUGS's rms.

## Open

- Run the mode map with `timedep.run_modes`, once alpha over the map is settled.
- Start-up: Fig. 4.8 gives the mode and the measured alpha at each voltage up to
  105 kV, at 6.77 T: a direct test for a multimode voltage rise.
- Window reflection of about 25 percent: worth a boundary-condition test?
