# Ioannidis et al. 2021 — 1.5 MW, 140 GHz short-pulse pre-prototype for W7-X

**Citation key:** `ioannidis2021preprototype`

Z. C. Ioannidis, K. A. Avramidis, T. Rzesnicki, I. Chelis, G. Gantenbein,
S. Illy, J. Jin, I. Gr. Pagonakis, M. Thumm, J. Jelonnek, "Generation of
1.5 MW–140 GHz Pulses With the Modular Pre-Prototype Gyrotron for W7-X,"
*IEEE Electron Device Letters* (2021). Read in full 2026-12-25 from the
accepted manuscript (4 pages). IEEE, all rights reserved: paraphrased;
numbers quoted as data, figures not reproduced.

## What it is

KIT's modular, flanged short-pulse (ms) pre-prototype of the W7-X 1.5 MW
upgrade (catalogue `th1507u`), sharing the scientific design of the CW
prototype (avramidis_towards15mw). Diode MIG, standard superconducting magnet
with only two supplies (so α and beam radius cannot be set independently),
XY-table for beam alignment. Quasi-optical coupler measured at low power:
about 97 percent Gaussian content.

## Design point and the short-pulse beam

Nominal TE28,10: 5.560 T, 55 A, 80 keV, beam radius 10.1 mm, α 1.2. These
values are for CW, with partial neutralisation. In ms pulses there is none,
and the authors expect **about 8 kV of space-charge depression**, so the
accelerating voltage has to be about 8 kV higher, which pushes α towards 1.6
at the nominal radius. To bring α down they widen the beam (which lowers the
coupling) and lower the field and the voltage.

**MUGS check:** `beam.space_charge_depression` for 88 kV, 55 A, r_b 10.1 mm,
R_cav 22.83 mm gives 8.4 kV at α 1.2 (8.2 kV at r_b 10.3 mm), 9.3 kV at
α 1.4, 10.2 kV at α 1.6: consistent with the paper's "about 8 kV".

## Measured, short pulses (Figs. 2–4)

Non-depressed collector, pulses 0.5 ms (no neutralisation); beam radius about
10.3 mm; α estimated by simulation:

| Field | Beam current | Accelerating voltage | Power | Total efficiency |
|---|---|---|---|---|
| 5.560 T | 54.5 A (51–57) | about 85.5 kV, α 1.15 | 1.4 MW | 31 % |
| 5.520 T | 55–59 A | about 82 kV | 1.5 MW | 32 % |
| 5.500 T | 63–65 A | about 81 kV | 1.6 MW | 30 % |

- At the nominal radius (10.1 mm) and 5.560 T the high α excites parasitic
  oscillations at 127–132 GHz from about 45 A, and the tube oscillates in
  several modes.
- At 5.560 T, above 85.5 kV, parasitics saturate the power before the
  nominal beam energy is reached.
- Lowering the field gives the same detuning at a lower voltage.

Depressed collector (1 ms pulses, so neutralisation starts to appear; the
voltage was lowered from 81 to 80 kV to avoid mode loss):

| Field | Current, voltage | Power | Total efficiency |
|---|---|---|---|
| 5.500 T | 65 A, 80 kV | 1.5 MW | 44 % |
| 5.520 T | 58 A, 82 kV | 1.4 MW | at least 45 % |
| 5.560 T | 45 A, 84 kV | over 1.1 MW | at least 46 %, up to 48 % |

## What MUGS takes from it

- **Measured short-pulse points for the 1.5 MW W7-X tube**, unneutralised:
  the kind of point that separates the electron models without the
  long-pulse unknowns (research/NOTES_AVRAMIDIS_2018.md). `th1507u` is not a
  preset (no published cavity profile), so these wait for its profile
  (avramidis_towards15mw is secondary; avramidis2021multifaceted requested).
- **Space-charge depression**: the paper's 8 kV short-pulse estimate agrees
  with MUGS's formula.
- **A diode gun at a fixed magnet cannot set α freely**: the operators lowered
  α by widening the beam, which costs coupling. The same constraint is in the
  diode-gun model of `timedep.DiodeGun` (α from V with p⊥ ∝ V).
- **Leads** (docs/inbox): Gantenbein et al. 2011 (J. Infrared Millim.
  Terahertz Waves, W7-X 140 GHz progress; A. Schlaich is a co-author, as on the
  neutralisation paper), Avramidis et al. 2019 (EPJ Web Conf. 203, 04003, open
  access: studies towards the 1.5 MW upgrade), Thumm et al. 2008 (IEEE TPS 36,
  the 10 MW W7-X ECH system).
