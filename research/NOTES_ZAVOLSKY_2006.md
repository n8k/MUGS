# Notes on Zavolsky, Zapevalov and Moiseev 2006: energy and velocity spread

**Citation key:** `zavolsky2006spread`

N. A. Zavolsky, V. E. Zapevalov, M. A. Moiseev (IAP Nizhny Novgorod), "Influence of the
energy and velocity spread in the electron beam on the starting conditions and efficiency
of a gyrotron", *Radiophysics and Quantum Electronics* 49(2), 108–119 (2006),
doi:10.1007/s11141-006-0042-0 (translated from Izv. VUZ Radiofizika 49(2), 121–133).
- **Licence:** Springer, all rights reserved. These notes paraphrase; values read off
  figures are approximate.
- **Read in full:** 12 pages, 2026-12-31, from the text layer, which keeps the equations
  and figure axes legible.

## Spread definitions (matter for comparing with MUGS)

- **Velocity spread δv⊥:** the pitch-angle spread at constant |v|, so no energy spread.
  Gaussian in p⊥, f ∝ exp{−[2(p⊥ − p⊥m)/(δv⊥ p⊥m)]²}.
  - **δv⊥ is the full width at the 1/e level.** The rms is δv⊥/(2√2) = 0.354 δv⊥, so
    their 40 percent is 14 percent rms and 10 percent is 3.5 percent rms.
  - The distribution is cut off at the 1/e points (±δv⊥/2), and both spreads are split
    into 11 classes; 17 phases.
- **Energy spread δU:** Gaussian in potential with the same form, independent of the
  velocity spread; in γ, δγ = δU·U_B/(511 kV·γ0). The mean energy is the depressed
  U_B = U0 − ΔU, with ΔU[kV] = 0.06 I ln(Rc/R0)/βz in short pulses and ΔU = 0 with
  neutralisation; η_el carries the factor U_B/U0.
- **Sources of energy spread (§1):** work-function spread (under 1 eV); spread of the
  depression across the beam and misalignment, under 0.2–0.5 kV at 80 kV, 40 A; trapped
  electrons in gun calculations, 1–3 keV; space-charge instabilities, at most about 5 keV.

## Linear theory (§3)

- Gaussian profile f(z) = exp[−(2z/L)²], start current Eq. 4 (Nusinovich and Erm 1972).
- **Energy spread** averaged into the transit-angle factor (Eq. 5): the start current
  doubles at δγ = 0.9 δω_c.r., the cyclotron-resonance width βzλ/L (3–4 percent). The
  efficiency (half-Gaussian against ωH, Eq. 6) halves at δγ = δω_c.r.
- **Velocity spread** lowers the start current, because electrons with small vz have a
  large linear gain. With g 1.4, θ 2: σ_lin 0.303μ without spread, 0.448μ at δv⊥ 0.4, so
  the start current drops by 1.5 (1.8 in their numerical model of a real tube).

## Numerical results (§4–7)

- **110 GHz TE19,5, 1 MW** (80 kV, 35 A, g 1.4; cavity optimised for efficiency; Figs.
  1–2):
  - transverse efficiency 75 percent without spread, against 72 percent for a Gaussian
    profile;
  - the efficiency hardly depends on δv⊥ (0 to 40 percent), because the self-consistent
    field profile adjusts; a fixed Gaussian profile loses much more;
  - δγ 4 percent (about 24 kV) halves the efficiency; the zone in field narrows and
    lowers (Fig. 2, 4.32–4.42 T);
  - **fit, Eq. 7:** η = η_max(1 − 425 δγ² − 0.4 δv⊥²), or 7.8 δU² in potential. Valid
    without after-cavity interaction.
- **170 GHz TE25,10** (80 kV, 35 A, g 1.3; cavity shorter than optimal because of the
  2 kW/cm² limit; Fig. 3):
  - output taper only 1.12 times the cavity radius, so the spent beam interacts again 55–75
    mm after the cavity (field 15–20 percent lower); integration to 120 mm;
  - after-cavity interaction costs 8–10 percent of the power, and K_γ is two to three
    times larger, because residual bunching of the spent beam is spread out by the energy
    spread;
  - the 110 GHz tube (taper ratio 1.4) has none.
- **Depressed collector (§6):** the initial energy spread (δγ under 2 percent, under 10 keV)
  is small against the 80 keV spread of the spent beam, so η1/η0 stays the same.
- **Second harmonic, 30 GHz TE0,2, 10 kW** (25 kV, 2 A, g 1.4; Figs. 4–6): energy spread
  matters twice as much as at the fundamental (narrower resonance at 25 kV, 2.2 against
  3.7 percent); K_γ 1370, K_v −0.5 (efficiency rises slightly with velocity spread at 2 A,
  from slow electrons); at 10 A the velocity spread costs a factor 1.14 at 0.4.
- **Conclusions:** energy spread above 1 percent costs efficiency noticeably; 1 percent in
  γ is as bad as 40 percent δv⊥ at the fundamental. Against experiments, real beams have
  δγ under 1 percent and δv⊥ under 40 percent (14 percent rms).

## MUGS check (2026-12-31)

MUGS-3, preset `th1507`, spread Gaussian in v⊥ (`spread_distribution = "perp"`, rms), best
point of the branch:

| rms spread | Their δv⊥ (1/e full width) | MUGS best power | Change | Eq. 7a |
|---|---|---|---|---|
| 0 | 0 | 1056 kW (5.537 T) | – | – |
| 0.05 | 0.14 | 1051 kW (5.533 T) | −0.5 percent | −0.8 percent |
| 0.10 | 0.28 | 1007 kW (5.533 T) | −4.6 percent | −3.2 percent |

- Same size of effect as Eq. 7a, although the tube (140 GHz TE28,8) is not theirs. Fine as
  a plausibility check, not a benchmark.
- **Larger spreads:** MUGS refuses 0.1414 rms ("some electrons would be reflected") and
  returned no branch at 0.12. The paper cuts the distribution at the 1/e points, so its
  δv⊥ 0.4 has no tail; MUGS's Gaussian does. Comparisons at large spread need the same
  truncation.
- **Energy spread:** MUGS has none (MODEL.md: only the α or v⊥ spread is an input).

## For MUGS

- **Convention:** IAP's δv⊥ (this paper, and probably the IAP 2004 papers it cites) is a
  1/e full width, 2.83 times an rms. Check every catalogue spread taken from an IAP source.
- **TODO:** an energy-spread input (independent Gaussian in γ, as here) for MUGS-3, low
  priority since real beams are under 1 percent; Eq. 7a gives the test.
- **Start current with spread:** the analytic factor 1.5 lower start current at δv⊥ 0.4
  is the opposite direction to MUGS's late onset. MUGS's linear and fixed-field stages do
  not take a spread yet (velocity_spread is MUGS-3 only), so this cannot be checked now.
