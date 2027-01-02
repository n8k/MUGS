# Catalogue presets (R20)

**Citation keys:** `dammertz_w7x_kit`, `iatrou1995iterfeasibility`, `kalaria2016demo236`, `anderson2004psfc`, `choi2006v2005`, `kern1996coaxial`, `rzesnicki2007fzka7299`, `piosczyk2006fec`, `franck2017coaxdemo` (the presets' default sources; per-field keys in data/gyrotrons.toml)

`src/mugs/catalogue.py` turns an entry of `data/gyrotrons.toml` into chain
inputs (`preset(id)`), each marked **published** (citation key), **derived**
(the formula, from published fields) or **assumed** (a stated default).
`complete_presets()` lists the entries with everything at the cavity
published; today exactly the nine of PROJECT.md M7 (2) (sixteen since: `fzk-coax-165` added 2027-01-01, `fzk-140-te22-6` and `bveri-140-te22-6` and `kit-dband-140-te22-8` 2027-01-02). Chain 0.6.3,
2026-12-24 (ted-coax-170-2mw: chain 0.6.4; re-run with chain 0.8.1 and its
published wall loss factor 1.7, 2026-12-25).

## Rules

| Input | Published when | Otherwise |
|---|---|---|
| voltage | `accelerating_voltage_v`, or `cathode_voltage_v` (body at ground; + `body_voltage_v` when given) | from `beam_energy_ev` + depression |
| space-charge depression | `voltage_depression_v` | voltage − `beam_energy_ev`; else `beam.space_charge_depression` (coaxial form with an insert) |
| pitch factor | convention "cavity, after depression" | "undepressed": converted at constant p⊥ (`beam.alpha_after_depression`); unstated: taken as after depression, **assumed**, with the other reading in `Preset.alternatives` |
| velocity spread | `beta_perp_spread_rms` | `alpha_spread` / (1 + α²); else 0 (cold, assumed) |
| gun field | `b_gun_t` | B / `compression`; else B / 24 (R20) |
| cathode-to-cavity distance | field | 350 mm (W7-X's, assumed) |
| cavity | radius, length, both tapers' angles and lengths (roundings 0 if absent, assumed), or `cavity_profile_table` + radius | refused |
| insert | radius, `insert_taper_deg`, `insert_groove_depth_m`, and `insert_groove_fraction` or count × width / (2π R_i) | refused |
| window | a diamond disc's `window_thickness_m` | diamond, the half-wavelength multiple nearest 1.80 mm at the operating frequency (a non-diamond published window is not modelled: assumed diamond) |
| cavity field | `b_cavity_t` | where MUGS has no steady state there: a field on MUGS's own branch (`OPEN_FIELD_T`, assumed; both MIT tubes 4.41 T, fzk-coax-170 6.70 T) |
| converter loss, stray | — | 0 for axial output (`output_coupling`, derived: no internal converter); else the TH1507 prototype's (assumed) |
| Gaussian content | `gaussian_content` | the TH1507 prototype's (assumed) |
| collector depression | `body_voltage_v` | 0: the run reports the highest depression without reflected electrons |

## Results (chain 0.6.3; presets with a velocity spread re-run with chain 0.7.0)

"At entry" is the catalogue's operating field; "best" is the branch maximum
over B (what an operator would tune to). Generated RF power P_rf, electronic
efficiency η_el, output power after converter and window P_out. The P_out of the
three axial-output tubes (both MIT tubes, fzk-coax-140) still includes the
TH1507 converter's 3.8 percent loss, which the presets no longer apply
(2026-12-26).

| Preset | Cold f, Q | At entry: P_rf, η_el | Best: B, P_rf, η_el, P_out | Alpha read before depression: best P_rf | Published |
|---|---|---|---|---|---|
| th1507 | 140.201 GHz, 854 | 0.955 MW, 0.317 | 5.537 T, 1.059 MW, 0.352, 1.006 MW | 1.273 MW | Q 855; 1 MW, η_el 0.35 (M6) |
| eu170-1995 | 170.017 GHz, 979 | 1.119 MW, 0.424 | 6.670 T, 1.119 MW, 0.424, 1.061 MW | (convention stated) | Q 1220; 1.164 MW at the cavity exit, η_el 0.44, 1.016 MW out |
| kit-demo-236 | 236.028 GHz, 1428 | 0.943 MW, 0.360 | 9.148 T, 0.974 MW, 0.371, 0.917 MW | 1.162 MW | Q 1443; 0.92 MW with spreads, 0.96 MW ideal beam, η 0.36 |
| mit-110-te22-6 | 110.082 GHz, 924 | none at 4.3 T | 4.405 T, 1.643 MW, 0.453, 1.553 MW | 1.791 MW | 110.08 GHz, Q 935; measured 1.4 MW at 4.36 T |
| mit-110-te22-6-v2005 | 110.074 GHz, 833 | none at 4.3 T | 4.404 T, 1.682 MW, 0.464, 1.589 MW | 1.827 MW | 110.069 GHz, Q 837; MAGY 1.62 MW, measured 1.67 MW |
| fzk-coax-140 | 139.954 GHz, 1648 | 1.520 MW, 0.356 | 5.590 T, 1.741 MW, 0.408, 1.654 MW | 1.776 MW | 139.96 GHz; single-mode 1.72 MW, 0.401; multimode at 5.62 T 1.67 MW, 0.380 |
| fzk-coax-170 | 169.988 GHz, 1646 | none at 6.67 T (start current 96 A) | 6.694 T, 2.610 MW, 0.454, 2.479 MW | 2.751 MW | 170.024 GHz, Q 1662; Rześnicki Fig. 3.15b about 2.6 MW at 6.716 T |
| ted-coax-170-2mw | 169.988 GHz, 1646 | 1.874 MW, 0.287; 1.760 MW out, 42.7 percent total at 35 kV; wall 43.9 kW | 6.797 T, 2.852 MW, 0.436, 2.685 MW | 2.965 MW | 2 MW out, above 45 percent total (design, Piosczyk 2006) |
| kit-demo-238 | 237.430 GHz, 2837 | 1.797 MW, 0.303 | 9.531 T, 2.233 MW, 0.377, 2.117 MW | (convention stated) | 1.9 MW, η_el 0.33 (multimode) |
| fzk-coax-165 (chain 0.9.7, 2027-01-01) | 164.976 GHz, 3061 | 1.232 MW, 0.286 | 6.628 T, 1.233 MW, 0.287, 1.207 MW | 1.274 MW | 164.976 GHz, Q 3010; measured 1.17 MW out, η_el 29.2 percent (with 7 percent loss); design 1.46 MW RF, η_el 0.406 (MUGS re-run 1.454 MW at the cavity exit) |
| fzk-140-te22-6 (chain 0.9.7, 2027-01-02) | 140.001 GHz, 1042 | 1.213 MW, 0.408 | 5.470 T, 0.479 electronic, 1.348 MW | - | Q 1000, 1 MW nominal; measured about 1 MW at 81.2 kV, 47 A, 5.49 T (MUGS 1.42 MW there) |
| bveri-140-te22-6 (chain 0.9.7, 2027-01-02) | 140.169 GHz, 1321 | 0.374 MW, 0.208 | 5.418 T, 0.398 electronic, 0.701 MW | - | Q 1286 (CST), 140.2 GHz; measured 0.43 MW at this point (MUGS 0.364 MW out) |
| kit-dband-140-te22-8 (chain 0.9.7, 2027-01-02) | 140.046 GHz, 1235 | 1.498 MW, 0.422 | 5.594 T, 1.412 MW out | - | Q 1240, 140.05 GHz hot (MUGS 140.048), 1.40 MW at the uptaper's end, 0.412 (EURIDICE); measured 1.15 MW at 76 kV, 45 A (MUGS 1.35 MW at its best field) |

- Every published input is the catalogue's; W7-X's preset is identical to
  `w7x_params()` (test), so the M6 numbers stand.
- **MIT at 4.3 T:** the design table's field; MUGS finds no steady state
  there. Its branch maximum is at 4.40 T (the measured best point was 4.36 T),
  and the power is reported there.
- **Pitch-factor reading:** for the tubes whose convention is unstated,
  reading alpha before the depression adds 2 to 20 percent of generated power
  (W7-X +20 percent, MIT +10 percent, FZK +2 to +6 percent, Kalaria
  +22 percent). mugs-web will show both readings (R21).
- **EU 2 MW industrial prototype (ted-coax-170-2mw):** the pre-prototype's
  cavity (Piosczyk 2006: same cavity, launcher and mirrors) at the full design
  point, 90 kV and 6.87 T, with the published 35 kV collector voltage. At the
  design field MUGS is 12 percent below the design output and 2.4 points below
  its total efficiency; the branch maximum is 1.1 percent lower in field, where
  the output exceeds the design (as for the pre-prototype, whose best field is
  above its entered one). No measured 2 MW result for this tube is in the
  catalogue yet.
  **Wall loss (2026-12-25, chain 0.8.1):** Piosczyk 2006 gives 1.7 kW/cm2 peak
  for Glidcop with roughness against 1 kW/cm2 for ideal copper, so the preset
  carries `wall_loss_factor` 1.7, the first published one. At the design field
  MUGS puts 43.9 kW into the wall with 1.874 MW generated (ideal copper:
  25.9 kW); the paper's 45 kW is at the 2 MW design point (about 2.1 MW
  generated), so MUGS is within about 10 percent, and ideal copper would be
  about 40 percent low. Output at the branch maximum 2.716 to 2.685 MW.
- **MIT spread (2026-12-24):** Anderson's 2.5 percent is
  delta v_perp / v_perp (anderson2004psfc p. 4), now `beta_perp_spread_rms`
  (it was filed as an alpha spread, 0.0085 in v_perp). Its row above is
  re-run with 0.025: best power 1.657 to 1.653 MW, the before-depression
  reading 1.827 to 1.801 MW.
- **Spread as a Gaussian in alpha (chain 0.7.0, 2026-12-25):** the six
  presets with a spread (eu170-1995, kit-demo-236, mit-110-te22-6,
  fzk-coax-140, fzk-coax-170, kit-demo-238) re-run. Kalaria's tube now gives
  0.917 MW out, her 0.92 MW "with spreads" (was 0.940); the others move by
  0.1–2 percent (`research/NOTES_SPREAD.md`).
- **Kalaria (kit-demo-236):** only the cavity energy (61 keV) is published,
  so the voltage is derived as 61 kV + 7.67 kV of space charge. Output and
  total efficiencies use that voltage.
- **Iatrou (eu170-1995):** cold Q 979 against 1220; the paper's smoothing
  convention is unclear (research/NOTES_IATROU_1995.md). The power still
  lands within 4 percent of the paper's cavity output (1.12 against 1.16 MW).
