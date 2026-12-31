# Notes on Avramidis 2015: reference frequencies in slow-variable codes

**Citation key:** `avramidis2015interaction`

K. A. Avramidis (KIT), "Investigations and advanced concepts on gyrotron interaction
modeling and simulations", *Phys. Plasmas* 22, 123114 (2015), doi:10.1063/1.4938043.
- **Licence:** AIP, all rights reserved. These notes paraphrase, use the values as data,
  and do not reproduce figures. Values read off figures are marked approximate.
- **Read in full:** 10 pages, 2026-12-31.

## What it is

How the two reference frequencies of a time-dependent slow-variable code affect its
results. The code is EURIDICE, using the trajectory approach (electrons pushed through a
field frozen during their transit, as in MUGS-4).
- **The averaging frequency ω0** is the one the electron momentum p⊥ is referred to.
- **The carrier ωn** is the one the field envelope Aₙ is referred to.
- **The model:** Ginzburg, Nusinovich and Zavolsky 1986 (`ginzburg1986nonstationary`),
  with the travelling-wave (local) output condition. The paper restricts itself to
  monochromatic operation, where that condition is adequate.

## Findings

- **The test case** is the EU 170 GHz TE32,9 ITER cavity (EGYC).
  - Beam kinetic energy 79.5 kV, 40 A, uniform 6.78 T, α 1.3, an ideal beam (no
    spreads).
  - Cyclotron frequency at entry 164.28 GHz; cold-cavity TE32,9 at 170.204 GHz.
  - The figure of merit is the energy balance ΔW of Eq. 12: stored-energy rate plus
    diffracted plus Ohmic power minus the beam's loss, as a percentage of beam power.
- **The averaging frequency changes the speed, not the result.**
  - Power and frequency converge to the same values for every ω0 (frequency within
    0.0006 percent, power within 0.3 percent).
  - ω0 at or slightly above the entry cyclotron frequency (164.3–168 GHz) converges
    fastest: about 1 percent energy balance at a space step of λ/5.
  - The single-mode habit ω0 = ωn needs a space step more than two times smaller.
- **The carrier changes the result, if it is held fixed.**
  - In the trajectory approach the electrons see the mode at exactly the carrier.
    Frequency pulling in the envelope's phase does not reach them.
  - So a fixed carrier gives a carrier-dependent power and frequency. In this example
    TE32,9 is lost for carriers above 170.3 GHz.
  - Cut-off at the midsection, and the cold-cavity frequency, both behave well here.
    That's only because the operating frequency (170.232 GHz) is within 30 MHz of the
    cold one.
- **A floating carrier fixes this (Sec. IV B).**
  - The carrier follows the mode's actual frequency.
  - That frequency is the envelope's phase rate, weighted by |A|² over z (Eq. 21),
    averaged over the last N steps (Eq. 22).
  - Single mode: N = 1 is enough. Multimode: N·Δt about the competing modes' average
    decay time ⟨2Q/ω⟩.
  - With it, the trajectory result equals a PIC run (Fig. 10, approximate): floating
    carrier 1085–1090 kW at 170.231–170.232 GHz over time steps of 2.5–40 ps; PIC
    1087 kW at 170.232 GHz. The PIC run is 6 times slower.
  - Fixed carriers give: cut-off (170.030 GHz) 1051–1060 kW at 170.238–170.242 GHz;
    cold cavity 1081–1084 kW at 170.232–170.233 GHz; 170.300 GHz 1091–1098 kW at
    170.228 GHz.
- **A varying averaging frequency for B(z) (Sec. IV A).**
  - Set ω0(z) = eB0(z)/γ(t0)m.
  - Its accuracy then holds for field tapers up to 30 percent, where a constant ω0 needs
    much finer steps or becomes unstable.
  - It matters when the domain includes the uptaper, for example for interaction after
    the cavity.

## For MUGS

- **MUGS-4 already uses a floating carrier.** In `timedep.py` the carrier follows the
  envelope's mean turning rate, weighted by |A|² (as Eq. 21). It is averaged over
  `TRACK_STEPS` = 10 steps, with the default step one tenth of the cold field time Q/ω.
  - So the averaging window is about one field time, the multimode choice this paper
    recommends.
  - This paper's PIC comparison supports that design. MUGS-4's steady states do not
    depend on the starting carrier, as stated in the module docstring.
- **Electron reference frequency.** MUGS's slow-variable electrons use the detuning
  Δ = 2(1 − nω_c/ω)/β⊥0² at the field frequency, that is ω0 = ωn, the single-mode habit.
  - This paper finds that converges more slowly in a predictor-corrector code. It does
    not change the converged result.
  - MUGS checks step convergence directly (tests), so this is only a possible speed-up.
    Not a TODO.
- **For interaction after the cavity (TODO):** if MUGS-3 or MUGS-4 adds the uptaper and
  B(z), use ω0(z) proportional to B0(z) (Eq. 16) in the electron phase.
- **A code benchmark waiting for a cavity.** The EGYC point (79.5 kV kinetic, 40 A,
  6.78 T uniform, α 1.3, ideal beam) gives about 1087 kW at 170.232 GHz, from EURIDICE's
  floating-carrier and PIC runs.
  - MUGS cannot run it: the `egyc-170-te32-9` preset has no cavity geometry. Fig. 1 here
    is in arbitrary units.
  - The cavity is in ref. 19 (Pagonakis et al., *Fusion Eng. Des.* 96–97, 149 (2015)),
    which is not in the bibliography.
  - **Update 2026-12-31:** ref. 19 (`pagonakis2015egyc`) has no cavity either. The cavity
    came from `jelonnek2013ppps` Fig. 2, and MUGS-3 gives 1085 kW at 170.245 GHz there
    (research/NOTES_JELONNEK_2013.md, tests/test_jelonnek2013.py).
