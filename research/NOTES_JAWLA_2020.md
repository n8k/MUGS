# Jawla et al. 2020 — MIT 527 GHz second-harmonic DNP gyrotron

**Citation key:** `jawla2020dnp527`

S. K. Jawla, R. G. Griffin, I. A. Mastovsky, M. A. Shapiro, R. J. Temkin,
"Second Harmonic 527-GHz Gyrotron for DNP-NMR: Design and Experimental
Results," *IEEE Trans. Electron Devices* 67(1), 328–334 (2020),
doi 10.1109/TED.2019.2953658. Read 2026-12-26 from the NIH author manuscript
(PMC). IEEE copyright: paraphrased, values as data.

## Tube

TE11,2,q (co-rotating), second harmonic, 10 T cryogen-free magnet (as the
Alberti/Rozier 263.5 GHz gyrotron); diode MIG (MICHELLE), compression 25.4,
beam radius 0.97 mm, α about 1.8 and under 3 percent spread at 15–17 kV;
4 kW supply (20 kV, 200 mA).

Cavity: straight 25 mm (about 45 λ) at R 1.593 mm (measured), output tapers
0.3°, 0.6°, 1.9° to 2.35 mm, total about 78 mm. Section lengths not stated;
read from Fig. 3: input taper about 3 mm (from about 1.48 mm), tapers about
10, 20 and 15 mm. Q_D 97500/q², ohmic Q 7500 (half copper).
Vlasov launcher (2.35 mm, about 86 percent), two mirrors, 12 mm corrugated
periscope, fused-quartz window 3.352 mm × 42 mm; about 84 percent HE11.

## Measured

- 9.3 W CW at 16.7 kV, 110 mA, 9.708 T, 527.2 GHz (about 0.5 percent).
- Tuning about 0.35 GHz by voltage, 0.25 GHz by field, about 0.4 GHz
  combined; more than 4 W over 0.35 GHz. 96 h: power within 2 percent,
  frequency within 2 MHz.
- Start current (Fig. 7, 16.7 kV, gun coil about −37 mT): minimum about
  21 mA. Linear theory (α 1.8, 3 percent spread, R 1.593 mm), read from the
  figure: q = 1 about 19.5 mA at 9.708 T, q = 2 about 18 mA at 9.714 T,
  q = 3 about 29 mA at 9.716 T, q = 4 about 46 mA at 9.721 T.
- MAGY matched with α 1.85 and **5 percent** spread (gun code 2.5 percent).

## MUGS checks (2026-12-26)

- MUGS-1 (profile read from Fig. 3): q = 1 527.192 GHz (cutoff 527.162),
  Q_D 90770 (7 percent below 97500, probably the unread taper lengths);
  ohmic Q 7542 at half copper (7500).
- MUGS-2 (no spread, half copper): q = 1 28.1 mA at 9.7077 T (field right,
  current 44 percent above the paper's with spread). q = 2–4 lowest lobes at
  lower field (9.692, 9.681, 9.672 T). Conjugated profile: 9.737, 9.754,
  9.772 T — the right order but two to four times the spacing of MIT's
  9.714–9.721 T (TODO, axial-mode lobes).

- Self-consistent linear start currents (2026-12-26): q = 3, 4 at 9.753 and
  9.77 T (30.1, 37.2 mA); first order q = 2–4 at 9.737, 9.7545, 9.772 T. The
  order is right. The spacing (about 20 mT per q) is wider than Fig. 7's linear
  theory (2–6 mT, confirmed on a clean copy of the figure 2026-12-26) but
  matches the paper's own MAGY run and the measured tuning (below).
- **Axial-mode spacing, MAGY and experiment** (read by eye, 2026-12-26).
  Fig. 10 (MAGY, self-consistent, 16.7 kV, 110 mA, alpha 1.85, 5 percent
  spread): power peaks labelled q = 1, 2, 3 at about 9.694, 9.728 and
  9.742 T, so 34 and 14 mT apart; frequency 527.25 to 527.62 GHz over
  9.694–9.75 T. Fig. 9 (measured, 90 mA): frequency 527.22 to 527.49 GHz over
  9.70–9.75 T, with plateaus near 9.71–9.715 and 9.72–9.725 T. Both put the
  axial modes tens of mT apart, as MUGS's self-consistent start currents do.
  Fig. 7's linear theory is described as a fixed axial field structure per
  mode with the cold-cavity profile; MUGS-2 with the field amplitude |f| alone
  (phase dropped) gives similar few-mT spacing (q = 2–4 at 9.710, 9.713,
  9.7165 T) but also spurious 7 mA lobes, so that reading is a guess, not a
  finding.