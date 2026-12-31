# Notes on Pagonakis et al. 2015: status of the EU 170 GHz, 1 MW CW gyrotron

**Citation key:** `pagonakis2015egyc`

I. Gr. Pagonakis, F. Albajar, S. Alberti, et al. (32 authors; KIT, F4E, CRPP, CNR, NTUA,
Thales, NKUA), "Status of the development of the EU 170 GHz/1 MW/CW gyrotron", *Fusion
Eng. Des.* 96–97, 149–154 (2015), doi:10.1016/j.fusengdes.2015.02.050. SOFT 2014.
- **Licence:** Elsevier, all rights reserved. These notes paraphrase and use the values as
  data.
- **Read in full:** pre-print layout, 6 pages, 2026-12-31. Figs. 2, 6, 8 and 9 were not read
  off.

## Why it was wanted

`avramidis2015interaction` cites it for the cavity of its EGYC benchmark. **It does not
give the cavity geometry.** It refers to the design papers: ref. 2 (Avramides et al.,
"Mode selection for a 170 GHz, 1 MW gyrotron", EPS 2008, P-4.105) and ref. 5 (Jelonnek et
al., "From series production of gyrotrons for W7-X toward EU-1MW gyrotrons for ITER",
*IEEE Trans. Plasma Sci.* 42, 1135–1144 (2014)).

## Content

- **Operating points (Table 1):**
  - **Nominal:** 6.78 T, 80 kV, 35 kV deceleration, 40 A, α 1.3.
  - **Low voltage:** 6.69 T, 70 kV, 45 A, α 1.2.
  - **Both:** beam radius 9.44 mm.
- **Expected performance (Table 2):**
  - 1 MW at the window;
  - 170 GHz (cold cavity 170.23 GHz);
  - Gaussian content 98.6 percent;
  - interaction efficiency 35 percent; overall 32 percent without the depressed collector,
    over 50 percent with it;
  - internal losses 10.5 percent, of which stray under 4 percent.
- **The gun and α:**
  - α is set by the field angle φB at the emitter, a diode gun's only control.
  - More than 8° of φB keeps the velocity spread under 3 percent.
  - The beam is non-laminar for negative φB and laminar for positive.
  - The voltage depression is about 10 percent of the accelerating voltage. The gun is
    designed for full CW neutralisation, so short pulses need a higher accelerating
    voltage.
- **First short-pulse tests**, with the coaxial tube's gun (2–3 times the nominal
  velocity spread, trapping criteria not met, no depressed collector):
  - TE32,9 at 170.170 GHz in 0.5 ms pulses.
  - **Alignment:** dipole coils move the beam 40 µm per A. The best point (Ix −8 A, Iy 2 A)
    is about 0.33 mm off. The criterion is the highest voltage before the next mode, and
    power is flat within ±0.3 mm.
  - Gaussian content 96.5 percent (theory 97.1 percent at 170.17 GHz).
  - Stray about 3.5 percent (large uncertainty).
  - No parasitic oscillations.
  - **Mode boundary against TE31,9** as a function of φB, for both operating points
    (Fig. 8).
  - Over 1 MW above 30 percent interaction efficiency (10 percent internal loss and the
    simulated depression assumed).
  - ARIADNE and EURIDICE match the power and efficiency against voltage (Fig. 9, "excellent
    agreement").
- **Above nominal (Table 3):**

  | Pulse | V (kV) | I (A) | Power (kW) | Efficiency |
  |---|---|---|---|---|
  | #383 | 75.6 | 50.7 | 1046 | 33 % |
  | #385 | 77.2 | 62.0 | 1192 | 30 % |
  | #386 | 78.0 | 64.0 | 1291 | 31 % |
  | #387 | 78.8 | 67.0 | 1313 | 30 % |

## For MUGS

- **No cavity, so the EGYC benchmark (TODO) still waits.** Next sources: Jelonnek et al.
  2014 (IEEE TPS 42, 1135) and Avramides et al. 2008 (EPS, P-4.105).
- **Alignment:** a 0.33 mm optimum offset, power flat within ±0.3 mm. It sits beside the
  (0.56, 0.41) mm magnet misalignment found later on the CW prototype
  (`gantenbein2017euiter`, NOTES_DUMBRAJS_2013.md).
