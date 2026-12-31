# Notes on Chang et al. 2001

**Citation key:** `chang2001stationary`

T. H. Chang, S. H. Chen, L. R. Barnett, K. R. Chu, "Characterization of stationary and
nonstationary behavior in gyrotron oscillators", *Physical Review Letters* 87 (2001)
064802, doi:10.1103/PhysRevLett.87.064802.
- **Group:** National Tsing Hua University, Taiwan.
- **Licence:** APS copyright. These notes paraphrase and keep only numbers.
- **Read in full:** 4 pages, 2026-12-31.

## What it is

The first measurement of a gyromonotron's transition from steady oscillation through
self-modulation to chaos as the beam current rises.
- **Two regimes, one structure:** the same Ka-band TE11 structure runs as a
  gyromonotron (the beam line crosses the forward branch near cutoff) or as a gyro-BWO
  (backward branch), switched by the magnetic field alone.
- **The contrast:** the gyro-BWO stays steady far above the threshold that theory gives
  for the gyromonotron.

## The device (Figs. 1–2)

**Structure:**
- A uniform interaction section 10 cm long, radius 2.66 mm.
- At each end, a 5 cm uptaper at 0.57° to a 0.7 cm uniform output section of radius
  3.175 mm. (The figure labels the radii; 2.66 mm plus 50 mm × tan 0.57° gives
  3.16 mm.)
- The tapers have a slightly elongated cross section, converting between circular and
  linear polarisation (0.2 dB loss). Both ends are open: power is taken out through the
  side walls of both output sections.

**Beam:**
- 100 kV from a magnetron injection gun, α = 1 (simulated trajectories), guiding centres
  at 0.09 cm.
- Uniform field from a superconducting magnet.

**Regimes:**

| | Field | Frequency |
|---|---|---|
| Gyromonotron | 13.47 kG | 33.148 GHz at 50 mA, rising to 33.42 GHz at 2 A |
| Gyro-BWO | 14.59 kG | 34.195 GHz |

**Their theory:** stationary, single TE11 mode, with weak reflections and mode conversion
in the tapers, and outgoing waves at both ends. It gives the frequency as an eigenvalue.
They assume a cold beam.

## Measurements (Figs. 3–6)

**Output power:** crystal detector, ±5 percent. Spectra from a gated spectrum analyser;
the rise and fall of the pulse are blocked.

**Both regimes start at about 50 mA.**

**The gyromonotron:**
- Steady to 1.29 A, 26 times the start current.
- **At 1.29–1.30 A, sidebands appear** at about ±102 MHz. That matches Δf = 1/(2τ), with
  τ the end-to-end transit time at the group velocity, for an effective interaction
  length of 18 cm.
- **Then, with rising current:**
  - harmonic sidebands at 1.60 A;
  - period doubling at 1.70 A;
  - period tripling at 1.80 A;
  - stochastic at 2.00 A.
- **Efficiency (Fig. 3):** at the upstream port about 6–10 percent, comparable at the
  downstream port. Both ports matter because the feedback comes from end reflections.
  The stationary code follows the upstream values only roughly. Fig. 3 is an image and
  is not digitised.

**The gyro-BWO:**
- Steady to the highest current tried, 5 A, 100 times the start current. It had a
  single line 1.2 MHz wide, which is the pulse length.
- Almost all its power leaves at the upstream port. Its feedback is internal, the
  backward wave against the forward beam.
- Efficiency up to about 18 percent near 4 A (Fig. 4).

**Their explanation (Figs. 1c–d, 2c–d):**
- **In the gyromonotron,** the structure fixes the field shape. Just before the threshold
  (1.2 A) the over-bunched beam gives up energy and then takes much of it back further
  downstream, and that imbalance tips into self-modulation.
- **In the gyro-BWO,** the field contracts towards the upstream end as the current rises.
  The shorter feedback loop stays in balance.

## For MUGS

**A measured self-modulation threshold for MUGS-4.**
- `airila2001nonstationary` gives the normalised theory. This gives the experiment, with
  geometry and beam stated: radii, lengths, taper angle, voltage, α, guiding centre,
  field.
- The thresholds are in the text, so no digitising is needed:
  start 50 mA, sidebands at 1.29 A, chaos at 2.0 A, sideband spacing about 102 MHz.

**Limits:**
- **A travelling-wave-like structure:** a 10 cm uniform section, about 11 wavelengths at
  33 GHz, with open ends and weak reflections. MUGS-4's cavities have been near-cutoff
  resonators. The gyro-BWO's backward-wave interaction is further from them.
- **Not axisymmetric:** the tapers' elongated cross section is not modelled by MUGS.
- **Assumptions:** α = 1 comes from simulated trajectories, and the beam spread is not
  stated.
- **The comparison that matters:** MUGS-4's threshold current relative to its own start
  current (26× measured), and the sideband spacing. Absolute efficiencies are rough
  (±5 percent detector, two ports).
