# Notes on Hogge et al. 2019

**Citation key:** `hogge2019tcvmw`

J.-P. Hogge, S. Alberti, K. A. Avramidis et al. (29 authors, SPC, KIT, CNR,
F4E, Thales), *Megawatt power generation of the dual-frequency gyrotron for
TCV at 84 and 126 GHz, in long pulses*. Four-page paper for the RFPPC 2019
conference (file "RFPPC-2019_Hogge_4pages_V6"). No licence stated, so these
notes paraphrase. Read by Claude 2026-12-21; text plus the numbers printed
in the Fig. 2 plot labels.

## What it adds to Alberti et al. 2019

Same tube, same test campaign and the same Table 1 numbers as
`alberti2019tcvlong`, but with more detail:

- **TE17,5 at 84 GHz is confirmed.** Table 1 and the abstract both say
  TE+17,5, so TE17,6 in Alberti's table is a typo. Physics agrees: in the
  20.54 mm cavity, TE17,5 cuts off at 83.5 GHz and TE17,6 would cut off at
  91.7 GHz (Claude).
- **'+' means co-rotating** in this group's notation. The paper calls TE+25,7
  co-rotating and TE−23,8 counter-rotating. That is the opposite sign
  convention from Kern and Rześnicki, where TE− is co-rotating. Always check
  the convention per source.
- **Geometry from the simulation plot labels** (Fig. 2c, f):
  - wall radius 20.54 mm and beam radius 10.6 mm, the same at both
    frequencies;
  - 3.27 T at 84 GHz and 4.96 T at 126 GHz;
  - beam energy = cathode voltage − 2 kV.

  The caustics are 9.72 mm (TE17,5) and 9.87 mm (TE26,7), so the beam sits
  about 0.8 mm outside them. Still no taper angles or cavity length, so MUGS
  cannot solve this cavity yet.
- **Pulse length.** 1.1 s at 84 GHz and 1.2 s at 126 GHz, against 2 s
  design. The limits were:
  - at 84 GHz, outgassing in the matching optics from stray radiation;
  - at 126 GHz, ripple on the anode voltage causing mode loss.
- **Power against voltage** (Fig. 2a, d). Lowering the cathode voltage by
  8–9 kV cuts power by 60–65 % while staying in the mode.
  - Mode jumps at 79 kV (84 GHz) and 82 kV (126 GHz) cathode voltage, as
    the monomode code TWANG predicts.
  - Power is fairly insensitive to the anode voltage.
- **Start-up** (Fig. 3). During the slow (about 20 ms) anode-voltage ramp,
  the authors computed time-dependent start currents from the changing
  pitch factor:
  - The co-rotating neighbour TE+25,7 (123.37 GHz) can start from about
    10 ms and the nominal TE+26,7 from about 15 ms.
  - The measured spectrogram shows exactly that order, with TE26,7 taking
    over through mode competition.
  - Before the beam radius was optimised, a counter-rotating TE−23,8 at
    125.75 GHz appeared for a few ms, with outgassing.
- **Efficiency.** The abstract gives 32 % and 34 % electronic efficiency;
  Table 1 gives 35 % and 36 %. That is a discrepancy inside the paper. The
  catalogue keeps the table values.
- **Other details:**
  - The collector sweep at 7 Hz, amplitude-modulated at 2 Hz, flattened
    the collector temperature (122 °C maximum).
  - The window thickness is an integer number of half-wavelengths at both
    frequencies.

## Why it matters for MUGS

The start-up case is a clean, small validation target for C4 (mode
competition). The inputs are:

- two modes;
- a known wall and beam radius;
- a voltage ramp with pitch factor against time;
- a measured order of appearance.

It only needs start-current curves against time, not a full multimode
time-dependent code. The missing piece is the cavity's length and tapers.
The first place to look is Genoud et al. 2016, *Novel linear analysis for a
gyrotron oscillator based on a spectral approach* (Phys. Plasmas 23, 043101,
doi:10.1063/1.4945611). It is the paper cited for TWANG, open access on MIT
DSpace and EPFL Infoscience, and added to the inbox as `genoud2016linspec`.
It is also directly relevant to start currents (R18).
