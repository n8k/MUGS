# Notes on Iatrou et al. 1995

**Citation key:** `iatrou1995iterfeasibility`

C. T. Iatrou, D. R. Whaley, S. Kern, M. Thumm, M. Q. Tran, A. Möbius,
H.-U. Nickel, P. Norajitra, A. Wien, T. M. Tran, G. Bon Mardion, M. Pain and
G. Tonon, *Feasibility study of the EU home team on a 170 GHz 1 MW CW
gyrotron for ECH on ITER*. Read as the preprint, CRPP Lausanne report
LRP 512/95 (March 1995, 31 scanned pages); published in Int. J. Infrared
Millim. Waves 16(6), 1129–1158 (1995). No open licence stated, so these
notes paraphrase and keep only the numbers; page numbers are the report's
printed pages.

First pass: Nate uploaded 2026-12-20; review and MUGS checks by Claude the
same day.

## What it is

A design study, not a built tube: a complete paper design of a 170 GHz,
1 MW CW gyrotron for ITER, by FZK, CRPP and CEA. It covers every stage of the
tube, which is unusual for one paper: diode electron gun (Sec. 2),
single-stage depressed collector (Sec. 3), cavity and mode selection
(Sec. 4), quasi-optical launcher (Sec. 5) and cryogenic window (Sec. 6).
Kern 1996 is a co-author, and his Chapter 2 worked example is this design.

## Why it matters for MUGS

It is the most complete published data set we have so far for one tube:
gun geometry, magnetic-field profile, beam, cavity profile, operating point,
start-current curves and a start-up simulation. Everything MUGS needs to run
the chain end to end, which W7-X and the TH1511 lack (no published cavity
profile). It is a design, so the targets are the authors' code results, not
measurements.

**MUGS-1 against the published cavity** (Claude, 2026-12-20; test
`test_iatrou_te28_8_cavity` in `tests/test_mugs1.py`):

| Quantity | Iatrou et al. 1995 | MUGS-1 |
|---|---|---|
| Frequency | 170.004 GHz (hot, self-consistent) | 170.002 GHz (cold) |
| Diffractive Q | 1220 (Q₀, Table 3) | 1345 (+10 %) |
| Coupling peak, co-rotating TE₂₈,₈ | 8.29 mm | 8.28 mm |
| TE₂₅,₉ spacing | 622 MHz | 622 MHz |
| Azimuthal neighbours TE₂₇,₈ / TE₂₉,₈ | 3.5 GHz | 3.47 / 3.46 GHz |
| TE₂₅,₉ (counter) coupling, relative, at 8.40 mm | 0.71 | 0.72 |
| TE₂₅,₉ (counter) coupling, relative, at 8.29 mm | 0.97 | 0.84 |

- The frequency and coupling peak agree closely. The paper's frequency is
  the hot (self-consistent) value, so close agreement with a cold-cavity
  number is partly luck; the hot shift is small at this Q.
- **Q is 10 % high.** The paper's cavity has 4 mm parabolic smoothing at
  both corners of the flat section (Fig. 8, p. 12); MUGS's
  `CavityProfile.from_angles` has sharp corners. Sharp corners reflect more,
  which raises Q, so this is the likely cause (TODO). The paper also says
  the linear uptaper in Fig. 8 is the one used for its own simulations
  (the real uptaper is non-linear), so the geometry is otherwise the same.
- **Update 2026-12-21 (Claude): smoothing does not simply close this gap.**
  The note above wrongly said MUGS cannot model smoothing; `tapered_cavity`
  can (`rounding_in` / `rounding_out`). With 4 mm centred on both corners
  (the reading that matches Rześnicki 2007 and Kalaria 2016 within about
  1 percent), this cavity gives Q 979 vs 1220 (-20 %). With 2 mm at both
  corners it gives 1237 (+1.4 %), with 4 mm at the input corner only 1244.
  So Iatrou's "4 mm" probably means something else (for example a smoothing
  that does not straddle the corner, or a different definition of length).
  Open; the test keeps the sharp-corner profile and its 15 percent tolerance.
