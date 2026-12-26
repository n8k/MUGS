# Avramidis et al. 2018 — cavity thermal expansion, EU 170 GHz ITER gyrotron

**Citation key:** `avramidis2018thermal`

K. A. Avramidis, A. Bertinetti, F. Albajar, F. Cau, F. Cismondi, G. Gantenbein,
S. Illy, Z. C. Ioannidis, J. Jelonnek, F. Legrand, I. Gr. Pagonakis, Y. Rozier,
T. Rzesnicki, L. Savoldi, M. Thumm, R. Zanino, "Numerical Studies on the
Influence of Cavity Thermal Expansion on the Performance of a High-Power
Gyrotron," *IEEE Trans. Electron Devices* 65(6), 2308–2315 (2018),
doi:10.1109/TED.2017.2782365. Read in full 2026-12-25 from the accepted
manuscript (8 pages). IEEE, all rights reserved: paraphrased; numbers and
table values quoted as data.

## What it does

An iterative multi-physics loop for the EU 170 GHz, 1 MW CW ITER prototype
(TE32,9; catalogue `egyc-170-te32-9`): EURIDICE (beam–wave interaction and
ohmic loading, Glidcop with temperature-dependent conductivity and a
Hammerstad roughness factor for about 0.1 µm rms) → STAR-CCM+ 3D
thermal-hydraulics of the porous-structure cooling (45 l/min, boiling model)
→ thermo-mechanical deformation → back to EURIDICE. A stationary scheme
(successive equilibria, 7 iterations of about 12 h each) and a transient one
(13 steps of 25 ms to 2 s, at most 10 µm of deformation per step) reach the
same final state. The cavity input is fixed (brazed), the output free to
expand axially.

## Numbers (single mode, ideal beam, HVOP)

Operating points: HVOP 79.5 kV, 40 A, 6.78 T, α 1.3; LVOP 71.0 kV, 45 A,
6.69 T, α 1.2.

| | Cold cavity | Hot, deformed (stationary / transient) |
|---|---|---|
| Power at the window | 1053 kW | 875 / 883 kW |
| Total efficiency (no depression) | 32.5 % | 27.0 / 27.3 % |
| Frequency | 170.24 GHz | 169.85 / 169.85 GHz |
| Diffractive Q, no beam | 1009 | 677 / 678 |

- **The deformation is bell-shaped, not barrel-shaped**: the output taper
  heats later (after about 150 ms) and opens, so Q falls and with it the
  efficiency (about 15 percent). The intuitive expectation from the loading
  profile alone was a barrel shape.
- Peak loading: 1.82 kW/cm² early in the transient (hotter wall, lower
  conductivity), falling to 1.19 kW/cm² once the deformation lowers Q.
- Window power from cavity output: 5 percent internal losses assumed,
  P_w = 0.95 P_out, η_tot = 0.95 η_el / (1 + Q/Q_ohm).

**Alternative hot-cavity points** (Table II, multimode, "realistic" beam:
6 percent rms α spread, 0.1 percent energy spread, 0.3 mm guiding-centre
spread): OP1 78.5 kV, 40 A, 6.76 T, α 1.4 → 1012 kW, 32.2 percent; OP2
72.5 kV, 45 A, 6.70 T, α 1.3 → 1036 kW; OP3 70.5 kV, 45 A, 6.68 T, α 1.3 →
1010 kW. The recovery needs a higher α. OP1 re-checked with its own
multi-physics loop (Table III): 1126 → 1013 kW, 169.78 GHz, Q 692.

## Measured long-pulse points and neutralisation (Sec. V, Table IV)

Best long-pulse points at KIT (power ±5 percent, V and I ±1 percent). The
beam voltage after neutralisation and α are ARIADNE calculations, with
**about 70–75 percent space-charge neutralisation expected in long pulses**:

| V_acc | V_b | I | α | P_w | η_tot |
|---|---|---|---|---|---|
| 72.3 kV | 70.2 kV | 45.4 A | 1.32 | 786 kW | 24.7 % |
| 72.8 kV | 70.7 kV | 47.5 A | 1.28 | 811 kW | 24.1 % |
| 80.8 kV | 79.0 kV | 41.0 A | 1.41 | 798 kW | 24.6 % |
| 80.3 kV | 78.4 kV | 41.0 A | 1.48 | 809 kW | 25.2 % |

(first two at 6.69 T, last two at 6.78 T). The experiment found its best
long-pulse points at α above nominal, as the hot-cavity simulations predict.
The authors propose a test that would separate the effect: power against
pulse length from milliseconds to 1–2 s at the nominal point.

## What MUGS takes from it

- **Neutralisation in long pulses, 70–75 percent** (ARIADNE, for this tube).
  The first published value for a tube of the TH1507 family; the TH1507's own
  value is still unpublished (outreach: `kit_thermal_neutralization`). Run on
  the W7-X prototype point (11.7 s, diode α, wall 1.7 × ideal, 2 percent
  spread), against the measured 0.97 MW:

  | Neutralised | slow | relativistic |
  |---|---|---|
  | 0 | +2.6 % | +9.2 % |
  | 60 % | −8.9 % | −2.0 % |
  | **70 %** | **−10.9 %** | **−3.9 %** |
  | **75 %** | **−11.9 %** | **−4.9 %** |

  At this tube's 70–75 percent the relativistic model stays within the ±5
  percent band (just), the slow model does not. Caveats: the fraction is for
  the EU 170 GHz tube, not the TH1507 (an inference); and MUGS does not model
  the second long-pulse effect below.
- **Thermal expansion lowers long-pulse power too** (here 15 percent through
  Q). The W7-X prototype's 11.7 s point includes whatever its own cavity did;
  the TH1507's cooling and deformation are not in this paper (its refs. 2–3,
  Cordova 2013, treat the W7-X cavity). Until that is known, the long-pulse
  point cannot discriminate between the electron models on its own.
- **The catalogue entry `egyc-170-te32-9`** gains the cold Q (1009), the
  simulation spreads, the loading figures and the measured long-pulse
  points. It is still not a preset: no published cavity profile (Fig. 1 is a
  schematic without dimensions).
- **Leads** (docs/inbox): `thumm2007eumw140` (EU MW-class 140 GHz CW
  gyrotron, IEEE TPS 2007: the W7-X series tube), `ioannidis2017cwexperiments`
  (the KIT CW campaign behind Table IV), `cordova2013w7xcavity` (W7-X cavity
  thermal deformation, KIT MSc thesis).
