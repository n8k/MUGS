# Notes on Ruess et al. 2018

**Citation key:** `ruess2018kitcoaxial`

S. Ruess, K. A. Avramidis, M. Fuchs, G. Gantenbein, Z. Ioannidis, S. Illy, J. Jin,
P. C. Kalaria, T. Kobarg, I. Gr. Pagonakis, T. Ruess, T. Rzesnicki, M. Schmid,
M. Thumm, J. Weggen, A. Zein, J. Jelonnek, "KIT coaxial gyrotron development: from
ITER toward DEMO", *International Journal of Microwave and Wireless Technologies*
10 (2018) 547–555, doi:10.1017/S1759078718000144 (EuMW 2017 special issue; extends
the EuMW 2017 conference paper). Open access, **CC BY 4.0**: it may be quoted and
its figures redrawn with attribution. Read in full (9 pages, 2026-12-27).

## What it covers

1. **The short-pulse results** of the 170 GHz 2 MW coaxial-cavity pre-prototype
   (TE34,19), MUGS's `fzk-coax-170`. These are summarised from Rzesnicki et al. 2010
   (`rzesnicki2010record`, its ref. [9]); Fig. 2 is that paper's power sweep.
2. **The upgrade to pulses of up to 1 s**: water cooling of the launcher, cavity, beam
   tunnel and mirrors, and the brazed and welded joints. The extended uptaper gives
   99.94 percent TE34,19 transmission.
3. **Two guns:** an inverse MIG (triode, for 170 and 204 GHz) and a conventional MIG
   with an anti-emission coating on the emitter edges.

## Numbers for MUGS

**Short-pulse operation (p. 548).**
- **Nominal point (Table 1):** 90 kV, 75 A, α about 1.3, cavity field 6.87 T. There it
  gave 2 MW for pulses of up to 10 ms, with an electronic (interaction) efficiency of
  about 30 percent. Overall efficiency with a depressed collector: 50 percent (design).
- **Record:** 2.2 MW at 170 GHz, at about 93 kV and 80 A, with the superconducting
  magnet set to 6.90 T. The paper gives no cavity field for this point.
- **Fig. 2:** calorimetric RF output power and efficiency against the accelerating
  voltage, at a cavity field of 6.87 T and about 75 A, without the depressed collector.
  Digitised as `data/reference/ruess2018_fig2.csv` (CC BY 4.0).
  - The power rises from 0.4 MW at 80 kV to 2.0 MW at 92 kV.
  - At 93 kV the operating mode is lost: 0.8 MW.
  - The plotted efficiency is the output efficiency, P_out / (V I): 2.0 MW / (92 kV ×
    75 A) is 29.0 percent, against 29.5 read off the graph. From 84 kV up it matches
    75 A within a point. At 77.5–82.5 kV it implies 61–65 A, so the current was lower
    there; the caption says "about 75 A". The MUGS comparison below starts at 86 kV.
  - Below 75 kV the power is 0.05–0.2 MW, presumably other modes (not said).
- **The authors' claim:** "excellent agreement" with KIT's multimode simulations, which
  are not shown.

**Beam and cavity (Tables 1–2).** These are the requested beam parameters, given with
the inverse MIG. They are the same as the nominal design:
- guiding-centre radius 10.0 mm;
- beam thickness 0.3 mm;
- α 1.3;
- velocity spread δβ⊥ 2.4 percent.

The preset uses Rześnicki 2007's 2.1 percent (`beta_perp_spread_rms`), which was
designed for the gun actually used in the short-pulse tests. The paper does not say
which gun produced the record.

**Cavity thermal (p. 549).**
- About 50 kW of wall loss at 2 MW.
- A peak loading of about 2 kW/cm² in a narrow region at the centre.
- A wall temperature limit of about 350 °C, which COMSOL turns into a maximum pulse
  of about 1 s.

These belong to the thermal drift loop (MODEL.md C5, post-v1). The catalogue already
has about 2 kW/cm² from Rześnicki 2007.

**Inverse MIG (pp. 550–551).**
- Emitter radius 62 mm, 5 mm thick, 25° to the axis; emitter ring pushed 70 µm into the
  cathode to tame the edge field.
