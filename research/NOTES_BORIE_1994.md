# Notes on Borie 1994: second-harmonic gyrotrons in the submillimetre region

**Citation key:** `borie1994secondharmonic`

E. Borie (KfK ITP), "Study for second harmonic gyrotrons in the submillimeter region",
*Int. J. Infrared Millim. Waves* 15(2), 311–337 (1994), doi:10.1007/BF02096244.
- **Licence:** Plenum (now Springer), all rights reserved. Paraphrased, numbers only.
- **Read in full:** 27 pages, 2027-01-01, a poor scan: the text layer garbles equations and
  several figures (Figs. 3, 10) are unreadable; pp. 2–4 checked as images. The text layer
  gives the 2.425 mm cavity's TE2,3 as 195.365 GHz; the page image shows 196.365 GHz.
- Cited by Kartikeyan et al. 2004 (NOTES_KARTIKEYAN_2004.md) for its harmonic formalism, and by
  Peponis 2023 for the general case for second-harmonic operation.

## What the paper does

Calculations for the step-tunable submillimetre second-harmonic gyrotrons of Fukui University
and the University of Sydney (Idehara et al. 1992, 1993; Brand et al. 1992), with calculated
cold-cavity field profiles in place of the sinusoidal ones used by Brand et al.

- **Start current at harmonic s (Eq. 4):** inversely proportional to
  Q (s^s / 2^s s!)² β⊥0^{2(s−1)} J²_{m±s}(x R_e/R_0) / ((x² − m²) J_m²(x)), i.e. for s = 2 the
  usual coupling factor times (1/4) β⊥². Gaussian profile: |∫ f e^{iΔz} dz|² ≈ L²π/4 ·
  exp(−(ΔL)²/8); Brand's sine profile gives a different form. The linear start currents agree
  with the nonlinear theory extrapolated to low power (a few percent of the expected output).
- **Mixed rotation:** for a beam off axis or not uniform, the coupling becomes
  cos²Θ J²_{m−s} + sin²Θ J²_{m+s} with a "mixing angle" Θ (π/4 for a standing wave). A small
  standing-wave admixture explains standing patterns on thermal paper without the mode being
  standing; which rotation is favoured depends on the beam radius (e.g. TE2,6 and TE2,3
  counter-rotating preferred at R_e/R_0 = 0.477, about equal at 0.514).
- **Iris to favour the second harmonic (Fig. 1):** a small step down in radius δR before the
  output taper, below cutoff for the second-harmonic mode but not for the fundamental, raises
  only the former's Q. For the 1.615 mm Sydney cavity this needs δR about 0.2 µm (and in any
  case under 0.75 µm): not machinable there, possibly useful at lower frequency, with mode
  conversion at the iris to be included. (The MIT 250 GHz tube's unintended iris, noted in
  the catalogue's `mit-460-te0-6` notes, is the same effect.)
- **Equations (Eqs. 1–2, 4–5):** single-mode and multimode slow-time equations at arbitrary
  harmonic in the Fliflet / Jödicke / Borie form; a relative phase average replaces the
  average over guiding-centre azimuth when s1 m1 ≠ s2 m2. Two-mode equilibria found by
  integrating the mode-energy equations in time (Eq. 5).

## Cavities and numbers

Cold frequency and diffractive Q (geometry other than the radius not given):

| R_0 | Mode (harmonic) | f (GHz) | Q_D |
|---|---|---|---|
| 1.615 mm | TE2,6 (2) / TE0,6 (2) / TE2,3 (1) | 576.569 / 579.609 / 294.681 | 57 994 / 60 147 / 10 798 |
| 2.425 mm | TE2,6 (2) / TE0,6 (2) / TE2,3 (1) | 384.046 / 386.074 / 196.365 | 33 179 / 33 670 / 6166 |
| 1.95 mm | TE10,4, TE5,6, TE3,7, TE1,8, TE8,5, TE4,7, TE2,8, TE0,8 (2) | 581.555 … 633.977 | 30 633 … 38 111 |
| 1.95 mm | TE1,4, TE4,3 (1) | 286.738, 310.596 | 5160, 6294 |

For the 1.95 mm cavity the total Q is dominated by the ohmic Q.

- **Start currents (Figs. 5–6, 39 kV, α 1.5):** R_e 0.83 and 0.77 mm in the 1.615 mm cavity;
  current for 1 kW (Figs. 7–8). 1.95 mm cavity at 30 kV, R_e 0.60 and 0.65 mm (Figs. 9–12,
  current for 200 W).
- **Predicted against observed (1.95 mm, R_e 0.60 mm):** expected TE2,8−, TE4,7+, TE8,5−, TE3,7+,
  TE1,8−, TE5,6+, TE4,3−, TE1,4+; observed TE0,8 (636 GHz), TE4,7 (629), TE1,8 (595), TE3,7
  (593), TE7,2 (316), TE4,3 (312), TE1,4 (288). The author has no explanation (beam radius,
  alignment, or window reflections suggested).
- **Two-mode competition (2.425 mm, 7.34 T, 39 kV, α 1.5, R_e 1.25 mm; Figs. 13–17):** TE2,6 at
  the second harmonic against TE2,3 at the fundamental. At 0.25 A TE2,6 holds and TE2,3 is
  suppressed; above 0.29 A TE2,3 can start beside it (multimoding at 0.30 A); higher still only
  TE2,3 (single-mode minimum about 0.27 A; 3.9 kW at 0.30 A). The outcome changes over a few
  10 mT (7.33–7.35 T); at 7.35 T TE0,6 is preferred at low current in a very narrow range.
  Agrees reasonably with Brand et al. 1992.

## MUGS check (2027-01-01)

- **Cutoffs:** every tabulated frequency sits 0.07–0.30 GHz above the hollow TE cutoff of its
  radius (e.g. TE2,6 in 1.615 mm: cutoff 576.503, paper 576.569), and within one cavity the
  offsets scale as 1/f, as for a fixed effective length (about 17 mm for the 1.615 and 2.425 mm
  cavities, 11 mm for the 1.95 mm one, from Δf ≈ c²/(8 f L²)). Nothing inconsistent apart from
  the scan's 195.365.
- **Iris:** TE2,6's cutoff radius at 576.569 GHz is 1.61482 mm (δR 0.18 µm) and TE2,3's at
  294.681 GHz is 1.61425 mm (δR below 0.75 µm), the paper's numbers.
- No interaction check: the cavity profiles are not given.

## For MUGS

- The harmonic factor (s^s / 2^s s!)² β⊥^{2(s−1)} is the check for `linear.start_current` with
  `interaction.couple(..., n=2)` (the linear module already takes the harmonic through the
  coupling). Kartikeyan 2004's Fig. 2 (TE4,2 against TE3,1) is a case with a full cavity.
- Figs. 13–17 are a reference for fundamental against second-harmonic competition once MUGS-4
  or the chain takes modes at different harmonics together; no cavity profile, so qualitative
  only.
- The mixing angle is the simplest model for a beam off axis; MUGS treats rotating modes only.
