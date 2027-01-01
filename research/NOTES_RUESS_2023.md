# Notes on Ruess 2023: a 2 MW (136)/170/204 GHz multi-frequency coaxial pre-prototype for DEMO (KIT thesis)

**Citation key:** `ruess2023multifrequency`

T. Ruess, *A First 2 MW-Class (136)/170/204 GHz Multi-Frequency Gyrotron Pre-Prototype for DEMO:
Design, Construction and Key Components Verification*, Dr.-Ing. dissertation, KIT, oral exam
30 May 2023 (referees J. Jelonnek, K. A. Avramidis); KIT Scientific Publishing, ISBN 978-3-7315-1309-4,
doi:10.5445/KSP/1000160391. 258 pp.
- Not the same author as `ruess2018kitcoaxial` (S. Ruess).
- **Licence:** CC BY-SA 4.0 except parts marked otherwise, the cover, pictures and graphs. Paraphrased
  here; no figures reproduced.
- **Read 2027-01-01 by its key chapters** from the text layer: 3.2 (existing cavity at 204 GHz),
  3.3.2 (new cavity, Tables 3.6–3.7), 5.2 (first operation), 6.1 (alternative mode series, Tables 6.5–6.9);
  3.3.1, 3.3.3, 3.4, 3.5, 4 and the appendices only skimmed. Figures not read.
- Tube: the KIT 170 GHz coaxial short-pulse pre-prototype (catalogue `fzk-coax-170`), to be extended to
  170/204 GHz (136 GHz as an option) with a new cavity, launcher and a future 10.5 T magnet.

## What it reports

- **Existing cavity at 204 GHz (Sec. 3.2):** EURIDICE adiabatic start-up with 0.2 percent energy and
  20 percent rms α spread (worst case): TE40,23 at 79 keV, 70 A, 8.15 T, α lowered to 1.2, gives 1.66 MW at
  31.2 percent, limited by 2 kW/cm² wall loading (insert 0.06 kW/cm²). The existing launcher gives
  91.6 percent Gaussian content at 204 GHz against 96.3 percent at 170 GHz. The new magnet moves the
  emitter–cavity distance from 367 to 400 mm, so the MIGs need adapting.
- **Existing cavity geometry (Table 3.6, the starting point):** downtaper 22 mm at 3°, smoothing 2 mm;
  midsection 16 mm at 29.55 mm; uptaper 30 mm at 2.5°, smoothing 2 mm; insert 68 mm long, 7.9 mm,
  −1°, 76 corrugations 0.44 mm deep (λ₀/4 at 170 GHz).
- **New dual-frequency cavity (Sec. 3.3.2, Table 3.7):** seven-step method adapted from a hollow-cavity
  procedure. Shorter midsection (Q near 1000 is the lower limit at 170 GHz; 13.6 mm chosen), both angles
  2.5°, smoothing 2.2 mm, downtaper 23.2 mm, uptaper 31.2 mm, non-linear uptaper 52 mm to the 32 mm
  launcher radius (mode conversion 0.05 percent at 204 GHz, under 0.1 at 170), insert 7.8 mm with the same
  corrugation (a 0.36 mm depth helps little at 204 GHz). **Q 1094 at 170 GHz and 1647 at 204 GHz.**
  Beam radii 10.00 mm (TE34,19) and 9.77 mm (TE40,23). Single-mode at 204 GHz: 2.15 MW, 35.8 percent
  (87.2 keV, 68 A, 8.23 T, α 1.23). Multimode without spreads (63 and 74 modes): 2.61 MW, 38.4 percent at
  170 GHz (91.7 keV, 77 A, 6.88 T) and 2.22 MW, 37.0 percent at 204 GHz (89.5 keV, 70 A, 8.27 T), each at the
  2 kW/cm² limit.
- **First operation (Sec. 5.2):** the in-house inverse MIG (iMIG) fitted to the 170 GHz pre-prototype,
  emitter temperature uniform to ±3 °C; first pulses with grounded modulation anode, insert and body at
  −55 kV and 4 T gave 3 A, then the heater shorted (2 Ω to 0.2 Ω). **No RF results.**
- **Alternative mode series (Sec. 6.1):** simulations with 6 percent α spread, 0.05 percent energy spread
  and a guiding-centre spread of two Larmor radii (Table 6.5). Series 1 (TE24,17 / TE30,21 / TE36,25):
  2.21 / 2.53 / 1.85 MW; series 2 (TE33,13 / TE41,16 / TE49,19), insert 9.7 mm: 2.27 / 2.20 / 1.73 MW at the
  2 kW/cm² limit; series 4 (TE28,13 / TE35,16 / TE42,19), insert 8 mm and beam 10.3 mm so the present MIGs
  fit: 2.30 / 2.30 / 1.81 MW at up to 2.5 kW/cm² (Tables 6.6–6.8); series 5 needs 2.75–2.86 kW/cm².
- **Window (Sec. 4.2):** CVD diamond εr 5.67, tan δ about 2e-5; a 1.601 mm disc measured in free space
  over 140–200 GHz (values only in a figure).

## MUGS checks (2027-01-01)

`cavity.tapered_cavity` + `coax.insert_profile` + `coax.solve_mode`, insert referenced at z = 30 mm as in
`fzk-coax-170`, grooves 0.35 mm wide (not given here; from the catalogue entry), insert −1°:

| Cavity | Mode | Rounding in MUGS | MUGS f (GHz) | MUGS Q | Thesis / reference Q |
|---|---|---|---|---|---|
| existing (Table 3.6) | TE34,19 | 2 mm | 169.986 | 1863 | 1662 (Rześnicki App. A.1) |
| existing | TE34,19 | 4 mm | 169.989 | 1641 | 1662 |
| new (Table 3.7) | TE34,19 | 2.2 mm | 170.012 | 1396 | 1094 |
| new | TE40,23 | 2.2 mm | 204.144 | 2012 | 1647 |
| new | TE34,19 | 4.4 mm | 170.016 | 1202 | 1094 |
| new | TE40,23 | 4.4 mm | 204.149 | 1667 | 1647 |

- Taking KIT's "smoothing length" as the full MUGS rounding gives Q 13–28 percent high; taking it as half
  of the corner-centred rounding (MUGS rounding = 2 D) matches the known existing-cavity Q within
  1.3 percent and the new cavity within 1 percent at 204 GHz and 10 percent at 170 GHz. The catalogue's
  4 mm for `fzk-coax-170` (from the drawing's "parabolic smoothing 4 mm") is consistent with this.
  Elsewhere (Avramides 2004, Kartikeyan 2004, and FZK's own Iatrou 1997) MUGS's rounding equals the
  published value, and Dammertz 2006 draws this same cavity with "parabolic smoothing 4 mm". So the
  thesis's 2 mm for the existing cavity most likely counts one side of the corner only. Piosczyk et al.
  2004 (`piosczyk2004coax170`, Fig. 1) labels the same cavity "parabolic smoothing 4 mm" too.
- The remaining 10 percent at 170 GHz may come from the insert reference position or groove width,
  which the thesis does not give.

## For MUGS

- A new-cavity check case for the coaxial solver at two frequencies, and evidence on KIT's smoothing
  convention. No measured RF data yet.
- The mode-series tables are design targets for a future multi-frequency comparison; not catalogued.