- Nominal temperature 1000 °C; minimum measured 993 °C, at the heater connections.
- Child–Langmuir current density 3.4–4.16 A/cm² for a 7 °C spread.
- The simulated rms α spread rises from 6.5 to 6.7 percent with the measured
  inhomogeneity, and to about 10 percent at ±27 °C. The mean α stays constant.
- Inputs for the gun ladder's G2 (emitter thermal), MODEL.md §1.5. The 6.5 percent is an
  α spread; for the MUGS-3 input (δv⊥/v⊥) divide by (1 + α²), giving about 2.4 percent
  at α 1.3, consistent with Table 2.

## MUGS against Fig. 2 and the record (2026-12-27, chain 0.9.1)

**Set-up:** the `fzk-coax-170` preset at 6.87 T, with only the voltage and current
changed:
- α 1.3 at every voltage (the paper does not say how α follows the voltage in this
  gun);
- the preset's 3.3 kV depression, which MUGS's formula keeps within 10 V at 93 kV and
  80 A;
- 2.1 percent spread, ideal copper, slow electrons.

Power out of the window:

| Voltage, current | Fig. 2 / record | MUGS | MUGS / measured |
|---|---|---|---|
| 86 kV, 75 A | 1.25 MW | no steady state | – |
| 88 kV, 75 A | 1.60 MW | 0.98 MW | −39 % |
| 90 kV, 75 A | about 1.85 MW (interpolated) | 1.51 MW | −18 % |
| 92 kV, 75 A | 2.00 MW | 2.07 MW | +3 % |
| 93 kV, 75 A | 0.80 MW (mode lost) | 2.26 MW | – |
| 93 kV, 80 A, 6.87 T | 2.2 MW (record) | 2.37 MW | +8 % |
| 93 kV, 80 A, 6.90 T | 2.2 MW (record, magnet setting) | no steady state | – |

**What this says.**
- **The peak is right, the onset is late.** At the top of the sweep MUGS is within 3
  percent. Its oscillation starts about 2 kV too late and grows faster with voltage.
  - At 86 kV MUGS has no state, while the tube gave 1.25 MW.
  - MUGS's best-efficiency field rises with the voltage: 6.755 T at 86 kV, 6.823 T at
    93 kV. 6.87 T is above it at every voltage, on the side where the branch ends, and
    further from it the lower the voltage.
- **This is the same pattern as W7-X and MIT:** MUGS's branch ends at a higher field
  (or, here, a higher voltage) than the measured one.
- **Not the fixed α.** MUGS keeps α at 1.3 at every voltage. In a diode gun α falls with
  the voltage, which would move MUGS's onset further up, not down. With a triode gun at
  fixed V_mod the same holds. The remaining suspects are the field calibration (6.87 T in
  the cavity) and the depression.
- **The record:** MUGS gives +8 percent at 6.87 T. That is inside the "highest measured
  power" class's 10 percent, and amber in the re-run class (5 percent).
  - At the magnet's 6.90 T MUGS has no steady state.
  - Since the paper gives the magnet setting, not the cavity field, for this point,
    6.87 T is an assumption (the field of the 75 A sweep).
- **The mode loss at 93 kV** in Fig. 2 is mode competition, which a single-mode MUGS-3
  run cannot show. That calls for an M8 P3 run: TE34,19 with TE33,19 and TE35,19 through
  a voltage ramp. Rześnicki 2007 already saw TE33,19 take over above about 74 kV at
  6.716 T.

**Added to validation** (`validation._rerun_cases`): the record at 93 kV, 80 A,
6.87 T, re-run class, with the field caveat in the row's note. The "highest measured"
row for this tube now names the record's beam.

## Open

- ~~**The cavity field of the 2.2 MW point.**~~ Settled 2026-12-30: 6.87 T
  (`nusinovich2014gyrotron50`, p. 361, citing rzesnicki2010record), the field assumed above.
  The same review reproduces the record's 80 A sweep (research/NOTES_NUSINOVICH_2014.md).
- **How α follows the voltage** in the short-pulse gun: diode or triode?
- **A multimode voltage sweep at 6.87 T** (M8 P3 tools) against Fig. 2's mode loss at 93 kV.
