# Nusinovich et al. 2001 — azimuthally nonuniform emission (MAGY)

**Citation key:** `nusinovich2001emission`

Source: G. S. Nusinovich, A. N. Vlasov, M. Botton, T. M. Antonsen Jr.,
S. Cauffman, K. Felch, "Effect of the azimuthal inhomogeneity of electron
emission on gyrotron operation", *Phys. Plasmas* 8(7), 3473–3479 (2001),
doi:10.1063/1.1379968. AIP, all rights reserved: paraphrased.

## What it does

MAGY (time-dependent, multimode) extended to beams whose current varies
around the azimuth. The current is written as I(ψ) = I0 u(ψ), mostly
u = 1 + u1 sin ψ. Applied to a 110 GHz TE22,6 gyrotron close to the CPI
design, with the 1.5 MW beam: 96 kV, 40 A, alpha 1.435, **5.5 percent rms
orbital velocity spread**, external field 4.4318 T for 1.5 MW.

## Findings

1. **Mode coupling.** In a perfectly symmetric tube, modes with different
   azimuthal index couple only nonlinearly (e.g. a quasi-equidistant triple
   TE21,6 / TE22,6 / TE23,6 with m1 + m3 = 2 m2). A current harmonic u_l
   couples modes whose indices differ by l already in the linear regime, much
   like an off-axis beam (Dumbrajs and Liu 1992; Nusinovich, Dumbrajs and
   Levush 1995).
2. **Satellites.** Even with uniform emission, TE21,6 and TE23,6 appear at
   about 100–200 W (parametric / sideband processes). Nonuniformity makes
   them beat and spike (peaks several times higher) without raising their
   average much. Without velocity spread they are several times stronger;
   spread halves them. With nonuniform emission TE23,6 is excited inside the
   cavity, not only in the uptaper. Satellite power depends strongly on the
   uptaper shape (much lower in smooth uptapers): **interaction in the
   uptaper matters**, the same lesson as the Tax B(z) result.
3. **Efficiency.** In a single mode, nonuniform current alone changes little;
   the loss comes because alpha and the velocity spread depend on the local
   current density (from EGUN, their Fig. 6 for a 1 MW CPI gun). Each
   azimuthal beamlet gets the alpha and spread of its own current. With
   u = 1 + u1 sin ψ the efficiency falls noticeably only for u1 above about
   0.5 (Fig. 7; 1 MW tube, 80 kV, 40 A, alpha 1.066). With the measured
   nonuniformity of that tube (Bishofberger 1996): 21.4 percent instead of
   23.3 percent, 8 percent relative; scaled to an optimal 35 percent tube,
   about 32 percent. Summary: 2–3 points of efficiency.

## For MUGS

- **The MIT 1.5 MW gap.** The MIT gun's azimuthal current scan varied by a
  factor of up to 5.2 between maximum and minimum (anderson2002gun). For
  u = 1 + u1 sin ψ that is u1 of about 0.68, above the 0.5 where the loss
  becomes noticeable. An 8 percent relative loss would take MUGS-3's
  1.526 MW (alpha 1.33, 5 percent spread) to about 1.40 MW, the measured
  value. Together with alpha (about 1.24 alone would do it), the gap is
  covered twice over; the two cannot be separated with what is published.
- **Can MUGS model it?** In the single-mode steady state, yes, in the same
  way as the velocity spread: azimuthal beamlets as extra electron classes,
  each with its own current weight u(ψ) and its own alpha and spread. What is
  missing is alpha(I) and spread(I) for the MIT gun (an EGUN result like
  their Fig. 6); with the same alpha everywhere the beamlets act alike and
  nothing changes. The mode coupling and satellites need a multimode model
  (MUGS-4, post-v1).
- **Code-to-code point (loose).** At their parameters (alpha 1.435,
  5.5 percent spread, 4.4318 T, 1.5 MW in MAGY) MUGS-3 on the Anderson
  cavity gives 1.42 MW at 4.4318 T with depression (best 1.635 MW at
  4.406 T); without depression 4.4318 T lies below the branch end. Not a
  clean comparison: their cavity is "close to the CPI tube" (regular section
  quoted as 2.5–5.2 cm, longer than Anderson's), and Anderson's MAGY curve
  for the MIT tube peaks near 4.37 T, so the two MAGY runs differ.
- Their quoted 5.5 percent rms orbital spread for this beam is the value to
  prefer over the gun paper's "about 5 percent".
