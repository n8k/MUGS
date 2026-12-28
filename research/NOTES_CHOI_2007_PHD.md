# Notes on Choi 2007 (MIT thesis): how the 110 GHz tube's field was set, and two new curves

**Citation key:** `choi2007phd`

E. M. Choi, "Experimental study of a high efficiency gyrotron oscillator", PhD
thesis, MIT, September 2007 (hdl:1721.1/45418). All rights reserved:
paraphrased, numbers only. Read 2026-12-28 from Nate's PDF: chapters 3, 4 and 7,
Sec. 5.4.2-5.4.3 and Secs. 6.2-6.4. Not read: theory, converter design (5.2-5.3),
two-stage collector (6.5). Same tube as `mit-110-te22-6` (V-2003 cavity) and
`mit-110-te22-6-v2005`.

## How the field was set (Sec. 3.1.2)

- Main field = magnet current times **0.0976 T/A**. Better than 0.7 percent uniform
  over 25 mm; drift under 4 mT a day in persistent mode. The shape along the axis was
  measured (Sec. 4.5). **No error on the absolute value is given.**
- NOTES_ANDERSON_2004 quotes 0.095276 T/A from Tax 2013. If that is the same magnet
  (assumed), the constants differ by 2.4 percent, 105 mT at 4.37 T. So an error of 36 mT is
  possible, but Tax's constant would make the true field *lower*, and MUGS needs it
  higher. Tax's value was not checked again at its source.
- Alpha probe: about 10 percent, mostly its calibration.

## Two measured curves that do not use the output power

`tools/choi_field_checks.py`, chain 0.9.2, 96 kV, cold beam, depression from the current.

**Start current against field (Fig. 5-38).** Lowest field where TE22,6 can start, MUGS
minus measured, in mT (converter output):

| Alpha | 41 A | 40 A | 37 A | 32 A | 29 A | 26 A | 25 A | 23 A | 22 A |
|---|---|---|---|---|---|---|---|---|---|
| 1.2 | +33 | +32 | +31 | +33 | +34 | +37 | +48 | +38 | +29 |
| 1.3 | +31 | +30 | +29 | +29 | +27 | +23 | +18 | +11 | +6 |
| 1.4 | +31 | +30 | +28 | +27 | +25 | +20 | +13 | +4 | -4 |
| 1.5 | +31 | +30 | +28 | +28 | +24 | +19 | +12 | +3 | -6 |
| 1.6 | +30 | +30 | +29 | +28 | +25 | +20 | +12 | +3 | -6 |

- **From 29 to 41 A MUGS needs 24 to 34 mT more field, for any alpha from 1.2 to 1.6.** Of
  all the evidence this is the least sensitive to alpha, and it points the same way as the
  branch end (about +36 mT).
- The gap shrinks to about zero at 22 A for alpha 1.3 and above, so it is not one constant
  shift. Voltage and alpha of the measurement are not stated, and alpha changes with the
  current.
- The axial output scatters more: medians +27 to +54 mT. The two outputs' measured curves differ by
  up to 10 A at the same field, which no single-mode start current explains.

**Frequency against field (Fig. 5-39b).** MUGS minus measured, in MHz:

| Alpha | Field | Mean | Fields without a state |
|---|---|---|---|
| 1.3 | as stated | -8 | 4 of 11 |
| 1.3 | +36 mT | +27 | 1 of 11 |
| 1.4 | as stated | +6 | 4 of 11 |
| 1.4 | +36 mT | +42 | 0 of 11 |

- It does not decide. The frequencies fit better without a shift, but then the lowest fields measured
  have no steady state in MUGS; with 36 mT nearly all have one. (Part of the missing states are holes
  in MUGS's branch, see TODO.) The stated precision is 20 MHz, and the cavity's 0.01 mm tolerance
  is worth 55 MHz.

## Choi's own calculations do not share one field scale

- **Start currents (Fig. 4-3, 6 kV depression):** the lowest points of all eleven modes lie 58-59 mT
  *above* MUGS's fixed-field ones (96 kV, alpha 1.4, 6 kV depression; alpha of the figure not
  stated). MUGS at 98 kV without depression, alpha 1.6-1.8, comes within about 5 mT. Anderson's
  figure of the same kind agrees with MUGS without depression (NOTES_ANDERSON_2005).
- **MAGY with the launcher (Fig. 6-9, 1.58 MW, 42 A, alpha 1.3, 7 percent spread):** the field drawn
  is about 4.27 T (read off the axis, about 0.03), 0.1 T below the measured best point. It may be a
  nominal value.
- So neither figure is a reference for the field.

## Why TE19,7 takes the V-2003 cavity (Sec. 4.5)

The argument of `choi2006v2005`: with the beam at 0.48 of the wall radius, TE19,7 reaches its start
current first in V-2003 and TE22,6 in V-2005. The margins are 1-2 kV, from linear start
currents at one field that is not stated, with no multimode run. MUGS's 60 seeded runs do not
show the difference (NOTES_MUGS4). The thesis adds nothing that would explain MUGS's TE19,7 and
TE20,7 misses.

## Also in it

- **Power taken back after the cavity (Sec. 6.3):** MAGY falls from 1.58 to 1.44 MW 2-3 cm into the
  launcher, and the lowest spent-beam energy from 37.5 to 28.5 keV; measured onset of body current at
  25 kV depression. MUGS has no interaction after the cavity.
- **Fig. 4-8, power against current at 4.541 T, 96.7 kV: do not use.** The mode is not named, and
  its 1.3 MW at 40 A does not fit the 0.6 MW at that field in Fig. 4-7.
