# Notes on Krier 2024: PLL frequency stabilisation of MW-class gyrotrons with diode MIGs (KIT thesis)

**Citation key:** `krier2024pll`

L. Krier, *Short-Pulse and Long-Pulse PLL-based Frequency Stabilization of MW-Class Gyrotrons with
Diode-Type MIG*, Dr.-Ing. dissertation, KIT, oral exam 7 March 2024 (referees J. Jelonnek, R. Wolf);
KITopen doi:10.5445/IR/1000169254. 172 pp.
- **Licence:** CC BY-SA 4.0 (whole document). Quoting with attribution is allowed; these notes paraphrase,
  and any adaptation of its text or figures stays CC BY-SA 4.0.
- **Read 2027-01-01 by its key chapters** from the text layer: 3.1 (gyrotron as a VCO, TH1507 frequency
  slopes), 4 (TH1507 at 174 GHz for CTS), 5.3 (TH1507 experiments, skimmed), 6 (TH1507U triode
  conversion, skimmed). Chapters 2, 3.2–3.3 and 5.1–5.2 (PLL design, CPI VGT8141A experiments) not read
  in detail. Figures not read as images.
- Tubes: `th1507` (W7-X series and the Maquette), `th1507u` (Ch. 6).

## What it reports

- **Control parameters (Sec. 3.1.2):** in a diode MIG only the accelerating voltage (cathode or body
  supply) is fast enough; a superconducting magnet changes at about 40 mT/s; the filament is far too slow;
  only a triode MIG can use the pitch factor.
- **TH1507 frequency slopes (Sec. 3.1.3, EURIDICE, TE28,8 alone, Table 3.1: 5.60 T, 80 keV, 40 A, α 1.3,
  guiding centre 10.1 mm, no spread):**

  | Swept | Range | Slope | Power change |
  |---|---|---|---|
  | cavity field | 5.59–5.65 T | 1.05 MHz/mT | 400 kW per 60 MHz |
  | kinetic energy | 70–82 keV | −9.9 MHz/keV | 150 kW per 10 MHz |
  | pitch factor | 1.2–1.5 | 166 MHz per unit (16.6 MHz per 0.1) | 40 kW per 10 MHz |
  | accelerating voltage (ESRAY beam, α follows) | 70–86 kV | −4.44 MHz/kV | — |

  Energy and α pull in opposite directions when the voltage changes; energy wins.
- **Spectrum with spreads (Table 3.2):** Δr_g 1.6 percent, Δα 5 percent, Δγ 0.01 percent broaden the line
  but keep a clear peak (Fig. 3.5).
- **Start-up down-shift (Sec. 3.1.5):** cavity heating (hundreds of MHz over hundreds of ms) and beam
  neutralisation (tens of MHz); CPI VGT8141A at 80 kV, 40 A: 140.175 to 140.025 GHz in the first 200 ms.
- **174 GHz for CTS (Ch. 4):** a new 7 T magnet with a high-field coil (HMC, fixed at 77 A) at the cavity;
  steeper profile than in the earlier study. Diamond window 1.799 mm, resonant at 140 and 175 GHz.
  Table 4.1: cutoffs 140.022 (TE28,8), 170.841 (TE33,10), 173.718 (TE34,10), 176.587 GHz (TE35,10);
  window reflection 0.002, 11.152, 1.176, 1.996 percent; relative caustic radii 1, 0.96, 0.98, 0.99. Gaussian
  content at the window 98.2 percent for TE28,8, 89.7–91.4 percent for the candidates (KarLESSS, Table 4.2).
  Optimal guiding centres 9.67, 9.79, 9.91 mm; fields 6.800, 6.915, 7.029 T (cyclotron frequency 3 percent
  below the cutoff); ESRAY at 80 kV, 40 A gives α only 1.11, 0.97, 0.88 (Table 4.5). EURIDICE (42 competitors,
  1300 electrons, ESRAY spreads) excites TE33,10 and TE34,10 at 80 kV; TE35,10 loses to TE34,10.
- **174 GHz measured (Sec. 4.4, Maquette, 10 ms):** TE33,10 up to 550 kW at 171.04 GHz; TE34,10 330 kW at
  82 kV (summary: 300 kW at 173.91 GHz), lost above 83 kV; TE35,10 never excited. TE34,10 chosen for CTS
  because TE33,10 reflects 11 percent at both windows.
- **Frequency jumps (Sec. 5.3.1):** all nine W7-X TH1507 tubes jump by 1–10 MHz during and after the
  start-up down-shift; SN1 (C1) settles near 139.950 GHz and climbs 50 MHz in steps after 3 s. At 174 GHz
  the Maquette drifts 22 MHz in 10 ms in 3 MHz jumps, some spaced at the 135 kHz period of the cathode
  supply's ripple.
- **TH1507U triode conversion (Ch. 6):** ESRAY study of two insulator positions to split a modulation anode
  from the body (not read in detail).

## MUGS checks (2027-01-01)

- **Frequency slopes on `th1507`** (MUGS-3 through the chain, chain 0.9.7; preset with B 5.60 T, 85.7 kV so
  that 80 keV remain after the preset's 5.7 kV depression, 40 A, α 1.3, 10.1 mm, no spread; ±5 mT, ±1 kV,
  ±0.05 in α):

  | Slope | Krier (EURIDICE) | MUGS | MUGS/Krier |
  |---|---|---|---|
  | df/dB | 1.05 MHz/mT | 1.28 MHz/mT | 1.22 |
  | df/dW | −9.9 MHz/keV | −11.2 MHz/keV | 1.13 |
  | df/dα | 166 MHz | 169 MHz | 1.02 |

  Base point: MUGS 140.243 GHz, 1.00 MW, η_el 31.2 percent; Krier's Fig. 3.3 axis passes 140.24 GHz near
  1 MW. Power per frequency change from α matches (MUGS 41 kW per 10 MHz against 40); from B MUGS gives
  about 300 kW per 60 MHz against 400. The field and energy slopes are steeper in MUGS: EURIDICE scales
  a measured field profile and includes wall losses, MUGS's preset profile and assumptions differ
  (not investigated). Script: research scratch, not committed.
- **Table 4.1:** all four cutoffs reproduce within 1 MHz at R = 20.480 mm, and `window.slab` (εr 5.67,
  tan δ 2e-5, 1.799 mm, normal incidence) gives exactly 0.002, 11.152, 1.176 and 1.996 percent. The dB row
  (−94.0, −19.1, −38.6, −34.0) is 20·log₁₀ of those power fractions; as power ratios they are −46.4, −9.5,
  −19.3 and −17.0 dB. The thesis's dB values are doubled.
- Relative caustic radii (m/χ)/(28/χ₂₈,₈): 0.966, 0.979, 0.991 (printed 0.96, 0.98, 0.99).
- Measured 174 GHz frequencies sit 0.20 GHz (TE33,10) and 0.19 GHz (TE34,10) above the cutoffs.

## For MUGS

- The tuning slopes are a cheap regression check for MUGS-3 on the benchmark tube, and the 22 and
  13 percent gaps in df/dB and df/dW are worth understanding (field profile, depression, wall losses).
- The 174 GHz operation (TE33,10 and TE34,10 measured, TE35,10 not) is a mode-selection case for the
  same cavity at another field; it would need the new magnet's profile.
