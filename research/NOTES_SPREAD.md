# Velocity spread: how it is drawn, and a code benchmark

**Citation key:** `kalaria2017phd`, `kalaria2016demo236`, `choi2006v2005`, `nusinovich2001emission`

Investigation of 2026-12-24/25 (TODO "Before M8: velocity-spread
discrepancy"), resolved in chain 0.7.0.

## The discrepancy

MUGS-3 (chain 0.5.0–0.6.4) lost about half the power to a velocity spread
that other codes report:

| Case | MUGS-3 (Gaussian in v⊥, 9 classes) | Published |
|---|---|---|
| Kalaria's 236 GHz tube, 6 / 8 percent rms v⊥ | 3.2 / 4.8 percent | 5.8 / 10 percent (EURIDICE multimode start-up, kalaria2017phd Table 2.6) |
| MIT V-2005 cavity, "5 percent" | 3.3 percent | 14 percent (MAGY, choi2006v2005 Table II) |

## What it was not

- **Electron count:** 16, 32 or 64 phases per class in the spread
  continuation change nothing; only the entered spread's phases matter.
- **The model's equations:** a spread class j (start |a| = u_j, axial
  velocity scaled by w_j, relativistic term measured from its own start)
  rescales exactly into the cold-beam equation with Δ_j = Δ/u_j²,
  F_j = F/u_j³ and μ_j = μ u_j² w_j. The full-orbit pusher already checks
  that equation (research/NOTES_MUGS4.md), so the per-class physics is
  sound; the whole electron equation, detuning included, is scaled by w_j.
- **The operating point:** at fixed fields along Kalaria's branch the loss
  is 2.9–3.4 / 4.9–7.1 percent, still 55–70 percent of hers.

## What it was: the distribution

kalaria2017phd App. A.3: EURIDICE draws equal-probability samples of a
**Gaussian in the pitch factor** (σ = δα·α0, 219 samples; "more than 50 are
needed"), and converts a v⊥ spread to an α spread with Eq. 1.12,
δα = (1 + α²) δβ⊥. MUGS drew a Gaussian in v⊥ with 9 classes. At the same
rms the α form has a long tail of high-α, slow electrons (α near 2 at
20 percent spread, α0 1.3) that stay long in the cavity and over-bunch.

## Benchmark: kalaria2017phd App. A.5

W7-X TE28,8, single mode, constant 5.59 T, R 20.48 mm, r_b 10.1 mm, 80 kV,
40 A, α 1.3, σ 1.4e7 S/m; α spread 5 to 20 percent (v⊥ 1.85 to 7.43
percent). Fig. A.10 (all codes with the axial velocity varying), average
output power read from the plot, loss against the cold beam:

| α spread (v⊥) | EURIDICE | EURIDICE quasi-PIC | TWANG | TWANG-PIC |
|---|---|---|---|---|
| 0 | 1013 kW | 1020 kW | 1006 kW | 1013 kW |
| 15 (5.57) percent | −6.1 % | −6.5 % | −4.3 % | −4.2 % |
| 20 (7.43) percent | −10.4 % | −10.8 % | −7.1 % | −7.1 % |

(Fig. A.9, EURIDICE with constant axial velocity: −7.5 / −11.7 percent; the
"Cavity" code is an outlier the thesis itself flags, −27 / −38 percent.)

MUGS-3 on the same case (σ 1.4e7 S/m, depression 0, output = generated
minus ohmic power at 5.59 T; chain 0.7.0, 25 classes × 64 phases):

| α spread | Gaussian in v⊥ | Gaussian in α (default) |
|---|---|---|
| 0 | 1027 kW | 1027 kW |
| 15 percent | −2.8 % | −4.5 % |
| 20 percent | −5.1 % | −7.3 % |

The α form matches TWANG and TWANG-PIC to about 0.2 points and lies inside
the EURIDICE–TWANG range; MUGS's cold output is 1–2 percent above the four
codes (test `test_spread_benchmark_kalaria_w7x`).

Class and phase counts were explored first with ideal copper (the
conductivity patch of those runs did not reach the code, found later; cold
1052 kW generated). α form, loss at 15 / 20 percent: 9 × 128 −3.8 / −6.7;
25 × 32 −4.1 / −6.9; 25 × 64 −4.2 / −6.9; 25 × 128 −4.2 / −7.0; 49 × 32
−4.3 / −7.0. v⊥ form: 9 classes −2.3 / −4.1, 25 classes −2.6 / −5.3. Chain
0.7.0 uses 25 × 64 (about 18.5 s a spread run against 15 s for the old
9 × 128).

At the branch maximum (re-tuned field, ideal copper) the loss is smaller, −0.3 /
−1.4 percent with the v⊥ form, −3.8 / −6.4 percent with the α form: the
spread moves the branch end down in field.

## Still open

- **Choi's MAGY 14 percent** for an undefined "5 percent": no reading gets
  MUGS there (5 percent in v⊥ drawn in α is about −4 percent). MAGY may
  include an energy spread or hold another quantity fixed. Not tuned to.
- **Which shape is physical** is not settled: measured and simulated gun
  beams are "Gaussian-like" (Kalaria's sources). The α form is the default
  because the benchmark codes use it; `spread_distribution = "perp"` keeps
  the other.
- mugs-web uses the default and does not offer the choice yet (TODO).
