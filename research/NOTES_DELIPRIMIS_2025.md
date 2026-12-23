# Deliprimis et al. 2025 — a 2 MW, 140 GHz TE28,12 gyrotron for W7-X (design)

**Citation key:** `w7x_2mw_te28_12_fed2025`

Source: E. Deliprimis, Z. C. Ioannidis, K. A. Avramidis, T. Ruess, S. Illy,
J. Jelonnek, M. Thumm, I. G. Tigelis, "Design considerations for a
TE28,12-mode 2-MW, 140-GHz gyrotron for the ECRH system at W7-X",
*Fusion Eng. Des.* 222 (2026) 115465, doi:10.1016/j.fusengdes.2025.115465.
**CC BY 4.0**: may be quoted and its figures reused with attribution.
Catalogue: `w7x-2mw-te28-12`; TH1507U facts added to `th1507u`.

## What it is

The NKUA/KIT design study for the next W7-X step after the TH1507U
(TE28,10, 1.5 MW): a conventional hollow cavity in TE28,12 for 2 MW at the
window (2.6 MW at the cavity), keeping the TH1507U's magnet field profile,
cathode block and the W7-X power supplies. Two options, both checked with
EURIDICE multimode runs and TRAK gun simulations:

| | LVHC (Table 1) | HVLC (Table 2) |
|---|---|---|
| Beam energy | 80.7 keV | 92.6 keV |
| Current | 80.5 A | 70.3 A |
| Accelerating voltage (70 % neutralisation) | 85 kV | 95.8 kV |
| Cavity field | 5.554 T | 5.6552 T |
| alpha / beam radius | 1.2 / 10.1 mm | 1.2 / 10.1 mm |
| Transverse velocity spread | 4.7 % | 4.9 % |
| Energy spread / guiding-centre spread | 0.04 % / 3.6 % | 0.03 % / 3.6 % |
| RF power at the cavity | 2.61 MW | 2.6 MW |
| Frequency | 140.38 GHz | 140.40 GHz |
| Ohmic loss / peak loading (factor 1.8) | 65.5 kW / 2.46 kW/cm2 | 58.7 kW / 2.49 kW/cm2 |
| Electronic efficiency | 41.3 % | about 40.7 % |

Cavity radius 25.16 mm (TH1507U: 22.83 mm), cold frequency 140.35 GHz;
midsection about 2 mm longer (LVHC) or shorter (HVLC) than the TH1507U's.
The full profiles are not given, so the entry cannot be a preset (R20).

## Usable for MUGS

**Space-charge depression check (MUGS-2/3 input).** The paper quotes the
unneutralised depression at alpha 1.2: 13.6 kV (LVHC) and 11.4 kV (HVLC).
`beam.space_charge_depression` with the same voltage, current, alpha, beam and
wall radius gives 14.4 and 11.7 kV (+6 and +3 percent). With 70 percent
neutralisation, MUGS gives 80.7 and 92.3 keV against the paper's 80.7 and
92.6 keV. For the TH1507U (82 kV, 55 A, 22.83 mm) MUGS gives 79.4 keV
against the paper's 80 keV.

**Neutralisation.** The KIT/NKUA designs all assume about 70 percent
space-charge neutralisation in long pulses (ions from residual gas), reached
in about 100 ms. MUGS has no neutralisation input: today one has to lower
`depression_v` by hand. Worth a parameter (TODO).

**Ohmic loss correction factor.** Ohmic loading is quoted with a factor 1.8
on ideal room-temperature OFHC copper (wall about 350 °C), or 1.6 (about
250 °C, said to be closer to reality). MUGS uses ideal copper. For the W7-X
validation that matters: the measured budget left 5.2 percent between
generated and output power, of which MUGS's ideal-copper cavity loss is 1.3
percent; with a factor 1.6–1.8 the cavity takes 2.1–2.3 percent and the
converter's share drops to about 3 percent (NOTES_VALIDATION.md). TODO: a
wall-conductivity factor input (the `conductivity` argument already exists in
`selfconsistent.setup`).

**M8 / MUGS-4 validation material.** EURIDICE start-up simulations, open
access, for a W7-X-class tube with full beam data including spreads:
- diode start-ups with the depression falling in time as neutralisation sets
  in (Figs. 3, 4): LVHC starts in TE29,12 and only reaches TE28,12 after
  neutralisation (about 100 ms in reality); HVLC with a 10.2 mm beam starts
  directly in TE28,12 at 95 kV, then the beam radius is brought to 10.1 mm;
- triode start-ups (Figs. 6, 7) with the modulation-anode voltage ramped,
  electrode potentials in Table 3, where TE28,12 starts cleanly;
- long-pulse multimode power vs beam energy (Figs. 1, 2; 59 and 49 modes),
  with the "2 keV margin from mode loss" design rule.
Missing for a faithful rerun: the two cavity profiles and the magnet
profile. The TH1507U profile with a ±2 mm midsection would be an
approximation. Candidate for M8 P3's "one published start-up scenario".

**Design rules worth recording** (MODEL.md, design / mode selection, post-v1):
- mode choice from ohmic loading (2.2 kW/cm2 manufacturer limit for the
  TH1507U, 2.5 kW/cm2 anticipated) and beam radius set by compression
  (about 25) and the existing emitter radius (about 50 mm) → TE28,p series;
- operating point 2 keV below the beam energy where the mode is lost;
- beam current sized from an assumed electronic efficiency of about 43 percent.

**TH1507U status (2025):** 1.5 MW confirmed in 1 ms pulses; 1.3 MW at 45.9
percent total efficiency for up to three minutes; 1.2 MW for 580 s (record
in its class); delivered April 2024.

## Not usable / open

- Triode gun geometry only as a potential plot (Fig. 5).
- Mode-loss energies and the competing-mode set only as plots.
