# Notes on Advani 1999: MIT 140 GHz TE21,13 coaxial tube

**Citation key:** `advani1999phd`

R. N. Advani, "Experimental investigation of a coaxial gyrotron oscillator", PhD
thesis, MIT, July 1999. All rights reserved: paraphrased, numbers only. Read
2026-12-28 from Nate's PDF: chapter 4 to the gun tables, chapter 5, Sec. 6.3. Not read:
the ferroelectric cathodes (chapters 2-3 in full), the converter design.

**Verdict: good for the coaxial mode solver, not for power. Not a catalogue tube.** The beam was
badly uneven in azimuth; about 1 MW was reached against a 3 MW design, and the author puts much of
that down to the beam.

## Cavity

- **Coaxial mode frequencies (Fig. 4.8):** nine modes against the radius of a smooth insert.
  `coax.eigenvalue` agrees within 0.002 up to 7.2 mm (test `test_advani_coaxial_mode_frequencies`);
  the insert built is 6.02 mm. Near 7.7 mm the gap grows to 0.013, on steep curves read by eye.
- **Wall radius:** the drawing (Fig. 4.2) gives 0.965 in, whose cutoff is 133 GHz. The twelve calculated
  frequencies of Fig. 5.7a all give 23.26 mm (spread 0.012 mm), 0.916 in: probably a misprint for 0.915.
- **Q:** 1386 from the drawing's lengths with 23.258 mm, against 1467 in Table 4.1. The drawing and
  the field plot (Fig. 4.4) show different tapers.
- The design mode rotates against the electrons. A preset holds only co-rotating modes, so the runs
  below used the co-rotating beam radius of equal coupling.

## Empty cavity, 85 kV, 65 A, 5.46 T (Fig. 5.10)

MUGS-3, cold beam, depression 14-17 kV: TE21,13 at 2.11, 2.11 and 1.90 MW for alpha 1.31, 1.43 and
1.55; no state found at 1.71. Measured
0.62 to 0.96 MW; the author's single-mode code 1.44 MW.

- **Open:** the design curves (Fig. 4.7, 95 kV, alpha 1.5) are best near 5.725 T; MUGS is best at 5.618 T
  without depression.
- **Field offset:** this tube does not settle it. No shift is needed, and 36 mT is not excluded: a 10
  percent error in the 15 kV depression moves the field by about 15 mT.
