# Notes on Kern 1996

**Citation key:** `kern1996coaxial`

S. Kern, *Numerische Simulation der Gyrotron-Wechselwirkung in koaxialen
Resonatoren* (Numerical simulation of the gyrotron interaction in coaxial
cavities), dissertation, Universität Karlsruhe, 1996; report FZKA 5837,
Forschungszentrum Karlsruhe; DOI 10.5445/IR/55396, free PDF on KITopen
[@kern1996coaxial]. In German, 246 PDF pages. The report carries no open
licence, so these notes **paraphrase** (short quotes at most), retype the
equations (formulas are facts, not expression), and **redraw** Figs. 2.6 and
2.10 (`research/figures/make_kern_figures.py`). Nate reads a private English
translation of the abstract and Chapters 1–3 and 8 (made by Claude,
2026-12-18); it is not in the repo and must not be added.

**Page numbers below are the thesis's printed page numbers** (PDF page =
printed page + 18).

First pass: Nate, 2026-12-20 (Chapters 1–3 and 8). Notes N1–N19, questions
Q1–Q4 and the TODO items from Nate; comments, answers and the W7-X numbers
from discussion with Claude the same day.

## Contents

1 Introduction (p. 1) · 2 Energy exchange in the cavity (p. 5) ·
3 Mathematical model of the interaction (p. 37) · 4 Eigenwaves and
excitation terms, incl. coaxial and corrugated cross-sections (p. 63) ·
5 Numerical implementation and the CAVITY package (p. 103) · 6 Behaviour
and design of conventional and coaxial cavities, incl. self-consistent start
currents (6.2.2, p. 156) and design criteria (6.4, p. 173) · 7 The FZK
140 GHz / 1.5 MW coaxial experiment (p. 177) · 8 Summary and outlook
(p. 193) · Appendices A1–A4 (p. 197; A1.4 power-estimate program p. 201) ·
References (p. 219).

## Answers to Nate's questions

### Q1. What does note 7.3 (Gaussian output beam) mean?

Inside the tube the power is in the cavity mode, here TE₂₈,₈: a pattern with
28 azimuthal and 8 radial field variations that only exists inside a round
metal pipe. A plasma heating system needs the power somewhere else, often
tens of metres away, delivered as a narrow beam that can be steered and
focused onto the plasma's resonance layer.

A radial-output gyrotron converts the cavity mode, inside the tube, into a
**Gaussian beam**: the simplest free-space beam, with a bell-shaped intensity
profile across it and flat phase fronts at the waist, the same shape as a
laser beam. The converter is the "launcher" (a cut waveguide that radiates
the mode sideways) plus a few shaped mirrors; the beam then leaves through
the side window (Fig. 2.5, p. 15). Kern's third advantage (p. 14) is that
this beam shape is what the rest of the system wants:

- **low-loss transport:** a Gaussian beam can be relayed by mirrors in free
  space or by corrugated waveguide (where it matches the low-loss HE₁₁ mode)
  with small losses over long distances. A high-order TE mode cannot: it
  would convert into other modes at every bend and imperfection;
- **efficient coupling into the plasma:** the beam can be focused to a small
  spot at a chosen place in the plasma, so the power is absorbed where the
  experiment wants it (local heating or current drive).

For MUGS this is the launcher / output-coupling stage after the cavity
(post-v1). The number that matters there is the Gaussian content of the
output beam (the fraction of power in the Gaussian shape; a few per cent of
non-Gaussian power is lost or becomes stray radiation in the tube).

### Q2. Notes 12 and 13 broken down: choosing the operating mode, and mode competition

**Mode names.** TE_m,p: m = number of field periods around the circumference
(azimuthal index), p = number of field maxima along the radius (radial
index). The minus sign in Kern's TE₋|m|,p only says which way the pattern
rotates: **co-rotating** means it turns the same way as the electrons gyrate,
**counter-rotating** the opposite way. Each TE_m,p (m ≠ 0) exists in both
senses.

**Step 1: why co-rotating, and why the beam sits just outside the coupling
peak (note 12).** Two facts:

1. A co-rotating mode couples a little more strongly to the beam than the
   same mode counter-rotating, so the co-rotating version is chosen as the
   operating mode.
2. The coupling of every mode depends on the beam radius R_e, and each mode
   has its peak just outside its own caustic radius (Q3). Modes with nearly
   the same frequency but different (m, p) have their peaks at different
   radii. So the beam radius is a **filter**: put the beam where the
   operating mode couples well and as many dangerous neighbours as possible
   couple badly.

In a hollow waveguide the nearest dangerous neighbours are TE_|m|−3,p+1 and
TE_|m|−2,p+1: their eigenvalues are very close to the operating mode's, and
their coupling peaks lie a little **inside** the operating mode's peak.
Placing the beam at the peak **or slightly outside it** weakens them at
almost no cost. Go too far out and you meet the next family, TE₋(|m|+2),p−1
and TE₋(|m|+3),p−1, whose peaks lie outside. So the beam radius is a
compromise between the two families.

