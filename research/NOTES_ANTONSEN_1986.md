# Notes on Antonsen, Manheimer and Levush 1986: AC and DC transverse self-fields

**Citation key:** `antonsen1986selffields`

T. M. Antonsen, B. Levush (University of Maryland), W. M. Manheimer (NRL), "Effect of AC
and DC transverse self-fields in gyrotrons", *Int. J. Electronics* 61(6), 823–854 (1986),
doi:10.1080/00207218608920924.
- **Licence:** Taylor & Francis, all rights reserved. These notes paraphrase; values read
  off figures are approximate.
- **Read in full:** 32 pages plus the download cover, 2026-12-31. The PDF has no text
  layer, so every page was read as an image.

## Why it was wanted

To see what MUGS leaves out by treating space charge as one depression value at the mean
beam radius (MODEL.md §2c) and by ignoring AC space-charge fields in the interaction.

## Formulation (§2, Appendix A)

- Relativistic Vlasov equation, transformed to guiding-centre position, gyrophase in a
  frame rotating at about the gyrofrequency, magnetic moment μ and canonical axial
  momentum P_z.
- Averaged over the fast gyro period: one slow-time Hamiltonian H = γ̄mc² + ⟨qΦ⟩ − Ωμ
  (Eqs. 11–13) gives all the slow equations of motion. Ordering: the wave is near one
  cyclotron harmonic, and axial variation is slow. Oscillators only, laboratory frame.
- Fields from Maxwell's equations with the beam's charge and current (Eqs. 14–15). The
  paper gives results only in the linear regime.

## DC self-fields (§3, Appendix B)

- **Steady, axially uniform self-fields** leave μ and P_z constant. They only make the
  guiding centres drift (E×B, a tilt term and a ∇B term, Eq. 19) and shift the
  gyrofrequency (Eq. 16).
- **The gyrofrequency shift has three parts:**
  - δΩ⊥, the transverse electric field plus the transverse self magnetic field; they
    combine to a factor γ_z⁻² (Eq. 17a, 18a);
  - δΩ_z, the beam's diamagnetic depression of the axial field (Eq. 17b, 18b); for a cold
    beam it dominates δΩ⊥ when 2β⊥² > 1 − β_z²;
  - δΩ_v, the change of γ as guiding centres at different radii sit at different
    potentials (Eq. B24); with a mono-energetic injected beam this is an energy spread.
- **A spread of guiding-centre radii therefore becomes a current-dependent spread of
  gyrofrequency,** which lowers efficiency the way an energy spread does.
- **Numbers (Figs. 1–3),** beam at 0.86 of the wall radius (the field peak of TE1,4),
  β⊥ 0.48, γ_z 1.7, Gaussian guiding-centre distribution of normalised width δ = Δ/R_b,
  normalised Larmor radius λ = ρ/R_b. Shifts are normalised to a current factor I*
  (Eq. B27).
  - Within one standard deviation of the beam centre the three parts are comparable.
    Further out the potential term δΩ_v dominates.
  - δΩ_v dominates when the beam is thicker than a gyroradius (Figs. 2–3). For beams
    thinner than a gyroradius the variation across the beam is small.
- **Drifts:** the E×B drift rotates the beam slowly. It matters only for azimuthal mode
  numbers near 2R/Δ.

## AC self-fields (§4–5, Appendix C)

- Fields expanded in vacuum TE, TM and electrostatic waveguide modes (Eqs. 20–23).
  Because of the averaging the perturbed distribution depends on one combination of all
  modes, so the infinite mode equations reduce to one integral equation (Eq. 40). For a
  cold beam with aligned guiding centres it is an algebraic dispersion relation
  (Eq. 47).
- **Electromagnetic and electrostatic limits:** at low density the instability is the
  usual electromagnetic one (growth ∝ density^(1/3)). At high density it becomes
  electrostatic (growth ∝ density^(1/2)). It is always one instability with both
  polarisations, not two (also for an infinite homogeneous beam, Appendix C).
- **Numbers (Figs. 4–6),** 35 GHz, γ 1.685 (350 kV), β⊥/β_z 0.75, radius 1.6 cm, beam at
  0.74 (TE6,2) or 0.86 (TE1,4) of the wall radius, 20 modes of each kind, waveguide (no
  cavity ends):
  - growth occurs in bands at the TE resonances; the stable gaps between them narrow as
    the current rises; TM modes add gaps, and electrostatic modes fill many in;
  - **below about 0.1 of the Alfvén current** (about 1.8 kA here) the growth rate is
    given accurately by the single fundamental TE mode;
  - near the Alfvén current the self-fields raise the growth rate by about 20 percent.
- **Conclusions on the nonlinear regime (not computed):** the electrostatic field adds to
  the field the electrons feel. A design that is optimal with electromagnetic fields alone
  would over-bunch, so the Q would have to come down. The authors leave the size of this
  to codes that include electrostatic fields.

## MUGS checks (2026-12-31)

- **AC self-fields:** the Alfvén current 17 kA × β_zγ is about 5.9 kA for W7-X (β_z 0.30,
  γ 1.15), so 40–80 A is 0.007–0.014 of it. That is far below the 0.1 where the authors find the single TE
  mode accurate. MUGS's neglect of AC space-charge fields is consistent with this paper.
- **DC spread across the beam, W7-X preset `th1507`** (81 kV, 40 A, 5.7 kV depression,
  α 1.3, beam radius 10.1 mm, 5.56 T). Only the potential term was estimated, with the
  thin-shell depression formula across the beam thickness:
  - Larmor radius 0.14 mm; the beam is thicker than that (0.3 to 0.5 mm, assumed), so
    by the paper this term should dominate;
  - potential difference across the beam: about 240 V (0.3 mm) to 400 V (0.5 mm);
  - δγ/γ: 4 to 7 × 10⁻⁴; that shifts the normalised detuning 2(1 − Ωc/ω)/β⊥² by about
    0.005 to 0.009;
  - for comparison, a 4 percent spread in β⊥ moves it by roughly 0.04 at Δ about 0.5.
  - The self-field spread is therefore an order of magnitude below the spreads already
    in the presets. The other two terms are comparable within the beam (Fig. 1), so the
    total could be two to three times larger, still small. An estimate, not a model.
- **What MUGS does:** one depression at the mean radius (MODEL.md §2c), no variation
  across the beam and no diamagnetic term. This paper supports that for thin beams at
  fusion currents.

## For MUGS

- No code change. If MODEL.md is revised, a sentence under §2c could say that the
  potential variation across the beam is about 0.05 percent of γ for W7-X, citing this
  paper. MODEL.md is a draft that needs Nate's approval, so it is not edited here.
