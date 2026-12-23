# Tax et al. 2010 — smooth-mirror internal mode converter, MIT 110 GHz

**Citation key:** `tax2010imc`

Source: D. S. Tax, E. M. Choi, I. Mastovsky, J. M. Neilson, M. A. Shapiro,
J. R. Sirigiri, R. J. Temkin, A. C. Torrezan, *Experimental Results on a
1.5 MW, 110 GHz Gyrotron with a Smooth Mirror Mode Converter*, MIT PSFC
report PSFC/JA-10-63 (2010), https://core.ac.uk/download/78059749.pdf.
Not under an open licence: paraphrased; numbers from Table 1 are given as
data. Catalogue: `mit-110-te22-6` (this is its internal-converter
configuration, between the axial experiment of `anderson2004psfc` and the
dual-frequency rebuild `mit-dual-110-124` of `tax2013phd`).

## What it is

The first internal mode converter (IMC) for the MIT 1.5 MW, 110 GHz TE22,6
tube: a dimpled-wall helical-cut launcher designed by Calabazas Creek
Research with LOT, checked with Surf3D, followed by four smooth mirrors
instead of phase-correcting ones (less sensitive to alignment). Output is a
round Gaussian beam with a flat phase front at a side window.

## Usable for MUGS

| Item | Value | Use |
|---|---|---|
| Launcher input | TE22,6 in a 20.96 mm radius waveguide | joins the cavity uptaper: Anderson's Fig. 2 cavity ends at 21.0 mm |
| Launcher | 164 mm long, 0.35 deg uptaper, helical cut | M7 schematic; converter section |
| Bunching modes in LOT | TE19±1,7, TE22±1,6, TE25±1,5, TE24,6, TE16,8, TE17,8 (same caustic as TE22,6) | background for the converter model |
| Mirrors (Table 1) | below | **M7 schematic: mirror positions and sizes** |
| Beam at the window | waist 2.9 cm (theory), 2.7 / 2.9 cm cold, 2.9 / 3.0 cm hot | converter output |
| Gaussian content | 95.3 percent cold (W 2.8 cm), 96.3 percent hot (W 2.9 cm); 95.8 ± 0.5 | `gaussian_content_measured` for this configuration |
| Operating point of the hot test | 98 kV, 43 A, 1.2 MW, 3 µs, 4.3 T | the nominal 96 kV / 40 A / 1.5 MW point lies at the edge of stable TE22,6 operation |
| ITER requirement | about 95 percent Gaussian content for its transmission-line loss budget (their ref. 5) | context for the output stage |

### Table 1 (mirror system), cm

Coordinates: z along the tube axis from the launcher, y towards the window,
x across. Beam sizes are the Gaussian radii (wx, wz) on each surface.

| Surface | Centre (x, y, z) | Size (dx, dz) | Rx | Rz | Beam (wx, wz) |
|---|---|---|---|---|---|
| M1 | (1.059, 5, 0) | 10 × 5 | 10 (parabolic cylinder, focal length 5) | flat | 2.2, 1.13 |
| M2 | (0, −5, 5.038) | 10.2 × 6.8 | flat | 62 | 2.53, 1.69 |
| M3 | (0, 11, 12.48) | 10.9 × 10 | flat | flat | 2.71, 2.474 |
| M4 | (0, −10, 22.55) | 14 × 14 | 209 | 104 | 3.11, 3.11 |
| Window | (0, 25.4, 22.55) | 9.754 × 9.754 | flat | flat | 2.93, 2.93 |

- M1 is offset by the caustic radius, 10.6 mm. Check: R·m/χ′ with
  χ′22,6 = 45.624 gives 10.11 mm at the launcher input (20.96 mm) and
  10.58 mm at its end (20.96 mm + 164 mm × tan 0.35° = 21.96 mm). The stated
  value matches the cut end.
- Window centre 25.4 cm from the axis and 22.55 cm downstream of the launcher
  cut; window aperture about 9.75 cm.
- Mirror 3 is flat and only folds the beam to fit the tube.

### Measurement method (background)

- Cold test: TE22,6 mode generator from WR-8, vector network analyser, 3-axis
  scanner, about 3 mm grid; amplitude only, phase recovered by iterative
  phase retrieval between planes.
- Hot test: diode with a programmable attenuator (record the attenuation that
  keeps the diode signal constant), planes 80, 100, 120 cm from the window,
  over 40 dB dynamic range.
- Gaussian content: overlap of measured and ideal fields, with the ideal
  beam's tilt optimised (to remove scanner misalignment).

## For M7

R22 draws the converter generically; with Table 1 this tube can show the four
mirrors at their published positions (to scale within the converter), the
launcher length and the window position. Same rule as before: drawn from
numbers, never traced from Fig. 1 or Fig. 6.
