# Notes on Avramidis et al. 2015: modelling dynamic after-cavity interaction

**Citation key:** `avramidis2015aci`

K. A. Avramidis, Z. C. Ioannidis, S. Kern, A. Samartsev, I. Gr. Pagonakis, I. G. Tigelis,
J. Jelonnek, "A comparative study on the modeling of dynamic after-cavity interaction in
gyrotrons", *Phys. Plasmas* 22, 053106 (2015), doi:10.1063/1.4919924.
- **Licence:** AIP, all rights reserved. These notes paraphrase.
- **Read in full:** 12 pages, 2026-12-31. Figures described from the text.

## What it is

- **Dynamic ACI:** one mode, excited at one frequency in the cavity, also interacts with
  the spent beam at another frequency in the uptaper, so its envelope beats. Static ACI is
  the same frequency in both places (`zapevalov2004aci`, `choi2007aci`). A third kind uses
  another transverse mode.
- **The question:** is dynamic ACI, found by EURIDICE, SELFT, COAXIAL and TWANG, real or
  an artefact of the codes' simplifications?
- **Codes:**
  - trajectory: EURIDICE and SELFT, with the single-frequency output condition, and
    EURIDICE with the broadband one;
  - 1-D PIC: EURIDICE quasi-PIC and GyroDyne (with a perfectly matched layer);
  - full-wave 3-D PIC: CST Particle Studio.

## Findings

- **Two suspect simplifications.**
  - **The single-frequency output condition** A′ = −i k0 A (in their sign convention). Its reflection at another
    frequency is |(k − k0)/(k + k0)|: 47 percent at the W7-X ACI frequency.
  - **The trajectory approach.** The beat between the two frequencies has a period of
    about 0.1 ns. That is much shorter than the electron transit, about 1 ns, so the
    frozen-envelope assumption fails.
- **The broadband condition does not remove dynamic ACI.** It is Eq. 6, the convolution
  of `ginzburg1986nonstationary`, with 5 percent reflection at 131 GHz. So the output
  condition is not the cause.
- **The cases (Table III):**

  | Case | Trajectory codes | 1-D PIC codes and CST |
  |---|---|---|
  | W7-X TE28,8, 140 GHz, real B(z) (75.3 kV, 40 A, α 1.3, 10.1 mm, 5.561 T) | ACI at 131 GHz | none |
  | TCV TE22,6, 118 GHz, uniform B (78 kV, 20 A, α 1.5, 9.4 mm, 4.71 T) | ACI at 110 GHz | ACI at 113 GHz |
  | Scaled TE0,3, 140 GHz, 1 A, real B(z) | ACI at 131 GHz | none (CST: 9.6 kW, 14.3 percent; quasi-PIC 10.3 kW, 15.4) |
  | Scaled TE0,3, uniform B | none in the final state | ACI at 134 GHz |

- **Conclusions:**
  - PIC codes can show dynamic ACI, so they have no hidden damping that would hide it.
  - Trajectory codes give it where PIC does not, and the reverse, and at other
    frequencies. So trajectory results on dynamic ACI are not reliable.
  - A "modified trajectory" scheme moves the results towards PIC but is not recommended:
    two envelopes with their own carriers, one for the cavity and one for the uptaper.
- **Numerics:** COAXIAL's first-order implicit time scheme damped dynamic ACI until its
  time step was reduced. A second-order scheme (EURIDICE, SELFT) does not.
- **Realistic reflection:** the quasi-optical system and window reflect any frequency
  other than the nominal one. So even a matched broadband condition is not realistic; a
  user-defined reflection against frequency is needed.

## For MUGS

- **MUGS-4 is a trajectory code** with a local output condition (A′ = +ik_out A at a
  floating carrier). Two consequences:
  1. **If MUGS adds the uptaper** (TODO "Interaction after the cavity"): static ACI, at
     one frequency, is within the trajectory model's validity, and so is the
     `zapevalov2004aci` estimate. Dynamic ACI found that way should not be trusted
     without a PIC-type check.
  2. **The same limit applies to self-modulation and chaos** (TODO "MUGS-4 beyond steady
     states"), where the envelope also varies within the transit time.
     - The normalised benchmarks there (`ginzburg1986nonstationary`,
       `airila2001nonstationary`) make the same instantaneous-transit assumption, so
       agreeing with them checks the code, not the physics.
- **BDF2 in MUGS-4:** a second-order scheme, but more dissipative than Crank–Nicolson. If
  MUGS-4 misses an oscillation that other codes find, check the time step first, as for
  COAXIAL.
- **A data point for W7-X:** the paper finds 0.95 MW at 75.3 kV and 40 A for the TE28,8
  resonator, a calculated value.
