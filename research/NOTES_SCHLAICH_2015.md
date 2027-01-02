# Notes on Schlaich 2015 (time-dependent spectrum analysis, KIT thesis)

**Citation key:** `schlaich2015timedependent`

A. Schlaich, *Time-dependent spectrum analysis of high power gyrotrons*,
PhD thesis, KIT. Karlsruher Forschungsberichte aus dem Institut für
Hochleistungsimpuls- und Mikrowellentechnik, KIT Scientific Publishing 2015,
doi 10.5445/KSP/1000046919, ISBN 978-3-7315-0375-0. 316 pages.

**Licence:** CC BY-SA 3.0 DE; the cover is CC BY-ND 3.0 DE. Adaptations,
including the digitised CSV, keep CC BY-SA with attribution.

This is the full version of the ICOPS 2014 work requested from KIT on
2026-12-25 (`kit_thermal_neutralization`, Outreach). The thesis answers that
request: it gives the neutralised fraction.

**How it was read (2026-12-26):**

- **Read:**
  - contents and imprint;
  - Ch. 3, measurement and simulation: Sections 3.1–3.3, the benchmark;
  - Ch. 5.1–5.3: long-pulse frequency, mode competition;
  - Ch. 7, electrostatic and thermal effects in long pulses, all of it.
- **Figures read as page images:** Figs. 3.1, 3.3 and 7.6.
- **Not read:** Ch. 1–2 (introduction, gyrotron basics), Ch. 4 (the
  spectrum-analysis hardware), Ch. 5.4 (window arc), Ch. 6 (parasitic
  oscillations, about 55 pages), Ch. 8 and the appendices.

Book page n is PDF page n + 26.

## Mode naming

The thesis calls the W7-X operating mode TE−28,8 and its neighbour TE−27,8
"the co-rotating lower azimuthal neighbor". So KIT's minus sign marks a
co-rotating mode with respect to its field direction, the opposite of MUGS,
where TE-m,p means counter-rotating. In MUGS terms the operating mode is
TE28,8 co, and the neighbour seen in experiment is TE27,8 co.

## 1. A measured W7-X voltage sweep (SN6, short pulse)

Figs. 3.1 and 3.3 show a cathode-voltage sweep from 70 to 88 kV during the
factory acceptance test of series tube SN6. The data are:

- Beam current, and α and the beam voltage in the cavity from ESRAY.
- Measured frequency and calorimeter power.
- A corridor for the power leaving the cavity. The calorimeter reading is
  scaled by 1.080 ± 0.021 (internal losses and calorimeter reflection) plus
  or minus 40 kV of pulse-to-pulse spread; Eqs. 3.4–3.9.

The cavity field is 5.604 T. It follows from Fig. 3.3's cyclotron-frequency
axis, which gives the same field at every tick to 0.02 percent. The thesis
says the same simulated field was used for all points, without tuning.

The figures were digitised from the PDF's vector drawing
(`tools/digitise_schlaich2015.py` → `data/reference/schlaich2015_sn6_sweep.csv`).
Fig. 3.1's beam-voltage axis is mislabelled in the thesis (its tick labels
repeat), so the beam voltages come from Fig. 3.3. Fig. 3.3's points start at
Fig. 3.1's second point: only that pairing matches the frequency steps.

| V_cath kV | V_b kV | I A | α | f GHz | P kW | corridor kW |
|---|---|---|---|---|---|---|
| 71.7 | 67.1 | 38.9 | 1.05 | 140.328 | 156 | 125–212 |
| 77.7 | 72.7 | 40.0 | 1.20 | 140.297 | 401 | 385–482 |
| 82.3 | 77.0 | 40.9 | 1.34 | 140.297 | 709 | 711–820 |
| 87.7 | 81.8 | 41.9 | 1.56 | 140.242 | 877 | 888–1005 |

The full table, 15 points, is in the CSV.

