# Self-consistent linear start currents (axial-mode lobes; chain 0.9.0)

**Citation keys:** `danly1986generalized`, `li2016thz330`, `torrezan2010tunable`,
`jawla2020dnp527`, `hornstein2005phd`, `tax2013startup`

**Code:** `src/mugs/linear.py`, `tests/test_linear.py`; chain stage
`competitors` (2026-12-26).

## The problem

For axial modes q ≥ 2, MUGS-2 (`interaction.start_current_amps`) put the
lowest start current on the forward-wave lobe, at lower field than q = 1.
Five sources have it the other way round: higher q at higher field, through
backward-wave interaction. They are the Torrezan 330 GHz thesis and
experiment, the MIT 110 GHz start-up, Li 2016's 0.33 THz simulation, and MIT's
linear theory for the 527 GHz and 460 GHz tubes (TODO item "Axial-mode start
currents in MUGS-2", now closed). Conjugating the cold profile reproduced the
order, which looked like a sign error.

## What was checked

- **Conventions.** cavity.py (e^{−iωt}, forward wave e^{+ikz}) and
  interaction.py (a travelling part e^{iκζ} acts as Δ → Δ − κ) are
  consistent. The full-orbit test from 2026-12-22 fixes the Doppler sign.
- **Gain.** The small-signal response of the slow equations was derived in
  closed form, j(ζ) = e^{iΔζ} ∫₀^ζ [(ζ − ζ') − i n] f e^{−iΔζ'} dζ'. It
  matches MUGS-2's numerical gain at n = 1 and n = 2.
- **Real profile.** For a real sin(2πζ/μ) profile MUGS-2 already prefers the
  backward lobe (Δ = −0.15 against +0.55, start current 30 percent lower).

So nothing is wrong in the sign conventions or in the gain.

## The cause

Near cutoff a high-Q cavity carries a large net forward-travelling wave,
because the group velocity is small. In li2016thz330's midsection the
forward/backward amplitude ratio is:

| q | ratio |
|---|---|
| 1 | 1.13 |
| 2 | 1.27 |
| 3 | 1.43 |
| 4 | 1.62 |

As an estimate, (|A|² − |B|²)/(|A|² + |B|²) ≈ ω² L/(c² k Q), which gives 0.23
for q = 1.

MUGS-2's start current is a fixed-field energy balance: the beam power comes
from ∫ f* j and the stored energy from ∫ |f|². That is the Rayleigh quotient
of a Hermitian problem. The open cavity is not Hermitian; its adjoint mode is
f itself, not f*. The beam therefore changes the field shape already at first
order in the current, and the fixed-field balance, which ignores this,
over-weights the forward lobe.

## The model (`linear.py`)

The field equation with the beam as a source,
f'' + (ε ω²/c² − k⊥²) f = σ ω² I j, uses the cold cavity's outgoing-wave
conditions and the exact linear response above. As ODEs, X' = s(iΔX + f),
Y' = s(iΔY + X) and j = Y − i n X, so there are no electrons, no ensemble and
no round-off floor.

σ comes from energy conservation, so in a closed cavity with a real profile
the growth rate at small current equals the fixed-field one. In the scratch
check this held to 0.1 percent.

There are two solvers:

- **`first_order`:** exact perturbation theory, δω = κ I with
  κ = σω² ∫ f j dz / N. N is the biorthogonal norm with the outgoing-wave
  boundary terms. It is cheap, but the second-order change of the field shape
  is not small (see the tables below).
- **`start_current`:** follows each cold mode's complex eigenvalue as the
  current rises, until its imaginary part reaches zero. This ties the root to
  the cold mode; independent solves from guesses landed on neighbouring axial
  modes, which in Li's cavity are only 2–3 bandwidths away. It solves several
  modes at once.

The solver cost is roughly the same for one mode or nine, because it is
dominated by sequential RK4 shots.

## Results

**W7-X TE28,8** (default chain inputs, cold beam):

| B [T] | Fixed field | First order | Self-consistent | MUGS-3 |
|---|---|---|---|---|
| 5.515 | 42.6 A | 152.9 A | 61.15 A | 61.08 A |
| 5.56 | 20.2 A | 28.5 A | 28.10 A | 28.10 A |
| 5.60 | 22.1 A | 14.2 A | 17.08 A | 17.09 A |
| 5.63 | 19.6 A | 16.9 A | 16.83 A | 16.82 A |

MUGS-3 is the electron-tracking solver (`selfconsistent.start_current`), an
independent check; the self-consistent results agree with it to 0.1–0.5
percent over 5.43–5.66 T.

Above about 5.69 T the followed eigenvalue keeps going down to 8.5 A at
5.75 T, where MUGS-3's continuation stops. This branch does not come from
the uptaper: stopping the beam at the end of the straight section still gives
about 9.4 A at 5.675 T. MUGS-3 reproduces the roots from these guesses, also
for competitors such as TE-24,9 and TE27,8. One point to remember: the
followed eigenvalue changes frequency by about 0.1 GHz near 5.66–5.69 T, so
the cold mode's character mixes with its neighbour's there.

**Li 2016, TE−3,4,q** (n = 2, 12 kV, α 1.75, half copper, no spread):

| q | Fixed field (lowest lobe) | First order | Self-consistent |
|---|---|---|---|
| 1 | 22.2 mA, 6.023 T | — | 22.2 mA, 6.028 T |
| 2 | 30.7 mA, 6.014 T (F) | 26.4 mA, 6.041 T (B) | 21.6 mA, 6.039 T (B); F 50 mA |
| 3 | 42.8 mA, 6.0075 T (F) | 38.7 mA, 6.052 T (B) | 31.8 mA, 6.051 T (B) |
| 4 | 59.9 mA, 6.0025 T (F) | 52.6 mA, 6.063 T (B) | 42.7 mA, 6.062 T (B) |

F is the forward lobe and B the backward lobe. The self-consistent order is
the paper's: higher q at higher field.

**MIT 527 GHz** (jawla2020dnp527), with the profile read from Fig. 3:

| q | First order | Self-consistent |
|---|---|---|
| 1 | 9.711 T | — |
| 2 | 9.737 T, 29.8 mA | — |
| 3 | 9.7545 T, 38.3 mA | 9.753 T, 30.1 mA |
| 4 | 9.772 T, 48.2 mA | 9.77 T, 37.2 mA |

These are from the prototype; its full solve failed to converge for q = 1
and q = 2.

The order is right. The spacing is about 20 mT per q, against 2–6 mT in MIT's
Fig. 7 (linear theory, fixed axial field per mode; the reading was confirmed
on a clean copy 2026-12-26). The same paper's MAGY run (Fig. 10,
self-consistent) has its q = 1, 2, 3 power peaks at about 9.694, 9.728 and
9.742 T (34 and 14 mT apart), and the measured frequency (Fig. 9) climbs
0.27 GHz over 9.70–9.75 T, which spans q = 1 to 3. The Doppler shift of the
backward component gives about 13 mT per q for this beam
(k_q v∥/ω = 2.7e-3 at q = 2), and Hornstein's MIT linear theory for TE5,2,q has
40–70 mT. So Fig. 7 is the outlier, not MUGS (research/NOTES_JAWLA_2020.md).

## What changes in the chain (0.9.0)

The competitors stage now uses `linear.start_current` for the operating mode
(`lin_ist_co`, `lin_start_current_a`) and all competitors, on every 4th field
of the start-current grid plus the entered field.

W7-X at 5.56 T (40 A beam):

| Mode | Before | Now |
|---|---|---|
| TE-24,9 | no start | 20.9 A |
| TE-25,9 | 26.9 A | 26.4 A |
| TE27,8 | 84.7 A | 29.1 A |
| TE22,10 | 41 A | 31.0 A |
| TE28,8 (own) | 20.2 A (fixed field) | 28.1 A |

Five competitors now start below the beam current, against one before.

The stage time rises from 0.65 s to about 5.5 s on the build machine.
MUGS-2's fixed-field `start_current_a` / `int_ist_co` are kept: they are
MUGS-3's starting guess and the C2 quantity. MUGS-3's `sc_ist` (operating
mode, with velocity spread) is unchanged.

## Limits

These are the same as MUGS-2's: cold beam (no spread in `linear.py`), single
mode, B uniform over the whole profile, RF magnetic field neglected, weakly
relativistic, one Q_ohm. Start currents say where a mode can start, not
which mode wins; that is P3 (`timedep.run_modes`).
