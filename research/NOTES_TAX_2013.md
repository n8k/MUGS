# Tax et al. 2013 — measured start-up scenario of the MIT 1.5 MW, 110 GHz gyrotron

**Citation key:** `tax2013startup`

D. S. Tax, O. V. Sinitsyn, W. C. Guss, G. S. Nusinovich, M. A. Shapiro,
R. J. Temkin, "Experimental Study of the Start-Up Scenario of a 1.5 MW,
110 GHz Gyrotron," MIT PSFC report PSFC/JA-12-59 (January 2013), the
accepted manuscript of the IEEE Trans. Plasma Sci. paper (2013; volume, pages
and DOI to verify). Read in full 2026-12-26 (11 pages). The report allows
reproduction by or for the U.S. government; the journal version is IEEE
copyright, so paraphrased; digitised values are data.

## Why it matters for MUGS

The only measured start-up scenario (modes excited during the voltage rise)
of a MW tube we have, on the tube MUGS already models: MUGS-4 P3 step 4 ("one
published start-up scenario"). It also bears on the MIT field-offset item and
on the axial-mode lobe order (NOTES_TORREZAN_2010.md).

## Setup

- MIT 110 GHz tube with the V-2005 cavity (ref. [25] = choi2006v2005) and a
  new smooth-mirror internal converter; diode MIG, nominal 96 kV, 40 A,
  beam radius 1.01 cm, α 1.4, B0 4.38 T; Q_D about 1000 (fill time about
  1 ns); 6.99 mm quartz window; 96 percent Gaussian.
- Table II cutoffs: TE21,6 107.001, TE22,6 109.941, TE23,6 112.876 GHz. MUGS
  check: all three give R = 19.800 mm (zeros of J′m), the `mit-110-te22-6-v2005`
  radius.
- **Cavity field measured only to about ±1 percent** (Section IV); the MAGY
  runs were scanned over a small field range to match.
- Temperature-limited cathode: beam current about 31 A at 50 kV rising
  linearly to 42 A at 96 kV; alpha about 0.7 at 50 kV rising adiabatically to
  1.4 at 96 kV (gun simulations, rough probe measurements).
- Mode map at 96.7 kV, 42 A (Fig. 2, B0 4.2–4.55 T, Bgun 0.17–0.21 T): all
  modes q = 1; similar to the earlier converter's map, with slightly larger
  TE19,7 and TE20,7 regions. Not digitised (choi2005iter120 has the V-2003
  and V-2005 maps).

## Results (digitised: data/reference/tax2013_startup.csv)

Flat-top method (voltage set per shot, gun field fixed), checked against the
time-gated method (Fig. 6) and a wavemeter (Figs. 7–8):

- **High-power point, B0 4.38 T, Bgun 0.184 T (Fig. 4):** oscillation from
  47 kV (about 5 kW at 109.03 GHz); a power minimum at 53 kV (600 W); the
  frequency falls by more than 1 GHz to 107.76 GHz at 69 kV (30 kW); at
  71 kV a power minimum and a jump to 110.22 GHz; then TE22,6,1 to 1.2 MW at
  96 kV with about 100 MHz of pulling.
- **Stable point, B0 4.45 T, Bgun 0.193 T (Fig. 5):** from 57 kV (1.5 kW at
  108.80 GHz); at 61 kV a jump to 110.71 GHz; 21 kW peak near 73 kV; a minimum
  near 81 kV with no frequency jump; then 600 kW at 96 kV, 110.12 GHz.
- **Mode identification** (output-beam patterns with Surf3d/LOT/SCATTER,
  uncoupled dispersion, kz ≈ qπ/L): the low-voltage modes are **backward
  waves far from cutoff**: TE21,6,4 first at both points, then TE21,6,3
  (52–69 kV) at 4.38 T, and TE22,6,2 (about 61–81 kV) at 4.45 T, before
  TE22,6,1. Counter-rotating p = 7 modes are excluded by the beam patterns.
  First observation of backward-wave high-order axial modes in a MW tube.
- An earlier MAGY start-up study (Nusinovich et al. 2006, triplet near
  cutoff, stepped voltage) predicted TE23,6 during the rise; none was seen.
  Single-mode MAGY with a voltage ramp reproduces the TE21,6,q tuning slope
  of Fig. 12 with a small frequency offset, and powers of 200 W–30 kW against
  3–30 kW measured. Full multimode time-dependent runs: not done.

## What MUGS takes from it

- **P3 step 4 test case:** voltage 40/47 → 96 kV, current and alpha as
  above, the two fields; observable: frequency and power against voltage,
  mode sequence. Needs modes far from cutoff (higher q) in the mode list,
  as the paper stresses for MAGY.
- **MIT field offset:** the experiment's field is uncertain by about
  ±1 percent, which covers the 0.9 percent gap between MUGS-3's branch end
  and the measured edge. It does not explain a MUGS–MAGY difference at the
  same nominal field.
- **Axial-mode lobe order:** at low voltage the MIT tube oscillates in
  backward-wave q ≥ 2 modes, as the Torrezan thesis found for the 330 GHz
  tube and unlike MUGS-2's forward-wave lobes (TODO, phase convention).
