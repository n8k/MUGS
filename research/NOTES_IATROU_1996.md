# Notes on Iatrou 1996: mode-selective properties of coaxial gyrotron resonators

**Citation key:** `iatrou1996modeselective`

C. T. Iatrou (FZK), "Mode selective properties of coaxial gyrotron resonators",
*IEEE Trans. Plasma Sci.* 24(3), 596–605 (1996), doi:10.1109/27.532942.
- **Licence:** IEEE, all rights reserved. Paraphrased, numbers only; no figure copied.
- **Read in full:** 10 pages, 2027-01-01; pp. 4–6 read as images (Eqs. 9–20, Figs. 3–6).
- Companion to [@iatrou1996corrugated] (the surface-impedance eigenvalue equation); the paper
  behind the Q and loading formulas in Avramides et al. 2004 (NOTES_AVRAMIDES_2004.md), which
  corrects a misprint in its Eq. 9.

## What the paper does

Worked example throughout: TE31,17 at 165 GHz (the FZK 1.5 MW coaxial tube then in design,
catalogue `kit-coax-165`), cavity length 22 mm, assumed Q_dif 3000, copper 5.7e7 S/m.

- **Model (Sect. II):** surface-impedance model for N slots with s < πR_i/m; fields in the slots
  as part of a rectangular TE10 mode, so the normalisation includes the energy in the slots.
- **Ohmic Q and loading of a corrugated insert (Sect. III, Eqs. 9–15):** stored energy with
  the slot term; losses on the slot bottoms, tops, side walls and the outer wall; peak loading
  on the outer wall (Eq. 12) and on the slot top, sides and bottom (Eqs. 13–15). Most of the
  insert's loss is on the slot bottoms and sides. Fig. 3: insert loading rises steeply as C
  falls (maximum near the mode's caustic); at C about 3.7 it is acceptable.
- **Diffractive Q with a tapered insert (Sect. IV):** a mode-dependent equivalent hollow cavity
  with the same cutoff along z (Eq. 16), wall angle tan θ_w = (C0²/χ0)(dχ/dC) tan θ_i (Eq. 17).
  A down-tapered insert gives modes with dχ/dC > 0 a down-tapered equivalent wall, so higher Q,
  and the reverse for dχ/dC < 0. A fit to numerical (Vlasov) results:
  Q_irr/Q_reg = (1 − τ/τ0)³ (0.42 e^{−1.67τ} + 0.58 e^{−0.36τ}) (Eq. 20), within 10 percent,
  with τ the irregularity parameter (Eq. 19) and τ0 set by the output taper (12.3 and 28.8 shown).
- **Configurations compared (Sect. V, Figs. 7–9, C0 = 3.70):**
  - smooth straight insert: the start-current spectrum is barely changed from the hollow cavity;
  - smooth insert up-tapered +1°: volume modes with dχ/dC < 0 gain diffractive Q, their total Q
    then set by ohmic Q (about 50 000), a factor 15 above the operating mode: worse;
  - smooth insert down-tapered −1°: volume modes with dχ/dC > 0 reach Q_dif 10 000–20 000, total
    8000–15 000, 3–5 times the operating mode: still worse;
  - resistive insert (1e4 S/m), up-tapered +1°, C 3.99: works except the next-radial-index
    modes (insert loading 0.5 kW/cm² for the operating mode); heat removal is the question;
  - **corrugated insert down-tapered −1°, 14.8 mm diameter (C 3.70), 72 slots 0.38 mm deep,
    slot = dam:** only the azimuthal neighbours of TE31,17 remain. "Surface modes" (e.g. TE40,12)
    have high Q_dif but ohmic Q about 1000 and almost no field at the beam, so no threat.
- **Temperature:** copper at 300 °C is 2.4e7 S/m; with a roughness factor of 1.3 the ohmic Q
  halves.
- **Second-harmonic competitors (Sect. VI, Figs. 11–13):** a depth of λ0/4 (0.45 mm) is λ/2 for
  modes at twice the eigenvalue (TE52,36 near χ 185), so the insert looks smooth to them and
  they can gain Q_dif and start at the second harmonic. Reducing the depth to 0.38 mm (about
  λ0/5) brings them back to the operating mode's start current. For such modes N = 72 slots is
  not enough for the impedance model; the mode-coupling model (Li and Li 1991) shows TE52,36
  partly converting to TE−20,p. The same effect could be used on purpose for second-harmonic
  operation (the idea Avramides 2004 develops).

## MUGS check (2027-01-01)

Cavity: R_0 from χ'31,17 = 94.616 at 165 GHz, 27.361 mm; insert 7.395 mm (C 3.70; paper 14.8 mm
diameter); midsection 22 mm with guessed 3° tapers (15 mm in, 20 mm out) and no rounding, since the
paper gives only the length. Smooth insert tapered ±1° about the midsection centre
(`coax.CoaxCavity`, `coax.insert_profile`).

| Mode | dχ/dC at 3.7 (MUGS) | Q_dif, down −1°, relative to TE31,17 | up +1° | straight | Paper (Fig. 6, text) |
|---|---|---|---|---|---|
| TE31,17 | 0.05 | 1 (Q 4239) | 1 (3698) | 1 (3968) | – |
| TE29,18 | 0.53 | 2.02 | 0.58 | 1.01 | about 2 (down) |
| TE26,19 | 0.79 | 2.87 | 0.53 | 0.98 | about 3 (down) |
| TE24,20 | −2.28 | 0.20 | 1.16 | 1.03 | well below 1 (down) |
| TE30,17 | 0.11 | 1.04 | 0.90 | 0.97 | about 1 |
| TE33,16 | 0.00 | 0.92 | 1.05 | 0.98 | about 1 |

- MUGS's coaxial solver reproduces the paper's "two and three times" for TE29,18 and TE26,19 with
  a −1° insert, and the drop for the negative-slope TE24,20. The straight insert changes Q by
  about 3 percent, as the paper says. These are ratios, so the guessed tapers matter little.
- **Eq. 20 not checked:** with Eq. 19 as printed (τ = χ_w L³ tan θ_w / (π² R_w³)) this cavity
  gives |τ| below 0.01, far from the range of Fig. 5 (−1.5 to 1.5), so the normalisation of L
  or R in Eq. 19 must differ from my reading (the source, Zapevalov and Malygin 1983, is not in
  hand). Not needed: MUGS solves the z-varying eigenvalue directly.
- **Bearing on the coaxial Q question:** the relative Q behaviour with insert taper is right in
  MUGS, so the absolute offsets against Peponis 2023 (+19 percent) and Feuerstein 2026 are
  more likely geometry details (tapers, roundings, the downtaper corner) than the insert model.
  The paper's Q_dif 3000 for TE31,17 is an assumption for the loading example, not a cavity
  result, so it is no test of absolute Q.

## For MUGS

- Ohmic Q and peak loading of a corrugated insert (Eqs. 9–15, with Avramides 2004's correction)
  are what `coax` would need for ohmic losses and insert loading; not built yet (TODO already
  lists coaxial ohmic Q).
- The design numbers for the 165 GHz insert (C 3.70, 14.8 mm, 72 slots, 0.38 mm, −1°) are added
  to the `kit-coax-165` cavity note as a design study; whether the built tube used them is not
  stated here.
- Second-harmonic competitors in corrugated coaxial cavities (depth near λ0/4) are a P3-type
  check once the chain takes n = 2.
