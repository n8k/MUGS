# Notes on Thumm et al. 2007: the W7-X series tubes

**Citation key:** `thummEUMegawattClass140GHz2007`

M. Thumm, S. Alberti, A. Arnold, et al. (23 authors; FZK, CRPP, IPF Stuttgart, IPP,
Thales), "EU Megawatt-Class 140-GHz CW Gyrotron", *IEEE Trans. Plasma Sci.* 35(2),
143–153 (2007), doi:10.1109/TPS.2007.892144. Invited paper.
- **Licence:** IEEE, all rights reserved. These notes paraphrase, use the values as data,
  and do not reproduce figures. Values read off figures are marked approximate.
- **Read in full:** 11 pages, 2026-12-31.

## What it is

- **The development tubes:** the TH1507 pre-prototype ("Maquette") and the prototype.
- **The series tubes:** FZK and IPP tests of the first three, SN1–SN3.
- **Two-frequency operation:** the prototype at 103.8 GHz.
- **What MUGS mostly has already:** the design values (Table I), via `dammertz_w7x_kit`,
  `gantenbein_w7x_iaea` and `erckmann2007ecrh`. The beam-radius window and the
  B/γ = const rule in the `th1507` notes come from `erckmann2007ecrh`, which reports the
  same SN1 tests.

## Design (Table I and Sec. II)

Matches the `th1507` preset:
- 140 GHz, TE28,8, 1 MW CW, 81 kV, 40 A, α 1.3.
- Beam radius 10.3 mm at the cavity, beam thickness 0.2 mm.
- Cavity radius 20.48 mm, length 14.5 mm. Input taper 2.5°, output uptaper starting at 3°,
  with transitions of 4 and 6 mm.
- Q 855 cold, 1100 "hot" (self-consistent, with the cavity deformed).
- B 5.56 T, compression 23.5, cathode to cavity 350 mm.
- Electronic efficiency 35 percent; 46–48 percent overall with 27–30 kV depression.
- Launcher input radius 21.9 mm, uptapered at 0.004 rad (this lowers the Q of the section
  before the cut). Converter 98 percent calculated, about 97 percent measured.
- **Two values not in the preset:**
  - **Current density at the cathode:** 2.5 A/cm².
  - **Design detuning:** the undeformed cavity is at 140.2 GHz so that the tube runs at
    139.8 GHz once thermally settled.
- **Time scales:** space-charge neutralisation about 100 ms at 1e-8 mbar; thermal
  expansion of the cavity 400–500 ms.

## Measurements (SN1 unless stated)

| What | Values |
|---|---|
| Power against current, short pulses, 5.53 T, beam radius 10.36 mm (Fig. 4, approximate) | about 0.74, 0.89, 0.98, 1.08, 1.14 MW at about 30.5, 36, 40.5, 44, 50.5 A. Voltage not stated; the text says about 30 percent at 50 A. No saturation, unlike the prototype; wrong mode below 30 A |
| Mode boundary against field, 40 A, 1 s pulses (Fig. 7, approximate) | highest voltage before the neighbouring mode takes over: a straight line from about 75.9 kV at 5.538 T to 83.6 kV at 5.61 T, consistent with B/γ = const (a 1.3 percent field step needs 7.6 kV; the figure shows about 7.7) |
| Frequency drop in a 0.57 MW, 1 s pulse (Fig. 6) | about 150 MHz in the first 0.35 s, then about 160 MHz, flat |
| Beam radius window | TE28,8 only for 10.25–10.45 mm |
| 180 s pulse | 0.92 MW (0.91 MW Gaussian), 81 kV, 40.6 A; 27.9 percent without depression, 43.4 percent with 28.5 kV |
| Power balance, long pulse (Table III) | generated 970 ± 50 kW; Ohmic 40 kW (4.2 percent); internal stray 9.6 kW (1.0); window 1.5 kW; output 920 kW; external stray 14 kW (1.4) |
| Longest pulse | 1893 s at 0.57 MW, below 30 A |
| SN2, 1 ms, 50 A (Fig. 14) | from about 0.29 MW at 72.8 kV to 1.2 MW at 85.8 kV. In longer pulses it hops to TE27,8 (137 GHz) within ms, even at 74 kV. Depression calculated 5.7 kV. Not understood. Field not stated (coil currents only) |
| SN3 | 0.65 MW, 180 s, 30.9 percent |
| Output beams (Table IV) | Gaussian content 97–97.5 percent; waists 17.5–22.5 mm, elliptical; SN1 beam 12 mm off centre at the window |
| Prototype at 103.8 GHz (TE21,6) | 0.53 MW at 21 percent without depression (theory 17 percent); 0.41 MW at 27 percent with depression, 10 s |

- **The preset's 5.7 kV depression** (cited to `gantenbein_w7x_iaea`) appears here as the calculated value for SN2 (Sec. V).
- **The prototype's power saturation** at 40–50 A was traced to uneven emission from
  the cathode (SEM showed areas with few pores). This is the same mechanism as the MIT
  tube's nonuniform emission (`choi2004magy`).

## MUGS check (2026-12-31, chain 0.9.6)

**Set-up:** the `th1507` preset at 40 A with a 10.36 mm beam radius and α fixed at 1.3,
MUGS-3 single mode. At each voltage the best field is the low-field branch end, where
power is highest. Fig. 7's line is the measured voltage of highest power (mode loss) at
each field. So compare the field at equal voltage.
(`mugs_scratch/th1507_fig7.py`, not committed.)

| V (kV) | Fig. 7 line | MUGS, 5.7 kV depression | MUGS, no depression |
|---|---|---|---|
| 76 | 5.539 T | 5.507 T (−32 mT), 0.92 MW | 5.556 T (+17 mT), 0.96 MW |
| 80 | 5.576 T | 5.541 T (−35 mT), 0.95 MW | 5.591 T (+15 mT), 0.99 MW |
| 84 | 5.614 T | 5.576 T (−38 mT), 0.98 MW | 5.626 T (+12 mT), 1.01 MW |

- **The slope agrees.** MUGS moves 34 mT per 4 kV, and the measurement about 37 mT.
- **The offset depends on the depression in the cavity, which these 1 s pulses do not
  fix.**
  - Neutralisation takes about 100 ms (Sec. II), and the operating point was tuned over
    1 s. So the beam is probably largely neutralised.
  - With no depression, MUGS sits 12–17 mT (0.2–0.3 percent) above the line.
  - Taking the offset as linear in the depression, it vanishes at about 1.7 kV left,
    that is about 70 percent neutralised.
- **Other unknowns:** α is held at 1.3, whereas a diode gun's α changes with voltage; and
  the cavity also expands during the pulse.
- **So this does not test MUGS's field scale to better than about 0.5 percent.** It is
  not the same kind of check as KIT's 0.1 percent pre-prototype match, which used 0.5 ms
  pulses with no neutralisation (`avramidis2021multifaceted`).
- **The useful W7-X check for the field would be a short-pulse mode map.** Only Fig. 4 is
  short-pulse here, and it lacks the voltage.

## For MUGS

- **Nothing to change in the preset values.** The field note gains Fig. 7 and the MUGS
  comparison.
- **TODO:** a short-pulse field scan of a TH1507 tube, with voltage and field stated, is
  the source to look for. Schlaich's SN6 sweep (`schlaich2015timedependent`) is the
  nearest we have.
