# Notes on Kartikeyan et al. 2004: a 42 GHz, 200 kW second-harmonic gyrotron design

**Citation key:** `kartikeyan2004secondharmonic42`

M. V. Kartikeyan, E. Borie, O. Drumm, S. Illy, B. Piosczyk, M. Thumm (IIT Roorkee, FZK),
"Design of a 42-GHz 200-kW gyrotron operating at the second harmonic", *IEEE Trans.
Microw. Theory Tech.* 52(2), 686–692 (2004), doi:10.1109/TMTT.2003.822015.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only; curves read by eye into
  `data/reference/kartikeyan2004_fig4-6.csv`, no figure copied.
- **Read in full:** 7 pages, 2027-01-01; pp. 1–4 read as images (tables, Figs. 1–7).
- **Purpose (stated):** heating source for a small experimental steady-state tokamak in India;
  extension of the same group's fundamental-harmonic 42 GHz TE5,2 concept (Int. J. Electron.
  87, 709, 2000).

## Design

- **Goals (Table I):** 42 GHz, 200 kW CW, 12–18 A, 60–70 kV, 0.081–0.082 T at the gun,
  α 1.35–1.45, about 30 percent, wall loading below 0.6 kW/cm².
- **Mode:** TE4,2 at the second harmonic, co-rotating, chosen over TE5,2 because its start
  current is well separated from all fundamental and second-harmonic competitors (Figs. 1–2,
  65 kV, α 1.25): the nearest, TE3,1 at n = 1, starts below 0.755 T, TE4,2 at about 0.83 T.
  Low-order mode, so competition is "not an issue". Coupling J²_{m±s}(χR_e/R_0) /
  (π(χ² − m²)J_m²(χ)) (Eq. 1); optimum beam radius at the first maximum of J_{m−2}.
- **Cavity (Sect. III-A, Fig. 3):** R_0 10.55 mm; input taper 45 mm at 2.5°, output taper
  45 mm at 3.5° (called nonlinear in the text, but given as an angle), 10 mm parabolic
  roundings at each transition; midsection L2 varied:

  | L2 (mm) | f (GHz) | Q_D |
  |---|---|---|
  | 40 | 42.008 | 653 |
  | 45 | 41.998 | 870 |
  | 50 | 41.976 | 1131 |
  | 55 | 41.966 | 1440 |

  L2 = 40 mm gave only about 18 percent (200 kW at 68 kV, 18 A); 50 mm (Q 1131) chosen; 55 mm
  exceeds 1.6 kW/cm² without gaining efficiency.
- **Interaction (Figs. 4–6, Borie/Liu self-consistent harmonic code):** well above 200 kW at
  about 30 percent; e.g. at 0.814 T, α 1.40: about 222 kW at 65 kV, 12 A; 355 kW at 20 A.
  Velocity spread is not stated (taken as zero).
- **Magnet:** one warm coil (Table III: 30 cm long, mean radius 12.5 cm, 8432 turns at
  30 A, 0.814 T, bore 8 cm), compression 11 at 33.5 cm behind the cavity centre.
- **Gun (Table IV):** a diode gun could not give a good beam (large relative Larmor radius at
  the second harmonic: 0.9 mm here); triode MIG, 65 kV, mod-anode 32 kV, 12–15 A, cathode
  radius 11.5 mm, angle 48°, emitter 6.3 mm wide at 1.8 A/cm², anode spacing 19.45 mm,
  2.4 kV/mm, α 1.3; spread 11 percent in α (about 4 percent in β⊥).
- Launcher (Vlasov, three mirrors), collector (about 1 m from the cavity, radius about
  15 cm), window (sapphire or SiN, 50 mm aperture): preliminary only.

## MUGS check (2027-01-01) — the first second-harmonic interaction check

**Cold cavity (`cavity.tapered_cavity`, 10 mm rounding centred on the corners):**

