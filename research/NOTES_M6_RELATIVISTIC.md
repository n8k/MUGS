# M6 benchmark re-read with relativistic electrons (M8 P1)

**Citation key:** `dammertz_w7x_kit` (measured points), `kalaria2017phd` (codes, KIT 236 GHz), `w7x_longpulse_osti`

Check of 2026-12-25, on #101 (chain 0.8.0), answering the P1 TODO question:
with the relativistic electrons W7-X comes out about 7 percent above the slow
model that matched TH1507's 1 MW. Is the M6 benchmark still met, and what
closes the gap? Scratch code (monkeypatches of the wall conductivity and of
`selfconsistent.setup`); nothing in `src/` changes. Same benchmark set as
research/NOTES_VALIDATION.md: the two measured points with the diode-gun α
(`mugs validate --alpha diode`), the four-code W7-X case and KIT's 236 GHz
design (both fully stated, `validate.benchmark_*`).

## Inputs that lower the power

None is in the chain yet (TODO "Model inputs"); each was applied by hand:

- **Wall conductivity:** surface resistance 1.7 × ideal copper (published
  designs use 1.6–1.8 × at 250–350 C; TODO), i.e. σ = 5.8e7 / 1.7² =
  2.0e7 S/m. The four codes' own case states 1.4e7 (2.0 ×) and uses that.
- **Velocity spread:** 2 percent rms δv⊥/v⊥, TH1507U's gun (Avramidis,
  `reference.py`: the emitter ring is identical to the TH1507's), drawn as a
  Gaussian in α (chain 0.7.0). The W7-X preset runs a cold beam.
- **Neutralisation:** 60 percent of the depression, prototype only (11.7 s
  pulse; the Maquette's few-ms pulses are not neutralised, kalaria2017phd
  Sec. 4.2.2). The fraction is not published; 60 percent is the value the
  M6 sensitivity table used.

## Fully stated cases (no input choices)

| Case | Reference | slow | relativistic |
|---|---|---|---|
| W7-X code case, 5.59 T, σ 1.4e7 | EURIDICE 1020 kW | +0.7 % | +3.3 % |
| | TWANG-PIC 1012 kW | +1.5 % | +4.1 % |
| | TWANG 1005 kW | +2.2 % | +4.9 % |
| KIT 236 GHz, Table 2.8 | 960 kW | 0.0 % | +2.0 % |
| KIT 236 GHz, Fig. 2.6 | 828 kW | −1.9 % | −1.5 % |

The relativistic model sits 2.6 points further above the four codes, and 2
points above KIT's Table 2.8; it is slightly closer on Fig. 2.6. The codes'
own electron equations are not checked here (whether EURIDICE and TWANG keep
the terms P1 adds is not established), and MUGS's W7-X cavity is a
reconstruction, so this does not show which model is right; it shows that
the relativistic model does not agree better with the codes.

## Measured points (diode α, output power at the branch maximum)

Deviation from the calorimetric power (±5 percent band):

| Inputs | Maquette 1.15 MW | Prototype 0.97 MW |
|---|---|---|
| | slow / relativistic | slow / relativistic |
| as in M6 (ideal copper, cold beam, no neutralisation) | −2.9 % / +2.8 % | +4.6 % / +11.4 % |
| wall 1.7 × | −4.2 % / +1.6 % | +2.9 % / +10.1 % |
| spread 2 percent | −3.8 % / +1.8 % | +3.8 % / +10.5 % |
| wall 1.7 × and spread 2 percent | −5.0 % / +0.6 % | +2.6 % / +9.2 % |
| ... and 60 percent neutralisation (prototype) | | −8.9 % / −2.0 % |

- **As in M6, the relativistic model fails the prototype** (+11.4 percent).
- **With all three inputs**, the relativistic model lands both points inside
  the band (+0.6 and −2.0 percent, 2.6 points apart), and the slow model
  drops out of it (−5.0 and −8.9 percent).
- The prototype point moves about linearly with the neutralised fraction:
  about 50 percent neutralisation would put the relativistic model on it.
  KIT/NKUA long-pulse designs assume about 70 percent
  (research/NOTES_DELIPRIMIS_2025.md). Both are plausible; the fraction for
  TH1507's 11.7 s pulse is not published.
- The wall and spread each take about 1.2–1.4 points off; neutralisation is
  the large one (−11 points).

## Against the replacement rule (PROJECT.md, 2026-12-23)

MUGS-4 replaces MUGS-3 only if it is closer to the published data on every
benchmark (W7-X, MIT, Tax, Kalaria). On today's numbers it is not:

| Benchmark | Closer? |
|---|---|
| W7-X measured, M6 inputs | no (+2.8 / +11.4 against −2.9 / +4.6) |
| W7-X measured, with the three inputs | yes, but two of the three inputs are choices (spread from the TH1507U gun, neutralised fraction unpublished) |
| W7-X four-code case | no (2.6 points further) |
| KIT 236 GHz | mixed (Table 2.8 no, Fig. 2.6 yes) |
| MIT 1.5 MW | power: closer to MAGY (1.74 against about 1.73 MW), further from the measured 1.4 MW; branch end: closer to MAGY by a quarter of the gap |
| Tax | not run (blocked on B(z) for Tax's long uptaper; research/NOTES_TAX_2013.md) |

**Reading:** the slow model stays the default. The relativistic model is not
ruled out: on the measured W7-X points it does better once the long pulse's
neutralisation and the real copper are counted, which the slow model's M6
match did not include. That match may have been partly two omissions
cancelling (slow electrons under-predicting, missing losses and
neutralisation over-predicting). Settling it needs the inputs to be sourced
rather than chosen.

## What would settle it

1. Wall-conductivity and neutralisation inputs in the chain (TODO "Model
   inputs"), so these runs are reproducible rather than patched.
2. The neutralised fraction for TH1507's long pulses, or a measured
   short-pulse point on the prototype (unneutralised, like the Maquette's).
3. Whether EURIDICE and TWANG keep the RF magnetic force and exact γ (then
   the four-code case is a direct test of P1).
4. P2: MIT's branch end is a time-dependence question as much as an electron
   one (research/NOTES_BZ.md).

## Addendum 2026-12-25: a published neutralised fraction

Avramidis et al. 2018 (research/NOTES_AVRAMIDIS_2018.md) give ARIADNE's
70–75 percent long-pulse neutralisation for the EU 170 GHz ITER gyrotron, a
tube of the TH1507 family. With it, on the prototype point (wall 1.7 ×,
spread 2 percent, now through the chain inputs of #103): slow −10.9 / −11.9
percent, relativistic −3.9 / −4.9 percent at 70 / 75 percent. The
relativistic model stays in the band, the slow model does not. Not decisive:
the fraction is another tube's, and the same paper shows long-pulse thermal
expansion lowering power by 15 percent there through Q, which MUGS does not
model.