**W7-X example (MUGS, `mugs.modes`, R = 20.48 mm, R_e = 10.1 mm;
`kern1996_w7x_competitors.svg`).** Coupling relative to TE₂₈,₈ co-rotating:

| Mode | Kern's family | Cutoff vs TE₂₈,₈ | Co-rotating | Counter-rotating |
|---|---|---|---|---|
| TE₂₈,₈ | operating | 0 | **1.00** | 0.61 |
| TE₂₅,₉ | \|m\|−3, p+1 | −0.37 % | **0.01** | 0.80 |
| TE₂₆,₉ | \|m\|−2, p+1 | +1.72 % | **0.09** | 0.89 |
| TE₃₀,₇ | \|m\|+2, p−1 | −1.94 % | 0.47 | 0.10 |
| TE₃₁,₇ | \|m\|+3, p−1 | +0.06 % | 0.36 | 0.07 |
| TE₂₇,₈ | azimuthal neighbour | −2.05 % | **0.98** | 0.75 |
| TE₂₉,₈ | azimuthal neighbour | +2.04 % | **0.96** | 0.48 |

Read it this way: the W7-X beam radius almost switches off the co-rotating
TE₂₅,₉ and TE₂₆,₉, exactly Kern's point. The same family matters for the
counter-rotating version too: in the 170 GHz TE₂₈,₈ design of Iatrou et al.
1995 (same mode, smaller radius), the main competitor is the
counter-rotating TE₂₅,₉, only 622 MHz away, and the beam is moved from the
coupling peak (8.29 mm) out to 8.40 mm to cut its relative coupling from
0.97 to 0.71 (`NOTES_IATROU_1995.md`). It does nothing against the
azimuthal neighbours TE₂₇,₈ and TE₂₉,₈, which couple as well as the operating
mode. (The counter-rotating column shows that the filter only works for one
rotation sense; counter-rotating modes are weaker partners for other reasons,
which the start-current calculation in M4 will show.)

**Start currents (M4, PROJECT.md R18; 2026-12-20).** Danly and Temkin's
linearised start current [@danly1986generalized] for each mode's own
cold-cavity field profile (MUGS-1), beam held fixed (75.3 kV in the cavity
after the 5.7 kV depression, α = 1.3, Rₑ = 10.1 mm) while the cavity field B
varies. Script: `research/figures/make_start_currents.py`; figure:
`w7x_start_currents.svg`.

| Mode | Rotation | Coupling vs TE28,8 co | f [GHz] | Q_D | I_min [A] | at B [T] | below 40 A for B in | I_ST at 5.56 T [A] |
|---|---|---|---|---|---|---|---|---|
| TE28,8 | co | 1.00 | 140.201 | 854 | 19.3 | 5.638 | 5.518–5.670 T | 20 |
| TE28,8 | counter | 0.61 | 140.201 | 854 | 31.7 | 5.638 | 5.537–5.657 T | 33 |
| TE27,8 | co | 0.98 | 137.339 | 835 | 20.9 | 5.442 | 5.402–5.550 T | 85 |
| TE27,8 | counter | 0.75 | 137.339 | 835 | 27.4 | 5.442 | 5.410–5.545 T | 111 |
| TE29,8 | co | 0.96 | 143.056 | 874 | 17.2 | 5.753 | 5.635–5.785 T | no gain |
| TE29,8 | counter | 0.48 | 143.056 | 874 | 34.3 | 5.753 | 5.720–5.770 T | no gain |
| TE30,7 | co | 0.47 | 137.484 | 836 | 43.2 | 5.450 | never | 93 |
| TE30,7 | counter | 0.10 | 137.484 | 836 | 196.1 | 5.450 | never | 424 |
| TE31,7 | co | 0.36 | 140.285 | 855 | 53.9 | 5.643 | never | 57 |
| TE31,7 | counter | 0.07 | 140.285 | 855 | 272.3 | 5.643 | never | 286 |
| TE25,9 | co | 0.01 | 139.689 | 851 | 2410.3 | 5.617 | never | 2591 |
| TE25,9 | counter | 0.80 | 139.689 | 851 | 25.0 | 5.617 | 5.505–5.645 T | 27 |
| TE26,9 | co | 0.09 | 142.605 | 871 | 180.6 | 5.735 | never | no gain |
| TE26,9 | counter | 0.89 | 142.605 | 871 | 19.0 | 5.735 | 5.617–5.765 T | no gain |