- The TE₂₅,₉ coupling at the peak (0.97 vs 0.84) does not match while the
  value at 8.40 mm does. The paper may normalise differently (for example
  to each mode's own maximum). Open, minor.

## The design (Tables 1–3, Fig. 8)

**Design constraints (Table 1, p. 2):** 170 GHz ± 100 MHz; 1 MW in the
Gaussian beam; RF efficiency > 35 %; losses: internal Q.O. converter 3 %,
non-Gaussian output 4 %, window 0.5 %, ohmic (cavity and launcher) 5.5 %, so
1150 kW out of the cavity; ΔV/V_K < 0.1; I_lim/I_b > 2; peak wall loading
< 3 kW/cm² (hot copper, about 1.5 kW/cm² for cold ideal copper);
ΔP/P < 10 % for a 1 kV voltage change; emitter current density
< 3.5 A/cm²; emitter / space-charge current density < 0.2; emitter radius
< 50 mm; cathode electric field < 7.0 kV/mm.

**Gun (Table 2, p. 4), diode MIG designed with DAPHNE:**

| Quantity | Value |
|---|---|
| Mean emitter radius / width | 49 mm / 3.6 mm |
| Cathode angle | 22° |
| Cathode–anode perpendicular distance | 19.4 mm |
| Cathode voltage | 79 kV (α = 1.5), 85 kV (α = 1.8) |
| Δα/α in the cavity | 2 % (I_b = 36 A) |
| Emission current density | 3.0 A/cm² |
| Beam radius in cavity / r_beam/r_cavity | 8.4 mm / 0.50 |
| Δr/r of the beam | 2 % |
| Voltage depression (α = 1.5) | 5.6 kV |
| Optimum cathode field gradient | 0.17 T/mm |
| Max. cathode electric field | 5.1 kV/cm (α = 1.5), 5.4 kV/cm (α = 1.8) |
| Cavity field / gradient | 6.67 T / 0 |
| Compression | 32.5 |

**The cathode field's unit is probably a misprint** (2026-12-30): 79 kV over 19.4 mm is already 4.1 kV/mm, so 5.1 and 5.4 must be kV/mm, not kV/cm.
The catalogue keeps the printed value. With kV/mm, adiabatic theory (p_perp = e E cos(phi)/B_gun, compressed 32.5 times) gives alpha 1.29 against 1.5;
alpha 1.5 needs 5.4 kV/mm, 5 percent more.

The magnetic field profile (Fig. 1) reuses an existing FZK 140 GHz cryostat:
cathode at z = 30 mm, cavity at z = 395 mm. α in the cavity varies little
across the emitter (Fig. 2: mean 1.50, 2 % spread at 36 A; 1.59, 5 % at
0 A), and α against cathode voltage is in Fig. 3.

**Cavity (Fig. 8, p. 12):** TE₋₂₈,₈ (minus = co-rotating in this paper's
notation), R = 16.89 mm; input downtaper 16 mm at 3.5°; flat section
12.5 mm; uptaper 15 mm at 4.5° (linear, as simulated); 4 mm parabolic
smoothing at the two corners of the flat section. Non-linear uptaper in the
real design, 99.8 % mode purity.

**Operating point (Table 3, p. 16):**

| Quantity | Value |
|---|---|
| Mode / frequency | TE₋₂₈,₈ / 170.004 GHz |
| Magnetic field | 6.67 T |
| Cathode voltage / beam current | 79 kV / 36 A |
| Voltage depression / beam energy | 5.6 kV / 73.4 keV |
| Cavity output power (before losses) | 1164 kW |
| Electronic efficiency | 44 % |
| RF efficiency (Gaussian beam at window) | 35.7 % (1016 kW) |
| Peak wall loading / total wall losses | 2.97 kW/cm² / 34 kW |
| Q diffractive / ohmic / total | 1220 / 41 555 / 1185 |
| Limiting current | 77 A |
| Normalised Gaussian length μ | 15 |
| 1 kV voltage change | Δf 6 MHz, ΔP/P 6.9 % |

Consistency (Claude): 1164 kW / (73.4 kV × 36 A) = 44.0 %, the electronic
efficiency; 1016 kW / (79 kV × 36 A) = 35.7 %, the RF efficiency. The
detuning is ω/Ω_c = 1.041 (cyclotron frequency 163.3 GHz at 73.4 keV), close
to W7-X's 1.045.

## Notes on the method

**N1. Mode selection with normalised variables (Sec. 4.1, pp. 9–12).** The
operating point is chosen in Danly & Temkin's variables
(F = 0.1, μ = 16, Δ_opt = 0.46, Eqs. 4–5; refs. [5, 6] are Kreischer et al.
1985 and Danly & Temkin 1986). Then every TE_m,p with 2 ≤ m ≤ 40,
2 ≤ p ≤ 12 is screened against the Table 1 limits at 73 kV (Fig. 7): wall
loading (Eq. 6), voltage depression (Eqs. 7–8), required beam current
(Eq. 9) and limiting current (Eq. 10). The p = 7 series would allow lower
voltage but has competitors too close in frequency; in the p = 8 series the
lowest m that passes is TE₂₈,₈. This is the "Design" capability of
MODEL.md §3.9 E2, done by hand.

**N2. Space-charge formulas with beam thickness (Eqs. 7, 8, 10).**
ΔV = 30 G I_b / β∥ and I_L = 1.707·10⁴ γ₀ [1 − (1 − β∥0²)^{1/3}]^{3/2} / G,
with G = (3/4)(Δ_b/R_b) + 2 ln(R_o/(R_b + Δ_b/2)) and beam thickness Δ_b =
four Larmor radii. For a thin beam G → 2 ln(R_o/R_b), which is Kern's
Eq. (2.24)/(2.25). For this beam (r_L = 0.12 mm) G = 1.383 against
2 ln 2 = 1.386, so the thickness correction is tiny.

**N3. α is the cavity value after depression.** The 73.4 keV beam energy is
"computed after voltage depression with ... α of its design value 1.5
inside the cavity" (p. 15). With that convention Claude reproduces both
published space-charge numbers: ΔV = 5.55 kV (β∥ = 0.269 in the cavity) and
I_L = 77.5 A (undepressed β∥0 = 0.300 at the same transverse momentum).
This resolved the open question in `NOTES_KERN_1996.md`.

**N4. Self-consistent cavity code (Sec. 4.2, Eq. 12).** Borie's code
(ref. [7], Int. J. Electronics 72, 1992): electron ensemble uniformly
distributed in azimuth, cutoff condition at the input, travelling-wave
condition at the output; electronic efficiency from the mean output γ, and
an independent RF efficiency from the Poynting flux at the output, which
"must be practically equal". **A good internal check for MUGS-3.**

**N5. Operating region (Figs. 9, 10, p. 14–15).** For a constant 1 MW, beam
energies 71–75 keV and fields 6.63–6.69 T meet all the limits; 69 keV fails
the I_L > 2 I_b rule and 75 keV the wall-loading limit. At 79 kV, 36 A the
efficiency against field (Fig. 10) shows the hard/soft excitation boundary
at 6.702 T; the operating point at 6.67 T is in the hard-excitation region,
reached during start-up because α and γ rise together with the cathode
voltage (diode gun).

**N6. Start currents and start-up (Sec. 4.3, Figs. 11, 12, pp. 16–18).**
Self-consistent start-current curves against cathode voltage at 6.67 T for
about a dozen modes (TE₂₉,₈, TE₂₈,₈, TE₂₇,₈, TE₂₅,₉, TE₃₁,₇, TE₃₀,₇, ...),
with the beam α following Fig. 3 and the current following a Child-type law
in the cathode voltage. Start-up simulation with a fixed-field multimode
code (Jödicke's, ref. [8]): TE₂₉,₈ starts first at 43 kV, TE₂₈,₈ takes over
at 65 kV and stays up to 79 kV. **Voltage overshoot to 83 kV (+4 kV)**
kills TE₂₈,₈ and lets TE₂₇,₈ start, and the tube stays in TE₂₇,₈ when the
voltage returns: hysteresis. Safe overshoot limit about 2.5 %. A ready-made
**R18 (start currents, M4) and C4 (start-up) benchmark**.

**N7. Depressed collector (Sec. 3, Eqs. 1–3, Figs. 4–6).** Recovery
efficiency η_c = q φ_c / Ē for a single stage; spent-beam energy
distribution after the TE₂₈,₈ interaction (10 % initial p⊥ spread) peaks
near 30–35 keV with a high-energy tail; collector potential limited to
−27 kV (lower would reflect electrons); η_c ≈ 65 %. System efficiency
η_sys = η_rf / (1 − η_c(1 − η_rf)) (Eq. 3): with η_rf = 36 %, 0.70 for an
ideal monoenergetic beam, 0.65 with the spread, back to 0.70 with a second
stage (η_c ≈ 76 %). **Eq. 3 is exactly the K0 bookkeeping MUGS plans** (MODEL.md
§0.7, §6); Fig. 4(d) is the kind of spent-beam distribution MUGS-3 will
produce.

**N8. Quasi-optical converter (Sec. 5).** Geometric-optics launcher design
(Möbius), shorter than a Denisov launcher: R_w = 20 mm, Brillouin angle
57.5°, caustic radius 9.32 mm, cut length 65.2 mm, total 200.4 mm; three
mirrors; 96 % Gaussian content. Post-v1 for MUGS.

**N9. Window (Sec. 6).** The 1995 bottleneck: no window could pass 1 MW CW.
Single-disc LN₂-cooled sapphire (Table 5: 0.4 MW Gaussian at 170 GHz,
0.85 MW annular), cryogenic sapphire at 20–30 K (about 2.3 MW at 170 GHz in
theory), distributed GA window, and CVD diamond as the future material
(Table 6). History now: CVD diamond became the standard (W7-X, TH1511).

## Gyrotron data in this source

Design only (not built as specified): EU 170 GHz / 1 MW / TE₂₈,₈ hollow
cavity, 1995. Data: gun geometry, field profile, cavity profile, operating
point, start currents, start-up, collector, launcher.
