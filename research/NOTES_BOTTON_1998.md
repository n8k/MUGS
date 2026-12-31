# Notes on Botton et al. 1998: the MAGY code

**Citation key:** `botton1998magy`

M. Botton, T. M. Antonsen Jr., B. Levush, K. T. Nguyen, A. N. Vlasov (University of
Maryland, NRL), "MAGY: A time-dependent code for simulation of slow and fast microwave
sources", *IEEE Trans. Plasma Sci.* 26(3), 882–892 (1998), doi:10.1109/27.700860.
- **Licence:** IEEE, all rights reserved. These notes paraphrase.
- **Read in full:** 11 pages, 2026-12-31. The equations are images and were not
  transcribed; the model is described from the text.

## Why it was wanted

MUGS is compared with MAGY at the MIT 110 GHz tube (`choi2004magy`, NOTES_CHOI_2004.md,
NOTES_MUGS4.md). These were the questions about MAGY's set-up: its output condition, how
it starts runs, how it defines α and the spread, and whether its triplet result could come
from the code.

## The model

- **Fields: generalised telegrapher's equations** (after Reiter 1959).
  - TE and TM modes of the local waveguide, in a wall radius that varies with z.
  - Three kinds of coupling between modes: the varying wall, finite wall conductivity, and
    the beam current.
  - Jumps in the wall use mode-matching matrices, as in CASCADE, so MAGY and CASCADE give
    the same cold frequencies.
  - The longitudinal fields have their own expansion, which carries the space-charge
    field.
- **Time stepping:** a semi-implicit predictor–corrector with a convergence operator that
  is tridiagonal in z and diagonal in mode. Second order in z, which avoids the spurious
  growth of evanescent modes. The step is a fraction of the fill time and is not limited by
  the Courant condition.
- **Electrons:** relativistic guiding-centre equations in an arbitrary B(z).
  - Trajectory approach: electrons cross the cavity in less than the fill time. At each
    time step an ensemble is integrated in z (RK4) through the frozen fields.
  - About 100 trajectories: initial gyrophases, spreads in energy and pitch angle, and
    guiding-centre spread.
  - Guiding centres follow field lines; the radius comes from flux conservation.
  - The guiding-centre angle is taken as zero, since averaging over injection time stands
    in for averaging over gyrophase.
- **Examples:**
  - **NRL two-cavity 35 GHz gyroklystron.** Beam spread is given as a spread in
    perpendicular velocity (3.92 percent). Raising it to 4.70 percent brings the peak
    efficiency down to the measured value but narrows the bandwidth to 0.29 percent
    (0.34 measured).
  - **An eight-period BWO,** with five TM modes; the frequencies converge slowly with
    the number of modes.

## What it settles, and what it does not

- **Spread convention:** MAGY's input is a spread in perpendicular velocity. So the
  "5.5 percent" of `choi2004magy` is most likely δv⊥/v⊥, MUGS's `velocity_spread`, as it
  was run in NOTES_CHOI_2004.md. That is an inference from the code paper; Choi does not
  say it.
- **α:** an "average pitch angle" is an input. Where along the beam it is defined is not
  stated here.
- **Not in this paper:** the output boundary condition, how runs are started (from noise
  or seeded, fixed field or continuation), and the multimode set-up used later for the MIT
  tube. These belong to the later version (Vlasov et al. 2001, "Simulations of
  multifrequency processes in fast wave devices by MAGY").
- **Guiding-centre angle:** one angle, zero.
  - Beat terms between modes of different m depend on the guiding-centre angle through
    e^{i(m1−m2)φ}.
  - For an equidistant triplet (2m2 = m1 + m3, as TE21/22/23,6) the phase-amplitude term
    has no φ dependence, so one angle is enough there (NOTES_NUSINOVICH_1986.md).
  - For two modes of different m it misses the averaging over φ that MUGS-4 does with
    `n_angles`. Their time beat may still average it out.
- **Trajectory approach:** MAGY is a trajectory code, like EURIDICE, SELFT and MUGS-4. Its
  multimode results carry the limits found in `avramidis2015aci` when the envelope beats
  within the transit time (NOTES_AVRAMIDIS_2015_ACI.md).

## For MUGS

- Treat MAGY's spread as δv⊥/v⊥ in comparisons.
- MAGY's triplet result at MIT cannot be put down to a missing φ average: for that
  triplet the coupling does not depend on φ.
- To learn MAGY's output condition and start-up, the paper to find is Vlasov et al. 2001
  (IEEE TPS 29, or the IVEC/IRMMW digest), or the MAGY manual.
