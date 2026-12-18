# Notes on Borie 1991

**Citation key:** `borie1991review`

E. Borie, *Review of Gyrotron Theory*, report KfK 4898, Kernforschungszentrum
Karlsruhe, August 1991, DOI 10.5445/IR/270031114, free PDF on KITopen
[@borie1991review]. 71 numbered pages (77 in the PDF). In English. "All
rights reserved" (no open licence), so these notes paraphrase rather than
copy text, and Figs. 1.4 and 2.1 are **redrawn** for MUGS (mode patterns
computed from the TE_mp field formulas; geometry as a new schematic) by
`research/figures/make_borie_figures.py`, credited to the report.

**Page numbers below are the report's printed page numbers** (the PDF page is
printed page + 6).

Reading in progress: Nate, 2026-12-18. Notes N1–N7, Q1 and Q2 from Nate;
comments and answers from discussion with Claude the same day.

## Contents

I Introduction and general gyrotron interaction (p. 1) · II Analysis of
waveguide cavities (p. 7) · III Equation of motion (p. 18) · IV Self-consistent
theory (p. 26) · V Dimensionless variables (p. 34) · VI Mode competition
(p. 38) · VII Complex (step) cavities (p. 60) · References (p. 64) · List of
symbols (p. 71).

## Nate's notes

**N1. Efficiency limit (p. 5).** Only the electrons' transverse energy can be
given to the RF field, which caps the efficiency. With α = v⊥/v_z:

  η_max ≃ α² / (1 + α²)

So a high-α beam is wanted, limited by the poorer beam quality at high α.

*Comment (Claude):* this is the same α²/(1 + α²) that KIT uses to convert
"transverse interaction efficiency" into electronic efficiency (MODEL.md
§3.2b, the "definition trap"); Borie gives it as the non-relativistic,
approximate (≃) limit. For an 80 keV beam (Claude's calculation, unverified
against a source):

| | W7-X (α = 1.3) | TH1507U (α = 1.2) |
|---|---|---|
| Borie, α²/(1 + α²) | 0.628 | 0.590 |
| exact: u_z constant, all transverse momentum removed | 0.611 | 0.572 |
| Danly and Temkin factor β⊥0²/(2(1 − 1/γ₀)) | 0.586 | 0.550 |

The exact value sits between the two common forms. For scale: the W7-X
design electronic efficiency of about 35 percent (`reference.py`) is a bit
under 60 percent of this limit.

**N2. Overbunching (p. 5).** Gain needs the wave frequency above the
cyclotron frequency (ω > ω_c). Electrons should give up their energy near the
end of the interaction region; if they do it too early, they can take energy
back from the field. That is "overbunching". Worked example in Sect. IV
(pp. 30–31, Fig. 4.2): the same TE10,4 cavity at 35 A instead of 20 A gives
about the same power (767 vs 762 kW) at much lower efficiency (27.3 vs
47.8 percent), higher Q (969 vs 701) and higher wall loading (6 vs
4 kW/cm²), because the electrons lose about half their energy mid-cavity and
are then re-accelerated.

**N3. Why gyrotron cavities can be large, and the price (pp. 5–6).** The
operating frequency is set by both the cavity mode and the cyclotron
frequency, so a gyrotron can run stably in a high-order mode. Its cavity is
therefore large for its frequency and can handle high power. The cost: many
cavity modes lie close together ("overmoded"), so mode competition can become
severe.

**N4. Fig. 1.4, common classes of cavity modes (p. 6).** Three cross-sections
of electric-field patterns:

![Common classes of gyrotron cavity modes: TE0,3, TE15,2, TE10,4 (redrawn)](figures/borie1991_fig1_4_mode_classes.svg)

*Redrawn for MUGS: |E| contours of standing TE_mp modes computed from the
field formulas; after Borie 1991, Fig. 1.4.*

- **TE0,3** — concentric rings; purely azimuthal electric field (the TE0n
  class). Used in many early gyrotrons, but prone to competition from TE2,n
  modes for n ≥ 3.
- **TE15,2** — "whispering gallery" (m ≫ p, p = 1 or 2): the field sits in a
  ring of lobes near the wall, with an empty centre. Higher wall losses than
  TE0n, but less mode competition if the beam radius is put on a radial
  maximum of the field.
- **TE10,4** — asymmetric "volume" mode (m ≫ 1, p > 2): several rings of lobes
  filling much more of the cross-section, still hollow in the centre. Lower
  wall losses than whispering-gallery modes. KfK concentrated on volume modes.

