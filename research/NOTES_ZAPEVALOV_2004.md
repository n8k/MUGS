# Notes on Zapevalov and Moiseev 2004: interaction after the cavity

**Citation key:** `zapevalov2004aci`

V. E. Zapevalov, M. A. Moiseev (IAP Nizhny Novgorod), "Influence of aftercavity
interaction on gyrotron efficiency", *Radiophys. Quantum Electron.* 47(7), 520–527 (2004),
doi:10.1023/B:RAQE.0000047243.18212.1d. Translated from *Izv. VUZ Radiofizika* 47(7),
584–592.
- **Licence:** Springer, all rights reserved. These notes paraphrase and use the values
  as data.
- **Read in full:** 8 pages, 2026-12-31. The figures (Figs. 1–7, efficiency and spectra
  curves) are described from the text, not read off.

## What it is

The original analysis of interaction after the cavity: the spent beam meets cyclotron
resonance with the outgoing wave in a gently opening output transition.
- **Who cites it:** Choi et al. 2007 (`choi2007aci`) and KIT (`avramidis2021multifaceted`)
  both cite it.
- **The case:** an IAP 170 GHz, 1 MW ITER design in TE25,10.
- **What it gives:** a one-particle estimate of where the interaction happens and how
  much it costs, numerical results against the transition shape, the magnet position
  and α, and the effect on energy recovery.

## The model

- **Why it appears:** transitions with Rout/Rc ≤ 1.1 (chosen for converter efficiency and
  low mode conversion) slow the wave's group velocity. The spent beam then meets
  ω − ωH ≈ h vz where the field has fallen 15–20 percent.
- **What the spent beam does there:** it has a large spread in velocity and phase, so it
  mostly absorbs.
- **Synchronism point (Eqs. 2–6).** Replace the spent beam by one electron at the mean
  energy, taken from the electronic efficiency, η_el = (γ0 − γ̄)/(γ0 − 1). Then:
  - its β⊥ follows the adiabatic invariant, β⊥ = β⊥1 (B/Bmax)^(1/2);
  - its βz follows from the energy;
  - ωH = (ω − ΔωH)(γ0/γ)(B/Bmax), with ΔωH/ω about 0.04 at the optimum;
  - the resonance condition becomes
    1 − (1 − ΔωH/ω)(γ0/γ)(B/Bmax) = βz [1 − (Rc/R)²]^(1/2).
  - In the example it gives zs about 70 mm, at the centre of the numerical loss region.
- **Worked numbers (80 kV, 35 A, α 1.4):**
  - η = 41.2 percent, η_el = 42.3 percent;
  - γ from 1.1565 to 1.0904;
  - β⊥ from 0.4088 to 0.251, βz from 0.292 to 0.3097.
- **Transit to that point:** many times 2π, with a spread also many times 2π. So the beam
  arrives unbunched, and with a velocity spread the interaction can only lower the
  efficiency. Without a spread, residual bunching gives +1 to −10 percent, which is not
  physical.
- **Loss estimate (Eq. 8), valid for small losses:**
  Δη_el/η_el = 1.45e-2 · I · G_mp (Rc/R)² / ([1 − (Rc/R)²]^(1/2) γ βz λ² |d(ωH/c + h βz)/dz|)
  - Everything is evaluated at the synchronism point.
  - G_mp is the structural (coupling) factor at the beam radius there; the beam radius
    goes as B^(−1/2).
  - Units follow refs. 3 and 8 and are not restated.
  - So the loss falls with a larger R/Rc at the resonance, a steeper fall of ωH or a wider
    opening there, and a small coupling at the resonance.

## Numerical results (TE25,10, 170 GHz, 1 MW; 140 GHz almost the same)

- **Pitch factor:** the loss in the transition is 8.5 percent of the efficiency at α 1.4
  and 4.2 percent at 1.2. The loss region (z about 60–80 mm) hardly moves with α.
- **Transition shape:** negligible for Rout/Rc > 1.25 with a transition under 120 mm. It
  grows quickly below 1.1.
  - Ohmic loss in the transition rises from 3 to 5 percent as Rout/Rc falls from 1.25 to
    1.05.
  - The loss also grows at lower accelerating voltage (larger βz, γ in Eq. 8).
- **Magnet position:** moving the cavity more than 7 mm towards the collector relative to
  the solenoid centre lowers the efficiency quickly, faster with the transition included.
  The paper says this is seen in experiment.
  - Lengthening the uniform field region by 1.5 times only moves the loss region.
- **Energy recovery:**
  - The spent-beam spectrum gains a low-energy tail. The lowest energy falls from
    30–35 kV to 11–23 kV.
  - Single-stage recovery falls from 65–70 percent to 45–52 percent (Fig. 7: 45–52
    percent at α about 1.3).
  - Reflecting 1 percent of the current recovers part of it.
- **Loss budget (Table 1), from η⊥ 70–85 percent to 27–35 percent at the window:**

  | Loss | Cost | Efficiency after it |
  |---|---|---|
  | α limited to 1.4 | −35 percent | 46–56 |
  | Velocity spread | −10 percent | 41–50 |
  | 2 kW/cm² wall-loading limit | −10 percent | 37–45 |
  | Ohmic | −5 percent | 35–43 |
  | RF space charge | −2 percent | 34–42 |
  | Mode conversion | < 0.3 percent | 34–42 |
  | Quasi-optical converter | −10 percent | 31–38 |
  | Window | −3 percent | 30–37 |
  | Interaction after the cavity | −5 to −10 percent | 27–35 |

## For MUGS

- **Eqs. 4–6 are the synchronism check in the TODO** (choi2007aci uses the same form).
  Eq. 8 adds a size: a per-preset estimate of the efficiency lost in the uptaper.
  - It needs MUGS's B(z), the wall R(z), the beam radius scaled as B^(−1/2), and the
    spent beam's mean γ, β⊥ and βz.
  - It costs no interaction run.
  - **Check against:**
    - MIT: MAGY drops 1.58 to 1.44 MW at z about 11 cm, `choi2007aci`.
    - KIT pre-prototype: 13 percent, `avramidis2021multifaceted`.
- **The collector stage** would need the low-energy tail, not just a power loss. That is
  for a later model with the uptaper in MUGS-3 or MUGS-4.
- **α trend:** the loss doubles from α 1.2 to 1.4. This is another reason measured
  efficiencies sit below MUGS's cavity-only numbers at high α.
