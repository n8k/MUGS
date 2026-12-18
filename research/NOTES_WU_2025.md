# Notes on Wu et al. 2025

**Citation key:** `wu2025rock`

C. Wu, L. Feuerstein, A. Schmidt, S. Illy, M. Thumm and J. Jelonnek,
*ROCK: A Flexible Gyrotron Cavity Simulation Toolkit Using an
Accuracy-Improved Time-Dependent Self-Consistent Multimode Interaction Model*,
Journal of Infrared, Millimeter, and Terahertz Waves 46:50 (2025),
https://doi.org/10.1007/s10762-025-01065-5 [@wu2025rock]. Open access,
Creative Commons Attribution 4.0 International (CC BY 4.0),
http://creativecommons.org/licenses/by/4.0/.

First pass: Nate, 2026-12-18. Comments from discussion with Claude the same
day.

**Tube/code context:** ROCK (Relativistic Oscillator Calculation Kit) is
KIT's new cavity interaction code, the successor in the family of SELFT and
EURIDICE (both used at KIT). Time-dependent, self-consistent, multimode and
multi-harmonic, finite elements.

## N1. Introduction (Section 1), reproduced

Nate: the simplest plain-language explanation of what a gyrotron is that he
has seen.

The following is Section 1 of the article, reproduced verbatim under the
CC BY 4.0 licence. Changes: page headers and footers removed, and Eq. (1)
written in plain text instead of typeset maths. Reference numbers [1]–[7]
refer to the article's own reference list (see "References cited in the
introduction" below).

> ### 1 Introduction
>
> Gyrotrons are vacuum electron tubes generating high-power microwaves
> (hereafter referred to as RF). Applications of gyrotrons can be found in
> magnetically confined fusion facilities and dynamic nuclear polarization
> (DNP) nuclear magnetic resonance (NMR) spectroscopy. The principle of a
> classical gyrotron is briefly explained as follows. The electron gun
> injects an annular hollow electron beam with a typical kinetic energy of up
> to 100 keV into a cavity. The cavity is a section of circular waveguide
> with carefully designed radial profile to facilitate beam-field
> interaction. Typically, the Larmor radius of the electron cyclotron (EC)
> orbit is smaller than the radius of the annular beam. The electrons of the
> annular beam follow helical cyclotron trajectories because of the static
> guiding magnetic field, which is significantly stronger than the RF and
> environmental magnetic field. The guiding magnetic field also defines the
> electron cyclotron frequency of non-relativistic electrons. Considering
> relativity, the EC angular frequency is
>
> Ω_e := −q_e B_sz / (γ m_0),     (1)
>
> where the subscript of B_sz means the static z component, as the dominant
> component of the total B field; γ is the Lorentz factor; and q_e/m_0 is the
> ratio of the electron charge to the electron rest mass. The beam exchanges
> energy along the cavity mainly with high-order transverse electric (TE)
> modes. After leaving the interaction region, the RF field may be converted
> to the linearly polarized fundamental Gaussian mode and launched outwards
> through the dielectric vacuum window, while the depleted electrons are
> collected.
>
> Intensive simulations are required for designing and parametrizing a
> gyrotron, as well as for supporting the experiments. Usually, each
> component of a gyrotron is simulated individually, since distinct physical
> principles are involved. Among them, the modeling of cavities requires the
> Helmholtz equation for the RF field, the Poisson equation for the potential
> depression by the electron beam space charges, Lorentz force, and Newton's
> law of motion for the electron kinetics. As the geometrical size is much
> larger than the wavelength, reasonable assumptions and special techniques
> have to be applied for reducing the simulation time to a practical range
> [1–3]. The classical approaches in SELFT [4], TWANG [5], EURIDICE [6], and
> other similar codes not only compute quickly but also provide acceptable
> accuracy, as has been historically validated by experiments.
>
> In this article, we present the essential improvements of the model
> implemented in the relativistic oscillator calculation kit (ROCK) recently
> developed at KIT. The basic version of ROCK implements a variant of the
> time-dependent self-consistent model, incorporating multimode and
> multi-harmonic interactions from the beginning. The differences of the
> methods in ROCK to the other codes of the same type are described in
> Section 2. Demonstrations in Section 3 show that ROCK produces results
> similar to classical codes, and its simulations are more accurate than
> existing codes of the same type in certain scenarios.