- The depression V_cath − V_b is 4.6–5.9 kV at 39–42 A. MUGS's W7-X preset
  has 5.7 kV at 40 A.
- The thesis writes 41.7 A for the 77 kV point (Section 3.3.4); Fig. 3.1
  shows 40.9 A. The CSV keeps the figure's value.
- At V_cath ≈ 88 kV (V_b 81.8–82.3 kV) the power drops and the tube switches
  to a mode at about 137.5 GHz, "quite probably the TE27,8 mode".
- Weak parasitic oscillations near 130 GHz appear above V_b ≈ 77 kV.

**KIT's codes on this sweep** (Section 3.3, five variants of SELFT and
EVRIDIKI, with start-up ramps and a multi-mode list, Table 3.2):

- Frequency within 20 MHz throughout.
- Power inside the corridor up to V_b = 78.8 kV, too high above, where α
  passes 1.5.
- None of them reproduces the switch to TE27,8. SELFT gives 763 kW at
  140.276 GHz at 77 kV; EVRIDIKI gives 753 kW at 140.304 GHz.

**MUGS-3 on the same points** (2026-12-26). Inputs: the CSV's V_b, I and α,
no further depression, 5.604 T, the W7-X cavity, single mode, no start-up
ramp.

| V_b kV | MUGS-3 P kW | corridor kW | Δf MHz |
|---|---|---|---|
| 67.1 | 133 | 125–212 | −2 |
| 69.0 | 233 | 187–276 | +3 |
| 70.8 | 338 | 292–385 | +7 |
| 72.7 | 456 | 385–482 | 0 |
| 74.9 | 611 | 495–596 | −8 |
| 75.3 | 646 | 577–682 | −10 |
| 76.4 | 734 | 671–779 | −9 |
| 77.0 | 786 | 711–820 | −10 |
| 77.6 | 841 | 740–851 | −3 |
| 78.8 | 948 | 812–925 | +2 |
| 80.0 | 1058 | 829–943 | +5 |
| 80.6 | 1133 | 863–979 | +18 |
| 81.8 | 1252 | 888–1005 | +29 |

- **Frequency:** within 10 MHz up to 80 kV.
- **Power:** inside the corridor up to 77.6 kV, except 74.9 kV, which is
  15 kW above it. From 78.8 kV on MUGS is too high, by up to 25 percent at
  81.8 kV. This is the same pattern as KIT's codes, and MUGS has the same
  missing physics there: no mode competition, and α above 1.5.
- **Velocity spread:** with δv⊥/v⊥ = 2.9 percent (KIT's δα = 8 percent at
  α = 1.34, using δα/α = (1 + α²) δv⊥/v⊥) power falls by 1–3 percent and
  frequency is unchanged.

This is the first measured W7-X power–voltage curve MUGS has. Before it,
MUGS had only single long-pulse points. Test:
`tests/test_schlaich2015.py`.

## 2. Neutralisation and thermal expansion in long pulses (Ch. 7)

**Data:** frequency against time from 1 ms to 2 s, for 500 kW pulses of
SN2i:

- V_cath 53.8 kV, V_body 24.7 kV (78.5 kV accelerating), I_b 27.3 A.
- The initial depression is 3.9 kV (ESRAY), so V_b,0 = 74.6 kV.

**Method:** fit two processes to the frequency over a map of power and
frequency against [Δr_c, ΔV_b] computed with EVRIDIKI (Fig. 7.5):

- thermal expansion of the cavity radius, exponential;
- neutralisation of the depression, linear in time (from the gas
  dynamics of Section 7.2).

The cavity radius on the map starts at 20.48 mm, as in MUGS's preset.

**Results** (Section 7.3.3):

- **Steady-state neutralisation:** about 57 percent (ΔV_b = 2.2 of 3.9 kV;
  the minimum is flat, ±0.25 kV). This agrees with the confinement estimate
  of 50–60 percent (Section 7.2.4). Complete neutralisation is never
  reached.
