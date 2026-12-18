# Notes on Marti et al. 2024

**Citation key:** `marti2024overall`

L. Marti, I. Gr. Pagonakis, L. Sieben, M. Millen, J. Genoud, J.-P. Hogge and
A. B. Barnes, *Electron optics simulation in the overall gyrotron geometry*,
Phys. Plasmas 31, 103102 (2024), open access (CC BY) [@marti2024overall].

First pass: Nate, 2026-12-17. Notes (N) and questions (Q) from Nate; answers
and additions from discussion with Claude the same day.

**Tube:** the TCV dual-frequency gyrotron (EPFL), simulated only at 126 GHz,
TE₂₆,₇, about 1 MW. Not the W7-X tube.

## What the paper does

The electron-optics code Ariadne follows the beam through the **whole tube**,
from the emitter through gun, beam tunnel, cavity, launcher and mirror box to
the single-stage depressed collector, in one model. The cavity's RF field is
included with a **fixed-profile, self-consistent** approach: the axial
profile f(z), frequency and Q come from the cavity code Phaedra, and Ariadne
adjusts only the field amplitude so that the power the beam loses equals the
power generated. As a demonstration, it tracks secondary electrons and ions
made when the beam ionizes residual gas.

## Method

**Field.** E_m = V f(z) e_mp(r, φ) e^{iωt}, with the mode voltage V as the
amplitude. Generated power P_gen = G V² (Eq. 1), with
G = (ω/(2μ₀c²)) (1/Q) ∫ f(z) dz (Eq. 2).

**Beamlets (N, C2).** In cavity codes, a beamlet is a set of electrons with
the same guiding centre and speeds, given evenly spread phases at the cavity
entrance (assumed phase mixing). Here instead, each macro-electron from the
emitter becomes a beamlet of n_e electrons that are identical except for
their emission time, spread over one RF period (t₀,ᵢ = iT/n_e). They reach
the cavity at different phases of the wave, which replaces the phase-mixing
assumption; the beam's laminarity at the cavity entrance comes from the
tracked trajectories. Inside the cavity the electrons' properties diverge and
are kept separate (that is the spread-out spent-beam distribution of Fig. 6).
What is averaged is the **space charge over one RF period**, so that the
static code has one charge distribution for the Poisson solve.

**Four phases (pseudo-code, p. 4).** (a) iterations 0–10: no RF field, beam
and space charge converge; (b) 10–20: amplitude ramped linearly to V_max;
(c) 20–25: held, beam re-converges; (d) 25–35: amplitude set to
V = √(ΔP_beam/G), enforcing energy conservation. Ramping in gradually is
what makes it converge; switching the full field on at once does not.

**Beam power loss: kinetic vs total energy (Eqs. 3–4).** Interaction codes use
the kinetic energy at cavity entrance and exit. With space charge, the
electrostatic potential differs between entrance and exit, so the correct
loss uses total energy (kinetic + potential).

## Results

- Generated power: Ariadne and Phaedra agree to about 2.5 percent (Figs. 3–4).
- At the cavity exit α and E_kin drop and their spreads grow; a small
  fraction of electrons gains energy (Fig. 6).
- Potential energy along the tube has two local maxima: the space-charge
  depression in the cavity, and the decelerating field in the mirror box.

## Questions and answers

**Q1. What is "axial position" 0–2.0?** Distance along the tube's axis in
metres (axis label "Axial position z [m]"): gun end at z ≈ 0, far end of the
collector at z ≈ 2 m. The cavity is only about 10 cm long, z ≈ 0.46–0.56 m
(Fig. 2). The coloured bands in Figs. 5 and 7 mark the sections.

**Q2. The 17 keV electron in Fig. 7.** Correct that it bounces back and forth
before escaping, with one clarification: it is a **secondary electron**,
made by ionization of residual gas inside the cavity, not a beam electron. It
starts inside well A and is reflected at both ends, by the depressed
collector's decelerating field (steps 2–3) and near the cathode (6–7). On
each pass through the cavity it gains energy from the RF wave (4–5, 8), the
reverse of normal operation; after the second pass it has enough to escape to
the collector wall (9). Above about 12 keV electrons escape after a few
passes (the number depends on phase, α and energy); below that they are too
far from resonance (the cavity is tuned to 80 keV electrons) and stay trapped
(Fig. 8: a 5 keV electron stays trapped for the whole simulated time).

**C1 / Q3. Trapping zones and their significance (Fig. 5).**

| Well | Where | Traps | Depth | Significance (per the paper) |
|---|---|---|---|---|
| A | gun → end of launcher | negative charges ("anions, in particular electrons") | 27 kV | not discussed beyond the escape study |
| B | cavity | cations | 3.8 kV | **neutralization effect**: well known; "significantly impacts the frequency and power" (refs. 37, 39, 40) |
| C | mirror box | cations | 12 kV | not well studied; partly cancelling the decelerating voltage might *help* the depressed collector; future work |