— Wu et al. 2025, Section 1 [@wu2025rock], CC BY 4.0.

**References cited in the introduction** (the article's numbering):
[1] Fliflet et al. 1982, self-consistent field theory for gyrotron
oscillators; [2] Cai et al. 1992, multifrequency theory of high-power
gyrotron oscillators; [3] Borie 1991, *Review of gyrotron theory*, KfK 4898
[@borie1991review]; [4] Kern 1996, FZKA 5837 (SELFT) [@kern1996coaxial];
[5] Alberti et al. 2011, TWANG; [6] Avramides et al. 2012, EURIDICE
[@avramides2012euridice]; [7] Avramidis 2015, Physics of Plasmas 22, 123114.

**Comment (Claude).** The first paragraph maps one-to-one onto the MUGS
chain: gun → beam with up to 100 keV → cavity (a waveguide section with a
shaped radius) → helical electrons in a strong static field → energy given
to a high-order TE mode → conversion to a Gaussian beam (Q.O.) → window →
collector. The second paragraph is the case for MUGS in one sentence: "each
component of a gyrotron is simulated individually". And it lists the four
pieces of physics a cavity model needs (Helmholtz, Poisson for space-charge
depression, Lorentz force, Newton's law), which matches MODEL.md §2–3.

## N2. Reference 4 for cavity geometry

Nate: reference 4 might be worth a look for cavity geometry
(https://doi.org/n7s6).

Checked 2026-12-18: S. Kern, *Numerische Simulation der
Gyrotron-Wechselwirkung in koaxialen Resonatoren* (Numerical simulation of
the gyrotron interaction in coaxial resonators), PhD thesis, Universität
Karlsruhe, report FZKA 5837, 1996, **in German**, XVI + 228 pages, DOI
10.5445/IR/55396; **free PDF** on KITopen [@kern1996coaxial].

Comments (Claude):

- It is the reference for **SELFT**, KIT's classical self-consistent code:
  ROCK compares its equations with Kern's Eq. (3.55) (electron motion) and
  Eq. (4.45) (source term), and its coaxial benchmark uses the cavity defined
  on p. 182 and the operating points in Table 7.2.
- Its geometry content is about **coaxial** cavities (an inner conductor,
  possibly corrugated). That makes it the key source for the "Coaxial
  cavities" future capability in TODO.md, rather than for v1's conventional
  W7-X cavity.
- Language: German. Equations and figures can be followed without it;
  machine translation for the text.
- For the **conventional cavity geometry and theory** in English, ref. 3 is
  likely the better read first: E. Borie, *Review of gyrotron theory*,
  KfK 4898, 1991, DOI 10.5445/IR/270031114, free PDF on KITopen
  [@borie1991review] (checked 2026-12-18; not yet read).

Both added to `docs/references-inbox.bib` (status `secondary`).

## Key points

1. **What ROCK is.** A toolkit of fine-grained functions (not one binary),
   with bindings to C99, Python and MATLAB Simulink, meant to be combined for
   non-standard problems, coupled with **thermal and mechanical
   co-simulations**, put inside optimisers, and swapped for **GPU
   counterparts** (p. 3). No statement that the code is publicly available.
2. **Same family as SELFT and EURIDICE.** Quasi-stationary assumption: the
   beam sees the field envelope as frozen during one transit; the field is
   excited by one full transit per envelope step (the T_trans ≪ T_field
   ordering in EURIDICE). Field per mode = slowly varying envelope × carrier.
3. **Difference 1: electron motion resolved exactly.** Classical codes treat
   u⊥ as a complex phasor, assume u⊥ = u_φ and tie the guiding centre to a
   field line. That is "a clever simplification": single electrons may be
   wrong, but the ensemble's energy exchange is right in standard cases.
   ROCK keeps both velocity components in a local cyclotron frame (8-number
   state vector, Eq. 7), monitors a figure of merit ω̃ (ideally 1) and
   re-centres the guiding centre when it drifts.
   Checked against Boris and Buneman integrators in Cartesian coordinates as
   unit tests (Fig. 1).
4. **Difference 2: several harmonic terms.** Graf's addition theorem gives a
   series over the harmonic index s; classical codes keep one s per mode,
   ROCK keeps s = 0–3 by default. Matters for strong interaction, electrons
   that drift across their guiding centres, the up-taper, and parasitic modes
   whose frequency is not near an integer multiple of the cyclotron
   frequency.
5. **Difference 3: source term with fewer approximations** (Eq. 13): uses the
   electron's own cyclotron frequency rather than the field frequency in one
   coefficient, keeps a term some analyses drop (including Avramidis 2015),
   and uses vectors rather than phasors.
6. **Numerics:** finite elements (non-uniform grids, local refinement);
   second-order steps for time and cyclotron phase (Eqs. 8–9);
   predictor–corrector overall; independent carrier phases per mode.
7. **Benchmarks:**
   - TE₂₈,₁₆ coaxial 140 GHz cavity (Piosczyk et al. 1997 / Kern 1996):
     ROCK 1.73 MW / 139.967 GHz vs SELFT 1.72 MW / 139.96 GHz single-mode;
     1.64 vs 1.67 MW multimode (Table 1). Reproduces the measured power drop
     before mode loss (Fig. 3).
   - Second-harmonic TE₀₂ cavity at about 96.5 GHz vs the full-wave PIC code
     EMPIC (part of ESRAY), space charge off: ROCK close to EMPIC, EURIDICE
     slightly off (Fig. 4). Plot only, no numbers.
   - No experimental validation yet (promised in a separate article).

## For MUGS

- **Confirms the architecture choices.** Fine-grained functions, Python
  bindings, coupling to thermal models, GPU-swappable kernels: the same
  direction as ARCHITECTURE.md's stage interfaces and array-backed ensembles
  (PR #20).
- **Confirms the C2 approximation is fine for v1.** The classical model's
  ensemble energy exchange is right in standard cases; ROCK's extras matter
  for strong interaction, the up-taper and parasitic modes. MUGS-2 keeps the
  classical (Danly and Temkin) model.
- **A test idea to adopt:** check the slow-variable electron equations
  against MUGS-0's Boris pusher in Cartesian coordinates for a fixed field
  (ROCK's Fig. 1 setup: a probe beam of 63 electrons around one guiding
  centre). Unit-testable; fits M4.
- **A fully specified 2nd-harmonic test case** (Table 2): mid-section radius
  3.47 mm; down-taper 30 mm at 2.5°, straight 32.5 mm, up-taper 30 mm at 2°;
  α = 1.5, 5 A, beam radius 1.53 mm, B = 1.92 T; voltage ramp 60 → 90 kV in
  300 ns; space charge off. MUGS-1 could compute its cold resonance
  (≈ 96.5 GHz expected) right away; the power curve is a time-dependent (C4)
  result shown only as a plot.
- **Coaxial benchmark** for the future capability: TE₂₈,₁₆ coaxial, numbers
  in Table 1.

## Follow-ups

- [ ] Set `mugs_status` of `wu2025rock` to `fulltext` in Zotero.
- [ ] Import `kern1996coaxial` and `borie1991review` from the inbox.
- Possible next reads: Borie 1991 (English review, conventional cavity
  theory) before Kern 1996 (German, coaxial, SELFT); Avramidis 2015, Physics
  of Plasmas 22, 123114 (advanced interaction modelling; not yet in the
  bibliography); Piosczyk et al. 1997, the TE₂₈,₁₆ coaxial gyrotron.