The W7-X tube's TE28,8 is a volume mode of this kind.

**N5. Fig. 2.1, resonator geometry (p. 11).** A side view of the classic
three-section cavity, radius R(z) along the axis z:

![Three-section resonator geometry with L1-L3, theta1-theta3, R0, z1-z4 (redrawn)](figures/borie1991_fig2_1_resonator_geometry.svg)

*Redrawn for MUGS (not to scale, angles exaggerated); after Borie 1991,
Fig. 2.1.*

- z₁ → z₂, length L₁, wall at angle θ₁: input down-taper; most of it is
  **below cutoff**, so no RF power reaches the gun.
- z₂ → z₃, length L₂, radius R₀, angle θ₂ (often 0): the **midsection**.
- z₃ → z₄, length L₃, angle θ₃: output up-taper; lets the RF leave.
- z_in = z₁ and z_out = z₄ are where the boundary conditions are applied.

This is exactly MUGS's `CavityProfile.from_angles` (R₀, L₁, θ₁, L₂, L₃, θ₃).

**N6. Boundary conditions (pp. 10–11).** Radiation conditions at both ends
(Eq. 12, after Bratman et al. 1981): an outgoing wave at z_out, a
cut-off/outgoing condition at z_in. Numerically, the input condition starts
the integration and the output condition is turned into "reflection
|R| = minimum", optionally with a non-zero load reflection. KfK minimised |R|²
over frequency and Q with CERN's MINUIT. Step size: Δz ≈ λ/20 is enough;
accuracy is poor if Δz > λ/10. Single-mode (Vlasov) is fine for taper angles
below about 6°, and is best solved with the Numerov algorithm (p. 12).
*Note:* Borie uses e^{+iωt} like Phaedra; MUGS uses e^{−iωt}, so signs flip
(MODEL.md §3.8 P1).

**N7. Runge–Kutta methods** (used by KfK for the coupled mode equations,
p. 11). Numerical methods that approximate solutions of differential
equations by combining slope estimates at several points within each step.
The common fourth-order version, RK4, takes four slope estimates per step; its
global error is proportional to the fourth power of the step size. (Danly and
Temkin also used RK4.)

## Q1. What is "cutoff", and what does "below cutoff" mean?

A waveguide can carry a given mode only above that mode's **cutoff
frequency**. For a TE mode in a round guide of radius R:
f_c = c · χ / (2πR), where χ is the mode's root (ν_mp, x_mp in Borie's
notation, defined by J'_m(x_mp) = 0).

- **Above cutoff** the mode propagates: it travels along the guide and
  carries power.
- **Below cutoff** it is evanescent: it decays exponentially along the guide
  and carries no power. "Below cutoff" means the section is too narrow for
  that frequency.

In a gyrotron: the cavity runs **just above** cutoff (k_z ≪ k⊥; high Q;
RF magnetic effects scale with 1 − c²k_z²/ω² and are small, p. 5); the input
down-taper is **below** cutoff, acting as a mirror towards the gun; the output
up-taper lets the mode propagate out. For W7-X, TE28,8 (χ ≈ 60.1) at
R = 20.48 mm has f_c ≈ 140.1 GHz, just under the 140.2 GHz cold-cavity
frequency that MUGS-1 computes.

## Q2. Table 1 (p. 14): what is a "good" or "bad" Q, and what is its unit?

Question from Nate while reading **Table 1, printed page 14** (frequency,
quality factor and FWHM of the TE₀,₃,n modes against resonator geometry).
Answer from Claude, 2026-12-18.

**Unit: none.** Q is a pure number, a ratio of two energies:

  Q = 2π × (energy stored in the cavity) / (energy lost per oscillation cycle)

Three equivalent ways to read it:

- **How long the cavity "rings":** the stored energy falls to about 37 percent
  (1/e) in Q/ω seconds. For Table 1's first row (Q = 851 at 140.23 GHz) that
  is about 1 ns, roughly 135 oscillations.
- **How sharp the resonance is:** its width is f/Q, about 165 MHz here.
- **How strong the field is for a given power:** higher Q means more stored
  energy, so a stronger field for the same output power.

Everyday comparison: a bell. A good bell has a high Q and rings for a long
time; a cracked one has a low Q and goes "thunk".

**"Good" or "bad" depends on which Q:**

