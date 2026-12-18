# Notes on Avramides et al. 2012

**Citation key:** `avramides2012euridice`

K. A. Avramides, I. Gr. Pagonakis, C. T. Iatrou and J. L. Vomvoridis,
*EURIDICE: A code-package for gyrotron interaction simulations and cavity
design*, EPJ Web of Conferences 32, 04016 (2012), EC-17 workshop; open access
(CC BY 2.0) [@avramides2012euridice]. Six pages, an overview of the code
package from the National Technical University of Athens.

First pass: Nate, 2026-12-18 (no notes of his own). Points below from
discussion with Claude the same day.

**Context:** EURIDICE is the code family behind the TH1507U design numbers in
`reference.py` (1.9 MW, 43.2 percent, the gun-exit spreads)
[@avramidis_towards15mw]. The paper's illustrations use the 170 GHz, 2 MW EU
coaxial ITER gyrotron (TE₃₄,₁₉). Written in FORTRAN with MPI.

## 1. Six codes, mapped onto MUGS's cavity ladder

| EURIDICE code | What it does | MUGS equivalent (MODEL.md §3.5) |
|---|---|---|
| Design | first design step: suitable operating modes, beam parameters, operating point, cavity hints, from Danly and Temkin's normalised variables (ref. 10) under user constraints (space charge, gun, ohmic losses) | none (W7-X mode is given); post-v1 candidate |
| Coldcav | cold-cavity frequency, Q_diff, Q_ohm, field profile; higher axial harmonics; list of competing modes (fundamental and 2nd harmonic) with relative minimum start currents | C1 (`cavity.py`), same Vlasov boundary conditions (ref. 13) |
| Istart | start-current curves vs beam voltage or magnetic field, from the linearised (small-signal) equations, for given profiles and beam | none yet; Danly and Temkin Eq. 17 covers the Gaussian case [@danly1986generalized] |
| Self | steady-state, single-mode, self-consistent frequency, power and profile; stable and unstable equilibria | C3 (MUGS-3) |
| Inter | time-dependent, multi-mode, **fixed-field**; beam parameters can vary in time (adiabatic theory + Schottky emission, or tables) → start-up | C2 (MUGS-2) is its steady single-mode core |
| Evridiki | time-dependent, multi-mode, **self-consistent**; spectra by FFT; beam importable particle by particle from Ariadne++; B may vary in space and time | C4 (MUGS-4, post-v1) |

A production code package independently arrived at the same staging as MUGS.

## 2. The interaction model (Eqs. 1–5)

- Field: each TE mode n has a slowly varying complex axial profile Aₙ(ζ, τ)
  around a carrier frequency ωₙ, obeying a time-dependent wave equation with
  a beam source term Iₙ (Eqs. 1–2). Ohmic losses enter through a complex k⊥ₙ.
- Boundary conditions: radiation (zero reflection) at the carrier ωₙ at both
  ends (Eq. 3). Non-zero reflection is "planned".
- Electrons: equations for p⊥ (complex) and u∥ with a tapered guide field and
  two RF-magnetic terms (Eqs. 4–5):
  - hₙ = (k⊥ₙ r_L)² Ω₀/(γ ωₙ sₙ): the **axial** RF magnetic field;
  - εₙ = i(ωₙAₙ)⁻¹ ∂Aₙ/∂ζ: the **transverse** RF magnetic field.
- Spreads in energy, α and guiding-centre radius; random initial values
  possible.

## 3. The ladder of simplifications (p. 5)

| Condition | Drop | Leads to |
|---|---|---|
| weakly relativistic, v⊥/c ≪ 1 | axial RF magnetic field (\|hₙ\| ≪ 1); small-argument Bessel expansions | |
| near cutoff | transverse RF magnetic field (\|εₙ\| ≪ 1) | (Danly and Temkin, p. 6) |
| near cutoff + weak B taper | change of u∥ | |
| all of the above | change of β∥ | Danly and Temkin's Eqs. 13–14 |

This closes the open question in `NOTES_DANLY_TEMKIN.md` about the axial RF
magnetic field: it is the hₙ term, dropped for weakly relativistic beams.
Rough size for W7-X (Claude's estimate, unverified): near resonance
k⊥r_L ≈ sβ⊥ and Ω₀/(γωₙ) ≈ 1/s, so hₙ ≈ β⊥² ≈ 0.16 — smallish, not tiny.
How much it changes the efficiency has not been checked.

## 4. Assumptions (p. 5)

1. Static electric field and beam space charge **neglected** (Phaedra
   includes both [@pagonakis2025phaedra]: a real difference between codes).
2. The beam does not change the modes' transverse structure.
3. The resonator's axial non-uniformity is much weaker than the profile's.
4. Modes near cyclotron resonance: (ωₙ − sₙω₀)/ωₙ ≪ 1.
5. Slow-time-scale approximation.

Geometry limits (p. 2): cylindrically symmetric, smooth outer wall, tapers
below about 5°, independent TE modes (no TM modes, no mode conversion or
coupling), annular beam with radius ≫ Larmor radius. Coaxial cavities are
supported. Fundamental and 2nd harmonic verified; higher harmonics possible
but not verified.

## 5. Time-dependent algorithm and numerics (pp. 5–6)

Time-scale ordering T_cycl ≪ T_trans ≪ T_field ≪ T_param; the critical one is
**T_trans ≪ T_field** (the field barely changes while an electron crosses).
Loop (Fig. 2):

1. hold the fields Aₙ fixed;
2. integrate N_e electrons through the cavity (different phase, guiding
   centre, energy, α);
3. average to get the source terms Iₙ;
4. advance the fields by Δτ; repeat.

Electrons: second-order predictor–corrector (equivalent to RK2). Fields:
Crank–Nicolson finite differences (second order in time and space). A
"filled cavity" PIC-like variant that drops the critical inequality is in
progress.

## 6. Cost (p. 2)

A "heavy" multi-mode start-up run (900 electrons, 60 modes, 100 000 time
steps, 1000 space steps) takes about 24 h on 16 processors. Non-time-dependent
codes are "very short". A concrete reason C4 stays post-v1 and off the Pi.

## 7. Validation

Benchmarked against KIT's CAVITY (incl. SELFT), COAXIAL, TWANG and Ariadne++,
and "satisfactory agreement" with experiments. No accuracy numbers given.

## For MUGS

- **Ladder confirmed** (section 1); MODEL.md §3.9 records the mapping.
- **Numerics for C4:** the loop in section 5, RK2 electrons + Crank–Nicolson
  field (MODEL.md §3.9).
- **First coaxial source** for TODO "Future capabilities": EURIDICE with
  KIT's CHIMP eigenvalue code and the surface-impedance model for corrugated
  inserts (refs. 6–7).
- **Design and Istart gaps:** see MODEL.md §3.9 — start currents are cheap
  and added to M4 (PROJECT.md R18); mode selection is post-v1.

## Follow-ups

- [ ] Set `mugs_status` of `avramides2012euridice` to `fulltext` in Zotero.
- Possible next reads: Kartikeyan, Borie and Thumm, *Gyrotrons* (eq. 5.40,
  start current) [@kartikeyan2004gyrotrons]; Edgcombe (ed.), *Gyrotron
  Oscillators* (1993), ch. 3–4 (the slow-time-scale model; not in the
  bibliography yet).