*Corrected 2026-12-22.* The first version of this table (2026-12-20) was
computed with the Doppler sign of the profile's travelling part reversed
(the slow-variable code conjugated the cold-cavity profile; full-orbit check
in `research/NOTES_FULLORBIT.md`). It put TE28,8's start-current minimum at
5.74 T and made the nominal 5.56 T hard-excited (242 A); TE27,8 looked like
the start-up competitor (27 A). Field range now 5.30–5.90 T.

What it says (linear theory, fixed cold profiles):

- **The operating mode is soft-excited at the nominal field.** At 5.56 T
  TE28,8 co starts from noise at 20 A, and below 40 A for 5.518–5.670 T. The
  fixed-field steady state at 40 A there gives η_el = 0.26 (0.78 MW); the
  best η_el is 0.29 at 5.53 T.
- **Competitors at the nominal field.** Two other modes are below 40 A at
  5.56 T: counter-rotating TE25,9 (27 A) and counter-rotating TE28,8 (33 A).
  TE27,8's window has moved to lower fields (5.40–5.55 T; 85 A at 5.56 T).
  An established TE28,8 oscillation suppresses neighbours whose linear start
  current is below the beam current; which mode wins is mode competition
  (MODEL.md level C4, post-v1), not something a start-current curve can settle.
- **Kern's beam-radius filter shows up as expected.** Co-rotating TE25,9 and
  TE26,9 never start; their counter-rotating partners do, from 5.505 and
  5.617 T.
- **Caveats.** Cold rather than hot field profile (Q 854 vs 1100 with beam),
  uniform B over the cavity, the depression and α values, and the uptaper
  shape (issue #1).

**Step 2: why the azimuthal neighbours matter at high eigenvalues.** Their
frequency spacing from the operating mode shrinks as the eigenvalue grows,
Kern's Eq. (2.20):

  Δf / f ≈ π / (2χ)

For χ = 60.1 that gives 2.6 % (the exact W7-X spacing is 2.05 %). The
excitation band (Eq. 2.5) is the range of frequencies the beam can drive at
one magnetic field. Its width is about 1/τ, with τ = L/v∥ the electrons'
transit time: for W7-X (v∥ = 0.31 c, L = 14.5–20 mm) that is 3.3–4.5 % of
f. So at χ ≈ 60 the azimuthal neighbours fall inside the band; at χ ≈ 20
(spacing ~8 %) they would not.

**Step 3: the two kinds of mode competition (note 13).**

- **Amplitude competition** (pairs of modes). Two modes both want the same
  electrons. Whichever is already oscillating takes the beam's energy and
  usually keeps the other below its starting threshold. Over a small range of
  parameters, though, a competitor can start anyway and even take over.
  Kern's multimode runs (Sec. 6.4) show this range is small in a well-designed
  cavity.
- **Phase–amplitude competition** ("mode cooperation", three modes). The
  operating mode bunches the electrons. Two side modes whose frequencies and
  azimuthal indices are symmetric around it, Kern's Eq. (2.21),

    |ω₁ + ω₂ − 2ω₀| ≤ ω/Q  and  m₁ + m₂ = 2m₀,

  can draw energy from that bunching together, because the bunching pattern
  carries the right phase for the pair. The azimuthal neighbours TE_m±1,p
  meet the m condition automatically. The result is three modes oscillating
  at once with lower efficiency, or the operating mode dying. One side mode
  may even lie outside the excitation band.

Kern's conclusion (p. 24): in a very oversized hollow cavity, the region where
the operating mode is stable shrinks, the efficiency falls a little, and the
phase–amplitude pairing with the azimuthal neighbours limits it. Beam
placement alone can no longer select the mode. The coaxial insert (removes
TE_|m|−3,p+1-type modes by lowering their Q) and an outer-wall
"mode-converter" corrugation (removes the azimuthal neighbours) are his
remedies (N14).

**What this means for MUGS:** M4's start-current curves (R18) are the first
tool here: they show which neighbours can start at the W7-X operating point.
The amplitude and phase–amplitude effects themselves need C4 (time-dependent
multimode, MUGS-4).

### Q3. What is the caustic radius?

Kern's Eq. (2.19):

  R_c = R_o · |m| / χ_m,p

A TE_m,p mode can be pictured as plane waves bouncing around inside the round
guide (ray picture, Fig. 2.7b). Rays with a high azimuthal index m travel
mostly around the circumference, so they glance off the outer wall and never
come close to the axis: every ray is tangent to an inner circle. That circle
is the **caustic**. Outside it the field is a standing wave; inside it the
field dies away quickly (exponentially, Fig. 2.7c). So:

- the caustic is roughly the inner edge of the mode's field;
- the strongest field, and the strongest coupling to the beam, sit just
  outside it;
- the beam is placed at or slightly outside the coupling peak (Q2).

W7-X: R_c = 20.48 mm × 28 / 60.10 = **9.54 mm**; the coupling peak is at
10.04 mm and the beam at 10.1 mm (mugs-web outputs `caustic_radius_m`,
`coupling_max_radius_m`). In a coaxial cavity the caustic also says how much
a mode "sees" the inner rod: modes with a caustic well outside the rod (the
operating mode) are hardly affected; modes with a small caustic radius are
(N14).

Special cases: TE₀,p (m = 0) has R_c = 0, its field reaches the axis.
Whispering-gallery modes (p = 1, 2; m/χ close to 1) have R_c close to the
wall.

### Q4. What can MUGS use from this thesis?

| Item | Where | Use in MUGS |
|---|---|---|
| Slow-variable electron equations (3.55, 3.56), field-profile equation (3.21), cold-cavity equation (3.23) | pp. 46–60 | M4 (MUGS-2) and later C3; same structure as Borie; Kern uses e^{+jωt} (MODEL.md §3.8 sign trap) |
| Output and reflecting-load boundary conditions (3.25)–(3.32) | pp. 48–51 | C3/C4; reflections at the window are a known stability limiter (§2.2.3, §6.3.2) |
| Why the second time derivative can be dropped (3.20) and the measured harmonic level (< 0.1 % of output, FZK) | pp. 45–46 | justification for the slow-time-scale model in C4 |
| Voltage depression (2.24) and limiting current (2.25), rule I_B ≤ I_lim/2 (2.29) | pp. 27–28 | a check on MODEL.md §(c); W7-X numbers below |
| Fresnel parameter C_F (2.13), Q_min (2.16), ohmic Q (2.17) and mean wall loading (2.18) | pp. 20–21 | cheap extra outputs for C1 / mugs-web; W7-X numbers below |
| Excitation band (2.5), Δf/f of azimuthal neighbours (2.20), mode-cooperation condition (2.21) | pp. 7, 23–24 | M4 start-current plots; C4 later |
| Power-limit equations (2.30)–(2.34), Tables 2.1, 2.2 | pp. 29–34 | the "Design" / mode-selection capability (post-v1); Fig. 2.10 reproduced below |
| Coaxial voltage depression (2.26), (2.27) | p. 28 | coaxial future capability |
| FZK coaxial experiment: almost 1.2 MW at 27 % (axial output, short pulse); stable single mode up to χ ≈ 99.2 (TE₃₂,₁₈) | Ch. 8, pp. 194–195 | second-tube and coaxial benchmark data (Table 7.2 has the operating points, still to read) |

**W7-X numbers from Kern's formulas** (Claude's calculation, 2026-12-20,
L = 14.5 mm flat section, λ₀ = 2.14 mm, χ = 60.10, m = 28, I_B = 40 A,
81 kV, α = 1.3, R_o/R_e = 2.03; unverified against W7-X design documents):

