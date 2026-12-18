# Notes on Pagonakis and Barnes 2025

**Citation key:** `pagonakis2025phaedra`

I. Gr. Pagonakis and A. B. Barnes, *A gyrotron cavity interaction simulation
approach*, Applied Mathematical Modelling 147, 116194 (2025), open access
(CC BY-NC) [@pagonakis2025phaedra]. The numerical model behind the cavity code
Phaedra (ETH Zürich).

First pass: Nate, 2026-12-18. Additions from discussion with Claude the same
day. Equation-level method notes for MUGS are in MODEL.md §3.8 (P1–P7); this
file holds the reading notes and the "how usable is it" discussion.

**Tube:** a 792 GHz, 1.5 kW, TE₁₅,₆ gyrotron at the fundamental, for a pulsed
DNP / 1.2 GHz NMR system (ETH, with Bridge12). Not a fusion tube.

## Summary

Nate: three methods for model simulation of gyrotron cavity interaction.

Refinement: the paper presents **one** cavity model; the three methods
(short axial step SAS, long axial step LAS, particle-less PLA) are three ways
to compute **one part of it**, the beam's source term in the wave equation.
The rest of the model is the same whichever method is used.

## Key points

1. **Frequency domain, not time domain.** In steady state the output spectrum
   is a few sharp peaks, so each peak ω_n gets its own axial-profile equation
   (Eq. 8) with boundary conditions matched to that frequency (Eq. 12).
2. **Energy conservation sets the operating frequency.** Iterating at a
   guessed frequency can converge to a field whose diffracted power exceeds
   the beam's power loss (Fig. 10). The operating frequency is the root of
   e_c(f) = P_beam − P_dif − P_ohm (Eq. 88): 792.07 GHz with ≈ 0.5 kW at
   15.5 kV, 432.5 mA, α = 1.32 (Fig. 11).
3. **Start-up as a staircase of steady states.** Voltage raised in small steps,
   each converged profile seeds the next: follows hysteresis into the
   hard-excitation region (as in Danly and Temkin's soft/hard excitation).
   Peak ≈ 1.7 kW, mode loss at 18.4 kV (Fig. 14); a full start-up in minutes.
4. **Two usually-omitted effects included:** the static space-charge electric
   field, and ohmic losses inside the wave equation (Eq. 20).
5. **Beamlets by entry time**, the same definition as Marti et al.
   [@marti2024overall]: electrons share one macro-particle's properties and
   enter at times spread over one RF period.
6. **Speed-ups for full-orbit tracking.** LAS integrates the deviation from a
   reference electron in a rotating frame: 3–4 steps per gyration instead of
   about 50 (Figs. 5–6). PLA expands beamlet properties in a Fourier series
   over entry time (after Antonsen and Levush 1987); 5 harmonics already give
   the same start-up curve (Fig. 14), more than 20 needed for single
   trajectories deep in the up-taper (Fig. 7).
7. **Validation is mostly internal.** The three methods agree with each other;
   the paper states benchmarks against TWANG (incl. the ITER cavity) and
   MAGY. Multi-mode operation (Eqs. 89–90) is future work. The code is not
   public; its implementation is to be published separately.

## Fig. 1: cavity geometry (read by eye)

| | 792 GHz DNP tube | W7-X TH1507 |
|---|---|---|
| Mode | TE₁₅,₆ | TE₂₈,₈ |
| Wall radius, straight section | ≈ 2.25 mm | 20.48 mm |
| Cavity length (down-taper to up-taper) | ≈ 22 mm in total | straight section ≈ 14.5 mm plus tapers |
| Magnetic field | ≈ 28–29 T (HTS pancake coils) | 5.56 T |
| Beam | 15.5 kV, 0.43 A (Sec. 4) | 80 kV, 40 A |
| Output power | ≈ 0.5–1.7 kW | ≈ 1 MW |

- Radius ten times smaller: radius scales as χ'·λ/2π, and λ ≈ 0.38 mm at
  792 GHz vs 2.14 mm at 140 GHz.
- The field is not flat across the cavity: it peaks near the cavity centre
  and falls by about 0.1–0.2 T through the straight section, so the resonance
  condition drifts along the cavity.

## How much is usable for MUGS?

- **Directly usable for MUGS-3 (C3, M6):** the profile equation with open-end
  boundary conditions, diffraction and ohmic power (Eqs. 15–20), the
  e_c(f) = 0 frequency search, the self-consistent iteration, and the
  start-up staircase. Recorded in MODEL.md §3.8.
- **MUGS already has half of it:** `cavity.py` (MUGS-1) solves the same
  equation without the source term, at a complex frequency (for Q). MUGS-3
  adds the beam's source term, solves at a real frequency, and wraps a root
  search for e_c(f) = 0.
- **Sign trap:** the paper uses e^{+iωt}, MUGS e^{−iωt}; boundary-condition
  and ohmic-term signs flip (MODEL.md §3.8, P1).
- **Not needed in v1:** LAS and PLA speed up full-orbit tracking. MUGS-2/3 use
  the orbit-averaged slow-variable equations (Danly and Temkin form)
  [@danly1986generalized]. PLA becomes interesting for multi-frequency work
  (C4).
- **Possible cross-check:** MUGS-0's Boris pusher tracks full orbits like SAS,
  so it can serve as a slow reference for the MUGS-2 equations.
- **Benchmark:** the 792 GHz case is a candidate second tube (PROJECT.md G7).

## Integrating with Phaedra?

Nate: no immediate use case. Agreed:

- Phaedra is not public (no source, no API; its own scripting language), and
  it is a design-grade tool for one component, while MUGS is a learning,
  system-level simulator.
- Later options: **cross-validation** (results for a W7-X case from the ETH
  group; an outreach question, not a software one), and a **swappable cavity
  block**: MUGS's cavity block has defined inputs and outputs (BeamState in;
  power, efficiency and spent BeamState out), so an external code could in
  principle fill that slot through file exchange. Clean interfaces (R17) keep
  that option open at no cost.

## Follow-ups

- [ ] Set `mugs_status` of `pagonakis2025phaedra` to `fulltext` in Zotero.
- Possible next reads: Antonsen and Levush 1987, *Gyrotron simulations without
  particles* (ref. 42, the particle-less idea); Pagonakis et al. 2024 on
  frequency jumps in the hard-excitation regime (ref. 15).
