# Notes on Airila et al. 2001

**Citation key:** `airila2001nonstationary`

M. I. Airila, O. Dumbrajs, A. Reinfelds, U. Strautiņš, "Nonstationary oscillations in
gyrotrons", *Physics of Plasmas* 8 (2001) 4608–4612, doi:10.1063/1.1402173.
- **Licence:** AIP; the copy may be downloaded for personal use only. These notes
  paraphrase.
- **Read in full:** 5 pages, 2026-12-31.

## What it is

A map of when a single-mode gyrotron oscillates steadily, self-modulates
("automodulation", periodic) or turns chaotic. It is drawn over the two normalised
parameters of the time-dependent slow-variable theory of Ginzburg, Zavolsky and
Nusinovich (`ginzburg1986nonstationary` and its companions): the cyclotron mismatch Δ
and the normalised current I.

## The model (Secs. II–III)

- **Electrons:** dp/dζ + i(Δ + |p|² − 1) p = i f(ζ, τ).
- **Field:** ∂²f/∂ζ² − i ∂f/∂τ + δ(ζ) f = (I/2π) ∮ p dϑ0.
  - p is the transverse momentum normalised to its entry value.
  - ζ is the normalised axial coordinate (β⊥0² ω / 2β∥0 c) z.
  - τ is the normalised time (β⊥0⁴ / 8β∥0²) ωc t.
  - δ(ζ) is the cutoff profile. Here δ = 0: a uniform waveguide.
- **The normalised current, Eq. 2:**
  I = 0.94e−4 I0 β∥0 β⊥0⁻⁶ J²_{m±1}(2π R_b/λ) / (γ (ν² − m²) J_m²(ν)),
  with I0 in A.
- **Boundaries:**
  - f(0, τ) = 0 at the entrance.
  - At the exit, ζout = 15, the **exact reflectionless condition** (Eq. 4). It sets f
    plus a convolution over its whole past to zero:
    f + (πi)^−½ ∫0^τ (τ − τ′)^−½ ∂f/∂ζ(τ′) dτ′ = 0.
    It is exact at every frequency for a uniform waveguide near cutoff.
- **Numerics:**
  - Their own fully implicit difference scheme, tridiagonal with the convolution
    discretised (Eqs. 6–9).
  - h = 0.25, Δτ = 0.02.
  - Starting field f(ζ, 0) = 0.1 sin(πζ / ζout).
  - Regimes classified over τ = 300–500. Periodic means an autocorrelation peak above
    0.95; steady means an amplitude swing under 10 percent; otherwise chaotic.

## Results (Sec. V)

**Fig. 1, the map** (an image; not digitised):
- Steady at low current and wherever the efficiency is high.
- Above that, alternating bands of steady, self-modulated and chaotic oscillation. At
  Δ = −0.8 and Δ = 0.05 the oscillation turns steady again at higher current.
- Negative Δ (backward-wave resonance) turns non-stationary at lower currents.

**The six worked points** (Figs. 2–7):

| I | Δ | Regime | η⊥ (momentary / time average) |
|---|---|---|---|
| 0.01 | 0.60 | steady; the map's maximum | 0.75 / 0.75 |
| 0.15 | −0.80 | steady; backward wave, field with many maxima | 0.15 / 0.15 |
| 0.15 | −0.30 | chaotic (snapshot at τ = 245) | 0.30 / 0.04 |
| 0.15 | −0.05 | self-modulated (τ = 200) | 0.07 / 0.06 |
| 0.15 | 0.30 | steady; two field maxima, many electrons gain energy | 0.19 / 0.19 |
| 0.15 | 0.40 | small self-modulation (τ = 500) | 0.22 / 0.23 |

**Two side results:**
- **Field taper (their Eq. 13):** a field rising through the cavity lowers the effective
  Δ along it, so it lowers the threshold for stochastic oscillation. A falling field
  raises it.
- **Velocity spread:** up to 20 percent, it changes the map only near region boundaries.

**For real tubes (Sec. VI):**
- **The FZK 165 GHz coaxial tube** (TE31,17, 84 A, α 1.3, 90 kV, 18 mm cavity): I ≈
  0.003 and μ ≈ 17. Self-modulation would need about 5000 A.
- **Its start-up:** the operating mode crosses the self-modulation region at 60–65 kV
  (Δ −0.25, I 0.042 at 60 kV; Δ 0.01, I 0.027 at 65 kV) on the way to Δ 0.47, I 0.003
  at 90 kV. The authors expect competing modes to suppress it there.
- **Testing it:** easier in low-order-mode tubes, where I is much larger for the same
  current.

## For MUGS

**A test of MUGS-4 (`timedep.py`) beyond steady states.**
- MUGS-4's output condition is the local radiation condition A′ = +i k_out A, evaluated
  at a carrier that follows the field's frequency (`track`). It is exact for a steady
  state, and MUGS-4's checks so far (ring-down, settling on MUGS-3, mode competition)
  are all of that kind.
- In self-modulation and chaos the field's spectrum widens, and the local condition is
  then an approximation. This paper's exit condition is exact.
- **The question:** do MUGS-4's regimes, the threshold current, and the averaged η⊥ at the
  six points match?
- **To compare:** build a physical cavity that maps onto the normalised one:
  - a uniform section of ζout = 15;
  - a sharp cutoff at the gun end, for f(0) = 0;
  - a uniform, non-reflecting exit;
  - Δ and I mapped to field and current through Eq. 2.
- **What is not needed:** the six points are in the text, so no digitising.
- **The measured counterpart:** `chang2001stationary` gives a measured threshold in a
  Ka-band tube (research/NOTES_CHANG_2001.md).

**For the catalogue's MW tubes:** I of about 0.003 is far from these regimes in steady
operation. The start-up crossing at 60–65 kV is where it could matter, and MUGS-4's
voltage ramps pass through it. It is worth checking once the boundary question above is
settled.
