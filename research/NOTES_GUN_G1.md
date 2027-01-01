# The gun by adiabatic theory (G1), and how much alpha matters

**Citation keys:** `kimura1997phd` (thesis pp. 37-38, 64-70, 101-104), `iatrou1995iterfeasibility`, `choi2007phd` (Table 3.1), `ma2021caep140`,
`schlaich2015timedependent`

**Code:** `src/mugs/gun.py`, `tools/gun_checks.py`, `tools/gun_sensitivity.py`, `tests/test_gun.py` (2026-12-31, PROJECT.md M9)

## The theory

p⊥ = m E_c cos φ / B_c at the emitter, p⊥²/B conserved up to the cavity, radius from r_c² B_c = B_0 (r_g² − r_L²), and the field of a cone facing a
cone, E_c = V cos φ / (r_c ln(1 + d cos φ / r_c)) (Kimura Eqs. 2.87-2.96). α follows from the energy after the space-charge depression.

## Against published guns

| Gun | α | Beam radius | Field needed | Published | From the gap | α from the published field / from the gap |
|---|---|---|---|---|---|---|
| EU 170 GHz 1995, 79 kV (diode) | 1.5 | +2.3 % | 5.37 kV/mm | 5.1 | 4.78 | 1.27 / 1.08 |
| the same, 85 kV | 1.8 | +2.3 % | 5.86 | 5.4 | 5.14 | 1.32 / 1.16 |
| MIT 110 GHz (diode) | 1.4 | −0.3 % | 7.75 | – | 7.18 | – / 1.14 |
| CAEP 140 GHz (triode) | 1.3 | +0.2 % | 3.39 | 3.54 | – | 1.48 / – |
| MIT 170 GHz (triode) | 1.6 | −0.4 % | 5.71 | – | 3.96 | – / 0.71 |
| FZK 170 GHz CMIG, 80 kV, 75 A (diode, coaxial) [@piosczyk2006cmig] | 1.31 | 0.0 % | 4.74 | 3.6 (4.1 at zero current) | 3.3–4.6 (gap only read off Fig. 4) | 0.76 / – |

- **M9 criterion 2:** beam radius within 3 percent: met on all four. Needed field within 10 percent of the published one: met on the two guns that
  publish it (three points). MIT 170 GHz publishes no field, and its gap formula is 31 percent too low. The FZK CMIG (added
  2027-01-01, NOTES_PIOSCZYK_2006.md) fails it: 32 percent above its published emitter field (16 percent above the zero-current
  value), and G1's α is far too flat against its ESRAY voltage and compression tables.
- **α from the dimensions alone is not usable:** dα/α = (1 + α²) dp⊥/p⊥, so 10 percent in the field is about 30 percent in α. `gun.calibrated` pins the
  scale at one known point. So pinned, G1 passes the W7-X test of MODEL.md 1.5 (α 1.359 at 84 kV and 1.287 at 80.1 kV).
- The EU paper's field unit is read as kV/mm (NOTES_IATROU_1995).

## How p⊥ follows the voltage (M9 criterion 3, outcome open)

Adiabatic theory says p⊥ ∝ V (gap voltage).

| Gun | Exponent |
|---|---|
| EU 170 GHz 1995, DAPHNE, two points | 1.19 |
| W7-X SN6, ESRAY | 1.27 |
| MIT 170 GHz, measured / EGUN | 0.50 / 0.37 |

- **SN6:** pinned at 82.3 kV, G1's α is 8 percent high at 71.7 kV and 6 percent low at 87.7 kV.
- **MIT 170 GHz was designed to break the rule.** Its beam crosses the gap between modulation anode and anode within about one gyration, and the
  design uses this to make α insensitive (Kimura Sec. 3.4.2). His measured α also peaks and falls again with cathode voltage (Fig. 4.11), which no power
  law gives.
- **So G1 cannot replace a trajectory code (G3)** where α at another voltage or field is wanted to better than about 10 percent.

## A benchmark for G3 exists

Kimura Fig. 3.11 (p. 64) draws the whole gun to scale: electrode outlines at −83, −64 and 0 kV, field along the axis, trajectories. With it come
Table 3.5 (α 1.6, spread 2.1 percent, 38 A, 0.189 T at the cathode), α against B_c, V_a and V_c from EGUN (Figs. 3.13-3.15), and α measured with a
capacitive probe (Figs. 4.11-4.13; `data/reference/kimura1997_gun_alpha.csv`). MODEL.md 1.5 asked for a gun with published outlines. This is one.

## What an error in α or spread costs (M9 item 4; MUGS-3, chain 0.9.7)

Best power and its field, against the preset with a cold beam:

| | W7-X (α 1.3) | MIT 110 GHz (1.4) | MIT 170 GHz (1.53) |
|---|---|---|---|
| α 10 percent lower | −23 %, +22 mT | −11 %, +13 mT | −9 %, +20 mT |
| α 10 percent higher | +18 %, −16 mT | +10 %, −8 mT | +9 %, −5 mT |
| 3 percent spread in v⊥ (rms) | −1 %, 0 mT | −1 %, 0 mT | −1 %, +6 mT |
| 6 percent spread | −4 %, −2 mT | −5 %, +3 mT | −5 %, +6 mT |

- **α matters far more than spread,** most of all for W7-X. A measured power within 5 percent says little about the model unless α is known to
  about 3 percent.
- **α moves the best field by at most about 20 mT per 10 percent,** so it does not explain MIT 110 GHz's 40 mT (as found before).
- Not done: the effect on the mode that wins. Only the start current of the operating mode was looked at (it falls by 23 to 25 percent for α 10
  percent higher).
