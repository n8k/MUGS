# Choi et al. 2007 — MIT 110 GHz, 1.5 MW, with a single-stage depressed collector

**Citation key:** `choi2007sdc`

E. M. Choi, A. J. Cerfon, I. Mastovsky, M. A. Shapiro, J. R. Sirigiri,
R. J. Temkin, "Efficiency Enhancement of a 1.5-MW, 110-GHz Gyrotron with a
Single-Stage Depressed Collector," *Fusion Sci. Technol.* 52(2), 334–339
(2007). Read in full 2026-12-26 (6 pages). Licence not stated in the copy;
treated as all rights reserved: paraphrased, values as data, figures not
reproduced.

## What it is

The MIT tube of `mit-110-te22-6-v2005` (same MIG, V-2005 cavity and magnet as
the axial experiment of choi2006v2005), rebuilt with a four-mirror internal
mode converter (dimpled-wall launcher, two focusing and two phase-correcting
mirrors) and a single-stage depressed collector (12.7 cm cylinder, ceramic
break). 3 µs pulses; nominal 96 kV, 40 A, α 1.4, 4.3 T, TE22,6.

## Results

- **Converter against axial output** (same operating point, 96.6 kV, 42 A,
  main field about 4.37 T): 1.5 MW (37 percent) against 1.67 MW (42 percent),
  about 10 percent less. A launcher-code estimate gives 6–9 percent converter
  loss; the rest may be small differences in alpha and excitation zone (the
  optimum sat at slightly different cavity and gun fields).
- Output beam waist 1.5 cm at the window, close to design.
- **Mode map (Fig. 4):** a wide TE22,6 region; beam reflection when the beam
  is over-compressed, interception when over-expanded; a small region of the
  counter-rotating TE19,7, attributed to power reflected at the launcher
  (rotation checked by reversing the field).
- **Depressed collector (Figs. 5–7):** output stays at 1.5 MW up to 25 kV
  depression; body current appears above that and the power falls. At 25 kV
  with no body current: **50 percent overall, 44 percent collector
  efficiency**. Overall efficiency still rose to 55 percent at 40 kV, with a
  body current too large for long pulses; stable to 46 kV.
- Threshold depression against current at 96.6 kV (Fig. 7): 0.82 MW
  (49.3 percent), 1.1 MW (51 percent), 1.5 MW (50 percent) at 30, 35 and
  42 A; lower current, lower power, higher minimum spent-beam energy.
- Alpha from the capacitive probe: about 1.3 at each current, ±15 percent.
- **MAGY:** to give 1.5 MW at 42 A it needed **alpha 1.3 and 7 percent
  velocity spread** (with space-charge depression included); spent-beam
  minimum energy 35.6 keV (81 beamlets, Fig. 8).
- Definitions (Eqs. 1–2): η_t = P_out/(V_b I_b − V_dep I_coll) =
  ε_out η_el / (1 − η_coll(1 − η_el)); η_coll = V_dep I_coll/(V_b I_b − P_RF).

## MUGS check (2026-12-26)

Chain on the `mit-110-te22-6-v2005` preset at 96.6 kV, 42 A, α 1.3, 25 kV
collector depression (branch maximum over the field, so not at a fixed
field; alpha convention of the preset is "unknown"):

| | Measured / MAGY | MUGS, no spread | MUGS, 7 % spread |
|---|---|---|---|
| Output power | 1.5 MW | 1.58 MW | 1.47 MW |
| Total efficiency at 25 kV | 50 % | 52.7 % | 48.8 % |
| Highest depression with no reflection | 25 kV (body current, measured); 35.6 kV (MAGY minimum energy) | 47.2 kV | 43.5 kV |

Power and efficiency with MAGY's spread are within about 2 percent. The safe
depression is 8 kV above MAGY and 18 kV above the measured onset:
`collector.py` tests reflection on an electron's whole kinetic energy, while
the real criterion is the energy along the field in the decelerating gap, so
its value is an upper bound (its docstring says so). This paper is the first
measured case to test a better criterion against (TODO).

## What MUGS takes from it

- MAGY's inputs for the MIT tube in the converter configuration: alpha 1.3,
  7 percent spread (one of the two suspects in the MIT field-offset item).
- A K0 collector test case (above).
- Converter loss on this tube: about 10 percent measured, 6–9 percent
  estimated.
