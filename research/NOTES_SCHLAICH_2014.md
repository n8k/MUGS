# Notes on Schlaich et al. 2014: separating thermal expansion and neutralisation in 140 GHz CW gyrotrons

**Citation key:** `kit_thermal_neutralization`

A. Schlaich, C. Wu, I. Pagonakis, K. A. Avramidis, S. Illy, G. Gantenbein, J. Jelonnek, M. Thumm (KIT IHM),
"Separation of Thermal Expansion and Beam Charge Neutralization Effects in High Power 140 GHz CW Gyrotrons",
ICOPS/BEAMS 2014, Washington DC, p. 1, doi:10.1109/PLASMA.2014.7012317.
- **Licence:** IEEE, all rights reserved. Paraphrased.
- **Read in full 2027-01-01** through Guy: a one-page abstract, so there are no results or numbers beyond the
  description below.
- Tube: `th1507` (the 1 MW, 140 GHz W7-X gyrotron).

## What it says

- In the first seconds of long pulses the main-mode frequency falls by a few hundred MHz before settling. Two
  causes combine: thermomechanical expansion of the cavity, and a change in effective electron energy as ionised
  residual gas neutralises the beam's space charge.
- Most work looks only at the first milliseconds or at the settled long-pulse state; the transition matters more
  as the operating corridors narrow and as reactors ask for power modulation.
- Method: continuous recording of the transient spectrum (the KIT measurement system of Schlaich 2013, modified),
  modelling of the two effects from the measured frequency traces with EURIDICE parameter studies, and Piosczyk's
  1990 ionisation model of space-charge compensation adapted to modern tubes.

## Relevance to MUGS

- The abstract gives no time constants. The numbers are in Schlaich's later work already in the notes
  (`schlaich2015timedependent`: about 150–200 MHz down-chirp in the first seconds for the W7-X series tubes).
- Supports the existing TODO for a neutralisation input (NOTES_DELIPRIMIS_2025.md): the two effects need
  separate parameters, one on the cavity radius (thermal) and one on the depression (neutralisation).

## Status

Abstract read in full (it is the whole item): `mugs_status` abstract stays, since there is no full paper.
