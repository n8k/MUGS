# Notes on Dumbrajs and Nusinovich 2013

**Citation key:** `dumbrajs2013misalignment`

O. Dumbrajs, G. S. Nusinovich, "Effect of electron beam misalignments on the gyrotron
efficiency", *Physics of Plasmas* 20 (2013) 073105, doi:10.1063/1.4813257.
- **Licence:** AIP, all rights reserved. These notes paraphrase and keep only numbers.
- **Read in full:** 6 pages, 2026-12-30.

## What it is

The first treatment of a **tilted** electron beam in a conventional cylindrical
gyrotron. Earlier work handled only a beam shifted parallel to the cavity axis:
- linear theory: `dumbrajs1994eccentricity` and its references;
- MIT experiment: Blank, Kreischer and Temkin 1994;
- nonlinear theory: Nusinovich, Dumbrajs and Levush 1995;
- self-consistent theory: Airila 2003.

The paper applies the theory to the EU 1 MW 170 GHz TE32,9 ITER gyrotron (MUGS's
`egyc-170-te32-9`), with the field profiles of two possible magnets (Oxford Instruments
and Ansaldo).

## The model (Sec. II)

**Coupling with an offset beam (their Eqs. 1–5).**
- **Concentric beam:** an electron whose guiding centre sits at radius R_b and angle ψ
  couples to a rotating TE_{m,p} mode at harmonic s through J_{m−s}(k⊥R_b) e^{i(m−s)ψ}.
- **Offset beam:** if the beam axis is displaced by d, Graf's addition theorem turns
  this into a sum over q of J_q(k⊥d) · J_{m−s−q}(k⊥R_0) · e^{iqψ}. Here R_0 is the
  guiding-centre radius in the beam's own frame. With d below a wavelength, a few terms
  of q suffice.
- **Tilt:** d varies along z. With the beam axis entering at (x00, y00) and tilted by
  angles (α_x, α_y),
  d(z)² = (x00 + z tan α_x)² + (y00 + z tan α_y)².
- **The working function:** everything is folded into one factor T(z, ψ), the coupling
  at (z, ψ) divided by the concentric coupling in the cavity's straight section.
  - It multiplies the field in the electron equations, and its conjugate weights the
    beam's source term.
  - For an ideal beam T depends only on z. It falls below 1 where the wall widens (k⊥
    falls) or the field weakens (the beam spreads, by Busch's theorem). Both move the
    guiding centres off the peak of the RF force, which is how the beam separates from
    the wave after the cavity.
  - In the uptaper the two effects partly cancel, so a magnet whose field falls there
    keeps T nearer 1 (their Fig. 3a).

**Equations.**
- **Field shape:** a cold-cavity axial profile f(ζ), as in MUGS-2. The paper calls this
  the cold-cavity approximation.
- **Amplitude:** a time-dependent amplitude, as in their earlier mode-competition work.
- **Electrons:** averaged over the angle around the axis ψ as well as the entry phase.
- **Two modes (Eqs. 11–16):** co- and counter-rotating TE±m,p with the same Q. An
  offset or tilt couples them directly through e^{i2mψ}, which a symmetric beam
  cannot do.

## Results for the EU 170 GHz tube (Secs. III–V)

**Beam inputs not stated.** The paper gives no beam voltage, current or pitch factor,
and the wall profile only as a drawing (Fig. 1). So none of the numbers below can be
reproduced as they stand.

- **A parallel shift of 0.25–0.5 mm** leaves T(z) practically unchanged. 1.5 mm changes
  it visibly (Fig. 3b).
- **Tilt:** a 0.25 mm entry shift plus a 0.5° tilt already weakens the coupling of some
  beamlets after the cavity (Fig. 4).
  - The damage is greatest in the output part.
  - At 1° the axis has moved 1.9 mm by 110 mm, more than the 1.76 mm wavelength.
- **Efficiency maps over the entry shift (Fig. 5):** for a pure shift and for 0.5° and
  1° tilt.
  - With the entry shift chosen well, the peak efficiency is practically the same in all
    three.
  - So a tilt can be compensated by a shift that centres the beam on average.
- **Fig. 6:** efficiency against tilt, with and without that compensation.
- **The authors' summary:** significant deterioration above about 0.4–0.5° tilt or
  0.4–0.5 mm parallel shift.
- **Co- and counter-rotating competition (Figs. 7–9):**
  - Tilt and shift both make the two waves coexist with steady amplitudes.
  - Above about 0.8 mm shift the counter-rotating wave is the larger one, and the
    efficiency falls by a factor of two or more.
  - The authors add that the counter-rotating content also degrades the mode converter,
    so the total efficiency falls faster than the interaction efficiency.
- **Velocity spread (Sec. V):** six fractions, no energy spread. A 6 percent rms spread
  in v⊥ lowers the efficiency:
  - from 0.28 to 0.22 with a centred beam;
  - from 0.05 to 0.009 with a 1 mm shift.
- **After-cavity interaction:** a small tilt could weaken it, since it weakens the
  beam's coupling in the uptaper. They leave this for a separate study.

## For MUGS

**R22 (beam offset and tilt, post-v1).** This is the recipe to follow. MUGS-4
(`timedep.run_modes`) already divides the beam into beamlets at 7 or more guiding-centre
angles ψ. An offset or tilt would:
1. replace each beamlet's coupling J_{m−s}(k⊥R_b) by the Graf sum at its ψ and z;
2. let modes with azimuthal indices m and −m (or m and m′ with m − m′ in the sum's
   range) couple through the beamlets, which they cannot do with a concentric beam;
3. for MUGS-3 (single mode), average the beamlets' gain. MUGS-3 now has one ψ-independent
   coupling, so this is the larger change.

**The EU tube's 0.69 mm is not an operating offset** (settled 2026-12-30 from
`gantenbein2017euiter`, Sec. 3, read again).
- **How KIT checked the alignment:** in short pulses, transverse superconducting dipole
  coils inside the KIT magnet shift the beam radially in the cavity.
  - They record where TE32,9 gives way to its neighbours as the coil currents change.
  - Those switching points form a circle around the currents where the mode is properly
    excited.
  - The circle's centre, measured from zero current, shows how far the magnetic axis is
    off the cavity axis.
