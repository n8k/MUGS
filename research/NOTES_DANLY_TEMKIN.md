# Notes on Danly and Temkin

**Citation key:** `danly1986generalized`

B. G. Danly and R. J. Temkin, *Generalized nonlinear harmonic gyrotron theory*
[@danly1986generalized]. Read from the MIT Plasma Fusion Center report
PFC/JA-85-6 (April 1985), the preprint of the 1986 *Physics of Fluids* paper.
**Page numbers below are the report's printed page numbers**, not the journal's
(pp. 561–567); the journal text may differ in small ways.

First pass: Nate, 2026-12-17. Additions from discussion with Claude the same day.

## What the paper does

It reduces the gyrotron cavity interaction, for any cavity mode and any
cyclotron harmonic *n*, to a pair of slow-variable ("generalised pendulum")
equations, integrates them numerically, and presents the efficiency as
contour plots in a few normalised parameters. One plot per harmonic then
covers every gyrotron that satisfies the paper's assumptions.

## Key takeaways (Nate's first pass)

1. **Harmonic isoefficiency zones and contour plots.** F–μ plots (efficiency
   and optimum detuning Δ_opt) and I–μ plots (efficiency with the start-current
   lines) for the fundamental and harmonics 2–5 (Figs. 2–11).
2. **Efficiency depends strongly on the axial field profile.** Complicated
   profiles that give very high efficiency are hard to achieve in practice; an
   asymmetric Gaussian is physically realistic and easy to model, with the
   formula given (p. 15; asymmetry parameter A, A = 1 is the symmetric case).
3. **Even moderate asymmetry helps substantially.** A = 2 raises both the
   maximum efficiency and the efficiency at non-optimum operating points
   (Fig. 13, 2nd harmonic), and allows lower wall loading (lower F) at the
   same efficiency (p. 16).
4. **General applicability.** The results allow optimised designs of harmonic
   gyrotrons with many different geometries (p. 17, via Luchinin and
   Nusinovich), and "provided the condition in equation (12) is satisfied, the
   results are valid for arbitrary cavity mode, voltage, current, beam radius,
   electron pitch factor, and cavity length" (p. 18).
   *Caveat:* condition (12), nβ⊥0²/2 ≪ 1, gets harder to meet at higher
   harmonics (see "Validity" below).
5. **Peak efficiencies:** 0.72, 0.57, 0.45 and 0.36 for the 2nd to 5th
   harmonics. *Caveat:* these are **transverse** efficiencies η⊥, for an ideal
   beam (see "Assumptions").

## The core idea: universal parameters

In the weakly relativistic limit (Eqs. 13–14), the transverse efficiency
depends on only three numbers:

| Symbol | Name | Definition (p. 9 onwards) |
|---|---|---|
| F | normalised field amplitude | E₀/B₀ · β⊥0^(n−4) · nⁿ⁻¹/(n! 2ⁿ⁻¹) · J_{m±n}(k⊥Rₑ) |
| μ | normalised interaction length | π (β⊥0²/β∥0)(L/λ) |
| Δ | magnetic-field detuning | 2(1 − nω_c0/ω)/β⊥0² |

Without the weakly relativistic approximation (Eqs. 10–11), β⊥0 is a fourth
parameter. The efficiency is optimised over Δ, leaving η⊥(F, μ): one contour
plot per harmonic.

This is the same slow-variable form MUGS-2 implements (MODEL.md §3.2b).

## Efficiency definitions

- η⊥ = ⟨u(ς_out)⟩ averaged over initial phase: the **transverse** efficiency,
  the fraction of perpendicular kinetic energy given to the wave.
- η = (γ₀ − γ)/(γ₀ − 1) = β⊥0² / (2(1 − 1/γ₀)) · η⊥: the **electronic**
  efficiency (p. 9). This is the relativistic conversion in MODEL.md §3.2b,
  not the α²/(1+α²) relation that KIT uses.
- Ohmic losses then take a further share before the output (see the worked
  example below).

## Energy balance: field ↔ current (Eq. 16)

F² = η⊥ I, with the normalised current

I = 0.238×10⁻³ · (Q_T I_A/γ₀) · β⊥0^(2(n−3)) · (λ/L) · (nⁿ/(2ⁿ n!))² ·
J²_{m±n}(k⊥Rₑ) / ((ν²_mp − m²) J²_m(ν_mp)).

