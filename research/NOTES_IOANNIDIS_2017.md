# Notes on Ioannidis et al. 2017: CW tests of the EU 170 GHz ITER prototype at KIT

**Citation key:** `ioannidis2017cwexperiments`

Z. C. Ioannidis, T. Rzesnicki, F. Albajar, et al. (32 authors; KIT, SPC, Stuttgart, NKUA,
CNR, Thales, F4E), "CW Experiments With the EU 1-MW, 170-GHz Industrial Prototype
Gyrotron for ITER at KIT", *IEEE Trans. Electron Devices* (2017),
doi:10.1109/TED.2017.2730242.
- **Licence:** IEEE (personal use permitted, no republication). These notes paraphrase
  and use values as data.
- **Read in full:** accepted version, 8 pages, 2026-12-31.

## What it is

The 2016 KIT campaign of the TE32,9 CW industrial prototype (`egyc-170-te32-9`).
- **The campaign:** short pulses first, then about seven weeks of conditioning up to
  180 s, the KIT power-supply limit.
- **Overlap:** most of its numbers are already in the preset's notes, from the companion
  `gantenbein2017euiter`: the design table, Table 2's power balance, the operational map,
  the frequency drop and the 811 kW best point.

## Values (beyond what the preset has)

- **The two operating points (Table I):**
  - **HVOP:** 79.5 kV, 35 kV depression, 40 A, 6.78 T, α 1.29.
  - **LVOP:** 71 kV, 30 kV, 45 A, 6.69 T, α 1.22.
  - **Both:** beam radius 9.44 mm, 170.23 GHz, 1 MW at the window, interaction efficiency
    35 percent, 32 percent without depression, over 50 percent with it, peak wall loading
    2.1 kW/cm².
  - **Neutralisation:** they expect about 70 percent neutralisation, so the beam voltages
    need about 2 kV more accelerating voltage.
- **Long pulses:**
  - **LVOP:** 811 kW at 36 percent at (φB −3°, Rb 9.50 mm). Up to 38 percent at 26 kV
    depression, measured at about 72 kV and 44.5 A. Above 26 kV, body current and
    instabilities appear.
  - **HVOP:** about 0.8 MW at about 35 percent, at about 80 kV and 40 A.
- **Frequency:**
  - From about 170.300 to 169.950 GHz in the first second or so (Fig. 8), at
    650–700 kW.
  - About 400 MHz drop per 0.8 MW of generated power (Fig. 9).
- **Calorimetry (Table II):** the cooling circuits account for 99 percent of the beam
  power. Internal losses are about 5 percent of the window power, external 2–3 percent.
  Beam-tunnel loss is negligible.
- **A parasitic signal near 159.3 GHz** at (φB −2°, Rb 9.45 mm).
  - It drops in frequency with the main mode and disappears after about 500 ms, once
    neutralisation and cavity expansion have finished.
  - There is no heat in the beam tunnel. The authors read it as after-cavity interaction
    (ref. 14: Avramidis et al., Phys. Plasmas 22, 053106 (2015)).

## For MUGS

- **Nothing new for the preset's values.** The catalogue entry still has no cavity
  geometry; the design cavity is now known from `jelonnek2013ppps` (NOTES_JELONNEK_2013.md).
- **The cavity source, ref. 3, now has a title:** I. Gr. Pagonakis et al., "Status of the
  development of the EU 170 GHz/1 MW/CW gyrotron", *Fusion Eng. Des.* 96–97, 149–154
  (October 2015). That is the inbox entry `pagonakis2015egyc`.
- **For the after-cavity TODO:**
  - A measured after-cavity signal, here 11 GHz below the operating frequency and
    transient.
  - Avramidis et al. 2015 (Phys. Plasmas 22, 053106) is the KIT study of dynamic
    after-cavity interaction: `avramidis2015aci`, NOTES_AVRAMIDIS_2015_ACI.md.
- **For the magnet set-up:** Pagonakis et al. 2017 (Phys. Plasmas 24, 033102) describes
  how KIT's operational maps over (φB, Rb) are taken.