- **Fresnel parameter** C_F = (π/4)(L/λ₀)²/√(χ² − m²) = **0.68**. Kern
  treats C_F < 0.5 as excluded and asks ≥ 0.7 (progressive) or ≥ 1
  (conservative) in Table 2.1. W7-X sits at the edge with the flat length; an
  effective length that includes the field in the tapers would raise it.
- **Minimum diffractive Q** Q_min = 4π(L/λ₀)² = 578; MUGS-1's Q = 854 gives
  Q/Q_min = 1.48 (Kern uses 1.2 in his studies).
- **Mean ohmic wall loading** (2.18) at P_dif = 1 MW: **1.0 kW/cm²** with
  Kern's σ = 1.42·10⁷ S/m (hot, rough copper), peak ≈ 1.4 kW/cm² (Kern's
  factor 1.4); with ideal copper (5.8·10⁷ S/m) half of that. Kern's CW limit
  is 2–3 kW/cm², so W7-X is comfortably below it.
- **Voltage depression** (2.24): 5.5 kV first order, 6.2 kV if v∥ is
  lowered self-consistently. MODEL.md already has 5.5 kV and the published
  5.7 kV [@gantenbein_w7x_iaea]; the published value sits between the two
  estimates.
- **Limiting current** (2.25): **I_lim ≈ 79–99 A**. 79 A if α = 1.3 is the
  pitch factor of the undepressed beam; 99 A if α = 1.3 is the cavity value
  after depression (the convention that explains Kern's own example, next
  item). Either way the 40 A beam is at or below I_lim/2 (2.29). Which
  convention MUGS's W7-X α uses is to be stated (TODO).
