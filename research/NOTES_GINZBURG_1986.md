# Notes on Ginzburg, Nusinovich and Zavolsky 1986

**Citation key:** `ginzburg1986nonstationary`

N. S. Ginzburg, G. S. Nusinovich, N. A. Zavolsky (IAP Gorky), "Theory of non-stationary
processes in gyrotrons with low Q resonators", *Int. J. Electronics* 61(6), 881–894
(1986), doi:10.1080/00207218608920927.
- **Licence:** Taylor & Francis; personal research use only. These notes paraphrase, keep
  the equations in MUGS's own notation, and do not reproduce figures. Values read off
  figures are marked approximate.
- **Read in full:** a scan, 14 pages, 2026-12-31.

## What it is

The origin of the time-dependent slow-variable model.
- **Who uses it:** KIT's EURIDICE (`avramidis2021multifaceted`, ref. 12), Airila et al.
  2001 (`airila2001nonstationary`), and in its essentials MUGS-4.
- **The set-up:** one TE mode in a low-Q open resonator, whose axial profile is left free.
  - The field obeys a parabolic (Schrödinger-type) equation in z and t.
  - The electrons follow the averaged gyrotron equation.
- **What it adds:**
  - the exact radiation condition at the output, for a field that is not monochromatic;
  - a stable time-stepping scheme;
  - maps of steady, self-modulated and chaotic oscillation for a uniform cavity.
- **What it reviews:** Flyagin and Nusinovich 1985, and Ginzburg et al. 1986 and 1987
  (Russian journals).

## Equations (Sec. 2)

- **Field:** ∂²f/∂ζ² − i ∂f/∂τ + δ(ζ) f = (I0/2π) ∮ pⁿ dϑ0.
  - This is MUGS-4's equation with the electrons' transit taken as instantaneous
    (d/dζ ≈ ∂/∂ζ). The paper justifies this: the transit is much shorter than the
    diffraction time Q/ω.
- **Electrons:** dp/dζ + i(Δ + |p|² − 1) p = i f (p*)ⁿ⁻¹.
- **Normalisation:** ζ = (β⊥0²/2β∥0)(ωc z/c), τ = (β⊥0⁴/8n²β∥0²) ω0 t, and the usual
  current parameter I0.
- **Gun end:** a cut-off narrowing, so f(0) = 0.
- **Output, the exact radiation condition (Eq. 15).** There is no wave coming in from the
  output guide. Each Fourier component then obeys ∂f_Ω/∂ζ = −i√Ω f_Ω. Back in time this
  becomes a convolution:

  f(ζout, τ) + (πi)^(−1/2) ∫0^τ (τ − τ′)^(−1/2) ∂f/∂ζ(ζout, τ′) dτ′ = 0

  - **A step in the wall at the exit** adds a factor exp(−iδ̃(τ − τ′)) inside the
    integral. The substitution f′ = f e^{iδ̃τ} turns this back into Eq. 15.
  - **Evanescent components (Ω < 0)** are included by the same transform (Eq. 14b).
- **Power balance (Eq. 17):** I0 η⊥ = dW/dτ + Pr, with W = ∫|f|² dζ and
  Pr = 2 Im(f ∂f*/∂ζ) at the exit. In a steady state, f = f(ζ) e^{iΩτ}, and the condition
  reduces to Bratman's f′ = −i√Ω f.
- **Numerics (Appendix):**
  - A Laplace transform and the free-space Green function, with an image term for the
    cut-off narrowing, give the field at the next time level.
  - That field depends only on the electron current at the same level, so the scheme is
    stable whatever the steps. Space and time steps are independent.
  - Integrals are done with tabulated Fresnel functions, and the electrons with
    Runge–Kutta.

## Results (Sec. 3: n = 1, uniform cavity of length ζout = 15)

| Δ | Steady | Self-modulated (periodic) | Chaotic |
|---|---|---|---|
| −0.6 (counter-propagating wave dominates) | I0 0.01, 0.1 | — | I0 0.15 |
| 0 | I0 0.1 | I0 0.15 | I0 0.2 |
| 0.3 | I0 0.15 | I0 0.2 | I0 0.25 |
| 0.6 (best efficiency) | every current tried, up to 50 times the optimum | — | — |

- **Where the boundary goes (Fig. 6):** it rises with Δ, because the internal feedback
  from the counter-propagating wave weakens.
- **Steady at the best point:** the best efficiency lies inside the steady region.
- **The optimum:** I0 about 0.008 at Δ 0.6, with η⊥ settling at about 0.78
  (Fig. 9, approximate).
- **At higher current (Δ 0.6, Fig. 5):** the field profile moves towards the gun and then
  grows a second axial variation. Efficiency falls almost to zero by I0 0.5, with high
  stored energy and little output.
- **Settling time:**
  - Typically τ about 100.
  - Estimated from the minimum Q: τ_tr = (15/4π²) ζout², which is about 85 at
    ζout = 15.
  - For a 3 mm, 70 kV tube with β⊥/β∥ 1.5, that is a few nanoseconds.
- **Spectra (Fig. 7, Δ 0.3):** sidebands relative to the carrier peak:
  - steady (I0 0.15): about 1.5e-5;
  - self-modulated (I0 0.2): about 1e-2;
  - chaotic (I0 0.25): about 1.5e-2, broad.

## For MUGS

- **The radiation condition.**
  - MUGS-4 uses the local form A′ = +i k_out A at a carrier that follows the field
    (`timedep.py`). That is Eq. 15 for a single frequency.
  - Eq. 15 is the exact form for any spectrum, and it is cheap: one convolution per step
    over the history at the exit node, with a kernel (τ − τ′)^(−1/2).
  - For steady states, the M8 runs and MIT's slow sweeps, the local form is exact. Only
    self-modulation, chaos and fast start-up transients can differ.
- **A ready benchmark in normalised units.** The table above and Airila 2001's six points
  (NOTES_AIRILA_2001.md) are the same problem, a uniform cavity of length 15 with
  f(0) = 0. A MUGS-4 run in normalised form (or a physical cavity mapped onto it) should
  find:
  - a steady state at (Δ 0.6, I0 0.01) with η⊥ about 0.75–0.78, settling in τ about 100;
  - self-modulation at (Δ 0, I0 0.15);
  - chaos at (Δ 0, I0 0.2).
  - If the local condition is the weak point, the steady case agrees and the two others
    are shifted or missing (TODO "MUGS-4 beyond steady states").
