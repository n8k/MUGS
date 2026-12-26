# Gantenbein et al. 2010 — parasitic RF oscillations in MW gyrotrons

**Citation key:** `gantenbein2010parasitic`

G. Gantenbein, G. Dammertz, J. Flamm, S. Illy, S. Kern, G. Latsas,
B. Piosczyk, T. Rzesnicki, A. Samartsev, A. Schlaich, M. Thumm, I. Tigelis,
"Experimental Investigations and Analysis of Parasitic RF Oscillations in
High-Power Gyrotrons," *IEEE Trans. Plasma Sci.* 38(6), 1168–1177 (2010),
doi 10.1109/TPS.2010.2041366. Read in full 2026-12-25. IEEE, all rights
reserved: paraphrased; table values used as data; figures not reproduced.

## Why it matters for MUGS

This is the peer-reviewed account of the beam-tunnel parasitics that limited
the W7-X series tubes (`th1507`), named as "to read" in docs/MODEL.md. It
gives the mechanism, the geometry used to model it, and the fix (corrugated
copper rings) that later W7-X and EU tubes carry.

## The W7-X problem (Section II)

- The TH1507 beam tunnel is the usual stack of copper and lossy ceramic (BeO)
  rings in the compression zone. Parasitics in the W7-X series tubes sat at
  **120–130 GHz**, weak (beam-tunnel calorimetry: roughly 1–5 kW against
  1 MW out) but enough to force operation at lower efficiency and power to
  keep the design mode over long pulses.
- Opened series tubes showed cracked ceramic rings, worst near the cavity;
  local cyclotron frequencies there match the parasitic frequencies. Not all
  series tubes had the problem: the design was "just at the limit" of
  exciting it.
- The EU 2 MW 170 GHz coaxial pre-prototype (`fzk-coax-170`) with a similar
  tunnel showed a weaker parasitic at about 159 GHz.

## Model (Sections III, VI)

- FISHBONE (small-signal, full-wave, azimuthally symmetric periodic
  structures; Latsas et al. 2009). Simplified periodic geometry averaged over
  the last four sections near the cavity (Table I): inner radius a 16.2 mm,
  outer D 23.8 mm, ceramic thickness b 1.9 mm, period L 6.4 mm, ceramic
  permittivity 25 − j1.0.
- TM modes are strongly damped by the ceramic; asymmetric modes grow
  slowly; **symmetric TE0,p modes are the danger**: their fields barely
  enter the ceramic, so they behave like smooth-waveguide modes and are not
  damped.
- Brillouin-diagram method: compute the local beam line
  ω − k_z v_z = Ω_c (Ω_c ≈ 2π·28 GHz·B/γ) at a trial position z, place each
  measured frequency on it to get k_z, and choose z where the points fall on
  one waveguide hyperbola. This locates the parasitic.

## Experiment (Sections IV–VIII)

KIT's modular step-tunable short-pulse D-band gyrotron (105–143 GHz; e.g.
TE22,8 at 140 GHz; typically 80 kV, 40 A, up to 60 A). Not in the catalogue.

- With the symmetric reference tunnel, parasitics appeared with lower output
  and efficiency and more stray radiation. Parasitic frequencies move much
  more with voltage and field than cavity modes do.
- The ~115 GHz parasitic fits a **TE0,12 gyro-backward wave at the tunnel
  exit** (z about 349–356 mm from the emitter). Backward waves extend towards
  the gun, which explains damage below that point. A second at ~129 GHz is
  TE0,13.
- Table II, FISHBONE at a = 16.06 mm against measurement (TE0,12):

| Cavity mode | U_cath | Measured | Simulated |
|---|---|---|---|
| TE20,7 | 76.3 kV | 115.38 GHz | 115.37 GHz |
| TE20,7 | 83.7 kV | 115.10 GHz | 115.10 GHz |
| TE22,7 | 75.7 kV | 116.79 GHz | 116.77 GHz |
| TE22,7 | 81.3 kV | 116.24 GHz | 116.28 GHz |

  (z was fitted within 1.5 mm of the Brillouin estimate, so the agreement is
  partly by construction.)
- **Fix:** irregular corrugations about λ/4 deep in the copper rings, varied
  in number, width and period, with ring diameters decreasing monotonically.
  This breaks azimuthal symmetry and longitudinal periodicity, so the ceramic
  damps TE0,p too. After the change, no beam-tunnel parasitics up to 60 A,
  and power rose with voltage as normal. The same tunnel on the coaxial
  pre-prototype removed its parasitic and gave 2.2 MW at 30 percent without
  depression (rzesnicki2010record). The corrugated structure cannot yet be
  simulated.
- **Remaining 135 GHz line** with TE22,8 at 140 GHz: not a tunnel mode. It
  fits a hyperbola with cutoff 129.35 GHz at z = 480 mm in the uptaper
  (radius 19.28 mm) once the lower γ after the cavity is used. The authors
  suggest a frequency-shifting gyroklystron/gyrotwystron interaction: the
  cavity mode bunches the beam, and the same m = 22 mode, further up the
  taper, takes residual energy at the lower local cyclotron frequency. It is
  weak, distinct from after-cavity interaction (ACI, same frequency as the
  cavity), and proposed as a code-validation case.
- LF (tens of MHz) oscillations sometimes modulated the cavity frequency, and
  sometimes suppressed the RF parasitics.

## MUGS checks (2026-12-25)

- TE0,p cutoffs at a = 16.06 mm (zeros of J0'): TE0,12 (χ 38.475)
  114.31 GHz, TE0,13 (χ 41.617) 123.64 GHz. The measured
  TE0,12 lines (115.1–116.8 GHz) sit just above cutoff, as a backward-wave
  interaction near cutoff should. TE0,13 at 129 GHz would need a radius near
  15.4 mm, i.e. a different position in the tapered tunnel (not checked).
- After-cavity line: cutoff 129.35 GHz at r = 19.28 mm means χ = 52.27.
  TE22,8 has χ 52.66 (130.32 GHz at that radius); TE19,9 52.26. Both are in
  the paper's 52–54 list; the authors pick TE22,8 because it is the cavity
  mode.

## What MUGS takes from it

- MODEL.md's open question on W7-X beam-tunnel parasitics: mechanism and a
  simplified geometry now known (Table I above); the full tunnel profile is
  still unpublished.
- A screening rule for a future beam-tunnel check (T2): symmetric TE0,p
  backward waves near cutoff at the tunnel exit, where B is close to the
  cavity field.
- The uptaper "gyrotwystron" line is a test case for MUGS-4 if the uptaper
  field profile and B(z) are modelled (needs the D-band tube's geometry,
  not published here).
- Leads (docs/inbox): Latsas et al. 2009 (FISHBONE), Sinitsyn and Nusinovich
  2009 (after-cavity interaction), Yan, Antonsen and Nusinovich 2008 (LF
  space-charge oscillations).