- **Kern's worked example, resolved 2026-12-20.** His example (p. 28:
  "β∥0 = 0.28", R_o/R_e = 2, U_K = 79 kV, I_B = 36 A, |ΔU| = 5.6 kV,
  I_lim = 77 A) is the EU 170 GHz ITER design of Iatrou et al. 1995
  (Table 3 there: the same 5.6 kV and 77 A; `NOTES_IATROU_1995.md`). There,
  α = 1.5 is the pitch factor **in the cavity after depression** (beam
  energy 73.4 keV). The undepressed beam with the same transverse momentum
  has β∥0 = 0.300 (α = 1.33), and Eq. (2.25) then gives **77.5 A**, matching
  both papers. The "0.28" in Kern's text is the β∥ for α = 1.5 at the full
  79 kV, which is not the β∥0 the formula wants. With the depressed β∥
  (0.269), Eq. (2.24) gives 5.55 kV, matching the 5.6 kV.

## Nate's notes (paraphrased) with comments

**N1. Why conventional CW gyrotrons stall at about 1–2 MW (p. 3).** Three
limits push against each other: wall heating forces a larger cavity as power
rises; a larger cavity puts the beam further from the wall, so space charge
lowers the beam energy more (voltage depression), costing efficiency and beam
quality; and a larger cavity needs higher-order modes, with a denser mode
spectrum and more competition. Together they cap a conventional hollow-cavity
CW gyrotron at about 1–2 MW at 140 GHz (as of 1996).

*Comment (Claude):* still roughly true for hollow cavities: W7-X's TH1507 is
1 MW, newer hollow designs reach about 1.5 MW (TH1507U), and 2 MW CW-class
tubes for ITER/DEMO use coaxial cavities (thumm2019review).

**N2. Coaxial cavities (p. 3).** As conventional tubes approached their
limit, interest in the coaxial cavity (a rod on the axis, so the cross-section
is a ring) grew; the idea goes back to Vlasov et al. 1976 (Nusinovich et al.
1994; Barroso and Correa 1992). Redrawn Fig. 2.6, middle panel:

![Fig. 2.6 redrawn](figures/kern1996_fig2_6_cavity_types.svg)

*Fig. 2.6 (redrawn): longitudinal sections of a) hollow-waveguide,
b) coaxial and c) stepped cavities. Not to scale. After Kern 1996, Fig. 2.6
(p. 17).*

**N3. Guiding centre follows the field lines; beam radius in the cavity
(p. 12).** By Busch's theorem the guiding centre of each electron follows a
magnetic field line, so the beam radius scales with the square root of the
field ratio, Eq. (2.10):

  R_e ≈ R_E · √(B_E / B_R) = R_E / √b

(R_E emitter radius, B_E field at the emitter, B_R field in the cavity, b the
compression). *Correction:* this passage is Kern's (p. 12), not Wu et al.
2025. *Comment:* MUGS-0 checks exactly this: the "Beam compression" plot of
the first mugs-web run shows the tracked guiding centre on the field line,
50.9 mm at the gun to 10.1 mm in the cavity (b = 23.5, √b = 4.85).

**N4. Limits on the pitch factor α (p. 13).** α is usually 1–2. It cannot be
raised freely: real beams have a spread in β⊥, and with too much compression
the electrons in the high-β⊥ tail run out of forward velocity (all their
energy in rotation) and are reflected back (magnetic mirror).

*Comment:* MODEL.md §2.2 (b) has the same effect: at α = 1.3 a 1 % spread in β⊥
is a 2.7 % spread in α. mugs-web shows `mirror_field_t` = 8.86 T: an electron with
α = 1.3 in the 5.56 T cavity field would be reflected only if the field rose
to 8.86 T; electrons in the high-α tail reach their reflection point at a
lower field.

**N5. Why a hollow (annular) beam (p. 13).** Most of the beam energy is
rotational, which is what the interaction can use, and a thin ring lets every
electron sit at the radius where the chosen mode couples best. The beam
tunnel must not oscillate on its own; its walls are sometimes lined with
absorbing ceramic.

**N6. The cavity (Sec. 2.2.2, p. 13).** An open resonator: the downtaper is
below cutoff for the operating mode, so the wave is fully reflected towards
the gun; the uptaper leaks power continuously towards the collector.

**N7. Axial vs radial output (Sec. 2.2.3, p. 14).** Radial output is the
state of the art for three reasons:

- N7.1 the collector is no longer the output waveguide, so it can be larger
  (lower power density) and electrically insulated, which allows a
  **depressed collector** (energy recovery): overall efficiency above 50 %,
  65–70 % in theory with several stages (Iatrou et al. 1995);
- N7.2 a well-designed launcher hardly reflects, and power reflected by the
  window or the load hardly gets back into the cavity; with axial output
  those reflections feed back and shrink the operating region of the desired
  mode (Gantenbein 1993);
- N7.3 the output is a Gaussian beam, see Q1.

*Comment:* W7-X has radial output and a single-stage depressed collector
(about 30 % tube efficiency without depression, 45–50 % with it; MODEL.md
§3.6); N7.2
is a C4 topic (reflections in the boundary condition, Kern Eqs. 3.26–3.32).