| L2 | Paper f, Q | MUGS f, Q | MUGS, rounding outside the flat | MUGS, sharp |
|---|---|---|---|---|
| 40 | 42.008, 653 | 42.088, 655 | 42.056, 1124 | 42.081, 913 |
| 45 | 41.998, 870 | 42.070, 873 | 42.045, 1432 | 42.064, 1204 |
| 50 | 41.976, 1131 | 42.056, 1135 | 42.036, 1793 | 42.051, 1552 |
| 55 | 41.966, 1440 | 42.045, 1445 | 42.029, 2210 | 42.041, 1962 |

- Q agrees within 0.4 percent with the centred rounding: the KIT/FZK convention is the same
  as NTUA's (NOTES_AVRAMIDES_2004.md).
- **Frequency is 72–80 MHz (0.19 percent) high in MUGS at every length.** The paper's
  frequencies are *below* the TE4,2 cutoff of a 10.55 mm midsection (41.982 GHz) for
  L2 ≥ 50 mm, which a cavity with that midsection cannot give; a radius near 10.57 mm would.
  Most likely a rounded radius in the paper; not settled.
- The J_2 maximum gives a beam radius of 3.471 mm (paper 3.47).

**Self-consistent interaction at n = 2 (`selfconsistent.solve(..., n=2)`, L2 = 50 mm, no
spread, beam energy as given, states followed by continuation).** The chain still couples at
n = 1 only, but MUGS-3 itself takes n.

| Case | Paper (Fig.) | MUGS at 0.814 T | MUGS at 0.8185 T (+4.5 mT) |
|---|---|---|---|
| 65 kV, α 1.40, 10 / 12 / 16 / 20 A | 175 / 222 / 288 / 355 kW (6b) | none / none / 347 / 446 | 175 / 224 / 304 / 358 |
| 65 kV, α 1.30, 12 / 16 / 20 A | 195 / 272 / 305 (6c) | none / 277 / 405 | 187 / 282 / 357 |
| 60 kV, α 1.40, 10 / 14 / 20 A | 133 / 170 / 183 (6a) | 156 / 234 / 309 | 129 / 181 / 221 |
| 12 A, α 1.40, 55 / 60 / 64 / 66 / 68 kV | 82 / 150 / 200 / 227 / 220 (4c) | 130 / 198 / 222 / none / none | 89 / 157 / 213 / 234 / 240 |

- **With the field raised by 4.5 mT (0.55 percent) MUGS reproduces the design curves:** Fig. 6b
  within 5 percent, 6c within 5 percent up to 16 A and 17 percent high at 20 A, Fig. 4c within
  about 10 percent, Fig. 6a within 10 percent to 16 A and 20 percent high at 20 A.
- At the paper's field MUGS sits on the wrong side of its resonance: too much power at low
  voltage, the mode lost above 64 kV, and no state at 65 kV below 13 A.
- About 0.19 percent of the 0.55 percent could be the frequency difference above (the
  resonance follows ω/B); the rest is the same kind of field offset MUGS shows against
  several KIT/FZK calculations and measurements (NOTES_FOKIN_2018.md, NOTES_GANTENBEIN_2019.md).
  Here both sides are calculations, so it is a model or convention difference (field
  definition, γ, or the cavity actually used), not a measurement question.
- The MUGS B sweep at 65 kV, 12 A peaks at 233 kW near 0.816 T; the paper's Fig. 5b has
  about 225 kW near 0.812 T: the same offset seen in a field sweep.

## For MUGS

- **A cleaner first n = 2 benchmark than Avramides 2004:** hollow cavity, full geometry,
  four cold Q values, and four power curves. MUGS-3 at n = 2 agrees in shape and size once the
  field offset is allowed for. Next step: n = 2 in the chain, then a preset for this design.
- The Q match confirms the centred-rounding convention for FZK cavities.
- The frequency offset is worth one more look (radius rounding, or something in the
  frequency definition) before using this as a field benchmark.