1. **Diffractive Q** (Table 1, and the 855 for W7-X): the useful part, energy
   leaving through the output taper as microwaves. Not "higher is better" but
   a trade-off; gyrotron cavities typically sit at a few hundred to a couple
   of thousand.
   - Too low: more current is needed to start oscillating, and the
     interaction is weaker.
   - Too high: a stronger field heats the walls more (wall loading rises with
     Q; for long-pulse tubes about 2 kW/cm² is the practical ceiling,
     MODEL.md §3.2a), and the narrower resonance makes the frequency more
     sensitive to the cavity expanding as it heats.

   Mostly set by the cavity length. The lowest diffractive Q a cavity of
   effective length L can have is **Q_min = 4π(L/λ)²** (λ the free-space
   wavelength). Source (checked 2026-12-18): Kreischer, Danly, Tran, Temkin
   and Saito 1986, *A gyrotron with a minimum Q cavity*, Int. J. Electronics
   61(6), 757–770 [@kreischer1986minimumq], which defines Q_min this way;
   the same expression appears as the "diffraction limited Q" in US patent
   4,356,430 (*Gyrotron cavity resonator with an improved value of Q*).
   Seen so far only in abstracts and the patent text, not the paper itself.
   Rough check (Claude): Table 1 row 1 has L_fwhm = 11.0 mm and λ ≈ 2.14 mm,
   so Q_min ≈ 330 against Q = 851, about 2.6 × Q_min. The answer depends on
   how "effective length" is defined (FWHM here vs the paper's definition),
   so treat the ratio as indicative only.
2. **Ohmic Q:** energy lost as heat in the copper walls. **Higher is always
   better.** W7-X has about 50 000–90 000, so only 1–2 percent of the power
   is lost in the walls. The fraction reaching the output is
   Q_ohm / (Q_ohm + Q_diff).
3. **Q of unwanted modes:** **lower is better**, because a lossy mode is
   harder for the beam to excite. This is the real point of Table 1: Borie
   compares each cavity's wanted mode (n = 1, first axial mode) with its
   second axial mode (n = 2).

| Cavity (Table 1, p. 14) | Q, n = 1 | Q, n = 2 | Ratio |
|---|---|---|---|
| 10 mm, θ₂ = 0° | 851 | 257 | ≈ 3.3 |
| 10 mm, θ₂ = 0.1° | 424 | 206 | ≈ 2.1 |
| 15 mm, θ₂ = 0° | 1679 | 432 | ≈ 3.9 |
| 15 mm, θ₂ = 0.1° | 481 | 298 | ≈ 1.6 |

A big ratio is good: the wanted mode is much easier to excite than its
competitor. Tilting the midsection by just 0.1° roughly halves the wanted
mode's Q, and the ratio drops with it; that is why θ₂ = 0° cavities, like
W7-X's, are the usual choice.

## For MUGS

- **A published cold-cavity benchmark, now a test.** TE10,4, R₀ = 8.11 mm,
  θ₁ = 5° × 10 mm, 11 mm straight, θ₃ = 3° × 12 mm (pp. 11–12). Borie:
  140.124 GHz, Q = 663 with mode mixing in the tapers; **140.128 GHz,
  Q = 590** single-mode. MUGS-1 (single-mode) gives **140.129 GHz, Q = 586**
  (`tests/test_mugs1.py::test_borie_te10_4_published_cavity`). The Q gap
  between mixed and single-mode (663 vs 590) shows what taper mode conversion
  can do even at 5°.
- Table 1 (p. 14): TE0,3,q cavities with Q for q = 1 and 2; row 1 gives
  140.224 GHz / Q 831 in MUGS-1 vs 140.23 / 851 (the report's R₀, θ₃ and L₃
  are given only approximately). Optional check in TODO.md.
- Start currents (Eqs. 22–23, pp. 23–25): the nonlinear limit and the linear
  formula give the same values — a check for R18.
- Space charge in the cavity interaction is usually negligible; voltage
  depression matters more (p. 23) — consistent with MODEL.md §2.
- Self-consistent Q is somewhat higher than cold Q, partly a numerical effect
  of the complex cold frequency (p. 30) — relevant to W7-X's 855 vs 1100.
- Mode competition (Sect. VI): stability of a working mode against a
  parasite, start-up as a sequence of steady states (about ten points on the
  voltage rise suffice, p. 52); input for R18 and C4.

## Follow-ups

- [ ] Finish reading; update `mugs_status` (import from the inbox first).
- [ ] TODO: beginner literature on waveguide modes (Nate's request).