**N8. Cavity types (pp. 16–17).** Hollow, coaxial and stepped (Fig. 2.6
above). The stepped cavity has two flat sections of different radius, each
holding a different waveguide mode, chosen so that the pair forms one cavity
mode with a higher Q than its competitors; it failed in practice (too tight
mechanical tolerances, too much mode conversion). The Fabry–Perot
(quasi-optical, two mirrors) cavity thins the mode spectrum better, but no
hollow-beam design has coupled well to it, so efficiencies stayed near 20 %.

**N9. Only TE modes in weakly relativistic gyrotrons (p. 18).** Near cutoff a
TM mode has almost no transverse electric field, and the transverse E-field
is what exchanges energy with the electrons' rotation; so only TE modes
interact efficiently.

*Comment:* this connects to the Danly & Temkin note on the RF magnetic field
being negligible near cutoff (NOTES_DANLY_TEMKIN.md).

**N10. Symmetric and asymmetric modes (p. 18).** Symmetric: m = 0 (TE₀,p).
Asymmetric (m ≠ 0): whispering-gallery modes (p = 1, 2, field hugging the
outer wall, e.g. TE₇₆,₂) and asymmetric volume modes (p > 2). High-power
tubes use an asymmetric volume mode (W7-X: TE₂₈,₈). The hollow-waveguide
approximations of Chapter 2 also hold for such a mode in a coaxial cavity,
because its field hardly reaches the rod; what changes is the set of
competitors.

*Correction:* the symmetric examples are TE₀,p modes (TE₀,₃ in Fig. 2.7), not
the cavity types of N8.

**N11. Oversized cavities (p. 22).** For modes like TE₋₂₂,₆ or TE₋₂₈,₁₆ the
spectrum is so dense that reaching and holding the desired mode is the main
problem, so mode selection and competition become central.

**N12. Choosing the operating mode and beam radius (pp. 22–23).** See Q2.

**N13. Mode competition (pp. 24–25).** See Q2. Sources: Nusinovich 1981,
Dumbrajs 1993 (book chapter). A free alternative: Nusinovich's 1984
Karlsruhe lectures, KfK 4111 (1986), on KITopen (inbox).

**N14. Advantages of coaxial cavities: mode selection (Sec. 2.4.1,
pp. 25–26).** In a coaxial guide the eigenvalue χ of a mode depends on the
outer-to-inner radius ratio C = R_o/R_i once the mode's caustic is not far
outside the rod. A longitudinally slotted rod (impedance corrugation, slots
much narrower than λ) makes all modes that reach the rod behave alike and
lowers their Q, while the operating mode with its large caustic radius is
unaffected. This removes the TE_|m|−3,p+1 and TE_|m|−2,p+1 competitors.
A second corrugation on the outer wall (mode-converter corrugation, slot
count Δm, Eq. 2.22: it couples modes with m₁ = m₂ + iΔm) couples the
azimuthal neighbours to low-Q modes so they lose their energy too; the
nearest competitors are then TE_m±2,p and the frequency spacing doubles.
Kern's estimate: usable eigenvalues above 45, probably well above 60, with
the slotted rod; at least 90, probably well above 120, with both
corrugations.

*Comment:* the slotted rod is the design used in the KIT 2 MW 170 GHz
coaxial gyrotrons; the outer-wall mode-converter corrugation is less common.
To check in thumm2019review.

**N15. Limiting current (p. 28).** Kern's Eq. (2.25) (Ganguly and Chu 1984):

  I_lim = 4π (m_e c² / (e Z₀)) · γ₀ (1 − (1 − β∥0²)^{1/3})^{3/2} / (2 ln(R_o/R_e))
       ≈ 17 070 A · γ₀ (β∥0/√3)³ / (2 ln(R_o/R_e))

with Z₀ = 376.7 Ω, and γ₀, β∥0 the values without depression. In practice
I_B ≤ I_lim/2 (Eq. 2.29), because the spread in β∥ degrades the beam above
that. W7-X: I_lim ≈ 79 A, I_B = 40 A (Q4).

**N16. Coaxial: less space charge (p. 28).** Eq. (2.26) (Correa and Barroso
1993):

  ΔU = −[(V_o − V_i) ln(R_o/R_e)/ln(R_e/R_i) + 60 V · (I_B/A)/β∥ · ln(R_o/R_e)]
       · ln(R_e/R_i)/ln(R_o/R_i)

and the limiting current (2.27) gains the factor ln(R_o/R_i)/ln(R_e/R_i).
The charge induced on the rod shields the beam; with a small bias V_i on the
rod the depression can even be cancelled. Kern's example: 1.3 kV and 328 A
instead of 5.6 kV and 77 A. So a coaxial tube can carry much more current
with almost no efficiency loss from space charge.