- **Time constants:** neutralisation 28–32 ms, thermal expansion 137–145 ms,
  over several pulses. There is a kink in df/dt at 30 ms. A second fit
  minimum has 590 ms and 70 ms.
- **Fit quality:** within ±5 MHz over 2 s, which is the limit of the data.
- **Thermal expansion:** at 2.2 kV, about 20 µm of radius (Fig. 7.6, by
  eye). If all the down-chirp were thermal, it would be 25 µm.
- **Power:** the simulated steady state is 565 kW. With 90 percent reaching
  the load, that matches the measured 500 kW.
- **Gas model:** the neutralisation time is 400 ms with no outgassing at a
  displayed 1e-9 mbar, and 370 ms with an outgassing factor of 10 at
  1.8e-9 mbar. A fast early phase (outgassing) followed by a linear one
  unifies the two fit minima (Section 7.3.4).
- **Scope:** the thesis says the conclusions also hold at 1 MW.

**Long-pulse behaviour** (Ch. 5.1):

- The frequency falls by about 150 MHz in the first 2 s (Fig. 5.2), in
  jumps of 1–10 MHz rather than continuously.
- After that it drifts by about 1–1.5 MHz/min as the coolant warms.
- 30-minute pulses show jumping between nearby operating states.

**For MUGS:**

- The `neutralisation` input (chain 0.8.1) now has a published value for
  TH1507: about 0.57 at 500 kW.
- The TODO's trial with 60 percent was close.
- The thermal radius change (about 20 µm, τ ≈ 140 ms) is a number to test
  against when long-pulse thermal expansion is modelled
  (`cordova2013w7xcavity`).
- The neutralisation time (30 ms by the fit) is consistent with
  ponomarenko2024edl's "about 20 ms" for TH1507U.

## 3. Mode competition (Ch. 5.3)

- **SN5, at the edge of stability:** TE28,8 is lost within 1 µs and
  replaced by TE27,8 at 137.51 GHz (Fig. 5.7). In another pulse TE28,8 and
  TE27,8 run together for 1 ms with 4–12 MHz low-frequency modulation and
  period doubling and tripling (Fig. 5.8).
- **SN6 sweep (above):** the switch also goes to about 137.5 GHz.
- **For MUGS:** TE27,8 co is the competitor seen in experiment. Since chain
  0.9.0 MUGS gives it 29.1 A at 5.56 T, one of five competitors below the
  40 A beam (fixed field: 84.7 A). Whether MUGS's multimode runs
  (`timedep.run_modes`) switch to TE27,8 near V_b ≈ 82 kV at 5.604 T is a
  direct test for P3 (TODO).
- **KIT 2 MW coaxial tube** (`fzk-coax-170`): TE33,19 at just under
  168 GHz runs in intervals alongside TE34,19 (170.04 GHz) at 82.4 kV,
  63.1 A.

## 4. Other points

- **Field calibration:** a main-coil uncertainty of ±0.1 A (of about
  83 A) moves the cavity cyclotron frequency by ±165 MHz. Hall-probe maps
  needed coil shifts of 0.1–3 mm to match, from cool-down strain
  (Section 3.1.1). The field is therefore known only to about ±0.1 percent,
  which bears on the MIT field-offset discussion.
- **Analytical frequency estimates:** these miss by hundreds of MHz, even
  with space charge. Only the self-consistent codes get within 20 MHz
  (Section 3.3.1).
- **Emitter roughness:** at least about 2.5 µm, assumed from the start-up
  simulations. It raises both α and its spread (Fig. 3.2).

## Not done

- Ch. 6 (parasitic oscillations) was read only in part (pp. 118, 133-142; 2027-01-02, research/NOTES_MUGS4.md); it belongs with
  `gantenbein2010parasitic` and the beam-tunnel parasitics in the TH1507
  catalogue notes.
- No numbers were taken from Figs. 5.2 or 7.8, the frequency against time,
  beyond what the text states.
