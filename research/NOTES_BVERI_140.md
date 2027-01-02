# Notes on the BVERI 140 GHz TE22,6 gyrotron (Beijing, for EAST)

Four two-page conference papers, read in full 2027-01-02. Numbers only.

- **Citation key:** `an2019resonator` (cavity, experiment)
- **Citation key:** `bentianliu2018te22` (second gun, experiment, modes against field)
- **Citation key:** `liu2015singleanode` (first gun, design)
- **Citation key:** `li2015oscillator` (earlier design study, 15.6 mm × 15.5 mm, 1.6 MW calculated)

## Cavity [@an2019resonator, Table 1, read on the page image]

Radius 15.55 mm; input taper 14 mm at 5 degrees; midsection 16 mm; output taper 15.7 mm at 3 degrees; 10 mm
guide. Fig. 1 draws sharp corners. Beam radius 0.515 of the cavity radius, α 1.25 (design), β⊥ spread 4 percent
[@bentianliu2018te22, Table 1].

| TE22,6 | Frequency | Q |
|---|---|---|
| Paper, own code / CST | 139.867 / 139.835 GHz | 1264 / 1286 |
| MUGS | 140.169 GHz | 1321 |
| Measured | 140.2 GHz [@bentianliu2018te22]; 140.02 GHz [@an2019resonator] | |

- **The papers' calculated frequency is below the cutoff** of a 15.55 mm guide (139.99 GHz), so it cannot belong
  to this radius.
- The two papers give different frequencies for what looks like the same test (68 kV, 28 A, 5.5 T, 430 kW).
- **TE22,6,2 at 141.237 GHz** (470 kW, 5.68 T) is doubtful: MUGS has the cold second axial mode at 140.70 GHz.

## Modes against field: 68 kV, 28 A [@bentianliu2018te22, p. 300]

Measured: nothing below 5.40 T; counter-rotating TE19,7 (139.3 GHz, about 380 kW) at 5.40–5.45 T; TE22,6
(430 kW) at 5.45–5.55 T; more modes above.

MUGS-4, one run per field: cold beam, 42 to 68 kV in 250 ns, 120 ns hold, 3.9 kV depression, cathode field held
at 0.297 T, five modes (TE22,6, TE-19,7, TE21,6, TE23,6, TE-20,7). Power generated in the cavity:

| B (T) | 5.40 | 5.43 | 5.46 | 5.48 | 5.50 | 5.54 | 5.58 |
|---|---|---|---|---|---|---|---|
| Mode | TE21,6 | TE22,6 | TE22,6 | TE22,6 | TE22,6 | TE22,6 | TE23,6 |
| kW | 240 | 697 | 577 | 496 | 397 | 234 | 686 |

- **At 5.50 T the power is close** (397 kW in the cavity against 430 kW out).
- **TE-19,7 never wins**, and TE22,6 holds at 5.43 T, where the tube has already changed mode.
- **An off-centre beam (0.3, 0.6, 0.9 mm) does not bring TE-19,7 either** (research/NOTES_MUGS4.md, 2027-01-02).
- Open: α against field (only the design value is published), spread, other noise, the cathode field.

## Preset `bveri-140-te22-6` (2027-01-02, chain 0.9.7)

The measured point, with the design's 4 percent v⊥ spread: 140.169 GHz, Q 1321, 364 kW out against 430 kW measured (−15 percent).
MUGS's best field is 5.418 T with 0.70 MW, inside the range where the tube ran in TE19,7.
