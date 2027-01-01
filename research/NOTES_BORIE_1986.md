# Notes on Borie and Dumbrajs 1986: eigenmodes of tapered gyrotron resonators

**Citation key:** `borie1986eigenmodes`

E. Borie and O. Dumbrajs, "Calculation of eigenmodes of tapered gyrotron resonators", *Int. J. Electronics*
60(2), 143–154 (1986), **doi:10.1080/00207218608920768** (from the publisher's cover page held by Guy; the
bibliography's DOI, 10.1109/TED.2024.3356472, is wrong).
- **Licence:** Taylor & Francis; research, teaching and private study use. Paraphrased; equations in MUGS's
  terms; numbers only.
- **Read in full 2027-01-01** through Guy (a scan; the table and mode names checked on page images).

## What it reports

- Cold-cavity eigenmodes (complex frequency ω₀(1 + i/2Q) and field profile) of a weakly irregular circular
  waveguide used as an open resonator: fields expanded in the local TE and TM modes of the cross-section,
  with the taper coupling all of them (for m ≠ 0 all six field components are needed). Outgoing-wave
  condition at the output, evanescent wave at the input. Without coupling terms this reduces to the Vlasov
  single-mode equation, which is what MUGS's `cavity` solves.
- Programs: GYRO1 (Vlasov, single mode, MINUIT search), GYRO2 (m = 0, up to six TE0,p), GYRO3 (m ≠ 0, up to
  four TE and four TM).
- **Conclusion:** mode coupling is negligible for taper angles of a few degrees and must be included above
  about 10°, where Q changes by about 10 percent; the frequency barely changes. TM admixtures stay tiny for
  m ≠ 0.
- **Examples:** TE0,3 at 150 GHz (R₀ 3.24 mm, 1° downtaper 10 mm, 16 mm midsection, 10° uptaper 15 mm):
  150.01 GHz, Q 3195 (Vlasov) and 3465 (GYRO2). Same cavity TE2,3: 147.01 GHz, Q 3064 (Vlasov) and 3185.
  Fliflet–Read low-Q cavity TE0,1 at 35.0 GHz: Q 230 (Vlasov) and 248. KfK model resonator scaled ×60 (TE9,2,
  3.74 GHz): Q 710 (Vlasov) and 694; the experiment (Möbius 1985) supports Vlasov. A 30° uptaper at 91 GHz
  (TE0,2, Q 1636) and 87 GHz (TE2,2, Q 1771), coupled-mode values only. A table of TE0,3 frequency and Q
  against midsection angle (0 or 0.1°), uptaper angle and length: a 0.1° opening of the midsection cuts Q
  by two to four.

## MUGS checks (2027-01-01)

MUGS's cold-cavity solver against every case (data: `data/reference/borie1986_table.csv`):
- **Vlasov cases agree within 0.3 percent in Q and 0.01 percent in frequency:** TE0,3 3193 against 3195
  (150.012 against 150.01 GHz); TE2,3 3057 against 3064 (147.011 against 147.01); Fliflet–Read 232 against
  230 (34.99 against 35.0); KfK model 711 against 710 (3.7412 against 3.74 GHz).
- **Table rows at 3° uptaper:** 808 / 2303 / 3960 against 809 / 2302 / 3954 (midsection straight); with the
  0.1° opening 411 / 514 / 528 against 410 / 514 / 520, taking R₀ at the start of the midsection (R₀ at the end
  gives Q 14–29, clearly not what the paper meant).
- **Steep uptapers differ as the paper says they should:** at 10° MUGS gives Vlasov-like values (1090, 3193)
  against the table's coupled-mode 1176, 3465; at 6° MUGS is above (2777 against 2626); at 30° 1468 and 1343
  against 1636 and 1771. MUGS has no mode coupling in the taper.
- `cavity.solve_mode` found no mode for the profiles with a 0.1° midsection ("no eigenmode found near cutoff")
  and needed `refine_mode` with a frequency guess. **Fixed 2027-01-01:** with no constant-radius run,
  `cavity.midsection` takes the longest nearly straight run narrower than the output end, and `solve_mode`
  finds the same modes unaided. `tests/test_borie1986.py` holds the Vlasov examples (1 percent in Q, 1.5 for
  Fliflet–Read, whose 230 is a round number in the text) and the 3-degree rows (1 percent; 2 for θ₂ 0.1°,
  L₂ 20 mm, where MUGS gives 527.9, converged in the grid, against 520). The KfK model resonator is left out:
  its profile is not recorded here.

## For MUGS

- A clean published check of the Vlasov solver, including a non-straight midsection, at no cost: could become
  a test (the table and the four Vlasov values).
- Above about 10° of taper, MUGS's Q is a single-mode value; coupled-mode Q can be 8–20 percent different.