I contains the total Q and the beam–wave coupling factor J²_{m±n}(k⊥Rₑ): the
beam radius Rₑ has to sit near a maximum of that factor for the chosen mode
and rotation. The ± is the sense of rotation of the mode.

## Starting current, soft and hard excitation (Eqs. 17–20, Fig. 12)

- I_ST(Δ, μ) = (4/(πμ²)) · e^(2x²)/(μx − n), x = μΔ/4 (Eq. 17); its minimum
  over Δ is I_MIN (Eq. 18).
- For n/μ ≪ 1 the ratio I_ST/I_MIN depends on Δ/Δ_MIN only, for every
  harmonic and length (Eq. 20, Fig. 12).
- **Soft excitation:** the beam current is above the start current at the
  optimum Δ, so the tube starts by itself.
- **Hard excitation:** the most efficient point needs more current than the
  start current there allows. The tube must start in the soft region and then
  be moved across by changing current, voltage or magnetic field (p. 13).
  This links to start-up scenarios for large tubes such as the TH1507, and to
  mode competition, which the paper leaves out (p. 19).

## Numerical recipe (p. 12)

Enough detail to reproduce the figures:

- fourth-order Runge–Kutta on Eqs. (13)–(14);
- Gaussian profile f(ς) = exp(−(2ς/μ)²) (Eq. 15), integrated from
  ς = −√3·μ/2 to +√3·μ/2 (the e⁻³ points of the field);
- 32 particles evenly spaced in initial phase, u = 0 at entry;
- optimise over Δ at each (F, μ); 800–1600 (F, μ) points per plot.

## Assumptions behind the numbers

- Fixed axial field profile (not self-consistent): valid when the
  diffractive Q is well above the minimum (p. 6).
- Cold beam: no velocity or energy spread; no space charge.
- Single mode; mode competition not treated.
- RF magnetic field neglected: valid near cutoff, where the axial phase
  velocity ω/k∥ ≫ c (p. 6; see "Questions while reading").
- Asynchronous field components dropped (slow-time-scale approximation).

## Validity of the weakly relativistic form: condition (12)

nβ⊥0²/2 ≪ 1. For the W7-X beam (80 kV, α ≈ 1.3, β⊥0² ≈ 0.16), rough values:
about 0.08 at the fundamental, about 0.16 at the 2nd harmonic, about 0.4 at
the 5th. So the high-harmonic results apply to lower-voltage beams; otherwise
use the full Eqs. (10)–(11).

## Benchmarks for MUGS

**MUGS-2 test target (M4).** Peak transverse efficiency after optimising
over Δ, Gaussian profile, weakly relativistic equations:

| n | Peak η⊥ | F | μ |
|---|---|---|---|
| 2 | 0.72 | 0.22 | 16.0 |
| 3 | 0.57 | 0.15 | 16.75 |
| 4 | 0.45 | 0.09 | 21.0 |
| 5 | 0.36 | 0.055 | 26.0 |

The n = 2 row is the primary target (TODO.md, PROJECT.md M4); n = 3–5 are
extra checks. These are an independent check of the solver, separate from
the W7-X data. The text gives no peak value for the fundamental; Fig. 2 shows
the peak region near F ≈ 0.1, μ ≈ 15–20.

