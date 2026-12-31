# Notes on Samartsev et al.: PIC simulation of gyro-BWO in the W7-X beam tunnel

**Citation key:** `samartsev2011beamtunnel`

A. Samartsev, G. Gantenbein, S. Illy, S. Kern, M. Thumm (KIT IHM/IHE), G. Latsas,
I. Tigelis (University of Athens), "Numerical simulation of parasitic gyro-BWO interaction
in a gyrotron beam tunnel", two-page conference digest.
- **Venue and year not printed.** The PDF was made in December 2011, the newest reference
  is June 2010, and the work is under an F4E 2009 grant, so probably IRMMW-THz 2011
  (Houston). To verify; no DOI found.
- **Licence:** assumed all rights reserved (IEEE conference style). These notes paraphrase.
- **Read in full:** 2 pages, 2026-12-31, from the text layer (Figs. 1–4 are plots without
  numbers beyond the text).
- Not to be confused with `latsas2009fishbone`, which it cites as ref. [2]; its reference
  list gives Latsas's title slightly differently ("slow-wave structures" for "corrugated
  structures").

## Content

- **Code:** 2.5-D body-of-revolution FDTD combined with PIC, written at IHM; PML at the
  open ends, the lossy ceramics as a lossy dielectric, metal as perfect conductor.
- **Geometry:** the beam tunnel first fitted to the W7-X 140 GHz 1 MW CW series tubes: an
  irregular stack of copper rings and BeO/SiC absorber rings (ε = 15 + 4j assumed), in the
  W7-X magnet's field.
- **Ideal beam, 75–80 keV, 40 A:** gyro-BWO oscillation in TE0,n modes, starting with two
  modes and settling to one peak after about 12 ns; strong mode conversion in the
  structure. Lowering Re ε from 15 to 10 changes little.
- **Pitch-factor spread (Fig. 3):** 2.5 percent spread in α halves the interaction; at
  5 percent there is practically no gyro-BWO at 40 A.
- **Comparison with the KIT step-tunable tube** (same tunnel, other field profile and
  adaptor; measured parasitics at 116–117, 128–129 and 124.3–125 GHz):
  - 80 keV, α 1.3, 60 A, no spread: 106.8 GHz, mostly TE0,8 with a high axial wave number;
    gone with 5 percent spread;
  - 80 keV, α 1.5 (ESRAY gives 1.4–1.5 in most experiments), 5 percent spread: 127.15 GHz,
    TE0,13, closer to the cavity and to cutoff; the energy goes mostly into the ceramics.
    Measured: 128 GHz at this energy at lower current;
  - 70 keV: 117 GHz (TE0,12), measured at a lower field.
  - Beam power lost to the parasitic: up to 200 kW, maximum about 30 ns after start.
- **Conclusion:** an unrealistically ideal beam excites lower-frequency backward modes;
  with spread the excited mode shifts to higher frequencies near cutoff, less sensitive to
  spread and closer to the measured frequencies. Next aim: start currents against the
  experiment.

## For MUGS

- **Context for the W7-X SN3a sweep** (`gantenbein2011w7xprogress`,
  NOTES_GANTENBEIN_2011.md): its flat tops at 120–130 GHz parasitics come from this beam
  tunnel; MUGS models none of it, so measured power above that limit is not a cavity test.
- **Spread matters before the cavity:** a few percent of α spread decides whether the
  tunnel oscillates, while in the cavity the same spread costs only a few percent of power
  (NOTES_ZAVOLSKY_2006.md). A beam-tunnel check in MUGS (none planned; the method source
  is `latsas2009fishbone`) would need the spread as an input.
- **α 1.4–1.5 from ESRAY** for the experiments, above the 1.3 design, the same direction as
  the EGYC case (NOTES_PAGONAKIS_2017.md).