- **The result:** the centre lay at currents that shift the beam by about (0.56, 0.41) mm.
  - So the magnet axis was off by about 0.69 mm, and the coils corrected that.
  - With those currents set, the beam was centred: 930 kW at 26 percent, LVOP, no
    depressed collector.
- **What follows:** the tube never ran 0.69 mm off-centre, so its 1 MW at 30 percent
  does not contradict this paper's Figs. 5 and 8.
  - The catalogue note's wording ("offset of the beam against the cavity axis") was
    misleading and is corrected.
  - The radius of the circle, how far the beam can move before the mode switches, would
    be the test of an R22 model. The paper does not give it; its ref. [5] (Rzesnicki et
    al., IRMMW-THz 2012) describes the method.

**No benchmark yet.** A comparison needs the beam behind the paper's figures. The
`egyc-170-te32-9` cavity is not a preset either (`has_cavity_profile = false`).
EOF
python3 - <<'EOF'
p='/home/claude/mugs/TODO.md'; s=open(p).read()
old="""        preset). Draw them when a preset gains one [@dumbrajs1997insert]."""
new="""        preset). Draw them when a preset gains one [@dumbrajs1997insert].
        Modelling recipe for a shifted or tilted beam [@dumbrajs2013misalignment]:
        Graf's addition theorem gives each guiding-centre angle ψ its own
        coupling (a short sum over q of J_q(k⊥d) J_{m−s−q}(k⊥R_b) e^{iqψ}, d
        varying along z for a tilt). MUGS-4's beamlets at several ψ can take it
        directly, and it couples TE±m,p through the beam. Before using the EU
        tube's 0.69 mm offset: by that paper it should cost much of the
        efficiency, yet the tube gave over 1 MW at 30 percent; check where
        `gantenbein2017euiter` measured it (research/NOTES_DUMBRAJS_2013.md)."""
assert s.count(old)==1; open(p,'w').write(s.replace(old,new))
EOF
cd /home/claude/mugs && PYTHONPATH=src timeout 120 python3 -m pytest -q tests/test_bibliography.py tests/test_bib_todo.py 2>&1 | tail -1