**MUGS results (2026-12-20, `src/mugs/interaction.py`, `tests/test_mugs2.py`).**
η⊥ with Δ optimised at the table's (F, μ), 128 electrons: n = 2 0.714
(Δ = 0.545), n = 3 0.568, n = 4 0.450, n = 5 0.362. Searched over (F, μ) the
n = 2 peak is 0.716 at F = 0.227, μ = 16.3. With the paper's 32 electrons
η⊥(Δ) is jagged near the peak (errors up to 0.03; electrons that reach u ≈ 1
jump in phase, so each one's output is discontinuous in Δ), and the
maximum of a jagged curve is biased upward: 32 electrons give 0.7187 at the
same search. That may be why the paper quotes 0.72 rather than 0.716.
Small-signal start current from the nonlinear equations matches Eq. 17 to
1e-3 once the Gaussian is integrated past ±1.5 μ (Eq. 17 is for the
untruncated profile; with the figures' e⁻³ window the difference is ~10 %).

**Closure check against the I–μ map (M4, 2026-12-20).** With F set by the
energy balance F² = η⊥ I and Δ optimised (`interaction.optimise_closure`), the
worked example's point μ = 18.2, I = 6.35×10⁻³ gives η⊥ = 0.421 at Δ = 0.336,
F = 0.052; the paper reads 0.43 from Fig. 5. The point lies beyond the
start-current line (I_ST = 1.6×10⁻² at that Δ): hard excitation, as for most
of the high-efficiency region. MUGS's whole n = 2 map is in
`research/figures/closure_map_n2.svg` (data: `closure_map_n2.csv`) for a
side-by-side look at Fig. 5. At high current and long μ (μ ≳ 22,
I ≳ 0.03) the contours wiggle. There the best Δ jumps between two branches
(about 0.5 and 0.4) and η⊥ dips between them by up to 0.2 (e.g. 0.70 → 0.48 →
0.68 across μ at I = 0.068): the electrons overbunch in a long, strong field.
Since η⊥ = F²/I at a steady state, the largest root is also the most
efficient one at each Δ, so the dip is not an artefact of the root choice.

**Which Q goes into I (found 2026-12-20).** The worked example below quotes
I = 6.35×10⁻³. MUGS reproduces it to 0.4 % with the *diffractive* Q_D = 4800;
with the total Q_T = 3680 it gives 4.89×10⁻³ (μ = 18.25 either way). The energy
balance F² = η⊥ I needs the total Q (the beam's power covers ohmic as well as
diffractive loss), so MUGS uses Q_T; either the example used Q_D or Eq. 16's Q
means something else. To settle with the journal text.

**Worked example to try by hand (p. 18).** Second-harmonic experiment,
241 GHz, TE₁₁,₂,₁: β⊥0/β∥0 = 1.5, V = 64.3 kV, I_A = 6 A, Rₑ = 1.82 mm,
L = 1.26 cm, μ = 18.2, Q_D = 4800, Q_ohm = 15 770, I = 6.35×10⁻³.
From Fig. 5, η⊥ = 0.43; the paper gives total efficiency η_T = 0.23.
Claude's pass: η ≈ 0.28 before ohmic losses; times the output share
Q_ohm/(Q_ohm + Q_D) ≈ 0.77 gives ≈ 0.22. Close to 0.23; not known whether the
gap is rounding or a different loss bookkeeping. (Measured efficiency was
lower; the paper blames lower Q_ohm, a mismatched window, or velocity spread.)

## Questions while reading

**"Phase velocity much greater than the speed of light" (p. 6).** Phase
velocity is the speed of the wave pattern, not of energy or information. Near
cutoff the wave bounces almost straight across the cavity (k⊥ ≫ k∥), so the
crest pattern slides along the axis at ω/k∥ ≫ c, while energy moves along at
the group velocity c²/v_phase ≪ c. (Beach analogy: the point where a crest
meets the shore runs along the beach faster than the wave itself.) For a TE
wave the transverse RF magnetic field is smaller than the electric field by
k∥c/ω = c/v_phase, so its force on the electrons is dropped. The static
guide field B₀ stays in. The approximation fails for devices well above
cutoff (gyro-TWTs, CARMs), where the RF magnetic force causes axial bunching.
The TE mode's axial RF magnetic field is not discussed in this paper
(refs. 20 and 21). **Answered by EURIDICE** [@avramides2012euridice]: it is
the hₙ term in their electron equations, dropped for weakly relativistic
beams (v⊥/c ≪ 1). Rough size for W7-X hₙ ≈ β⊥² ≈ 0.16 (estimate; effect on
efficiency not checked). See `NOTES_AVRAMIDES_2012.md`.

## Transcription notes (Nate's ePub copy)

- Eq. (7), p. 8: printed as sin(θ − ψ − (m−n)φ₀), while Eq. (6) uses
  θ + ψ − (m−n)φ₀. Probably a typo; not yet re-derived.
- p. 7: "k₋ = ν_mp/a" should be k⊥.

## Follow-ups

- [ ] Upgrade `mugs_status` of `danly1986generalized` to `fulltext` in Zotero
      (read in full from the report version).
- [ ] Re-derive Eqs. (6)–(9) to settle the sign in Eq. (7).
- [ ] Work the 241 GHz example by hand.
- Possible sources to read next: Nusinovich and Erm 1972 (ref. 18, the
  original fundamental and 2nd-harmonic plots); Kreischer et al. 1985 (ref. 23,
  design constraints in F and μ).