**N17. Upper bounds on output power (Sec. 2.5, pp. 29–33).** *Correction:*
the coaxial bound grows **quadratically** with χ (Eq. 2.31: P ∝ χ² at fixed
m/χ), not exponentially; the hollow-cavity bound grows roughly **linearly**
because the limiting current forces the beam (and caustic) further from the
wall as χ grows.

![Fig. 2.10 recomputed](figures/kern1996_fig2_10_power_limits.svg)

*Fig. 2.10 (recomputed by MUGS from Kern's Eqs. 2.30 and 2.31 with the
parameters printed on his figure; P_out = 0.85 P_dif). The curves agree with
Kern's: hollow 2.5 MW at χ = 100 and 4.3 MW at χ = 160; coaxial reaches
8 MW at χ ≈ 129. After Kern 1996, Fig. 2.10 (p. 30).*

The equations, what each one bounds:

- **(2.30), hollow cavity, wall loading + limiting current:**
  χ² ≥ [2.8√π / (c³√(μ₀σ))] · f^2.5 · 4π(L/λ₀) · P_dif · (Q_dif/Q_min) /
  (ρ_ohm,max · (1 − exp[−17 070 A · U_B η_elec γ_in (β∥,in/√3)³ / (2 P_dif)]))
  — the smallest eigenvalue that keeps the wall loading below ρ_ohm,max
  while the beam current stays below I_lim/2. Implicit in P_dif.
- **(2.31), coaxial cavity, wall loading only:**
  P_dif ≤ ρ_ohm,max (1 − (m/χ)²) c³√(μ₀σ) χ² / (f^2.5 · 4π(L/λ₀) ·
  (Q_dif/Q_min) · 2.8√π) — the limiting current no longer binds, so the
  bound is quadratic in χ.
- **(2.32), wall loading + minimum Fresnel parameter, any χ:**
  P_dif ≤ [c³√(πμ₀σ) / (2.8 · 64)] · (L/λ₀)³ ρ_ohm,max /
  (f^2.5 (Q_dif/Q_min) C²_F,min) — eigenvalue-independent ceiling; 7.8 MW
  for the Fig. 2.10 parameters with C_F = 0.7.
- **(2.33), wall loading + emitter current density:**
  χ²_mp ≥ (π f_c f sin θ_T P_dif / (η_elec U_B c² J_E,max b β⊥))² +
  [2.8√π / (c³√(μ₀σ))] · f^2.5 (Q_dif/Q_min) 4π(L/λ₀) P_dif / ρ_ohm,max
  — the gun's emitter (current density J_E,max, emitter angle θ_T,
  compression b) sets a minimum mode size.
- **(2.34), the equality case of (2.33):**
  |m| = P_dif π f_c f sin θ_T / (η_elec U_B c² J_E,max b β⊥) and
  R_e ≈ R_c ≈ |m| λ₀ / (2π) — then m and the beam radius no longer depend
  on χ.

The actual limit is the smallest of all bounds. Kern's program (Kern and
Iatrou 1996, App. A1.4) searches U_B, b and m/χ for the largest power that
respects every limit in Table 2.1; it also gives a starting point for cavity
design.

**N18. Table 2.1: limits on gyrotron power (p. 31).**

| Quantity | Meaning | Limit (1996) |
|---|---|---|
| *Technology (CW)* | | |
| ρ_ohm | ohmic wall loading | ≤ 2–3 kW/cm² |
| J_E | current density at the emitter | ≤ 3–10 A/cm² |
| E_E | electric field at the emitter | ≤ 70–100 kV/cm |
| *Physics* | | |
| I_B | beam current | ≤ I_lim/2 |
| Q_dif | diffractive Q | ≥ Q_min |
| C_F | Fresnel parameter | ≥ 0.5–1 |
| J_E/J_sc | emitter / space-charge-limited current density | ≤ 0.15–0.3 |
| *Manufacturing (used so far)* | | |
| R_E | mean emitter radius | ≤ 55 mm |

Summary: wall loading, emitter current density and the Fresnel parameter are
the three that bind most often; in hollow cavities the limiting current too.
Frequency itself is limited by the magnet (unless a cyclotron harmonic is
used). *Comment:* W7-X's numbers against this table are in Q4.

**N19. Table 2.2: maximum CW output power at 140 GHz (p. 34).** Common
parameters: f = 140 GHz, α = 1.5, η⊥ = 65 % (η_tot > 35 %),
σ = 1.42·10⁷ S/m, Q_dif/Q_min = 1.2, P_out/P_dif = 0.85 (15 % losses).
Conservative limits: ρ_ohm ≤ 2 kW/cm², J_E ≤ 3 A/cm², C_F ≥ 1,
R_E ≤ 55 mm, J_E/J_sc ≤ 0.2. Progressive limits: ρ_ohm ≤ 3 kW/cm²,
J_E ≤ 7 A/cm², C_F ≥ 0.7, R_E ≤ 80 mm, J_E/J_sc ≤ 0.3. Each cell gives the
eigenvalue χ found by the optimiser and P_out in MW; for the hollow cavity,
results needing χ > 60 are in brackets (probably unusable because of mode
competition).

