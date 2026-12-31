# Notes on Nusinovich 1986: theory of mode interaction (KfK 4111)

**Citation key:** `nusinovich1986kfk4111`

G. S. Nusinovich (IAP Gorky), "Theory of Mode Interaction in the Gyrotron", KfK 4111,
Kernforschungszentrum Karlsruhe (1986), doi:10.5445/IR/270023119. Four lectures given at
KfK in October 1984; edited by E. Borie and G. Hochschild.
- **Licence:** KfK, all rights reserved ("Für diesen Bericht behalten wir uns alle Rechte
  vor"), free on KITopen. These notes paraphrase and do not reproduce figures.
- **Read in full:** 77 pages of text and figures, 2026-12-31. The text layer is OCR, so
  equations were read from the context.

## What it is

The multimode theory behind MUGS-4 P3 (mode competition): mode equations, the stability
of single-mode oscillation, start-up scenarios, competition, nonlinear excitation and
mode locking. It summarises Nusinovich 1981 (`nusinovich1981modeinteraction`), Moiseev
and Nusinovich 1974, and Zarnitsyna and Nusinovich 1974–77.

## Content by lecture

**1. Equations (Lecture 1).**
- **Fixed axial profiles:** each mode s has a fixed profile f_s(ζ) and a slow complex
  amplitude F_s e^{iψ_s}.
- **Electrons:** the averaged electron equation sums the forces of all modes, at
  any harmonics.
- **Mode equations:** first-order equations for F_s and ψ_s with excitation factors Φ_s
  (Eqs. 9–11).
- **Two kinds of coupling:**
  - **Amplitude-only coupling.** Modes far apart in frequency compared with ω/Q, or
    azimuthally orthogonal: the beat phases average out, so only amplitudes couple.
  - **Phase-amplitude coupling.** Modes with a nearly equidistant spectrum and
    2m₂ = m₁ + m₃. Whispering-gallery neighbours TE(m−1,p), TE(m,p), TE(m+1,p) are the
    standard case, for example TE21,6/22,6/23,6. The beat phase 2ψ₂ − ψ₁ − ψ₃ must be
    carried.
- **Time scales:** the electron transit time is much shorter than the amplitude growth
  time (about Q/ω), so the electrons can be integrated in a frozen field. The beat times
  between modes can be comparable to the transit time.

**2. Stability of single-mode oscillation (Lecture 2).**
- **Amplitude coupling.** A parasitic mode grows on the operating mode's steady state if
  Re Φ₁/(I₁Q₁) > Re Φ₀/(I₀Q₀) (Eq. 18a).
  - The operating mode mostly suppresses parasitic modes. Self-excitation of a parasite
    is possible only on the low-amplitude (left) side of the operating zone.
  - At the operating mode's best efficiency (I₀ = 10³, ζout 17, Δ₀ = 0.4), a parasite
    needs about twice the product of Q and coupling to grow (Fig. 4).
- **Phase-amplitude coupling (two satellites).**
  - Self-modulation sets in only above about 2 times the optimum current, for any mode
    spacing.
  - The spacing most dangerous is about 0.3 of the cyclotron band (Fig. 6).
  - Satellites with half the operating mode's Q are not destabilising up to twice the
    optimum.
- **The conclusion:** below the optimum current, stable single-mode high-efficiency
  operation is possible however dense the spectrum. The real problem is the start-up
  scenario.

**3. Start-up and competition (Lecture 3).**
- **Start-up scenario:** the operating mode must reach self-excitation first. In a pulsed
  tube this is set by how anode and cavity voltages rise together (Fig. 8).
  - With equal pulses on anode and cavity, a higher-frequency parasite may start first.
  - With a constant difference between them, only the operating mode starts, if the
    spectrum is not too dense: the limit is about 1 percent mode spacing at β⊥² about
    0.2.
- **Two modes, amplitude coupling (Lamb's equations, Eq. 39).**
  - Strong coupling (ϑ = ϑ₁₂ϑ₂₁/β₁β₂ > 1) means competition: whichever mode starts
    first wins (Fig. 10a).
  - Weak coupling means the modes coexist.
  - For close frequencies and the same profile, ϑ₁₂ = 2β, so competition always wins.
  - Spreads in velocity and guiding centre weaken the coupling.
- **Nonlinear excitation (Figs. 11b, 13, 14).**
  - The cross-coefficient ϑ_ss′ turns negative at large transit angle. An active mode
    with a low start current can then raise the increment of a passive mode.
  - That passive mode can be higher in frequency, below its own start threshold, and in
    its hard-excitation zone.
  - It is then excited and can run at high efficiency.
  - In the single-mode-start examples this needs currents well above the optimum
    (Fig. 13: 7 to 110 times the start current).
  - In the plane of the two detunings (Fig. 14), the active mode extends the passive
    mode's zone towards large detuning (the high-efficiency side), on the side where
    the active mode is weak.

**4. Three modes, phase-amplitude coupling (Lecture 4).**
- **Equal Q and close frequencies:** every multimode state is unstable. The central mode
  alone is only marginally stable against symmetric satellites.
- **Satellites with lower Q** make the central mode more stable.
- **Different transit angles** (θ₁ = π, θ₂ = 2π, θ₃ = 3π, Fig. 17), as the current rises:
  1. the low-threshold mode 1 alone;
  2. mode 3 pulsates;
  3. mode 1 nonlinearly excites mode 3, which pulsates mode 2;
  4. from 1.3 times threshold, **mode locking**: three modes at constant amplitudes and
     phase, stable to 5–10 times threshold.
- **Space-time models for overmoded resonators:**
  - azimuthally extended envelopes;
  - a quasi-optical resonator, which goes from steady through self-modulation and
    period doubling to chaos;
  - the free axial profile model, the precursor of `ginzburg1986nonstationary`
    (at Δ −0.6, ζout 10: steady at I 0.01–0.04, self-modulated at 0.1).

## For MUGS

- **The M8 statement "mode competition can only end the operating mode earlier"**
  (research/NOTES_MUGS4.md) holds for amplitude-only competition.
  - There a second mode only lowers the operating mode's increment and amplitude.
  - It does not hold in general. This theory has two ways a neighbour can keep a mode
    oscillating where it would not alone.
- **First way: nonlinear excitation.** An active mode can excite a higher-frequency mode
  in that mode's hard-excitation zone.
- **Second way: phase locking in an equidistant triplet.** Three-mode states with fixed
  phases, at constant amplitudes.
- **TE21,6/22,6/23,6 is exactly the 2m₂ = m₁ + m₃ triplet.** So MAGY's triplet run, which
  ends TE22,6 about 20 mT below its single-mode end (`choi2004magy`), may be one of these,
  not a set-up effect.
- **What MUGS-4 can test:** whether, in a downward sweep with all three modes,
  - TE22,6 goes past its single-mode fold (4.4014 T) together with satellites (locked or
    pulsating);
  - or competition alone ends it at or above the fold.
- **The catch:** MUGS-4's multimode model (`run_modes`) must keep the beat phase.
  - It has the ingredients: one electron ensemble shared by the modes, several
    guiding-centre angles (`n_angles`, which carry the azimuthal factor e^{i(m₁+m₃−2m₂)φ}),
    and each mode on its own carrier.
  - Before reading anything into a triplet result, check two things: that a locked state
    can appear (for example Fig. 17's case in normalised form), and that the beat between
    carriers is resolved in the electrons' phase.
- **Rotation:** MIT's satellites co-rotate with TE22,6. The coupling needs the same
  rotation sense and Δm = ±1.
- **Start-up stability (Lecture 2)** gives the expected thresholds for MUGS-4 runs: about
  2 times the optimum current for self-modulation, and about 2 times the Q·coupling
  product for a parasite to take over at the optimum point. These are checks for P3
  results.
