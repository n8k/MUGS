# Avramidis et al. 2021 — simulations reproducing the 1.5 MW W7-X pre-prototype

**Citation key:** `avramidis2021multifaceted`

K. A. Avramidis, Z. C. Ioannidis, S. Illy, J. Jin, T. Ruess, G. Aiello,
M. Thumm, J. Jelonnek, "Multifaceted Simulations Reproducing Experimental
Results From the 1.5-MW 140-GHz Preprototype Gyrotron for W7-X," *IEEE
Trans. Electron Devices* 68(6), 3063–3069 (2021), doi 10.1109/TED.2021.3075653.
Read in full 2026-12-25 from the accepted manuscript (8 pages). IEEE, all
rights reserved: paraphrased; table values used as data; figures not
reproduced (values read off figures are marked approximate).

## Why it matters for MUGS

The closest published analogue of what MUGS does: a code chain (magnet →
gun optics → multimode interaction → losses) compared point by point with
measurements on one tube, the KIT short-pulse pre-prototype of `th1507u`
(experiment: ioannidis2021preprototype). It states the assumptions behind
the match, which is what the Outreach request asked for.

## Chain

1. **Magnet:** coil geometry of the Oxford Instruments magnet from its
   construction file, coil currents from the experiment (main and gun coil).
2. **Beam optics (ESRAY):** B at the cavity, beam radius, guiding-centre
   spread (uniform), and per operating point the kinetic energy, α and rms
   spreads at the cavity. **No neutralisation** in the 0.5 ms pulses (no sign
   of its onset), so the kinetic energy is about 7–8 keV below the
   accelerating voltage.
3. **Interaction (EURIDICE):** time-dependent, multimode, slow-variable
   self-consistent model (Ginzburg–Nusinovich–Zavolsky type), Vlasov
   approximation (no mode conversion in the taper). Extras: improved
   reference frequencies, B(z) acting on beam radius and axial momentum, and
   the change of space-charge depression along the path as the wall distance
   changes. Modes kept: within ±5 percent of the cyclotron frequency and
   coupling above 50 percent of TE28,10's (52–99 modes, 120–161 GHz).
   Two domains: cavity + non-linear uptaper (usual), and the same plus the
   launcher modelled as a smooth symmetric taper (to include after-cavity
   interaction, ACI).
4. **Losses:** Ohmic losses with room-temperature copper σ = 5.8e7 S/m (no
   heating in 0.5 ms) times a roughness factor for 0.1 μm rms
   (Hammerstad–Bekkadal); quasi-optical Ohmic and diffraction losses from
   separate codes; mode conversion at the tapers; window absorption from
   (π d/λ)(1 + ε_r) tan δ for the Infrasil 302 disc (ε_r 3.81, tan δ about
   4e-4) and reflection from a measured curve.

## Inputs (Table I) and losses (Table II)

| Case | Main / gun coil | B cavity | Beam radius | Guiding-centre spread (uniform) |
|---|---|---|---|---|
| 1 | 48.786 / 8.667 A | 5.54 T | 10.32 mm | 0.35 mm |
| 2 | 48.436 / 8.542 A | 5.50 T | 10.30 mm | 0.35 mm |
| 3 | 48.975 / 8.329 A | 5.56 T | 10.19 mm | 0.35 mm |

Losses between uptaper and window, percent of power, for TE28,10 at
140.25 GHz (and TE29,10 at 142.91 GHz): launcher Ohmic 1.32 (1.28), mirrors
Ohmic 0.35 (0.34), mirror-box stray 1.65 (2.30), mode conversion 0.24
(0.24), window absorption 1.86 (1.90), window reflection 0.007 (13.9);
**total 5.43 (19.96)**. Stray power about 32 kW at 1.6 MW for TE28,10.

From Fig. 1 (case 1, approximate): kinetic energy about 58–77 keV for
65–85 kV, rms energy spread about 0.3–0.4 percent, rms α spread about
3.5–5 percent, smallest near 72 kV.

## Results

- **Mode loss** came 1–2 kV too late in the simulation. With B 0.1 percent
  lower (the coil-current uncertainty) the TE28,10 power curves match the
  measurements across cases 1 and 2 within the ±5 percent power error.
- **Frequency:** a constant offset of about 110 MHz disappears if the cavity
  midsection radius is 19 μm larger than design (manufacturing tolerance
  ±20 μm).
- **ACI:** at 81.3 kV, 64 A (case 2) the launcher costs 13 percent of the
  power. With and without ACI both sit within the error bars, but only the
  ACI curves show the undulations seen in the measured power: indirect
  evidence that ACI happens.
- **TE29,10** (case 2): simulated mode loss 3 kV too late and power too high;
  the authors suggest beam degradation from its much higher stray power
  (about 62 kW at 0.3 MW, mostly window reflection).
- **Case 3 parasitics** (α above 1.25, V above 83 kV, 130–134 GHz filter-bank
  channel, power saturates): with 97 modes down to 120 GHz, EURIDICE excites
  TE24,9 (127.9 GHz) and TE26,9 (130.9 GHz) backward waves at about 3 kW in
  the cavity/uptaper over the same voltage range. Cases 1 and 2 with 99
  modes stay at the 0.1 kW noise level, as in the experiment. The simulated
  power is still higher than measured above 83 kV; possible cause is extra
  stray power and vacuum degradation (not modelled). This adds a cavity
  origin to the usual beam-tunnel explanation (gantenbein2010parasitic).

## MUGS checks (2026-12-25)

- **Radius and frequency:** f ∝ 1/R gives 140.25 GHz × 19 μm / 22.83 mm =
  117 MHz, consistent with the ~110 MHz offset.
- **Spread conversion:** an α spread of about 4 percent rms at α 1.2 is a
  β⊥ spread of 4/(1 + α²) ≈ 1.6 percent, close to the 2 percent rms
  δβ⊥ from avramidis_towards15mw that `th1507u` carries.
- **Depression:** 7–8 keV agrees with MUGS's formula (8.2–8.4 kV;
  NOTES_IOANNIDIS_2021.md).
- **Window:** 1.86 percent absorption with ε_r 3.81, tan δ 4e-4 implies a
  disc about 6.6 mm thick (derived, not stated).

## What MUGS takes from it

- **A benchmark recipe for `th1507u`:** Table I fields and radii, the
  Fig. 1 spreads, the 5.43 percent loss budget, and a 0.1 percent field and
  +19 μm radius tolerance. Still missing: the cavity profile (Fig. 2 has the
  contour in arbitrary units), so the tube is still not a preset.
- **Magnet calibration at 0.1 percent** is what the authors allow for. The
  MIT field offset in MUGS (0.9 percent, 22 of 33 mT left; TODO) is much
  larger, so a coil-current error of this size would not explain it unless
  the MIT calibration is worse.
- **ACI in the launcher** (up to 13 percent) is outside MUGS's cavity +
  uptaper domain; worth a TODO if MUGS adds the launcher taper.
- **Wide mode lists find cavity backward waves** at 5–15 percent below the
  operating frequency: a check for MUGS-4 P3 (multimode) with the mode list
  extended downwards.
- Leads (docs/inbox): Avramidis 2015 (Phys. Plasmas, interaction-model
  improvements), Choi et al. 2007 (Phys. Plasmas, ACI observed with a
  depressed collector), Zapevalov and Moiseev 2004 (ACI and efficiency),
  Ginzburg, Nusinovich and Zavolsky 1986 (non-stationary theory behind
  EURIDICE's model).