| Limits | Geometry | μ = 16 | μ = 19 | μ = 22 | μ = 25 |
|---|---|---|---|---|---|
| conservative | hollow | χ 60: 1.1 | χ 60: 1.1 (χ 69: 1.3) | χ 60: 1.1 (χ 75: 1.4) | χ 60: 1.0 (χ 79: 1.5) |
| conservative | coaxial | χ 60: 1.1; χ 63: 1.2 | χ 60: 1.1; χ 73: 1.6 | χ 60: 1.1; χ 81: 1.8 | χ 60: 1.0; χ 87: 2.0 |
| progressive | hollow | χ 60: 1.6 (χ 75: 2.1) | χ 60: 1.7 (χ 79: 2.3) | χ 60: 1.8 (χ 85: 2.4) | χ 60: 1.7 (χ 87: 2.4) |
| progressive | coaxial | χ 60: 2.3; χ 85: 3.2 | χ 60: 2.1; χ 97: 4.3 | χ 60: 1.9; χ 115: 5.9 | χ 60: 1.7; χ 120: 6.5; χ 137: 7.9 |

Summary: at χ = 60 (the W7-X class) both geometries give about the same
power, 1–2 MW. The coaxial advantage appears only because it can use higher
eigenvalues: 2 MW (conservative) to about 8 MW (progressive, χ = 137,
μ = 25), against at most about 2.4 MW for a hollow cavity even if χ ≈ 85
were usable. Chapter 8 summarises this as 3–8 MW coaxial vs at most 2 MW
hollow at 140 GHz.

## Figure: W7-X competitors (MUGS, not in Kern)

![W7-X competitors](figures/kern1996_w7x_competitors.svg)

*TE modes within ±5 % of TE₂₈,₈ for the W7-X cavity radius, coupling at
R_e = 10.1 mm relative to TE₂₈,₈ co-rotating. Computed with `mugs.modes`;
illustrates Kern Sec. 2.3.5 (Q2).*

## Sources named in Chapters 1–2 (added to the inbox)

Nate's TODO items; full citations from Kern's reference list (p. 219 ff.),
DOIs found 2026-12-20 where they exist:

- Nickel and Heidinger 1992, survey of vacuum windows (conference) → window
  power limits (single-window power is the main CW limit, N1).
- Nusinovich et al. 1994, *Theory of gyrotrons with coaxial resonators*,
  IEEE TED 41(3) 433–438, doi 10.1109/16.275231; Barroso and Correa 1992,
  TE₄₂,₇ coaxial cavity for 1 MW / 280 GHz, IJIMW 13, 443–455,
  doi 10.1007/BF01010704 → coaxial cavities.
- Iatrou et al. 1995, EU feasibility study of a 170 GHz / 1 MW CW gyrotron
  for ITER, IJIMW 16(6) 1129–1158 (Kern a co-author) → depressed collector,
  65–70 %. Confirmed 2026-12-20: the feasibility study gives about 0.65
  system efficiency with a one-stage collector and 0.70 with two stages
  (its Eq. 3, Fig. 6). (Kern's other "Iatrou et al. 1995" is a 165 GHz
  coaxial conference paper.)
- Nusinovich 1981, *Mode interaction in gyrotrons*, Int. J. Electronics
  51(4) 457–474, doi 10.1080/00207218108901349; Dumbrajs 1993, review of
  Soviet mode-competition theory, chapter 4 of Edgcombe (ed.), *Gyrotron
  Oscillators*, Taylor & Francis; plus Nusinovich, *Theory of mode
  interaction in the gyrotron*, KfK 4111 (1986), free on KITopen → mode
  competition.
- Goldenberg and Litvak 1995, *Recent progress of high-power millimeter
  wavelength gyrodevices*, Phys. Plasmas 2(6) 2562–2572,
  doi 10.1063/1.871218; Thumm 1996, *State-of-the-art … update 1995*,
  FZKA 5728, free on KITopen → TE₂₂,₆ experiments.
- Also used above: Ganguly and Chu 1984, *Limiting current in gyrotrons*,
  IJIMW 5(1) 103–121, doi 10.1007/BF01014037; Correa and Barroso 1993,
  space charge in coaxial cavities, Int. J. Electronics 74, 131–136.

## Still to read

Chapters 4–7 and the appendices (coaxial eigenvalues and corrugations, the
CAVITY code and its verification, starting-current studies incl. backward
waves (Sec. 6.2), the FZK experiment, Table 7.2). A second translation round
can cover them.
