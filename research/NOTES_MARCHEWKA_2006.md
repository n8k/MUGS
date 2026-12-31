# Notes on Marchewka 2006: the MIT 110 GHz gun, and MUGS's electron paths through it

**Citation key:** `marchewka2006ms` (with `anderson2005phd`, `anderson2004psfc`)

C. D. Marchewka, "Non-uniform Emission Studies of a Magnetron Injection Gun", MIT master's thesis, 2006. Read: pp. 1-3, 45, 58-64, 74-79, 101-104;
the rest through a tool summary. All rights reserved: numbers only.

**Code:** `geometries/mig/mit-110-te22-6.toml`, `tools/gun_mit110.py`, `tests/test_gunoptics.py` (2026-12-31, PROJECT.md M9)

## What it gives

- The 96 kV, 40 A diode gun of `mit-110-te22-6`: outline (Figs. 2-7, 4-1), emitter 11.1 cm² at 36 degrees, field on the axis (Fig. 2-7a).
- The gun code EGUN and MICHELLE: α 1.4, spread 1.8 percent (Table 3-1, Fig. 4-3). Anderson's Table 3.1 for the same gun: 1.4 and 2.5 percent.
- Alpha probe: 1.37 on average at 96.5 kV, 40 A, plus or minus 15 percent (Fig. 5-9); 1.5 to 1.1 from 4.35 to 4.455 T (Fig. 5-8). The cathode fields
  are not stated.

## The outline

Read from Fig. 2-7 (0.17 mm a pixel), its radial scale set by the 7.0 cm anode of Anderson's Fig. 3-2. Checks not used in the reading: the emitter's slope comes out
near the stated 36 degrees, and the two drawings agree within about 0.2 mm near the emitter (0.8 mm at the cathode's face, 6 mm in the place of the anode's far kink). MUGS's
potential along the thesis's equipotential lines rises in equal steps, within about 1 to 2 kV.

**The outline is not the weak point here:** 0.2 mm on the anode's radius or 0.3 mm along the axis moves p⊥ by about 1 percent, 0.75 mm in the emitter's place by 2.

## The published field and the published α do not fit together

| Cathode field from | T at 4.3 T | α in MUGS | Published |
|---|---|---|---|
| Field curve in Anderson's Fig. 3-2 (compression about 25, as Marchewka states) | 0.168 | none: the beam would be reflected | 1.4 |
| Compression 22.13 (Anderson's Table 3.1) | 0.194 | **1.48** | 1.4 |

- With the drawn field p⊥ is about 30 percent above what α 1.4 needs. No reading error found explains that. The gyration in Anderson's own drawn beam gives
  p⊥ = 0.50 mc in the cavity, which is α 1.4; the same reading of MUGS's beams returns their p⊥ within 4 percent. So the drawn beam and α agree, and the drawn field does not
  go with them.
- With 22.13 p⊥ is 2 percent high. But the drawn beam then lies 1 to 2 mm inside MUGS's (figure, a); its radius at the cavity, 10.2 mm, asks for about 0.178 T. **So
  neither field fits everything, and what was in the simulation is not known.**
- The spread is 1.7 percent with 22.13 (1.9 on a coarser grid): near Marchewka's 1.8, not Anderson's 2.5.

## Against the experiment

![The gun and its beam; pitch factor against voltage](figures/gun_g3_mit110.png)

- **Voltage scan** (`anderson2004_fig8_voltage.csv`, 66 to 100 kV at 4.4 T): the cathode field is not stated, so it is set once, at 95.9 kV (0.205 T). The other nine
  points follow within 0.043 (rms 0.026 over all ten), inside the probe's 10 percent. p⊥ goes as V^1.03: this gun follows the simple theory, unlike MIT's 170 GHz triode. The figure's
  "beam energy" is taken as the voltage.
- **At stated cathode fields α comes out too high:**

| Point | Cathode field | α in MUGS | EGUN | Probe | p⊥ too high by (EGUN) |
|---|---|---|---|---|---|
| Best TE22,6 point, 4.364 T | 0.1852 T | 2.33 | 1.45 | 1.33 | 10 % |
| Middle of the TE22,6 band, 4.459 T | 0.198 T | 1.44 | 1.20 | 1.04 | 7 % |

  A cathode field 4 to 7 percent higher would remove it. The 0.205 T that the voltage scan asks for is also about 7 percent above the band at 4.4 T (0.187-0.195 T). How MIT got the
  cathode field (calculated or measured, on the axis or at the emitter) is not known; the value on the axis is 2.4 percent above that at the emitter, which would make the gap larger.

## What this allows

- **Trends yes, absolute α no.** With one known point the gun model carries α along voltage. From the outline and the published field alone it does not give α to better than 5 percent (design
  table) to 60 percent (best point).
- It says nothing new on the 36 mT field offset of this tube: α moves the best field by at most 20 mT per 10 percent (NOTES_GUN_G1.md).
- Converged: α 1.481 with 16 or 24 rays, 80 or 160 steps a gyration, 0.25 or 0.35 mm grid.
- Not included: reflected electrons, uneven emission (the subject of the thesis), surface roughness.
