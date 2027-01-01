# Notes on Pagonakis et al. 2019: overview of recent progress in MIG theory and design

**Citation key:** `pagonakis2018overview`

I. Gr. Pagonakis, S. Alberti, K. Avramidis, F. Legrand, G. Gantenbein, J. Genoud, J.-P. Hogge, S. Illy,
Z. Ioannidis, P. Kalaria, B. Piosczyk, S. Ruess, T. Ruess, T. Rzesnicki, M.-Q. Tran, T.-M. Tran, M. Thumm,
I. Vomvoridis, J. Jelonnek, "Overview on recent progress in magnetron injection gun theory and design for high
power gyrotrons", *EPJ Web Conf.* 203, 04011 (2019; EC-20), doi:10.1051/epjconf/201920304011.
- **Licence:** CC BY 4.0: may be quoted with attribution.
- **Read in full 2027-01-01** through Guy (5 pages; Fig. 5 checked on the page image).
- Guns discussed: the EU 170 GHz, 1 MW conventional ITER gyrotron, the EU 170 GHz, 2 MW coaxial prototype and its
  refurbished version.

## What it reports

- **Codes in the EU:** Ariadne (finite elements, 2-D and 3-D, parallel, self-consistent), ESRAY/ESPIC (finite
  differences, 2-D, tracking and PIC), DAPHNE (finite elements, 2-D, self-consistent).
- **Trapping (summary of Pagonakis 2016, NOTES_PAGONAKIS_2016.md):** the two design criteria (no potential well;
  no adiabatically trapped secondary from the cathode surface) were applied to the refurbished 2 MW coaxial gun
  and the EU 1 MW conventional gun; both had excellent voltage stand-off and no trapping-related instability.
- **Emitter alignment:** in the EU 1 MW gun, a radial displacement of the emitter ring of +80 µm relative to the
  nose and the prolongator changes the pitch-factor distribution markedly, with long tails; tubes of identical
  design could then differ. Fix: anti-emissive coating on the two edge rims of the emitter, which suppresses the
  sensitivity (Fig. 3); first used in the EU on the new gun of the 170 GHz, 2 MW, 100 ms coaxial tube.
- **Temperature inhomogeneity:** emitter around 900 °C, temperature-limited. A ±15 °C azimuthal tolerance is
  modelled as J(φ) = J0 (1 + 0.5 cos nφ). 3-D runs of the EU 1 MW gun: the kinetic-energy spread rises from
  0.1 percent (ideal) to 2 percent for n = 1; Fig. 5 shows the energy varying with azimuth by about ±1.7 keV
  (n = 1), ±1.1 (n = 2), ±0.7 (n = 4) and ±0.35 keV (n = 8) around about 69.6 keV (read off the figure).
  Preliminary single- and multimode cavity runs show little effect on mode excitation, stability or efficiency.

## MUGS checks

- **Does ±15 °C give ±50 percent current density?** Richardson–Dushman gives dJ/J = (2 + W/kT) dT/T. At 900 °C
  and an effective work function of 1.8–2.2 eV, ±15 °C gives ±25–30 percent; ±50 percent needs about ±25–30 °C.
  So the 0.5 amplitude looks conservative by about a factor of two, unless the effective work function or the
  Schottky term is larger than assumed here. The paper says only that it "approximates" ±15 °C.
- **Why the energy ripple falls with n:** if the ripple is the beam's own space-charge potential following the
  local current, a thin ring with a cos nφ charge modulation inside a conducting wall gives a potential ripple,
  relative to the mean depression, of ε (1 − (b/a)^{2n}) / (2n ln(a/b)). For b/a of 0.40–0.46 the ratios to n = 1
  are 1 : 0.58–0.61 : 0.30–0.32 : 0.15–0.16 for n = 1, 2, 4, 8, against about 1 : 0.63 : 0.40 : 0.20 read off
  Fig. 5. The falling trend matches; the higher harmonics come out somewhat above the thin-ring estimate. The n = 1
  amplitude (1.7 keV at ε 0.5) would imply a mean depression of about 6.5–7.5 keV, plausible for this tube but not
  checked against a catalogue entry (the EU 1 MW TE32,9 tube is not in the catalogue). Rough: figure reading and
  an assumed b/a.
- For MUGS the practical point: a realistic energy spread of up to 2 percent from emission non-uniformity is
  something MUGS-3 can take as an input (energy spread) if a sensitivity run is wanted.

## Status

Read in full: `mugs_status` fulltext.