- Well B is the important one for MUGS: trapped ions partly cancel the beam's
  space charge, the cavity voltage depression falls, the electrons carry more
  energy, and frequency and power change. Already in MODEL.md §2.2c: the
  TH1507U design assumes about 70 percent long-pulse neutralization and
  therefore 82 kV for 80 keV electrons [@avramidis_towards15mw].
- The paper says explicitly that it does not study the effect of these
  particles on the main beam or the cavity interaction.
- Claude's general understanding (not from this paper, unverified): electrons
  trapped between cathode and cavity can cause problems in gyrotrons.

**Q4. Is the 2.5 percent agreement significant, and is the conclusion
credible?** 2.5 percent is good agreement between two codes. The conclusion
("velocity spread, beam thickness and the omission of potential energy …
do not significantly affect the cavity interaction") is reasonable but
narrower than stated:

1. One operating point of one tube.
2. The spread tested is the small one Ariadne's idealized gun produces
   (α tightly grouped around 1.2–1.3 at the cavity entrance, Fig. 6). Real
   tubes have larger spreads (emitter roughness, thermal effects).
3. Not an independent check: Ariadne uses Phaedra's profile and frequency
   and adjusts only the amplitude, so an error in the profile would not show.
   Both codes come from the same lead author.
4. The gap is not zero, and it has a cause (see the next point).
5. Both codes ignore ohmic losses.

Fairer summary: *at this operating point and beam quality, these effects
change the generated power by a few percent.* Consistent with the TH1507U
design, where realistic spreads lowered the power from 1.9 to 1.83 MW,
about 4 percent [@avramidis_towards15mw].

**Reading Fig. 3 closely (Claude, from the plot; values read by eye).**

| Phase | ΔP_beam from E_kin | ΔP_beam from E_tot | Phaedra |
|---|---|---|---|
| (a) no RF field | ≈ 0.05 MW | 0 | — |
| (d) final | ≈ 1.175 MW | ≈ 1.14 MW | ≈ 1.17 MW |

- Without RF, total energy is conserved (purple line at 0) while the kinetic
  estimate already shows a ≈ 0.05 MW "loss": that is the space-charge
  potential differing between cavity entrance and exit.
- At the end, the **kinetic** estimate matches Phaedra almost exactly; the
  **total-energy** value is the one about 0.03–0.04 MW (≈ 2.5–3 percent) lower.
  So the gap is about the size of the potential-energy correction itself.
  The caption attributes the gap to "parameter spread", but on this plot the
  omitted potential energy looks like a comparable or larger part of it.
  This is a reading of one figure, not something the paper states.
- Text vs figure: on p. 4–5 the text says total energy stays constant in
  phase (a) and then "when the potential energy is also considered, the beam
  power losses are not zero anymore". The figure shows the opposite
  assignment for the second clause (the kinetic estimate is non-zero). The
  figure is the physically consistent one; the sentence looks like a slip.
- Minor: "initial velocity of 17 kV" (p. 6) means initial kinetic energy
  17 keV.

## For MUGS

1. **Fixed-profile amplitude from energy balance.** V = √(ΔP_beam/G) is the
   same steady-state closure as Danly and Temkin's F² = η⊥ I (Eq. 16), in
   unnormalised form: hold the field's shape, set its strength so that the
   power the beam loses equals the power leaving the cavity. MUGS-2 (C2)
   gets an operating point for a given beam current from this cheaply; C3
   then makes the profile self-consistent as well. See MODEL.md §3.2b.
2. **Count total energy in the cavity power balance.** Fig. 3 suggests the
   difference is several percent of the generated power (≈ 0.05 of 1.17 MW
   before the RF is on), the same size as MUGS's benchmark tolerances. MUGS
   evaluates the space-charge potential (MODEL.md §2) at cavity entrance and
   exit and books the difference. See MODEL.md §0.7 and §6.5.
3. **Ramp-in for convergence.** If MUGS-3's beam–field iteration oscillates,
   ramp the amplitude in over several iterations, as here.

## Follow-ups

- [ ] Set `mugs_status` of `marti2024overall` to `fulltext` in Zotero.
- Possible next reads: Sieben et al. 2024, *A model of electron beam
  neutralization for gyrotron simulations* (ref. 37; same group); Schlaich
  et al. 2015 on frequency-based investigation of neutralization and
  thermal cavity expansion (ref. 40; KIT, relevant to C5); Pagonakis et al.
  2018 on spent-beam deceleration schemes (ref. 29; collector).
