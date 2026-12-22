# Output stage: converter (Q0), window (W1), collector (K0), whole-tube balance

**Citation keys:** `avramidis_towards15mw`, `dammertz2002tps`, `dammertz_w7x_kit`,
`w7x_longpulse_osti`

M6, PROJECT.md R5a–R5d; MODEL.md §0.7, §4.5, §5.2a, §6.2b. Chain 0.4.0,
stage `output` (after `selfconsistent`); modules `converter.py`,
`window.py`, `collector.py`.

## What each block does

**Q0 converter** (`converter.py`). A stated loss map, not a launcher model:
of the power leaving the uptaper (MUGS-3's diffracted power), a fraction
`converter_loss` is lost before the window, of which `converter_stray` is
stray radiation into the tube and the rest launcher and mirror wall loss.
`gaussian_content` of what reaches the window is Gaussian; it is reported,
not booked as a loss (the non-Gaussian part still passes the window). No
converter data are published for the TH1507, so the defaults are the TH1507U
design values [@avramidis_towards15mw]: 5 % loss, 1.65 % stray, 99 %
Gaussian. **Assumptions.**

**W1 window** (`window.py`). Plane wave at normal incidence on a lossy slab,
ε = ε_r (1 + i tan δ) with the e^{−iωt} convention (Im n > 0 decays). One-layer
Fabry–Pérot: r₁ = (1 − n)/(1 + n), φ = n k₀ d,
r = r₁(1 − e^{2iφ})/(1 − r₁² e^{2iφ}), t = (1 − r₁²) e^{iφ}/(1 − r₁² e^{2iφ}),
A = 1 − |r|² − |t|². Checks (tests/test_output.py):

| Check | Expected | W1 |
|---|---|---|
| Lossless: R + T | 1 | 1 to 1e-12 |
| Lossless resonances f_N = N c / (2 d √ε_r) | R = 0 | R < 1e-20 |
| Reflection maximum between resonances | ((ε_r − 1)/(ε_r + 1))² | to 1e-9 |
| W7-X disc d = 1.80 mm, ε_r = 5.67: order and resonance | N = 4 ("four half wavelengths", published) | N = 4 at 139.89 GHz |
| R at 139.8 / 140.3 / 141 GHz (MODEL.md §5.2a) | 6e-5 / 1.3e-3 / 9e-3 | 6.3e-5 / 1.30e-3 / 9.4e-3 |
| A at tan δ = 2e-5 | ≈ 3.5e-4 | 3.5e-4 |
| A at KIT's worst case tan δ = 5.68e-5 | 1.5 kW of 1.5 MW = 1e-3 | 1.0e-3 |

ε_r = 5.67 and tan δ = 2e-5 are textbook room-temperature CVD-diamond values,
not TH1507 measurements; tan δ rises with temperature (W2, post-v1).

**K0 collector** (`collector.py`). Bookkeeping of the spent ensemble. MUGS-3's
final shot now keeps η⊥ of each of its 128 electrons; electron j gives the
wave ΔE_j = η_el(η⊥,j) · e(V − V_sc) (the slow-variable model's energy loss is
linear in η⊥,j, so the mean over the ensemble is MUGS-3's P_rf exactly).
Energies are booked as **total** energy from the cathode: e·V everywhere
before the interaction, e·V − ΔE_j after it. In the collector the space-charge
potential is neglected, so electron j arrives with K_j = e·V − ΔE_j − e·V_dep
and is reflected if K_j ≤ 0.

P_rec = V_dep I_collected, P_heat = Σ K_j I/N (collected), P_refl = Σ (eV − ΔE_j) I/N (reflected).

The reflection criterion counts all kinetic energy. The real one is the
energy along the field in the decelerating gap, where the residual magnetic
field still holds part of the transverse energy, and the gun's velocity
spreads widen the spectrum. Both lower the highest safe depression, so K0's
value is an **upper bound**.

## Whole-tube balance (R5b)

P_beam = V I = P_out + P_cavity,ohmic + P_QO,stray + P_QO,ohmic + P_window,abs
+ P_window,refl + P_rec + P_collector,heat + P_reflected electrons.

It closes to rounding (< 1e-12, test), by construction: every term is
derived from MUGS-3's P_rf and the ensemble. The physics behind it is the
cavity's own balance (beam power given = diffracted + wall power, computed
independently from the field: 1.5e-4 at 3 RK4 steps per unit ζ). Booking
kinetic energy only would leave V_sc I unaccounted (0.228 MW at W7-X, 7 % of
the beam power): the space-charge potential is energy the beam still has,
not a loss (`out_cavity_potential_w`, test).

## W7-X (5.56 T, 40 A, 81 kV, V_dep = 26.3 kV)

*Chain 0.4.0, with the TH1507U converter values (5 %, 1.65 % stray). From
0.4.2 the converter defaults come from the TH1507 prototype's measured budget
(3.8 %, 1.35 % stray): 0.905 MW out, η_out 27.9 %, η_total 41.4 % at 5.56 T;
at the branch maximum (5.537 T) 1.006 MW, 31.0 %, 46.0 %. The comparison
with measured points is in `research/NOTES_VALIDATION.md`.*

| Term | MW | % of 3.24 MW |
|---|---|---|
| Output after the window | 0.894 | 27.6 |
| Cavity wall | 0.0128 | 0.40 |
| Converter stray | 0.0155 | 0.48 |
| Converter mirrors | 0.0315 | 0.97 |
| Window absorbed / reflected | 0.0003 / 0.0009 | 0.01 / 0.03 |
| Collector recovered | 1.052 | 32.5 |
| Collector heat | 1.233 | 38.1 |
| Reflected electrons | 0 | 0 |

| Quantity | MUGS | Published |
|---|---|---|
| Output power | 0.89 MW | 1 MW nominal CW |
| η_out (no depression) | 27.6 % | about 30 % [@dammertz2002tps] |
| η_total (26.3 kV) | 40.8 % | 45–50 % |
| Highest depression, no reflected electron | 43.5 kV (upper bound) | 33 kV without power loss |

Reading:
- **The output is ~11 % low because the cavity is.** MUGS-3 generates
  0.955 MW at 5.56 T; MODEL.md §6.2b's worked check (46 % total) assumed
  ≈ 1.1 MW. Converter and window take only 5.1 % of what leaves the cavity.
  Entered at 5.546 T, near the branch's best point, the chain gives
  1.03 MW generated, 0.96 MW out and 44.0 % total.
- **The depression bound points the right way**: 43.5 kV against the
  published 33 kV, with both missing effects (spread, residual field at the
  gap) lowering it. A K1/K2 collector or a spread ensemble would quantify the
  gap.
- The 26.3 kV is the Maquette record's depression [@dammertz_w7x_kit]
  (25 kV in [@w7x_longpulse_osti]); the series tubes' operating depression is
  not published here.

## Not modelled (post-v1)

Reflected wave from the window back into the cavity (loop L5) and reflected
electrons back into the cavity (loop L7) are booked as losses, not fed back.
No window temperature (W2), no launcher or mirror optics (Q1–Q3), no
collector footprint or sweeping (K1–K3).
