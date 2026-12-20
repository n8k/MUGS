# Full-orbit check of the slow-variable equations (M4)

**Citation keys:** `wu2025rock`, `danly1986generalized`

**Sources:** the test idea and setup are from ROCK [@wu2025rock, Fig. 1]
(`research/NOTES_WU_2025.md`); the equations under test are Danly and Temkin's
[@danly1986generalized] (`research/NOTES_DANLY_TEMKIN.md`).
**Code:** `src/mugs/fullorbit.py`, `tests/test_fullorbit.py`,
`research/figures/make_fullorbit_check.py`. Checked 2026-12-20.

## What is compared

- **Slow variables** (`interaction.efficiency`): two numbers per electron
  (u, θ), gyration averaged, weakly relativistic (n β⊥0²/2 ≪ 1), RF magnetic
  field neglected.
- **Full orbits** (`fullorbit.efficiency`): a probe beam of 63 electrons
  around one guiding centre, entry gyrophases evenly spaced, pushed with the
  relativistic Boris scheme in Cartesian coordinates through
  - a uniform B₀ ẑ, and
  - an RF field Re[A g(z) ẑ×∇⊥ψ e^{−iωt}] with ψ = J_n(k⊥ρ) e^{inφ} centred
    on the guiding centre, k⊥ = ω/c, g(z) the model's f(ζ), and the RF B
    from Faraday's law (optional).

  This ψ is the one term of Graf's addition theorem that is synchronous with
  harmonic n. A cavity mode seen from a guiding centre at R_e is this term
  times J_{m∓n}(k⊥R_e), plus non-synchronous terms the model drops.
  40 steps per RF period (converged to 3e-4 in η⊥).
- Both sides use the same F, Δ and μ. A is set so the initial energy
  exchange is exactly du/dζ = 2F Im(f e^{iθ}); for small Larmor radius
  this reduces to Danly and Temkin's F (tested). η⊥ from the full orbits is
  2(γ₀ − γ_out)/(γ₀ β⊥0²), averaged. With 63 (odd) electrons, θ = nφ covers
  the same evenly spaced set as the model's 63 entry phases.

## One fix needed: exact gyration in the Boris rotation

Plain Boris turns the momentum by 2·atan(ω_c dt/2) per step, a cyclotron
frequency error of (ω_c dt)²/12. That is harmless for MUGS-0's orbits, but in
the normalised detuning Δ = 2(1 − nω_c/ω)/β⊥² it is divided by β⊥²/2. At 40
steps per period and β⊥ = 0.15 it shifts Δ by about 0.2, and the first
comparison was off by up to 0.35 in η⊥. `fullorbit.boris_em` therefore rescales
the rotation vector to tan(θ/2) so the gyration angle is exact (tested to
1e-9 rad over 50 turns). With that, the agreement below needed no tuning.

## Result

At the η⊥ peaks over Δ (n = 1: F = 0.12, μ = 15, Δ = 0.503; n = 2:
F = 0.227, μ = 16, Δ = 0.548), with β∥ = β⊥:

| n | β⊥ | η⊥ model | η⊥ Boris (RF B) | diff | η⊥ Boris (no RF B) | diff |
|---|---|---|---|---|---|---|
| 1 | 0.10 | 0.6782 | 0.6789 | +0.0006 | 0.6785 | +0.0003 |
| 1 | 0.20 | 0.6782 | 0.6824 | +0.0041 | 0.6815 | +0.0032 |
| 1 | 0.30 | 0.6782 | 0.6873 | +0.0091 | 0.6859 | +0.0077 |
| 1 | 0.40 | 0.6782 | 0.6976 | +0.0194 | 0.6911 | +0.0129 |
| 2 | 0.10 | 0.7161 | 0.7197 | +0.0035 | 0.7175 | +0.0013 |
| 2 | 0.20 | 0.7161 | 0.7283 | +0.0122 | 0.7208 | +0.0047 |
| 2 | 0.30 | 0.7161 | 0.7433 | +0.0271 | 0.7243 | +0.0082 |
| 2 | 0.40 | 0.7161 | 0.7576 | +0.0415 | 0.7237 | +0.0076 |

(Full table, every 0.05 in β⊥: the script's output and
`research/figures/fullorbit_check.csv`; plot `fullorbit_check.svg`.)

- **The slow-variable equations are the β⊥ → 0 limit of the full orbits.**
  The difference goes to zero roughly as β⊥² (halving β⊥ from 0.3 to 0.15
  cuts it 3.7×), as the weakly relativistic ordering says. This checks the
  equations, the sign conventions and the F, Δ, μ normalisation all at once.
- **The small-signal gain agrees** to better than 3 % at β⊥ = 0.2, so the
  start currents carry over.
- **Most of the n = 2 difference is the RF magnetic field**, which the
  model neglects. At n = 1 the RF B matters less.
- **Guiding centres drift** by 0.1–0.16 r_L during the transit (ROCK's
  point 3: classical codes pin them to a field line). The ensemble energy
  exchange is still right, as ROCK says of the classical model.

## For W7-X

W7-X has β⊥0 ≈ 0.39 (75.3 kV, α = 1.3). There, at n = 1 and the peak, the
full orbits give η⊥ about 0.017 (2.5 %) above the slow-variable value with
the RF field included (β∥ = β⊥ here; W7-X's β∥ ≈ 0.30 changes little,
0.0174 at the F = 0.12 peak). That is small next to the 0.28 vs 0.35 gap
between MUGS's cold-cavity η_el and the design value, so it does not
explain that gap. The normalisation in `interaction.couple` uses the
small-Larmor-radius coupling; at β⊥ = 0.39 the exact J_n'(k⊥r_L) is about
6 % smaller for n = 1. Not changed here; worth a look if C2 accuracy at
W7-X matters.

## Cost

About 1.5 s per probe-beam run at β⊥ = 0.2 on the dev container (numpy,
63 electrons vectorised); the run time scales as 1/β⊥² (transit time in RF
periods ≈ 1.7 μ/(π β⊥²)). Tests: 12, about 10 s.
