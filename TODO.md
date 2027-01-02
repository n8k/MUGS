# MUGS — Master to-do list

The single list of open actions for MUGS. Detailed or long-running items get a
GitHub issue and are linked from here. Milestone done-criteria live in
`docs/PROJECT.md`; this list is for the concrete next actions.

Status: `[ ]` open · `[~]` in progress · `[x]` done (move to *Done* with the date).

## Approvals and project admin

- [ ] Update the GitHub about page: Abstract, About the Physics, About the
      Code. (Nate)
- [x] (public as of 2026-12-30) **Make the GitHub repository public** (or change the site's links): mugs.n8k.org
      links to the source, MODEL.md, CITATION.cff and GitHub issues, which are 404 for
      visitors while it is private. Optional: set `MUGS_CONTACT` for /about. (Nate)

## Milestones (next up)


- [x] **M8 closed** (2026-12-31, PROJECT.md decision log): reruns with chain 0.9.7 in research/NOTES_MUGS4.md. Two MIT criteria not met.
- [ ] Publish the two W7-X start-up records 598e260aff49757e and b8afc3c810e7faa3 (Nate: `tools/publish_results.sh`).
- [ ] **M9 electron gun** (approved 2026-12-31; research/NOTES_GUN_G1.md):
  - [x] G1 by adiabatic theory (`src/mugs/gun.py`), checked on four guns; W7-X acceptance test passes. Criteria 1 and 2 met.
  - [x] Voltage scaling (criterion 3): exponent 1.19-1.27 for diodes, 0.5 for the MIT 170 GHz triode, theory 1. G1 is not enough.
  - [x] What alpha and spread errors do (item 4, 2027-01-01): power, field and the winning mode, for three tubes (the mode with FZK 140 GHz
        in place of MIT 170 GHz). +-10 percent in alpha shifts mode boundaries but explains neither the MIT map nor SN6's switch (research/NOTES_MUGS4.md).
  - [ ] The MIT map's TE20,7 and TE23,6 points: won in none of six maps (alpha, spread, noise). Next suspects: the field offset (+36 mT map, not
        rerun since the noise-floor fix) and a misaligned beam.
  - [x] An off-centre beam in MUGS-4 (2027-01-02): up to 0.6 mm explains neither BVERI's TE-19,7 nor SN6's switch. At 0.9 mm, past the
        limit set beforehand, SN6 switches at the measured voltage with about the measured powers, in three noise sets, but TE28,8 is
        60-70 MHz too low (research/NOTES_MUGS4.md).
  - [x] The 60 MHz drop is real in this model: an independent steady calculation agrees (`tools/beam_shift_steady.py`). It counts against
        a 0.9 mm shift in SN6 unless its cavity radius was about 10 µm below nominal.
  - [x] A wider alpha spread for SN6 (2027-01-02): takes the excess power away at the right frequency, but would have to grow from at most 20
        percent at 83 kV to about 37 at 87.7 kV (research/NOTES_MUGS4.md).
  - [ ] W7-X SN7's field sweep at 82 kV [@schlaich2015timedependent, Fig. 6.5]: digitise it and run MUGS-4 on it. Energy and alpha are nearly
        constant there, so it tests the loss of TE28,8 without the voltage sweep's unknowns.
  - [x] G3, a trajectory code (Nate, 2026-12-31): `src/mugs/gunoptics.py`; MIT 170 GHz gun: α 1.61 against 1.6, p⊥ within about 3 percent of EGUN
        along its curves (research/NOTES_GUN_G3.md).
  - [x] Second gun, MIT 110 GHz diode (research/NOTES_MARCHEWKA_2006.md): α against voltage within 0.043 of the probe once pinned at one point;
        absolute α too high, because the published cathode fields do not fit the published α.
  - [x] Third gun, MIT 140 GHz inverted (research/NOTES_ADVANI_1999.md): pinned at one point, α follows EGUN along voltage, current and
        anode position within 0.04 (0.15 at α 2.4), where adiabatic theory fails.
  - [ ] More guns with published outlines (research/MIG_REFERENCES.md); reflected electrons above α about 2.
  - [x] α from the gun on mugs-web and in sweeps (item 5; `gun.carry`, `alpha_from`): W7-X and MIT 110 GHz, from one known point.
  - [x] The MIT 170 GHz triode: table made and tested, not offered (research/NOTES_GUN_G3.md): against the measured cathode-voltage scans it is
        worse than leaving α alone. The tube keeps typed α.
- [ ] After the noise-floor fix, not run again yet: the MIT map at +36 mT and the FZK overshoot runs (87 -> 91 -> 87 kV).
- [x] **M8 MUGS-4 (closed 2026-12-31; approved 2026-12-24, tolerances 2026-12-25):** P1 → P2 → P3.
  - [x] P1 (R24, 2026-12-25, chain 0.8.0): `src/mugs/relativistic.py`,
        gyro-averaged electrons with exact γ, RF magnetic force and full
        Bessel functions; in MUGS-3 as `GyrotronParams.electron_model =
        "relativistic"` (default stays `"slow"`). Criterion (1) met: against
        the full orbit (`data/reference/fullorbit_gaussian.csv`, 511 electrons)
        plateau within 0.0004, edge within 0.0001 in Δ, β⊥ 0.15–0.45, both
        profiles; MUGS-3 within 0.32 percent of the slow model at β⊥ 0.15, gap
        0.14 β⊥². Reported: MIT branch end 4.4034 → 4.3946 T (MAGY 4.37 T),
        best power 1.646 → 1.741 MW (`research/NOTES_MUGS4.md`).
  - [ ] P1 leftovers: a mugs-web control for the electron model (batch and
        `GyrotronParams` only for now); start currents and the competitor
        stage still use the slow equations. (The R27 records are the sweeps
        `sweeps/mugs4_p1_*.toml`.)
  - [x] W7-X with relativistic electrons: branch maximum P_rf 1.126 MW, P_out
        1.069 MW, about 7 percent above the slow model's 1.006 MW that matched
        TH1507's published 1 MW (M6). Decide whether the M6 benchmark is re-read
        with the relativistic model and what closes the new gap (spread,
        neutralisation, the real pitch factor). (Nate)
        Checked 2026-12-25 (`research/NOTES_M6_RELATIVISTIC.md`): with M6's
        inputs the relativistic model fails the prototype (+11.4 percent);
        with real copper (1.7 x), the gun's 2 percent spread and 60 percent
        neutralisation on the long pulse it lands both measured points in
        the band (+0.6 / −2.0) and the slow model drops out (−5.0 / −8.9).
        Against the four codes and KIT's 236 GHz design it is not closer, so
        under the replacement rule the slow model stays the default.
  - [x] P2 (R25): time-dependent single mode (2026-12-25, `timedep`,
        research/NOTES_MUGS4.md P2). Settles on MUGS-3 from noise at soft
        points (W7-X 5.60 T, MIT 4.48 T, both electron models): power within
        0.6 percent, frequency 2e-6. MIT downward sweep (slow electrons): stops
        at about 4.4004 T (quasi-static), 1 mT below MUGS-3's fold; the whole
        branch is stable; MAGY's 4.37 T not approached. Records: timedep/*.toml.
  - [x] P2: the MIT sweep with relativistic electrons (EliteDesk, 2026-12-25,
        timedep/manual/): follows the relativistic branch (1.7385 MW at
        4.3968 T) and stops at 4.3904 T, about 4.393 T quasi-static, 2 mT
        below MUGS-3's relativistic fold (numerical: the steady states are the
        same). Time dependence explains none of MAGY's 33 mT offset; about
        25 mT is left after P1 (research/NOTES_MUGS4.md, corrected 2026-12-26).
  - [ ] Whether the MIT 0.3–0.6 percent settling offset is the spread
        classes' phase discretisation (P2).
  - [x] Voltage ramps (2026-12-25, `timedep.DiodeGun`): p_perp ∝ V, depression
        from MUGS's formula scaled to the preset's; a 70 → 81 kV start-up at
        W7-X's 5.56 T reaches MUGS-3's 0.955 MW state (noise at fixed 81 kV:
        0.12 MW). Progress log for long runs (every 1000 steps).
  - [ ] P3 (R26): multimode, mode competition, start-up.
        Candidate method: Phaedra's per-mode energy-conservation system
        e_c,n(f₀, f₁, …) = 0 [@pagonakis2025phaedra] (MODEL.md §3.8).
    - [x] Step 1: competitors by frequency and coupling (2026-12-25, chain
          0.8.2). W7-X: the counter-rotating TE25,9 starts at 26.9 A at
          5.56 T, below the 40 A beam. (Chain 0.9.0: self-consistent linear
          start currents; five competitors below 40 A, lowest TE-24,9 at 20.9 A;
          research/NOTES_LINEAR_START.md.) MIT: TE19,7 selected; the V-2003 against
          V-2005 difference does not show in start currents.
    - [x] Step 2: multimode core in `timedep` (2026-12-25, `run_modes`,
          research/NOTES_MUGS4.md P3 step 2). One mode reproduces `run`
          exactly; W7-X 5.60 T: TE28,8 suppresses TE25,9 from equal seeds, an
          established TE25,9 holds off TE28,8; the beam's power is the modes'
          sum within 1e-3. Record: timedep/mugs4_p3_w7x_competition.toml.
    - [x] Voltage ramps with several modes (2026-12-26): `run_modes(gun=)`,
          `modes_gun_for`; one mode reproduces `run(gun=)` exactly; run files
          take `voltage_kv` with `modes`.
    - [ ] Relativistic electrons with several modes: the RF magnetic term
          leaves out the beat's z derivative and uses the operating mode's
          Bessel factors (small, not yet measured).
    - [ ] Step 3: MIT V-2003 against V-2005. Mode maps of both cavities at
          96 kV, 40 A now digitised (choi2005iter120 Figs. 4–5:
          data/reference/choi2005_fig4_v2005_modemap.csv,
          choi2005_fig5_v2003_modemap.csv), with power against field for both
          (choi2005_fig3.csv). Test: TE19,7 near the TE22,6 optimum for V-2003,
          absent for V-2005.
          First runs 2026-12-27 (research/NOTES_MUGS4.md, "Three checks"): with a
          noise floor TE19,7 takes TE22,6's low-field edge, but in both cavities;
          at 4.400-4.415 T the start-up noise picks the mode. Next: 10 or more seeds
          per point in both cavities (EliteDesk). `modemap.run_point` now keeps a
          noise floor (10 W, `StartUp.floor_w`); the first map runs had none and
          are to be repeated. `run_modes(floor_w=)` also takes one floor per mode;
          `tools/mit_seed_batch.py` runs the seed batch (draw 0 is the notes' noise;
          draws 1-10 vary each mode's floor 3-100 W and its seed); draw 0 at
          4.410 T reproduces the notes (V-2003 TE-19,7 1.54 MW, V-2005 TE22,6
          1.22 MW). Both batches ran on the EliteDesk (2026-12-28;
          research/NOTES_MUGS4.md): TE19,7 in 4 of 30 runs in V-2003 and 8 of 30
          in V-2005 (p = 0.33), so the measured difference is not reproduced; the
          map scores 12 of 42 (0.29, criterion 0.70: not met). In 23 of the 30
          misses the measured mode has no high-power state at that field, and
          alpha alone does not explain it. Anderson's thesis (read 2026-12-28)
          rules out the voltage rise, and puts all three TE_m,6 ends 37-53 mT below
          MUGS, while MAGY's voltage scan there agrees with MUGS
          (research/NOTES_ANDERSON_2005.md). Next: the field scale (0.8-1.3
          percent), and alpha at high cathode field, before more cavity runs.
          Nate decides what the unmet criterion means for M8.
          The V-2003 map's measured points (anderson2004psfc Fig. 3, lower
          and upper cathode-field limits per mode) agree with Choi's lines
          within 2 mT; with them come the probe and EGUN α along the TE22,6
          sweep (Fig. 6) and the 4.4 T voltage scan (Fig. 8)
          (`data/reference/anderson2004_*.csv`, NOTES_ANDERSON_2004.md). The
          cathode field maps to α and beam radius through the report's Eq. 2,
          anchored at the best TE22,6 point.
    - [~] Step 4: one published start-up scenario: Schlaich's EURIDICE
          start-up of W7-X SN6 (schlaich2015timedependent Figs. 3.5–3.6,
          `data/reference/schlaich2015_startup.csv`; research/NOTES_MUGS4.md,
          P3 step 4). Cold beam, 21 modes (2026-12-26): TE28,8 co alone at the
          end, 798 kW, 140.2875 GHz (EVRIDIKI 753 kW, 140.304; SELFT 763 kW,
          140.276; measured 140.297, corridor 711–820 kW); TE28,8's rise inside
          the band of KIT's two codes; transients differ, as they do between
          those codes. Tolerances approved 2026-12-26 (PROJECT.md decision
          log). Records on the EliteDesk (chain 0.9.1, 2026-12-27), both meeting
          them: cold 0d41a7623d659fe6, 791 kW diffracted, 140.2878 GHz; with the
          8 percent α spread 49dc7b9669b20a36, 787 kW, 140.2872 GHz, TE28,8
          99.8 percent, rise 1257/1599/1906 ns. Replaced by the 0.9.7 records above.
    - [ ] Extra test, outcome open (not a criterion): Tax 2013's measured
          start-up of the MIT V-2005 tube (research/NOTES_TAX_2013.md,
          data/reference/tax2013_startup.csv): backward-wave TE21,6,4,
          TE21,6,3, TE22,6,2 before TE22,6,1 during the voltage rise, at 4.38
          and 4.45 T. First look (linear start currents, 2026-12-26): no
          q ≥ 2 mode starts at 47–69 kV, and TE23,6 starts first, which was
          not seen. Needs axial modes in `run_modes`' list, and reliable
          linear start currents for low-Q axial modes.

- [ ] **Validation rows still to add** (`src/mugs/validation.py`): the efficiencies,
      operating frequencies and Q with the beam that the run page compares
      (`[<tube>.compare]`), so every published point has a status.

- [ ] **After M7** (left over from M7; none blocks M8):
  - [ ] Coaxial limiting current and space-charge depression (ARCHITECTURE
        `coax` row; Rześnicki Eq. 3.44): the depression is an input for now.
  - [x] The invented magnet could not carry KIT's 50:1 compression (beam stage
        error on mugs-web, 2026-12-25). `magnet.magnet_for_beam` now keeps the
        W7-X-like coils where they carry the beam and otherwise shortens the
        main coil and widens the gun coil (KIT 238: 80 mm main coil, tracked
        alpha 1.31 against 1.22). Plots only; no result changes. A sourced coil
        set per tube is still open (catalogue, R20).
  - [x] `mit-110-te22-6` spread (2026-12-24): Anderson 2004 p. 4 gives
        delta v_perp / v_perp = 2.5 percent, so it moved from `alpha_spread` to
        `beta_perp_spread_rms`. Best power 1.657 to 1.653 MW.
  - [x] Velocity-spread discrepancy (2026-12-25, chain 0.7.0,
        `research/NOTES_SPREAD.md`): MUGS-3 lost about half the power other
        codes lose to a spread. Not numerics and not the equations (a spread
        class rescales exactly into the cold-beam equation): the distribution.
        EURIDICE and TWANG draw a Gaussian in alpha (kalaria2017phd App. A.3);
        MUGS drew a Gaussian in v_perp, 9 classes. Now Gaussian in alpha, 25
        classes of 64 phases (`spread_distribution`; "perp" keeps the old
        form). Kalaria's W7-X benchmark (App. A.5): MUGS-3 loses 4.5 / 7.3
        percent at 15 / 20 percent alpha spread, TWANG 4.3 / 7.1 (test).
  - [ ] Choi's MAGY "5 percent" spread costs 14 percent (choi2006v2005);
        MUGS about 4 percent in any reading. Find what MAGY's "5 percent" is
        (energy spread too? a fixed field?) before tuning to it.
  - [ ] mugs-web: offer `spread_distribution` (Gaussian in alpha or v_perp) in
        the form; it uses the default (alpha) and the label says so.
  - [ ] Catalogue windows that are not diamond (MIT: fused quartz) run with a
        diamond disc resonant at the operating frequency (marked assumed):
        window.py has no quartz values yet.
  - [ ] Window heating (W2), if wanted: aiello2025w7xwindow gives a full
        benchmark for TH1507U's edge-cooled disc (1.8 mm by 106 mm, 20 mm
        beam, coolant data, peak temperatures for 0.55–1.5 kW absorbed,
        temperature-dependent conductivity). MUGS's absorption already matches
        the paper's formula (research/NOTES_AIELLO_2025.md).
  - [ ] Cavity heating and deformation, if wanted: rao2019wband95 tabulates
        inner-radius growth and outer temperature of a 95 GHz TE6,2 cavity
        for five fin designs, five cooling coefficients and three wall
        thicknesses (low-weight source; research/NOTES_RAO_2019.md).
  - [ ] MUGS-3 known left-overs from the MIT alpha scan 1.20–1.70 (chain
        0.6.2): alpha 1.63 finds no state (also before the fixes); the best
        power wobbles by up to 1 percent between neighbouring alphas up to
        1.55 and up to 3 percent above 1.6, from resolving the fold edge.
        None affects a current preset's operating point.
        2026-12-26, chain 0.9.1: the branch is now followed along itself to its
        fold (`selfconsistent.trace`), so the end and the best power are smooth
        in alpha from 1.20 to 1.70 and in current from 40 to 70 A; before, the
        end jumped by up to 27 mT and alpha 1.60-1.70 could stop on one state
        (research/NOTES_MUGS4.md, "The branch end in the chain"). Left: alpha
        1.625 ends about 1.5 mT above its neighbours.
  - [x] **B(z) on the MIT branch end** (2026-12-25, `research/NOTES_BZ.md`):
        checked with both electron models (Tax's MIT magnet shape; W7-X with
        the invented magnet's shape). With the peak on the straight section
        the best power changes under 0.6 percent and the MIT branch end moves
        2–3 mT up, away from MAGY; off-peak placement raises it further. Not
        the cause of the MIT offset, nor of the relativistic W7-X overshoot.
  - [x] Competitor check misses the mode that matters for MIT: the
        `competitors` stage only looks at TE_{m±1,p} (co-rotating), but the
        V-2003 cavity lost its efficient region to the counter-rotating
        TE19,7 (choi2006v2005, Figs. 5–6 and 10). Pick competitors by
        frequency and coupling (both rotations), e.g. every mode within the
        excitation band whose coupling at the beam radius is above some
        fraction of the operating mode's; MUGS-1 already gives TE19,7 at
        109.63 GHz in Anderson's cavity. Check: TE19,7's start current must
        dip below TE22,6's for V-2003 at low beam radius (rb/a 0.48) and not
        for V-2005. Also the M8 P3 (multimode) acceptance case.
        Done 2026-12-25 (M8 P3 step 1, chain 0.8.2): `competitor_candidates`,
        within 3 percent in cut-off eigenvalue, both rotations, coupling at
        least half the operating mode's, at most 8. TE19,7 is selected and the
        couplings cross near rb/a 0.5, but the start-current ratio is the same
        in both cavities (0.77 at rb/a 0.48), so the V-2003-only part of the
        check is not met statically. It is left to P3 step 3
        (research/NOTES_MUGS4.md, P3 step 1).
  - [ ] Insert-induced mode conversion (suspected missing physics): MUGS's
        coaxial cavity is single-mode on an equivalent hollow profile, so the
        tapered insert cannot convert TE_{m,p} into neighbours. Suspected cause
        of Q running 6–17 % high for modes with the caustic near or inside
        the insert, and of the TE25,22 / TE25,23 mixing. Check with a
        coupled-mode (multimode) cold-cavity calculation, e.g. with M8's
        multimode machinery; compare the band statistics
        (`research/NOTES_COAX.md`).
  - [ ] R22: insert offset or tilt and beam offset are not drawn: no
        complete preset has a source that gives them (the only offset in the
        catalogue, `egyc-170-te32-9`'s 0.56/0.41 mm beam offset, is not a
        preset). Draw them when a preset gains one [@dumbrajs1997insert].
        Modelling recipe for a shifted or tilted beam [@dumbrajs2013misalignment]:
        Graf's addition theorem gives each guiding-centre angle ψ its own
        coupling (a short sum over q of J_q(k⊥d) J_{m−s−q}(k⊥R_b) e^{iqψ}, d
        varying along z for a tilt). MUGS-4's beamlets at several ψ can take it
        directly, and it couples TE±m,p through the beam. Before using the EU
        tube's 0.69 mm offset: by that paper it should cost much of the
        efficiency, yet the tube gave over 1 MW at 30 percent; check where
        `gantenbein2017euiter` measured it (research/NOTES_DUMBRAJS_2013.md).

- [ ] **After M6** (v1 leftovers; none blocks M7):
  - [ ] Self-consistent start currents for the counter-rotating mode and the
        neighbours TE_{m±1,p} (still fixed-profile; ~0.8 s each). Post-v1,
        with mode competition.
  - [ ] Collector depression for the series tubes: only the Maquette record's
        (25 or 26.3 kV) is in reference.py; find the TH1507 series value.
  - [ ] Neutralisation for long pulses: now an input (`neutralisation`, chain
        0.8.1); with 60 percent the prototype (11.7 s) moves from +4.6 to −8.9
        percent (slow) or +9.2 to −2.0 (relativistic,
        research/NOTES_M6_RELATIVISTIC.md). Published value now in hand:
        about 57 percent in steady state for SN2i at 500 kW, time constant
        about 30 ms, plus thermal expansion of about 20 µm with about 140 ms
        (schlaich2015timedependent Ch. 7, research/NOTES_SCHLAICH_2015.md).
        Next: rerun the prototype point with 0.57. Time scale: TH1507U's frequency settles within about
        20 ms of the pulse start, attributed to neutralisation
        (ponomarenko2024edl). For the EU 170 GHz tube ARIADNE gives 70–75 percent
        (avramidis2018thermal): prototype −10.9 / −11.9 (slow), −3.9 / −4.9
        (relativistic). Long-pulse thermal expansion (15 percent there) is
        not modelled: see Cordova 2013 (`cordova2013w7xcavity`) for W7-X.
  - [ ] Kalaria Fig. 2.6: MUGS-3 is 1.9 % low (Table 2.8 agrees); check the
        cold-cavity frequency against KIT's CAVITY and the field it implies
        (`research/NOTES_VALIDATION.md`).


## Research

- [ ] **TH1507 frequency slopes against Krier 2024** [@krier2024pll] (research/NOTES_KRIER_2024.md): MUGS-3 on
      `th1507` at 5.60 T, 80 keV, 40 A, alpha 1.3 gives df/dB 1.28 MHz/mT and df/dW -11.2 MHz/keV against EURIDICE's
      1.05 and -9.9 (df/dalpha agrees, 169 against 166 MHz). Find why (field profile, depression, wall losses), then
      keep the three slopes as a regression test.
- [x] **Borie and Dumbrajs 1986 as a solver test** [@borie1986eigenmodes] (`data/reference/borie1986_table.csv`):
      `tests/test_borie1986.py` (2027-01-01): the Vlasov examples and the 3-degree table rows. `cavity.midsection` now
      takes the longest nearly straight run when there is no constant-radius one, so `solve_mode` finds the modes of a
      midsection opening by 0.1 degree. Left out: the KfK model resonator (its profile is not in the notes).
- [ ] **Tapered field in MUGS-3**: `selfconsistent` uses one uniform field. Muggli 1991 Fig. 5.3.3.7
      (`data/reference/muggli1991_gradient160.csv`, research/NOTES_MUGGLI_1991.md) measures TE0,1,1 power against a linear gradient
      (48 to 79 kW for g 0 to -0.188 per metre, with EGUN alphas), with the author's own calculation beside it; Malygin 2016's 124 mm cavity
      also needs a real profile. Add B(z) to the detuning, then compare.
      Sinitsyn and Nusinovich 2009 [@sinitsyn2009aftercavity]: with a uniform field MUGS also misplaces after-cavity interaction
      in the uptaper (their MAGY runs: 40 percent at the cavity exit, 45 at the uptaper end, 36 after the launcher).
- [ ] **KIT smoothing length** (research/NOTES_RUESS_2023.md): Ruess 2023 gives 2 mm (existing 170 GHz coaxial
      cavity) and 2.2 mm (redesign); MUGS matches their Q only with twice those values as roundings, while Dammertz
      2006 draws the same cavity with 4 mm. Check against a drawing before using a KIT thesis's "smoothing length".
      Piosczyk et al. 2004 [@piosczyk2004coax170] Fig. 1 also labels it "parabolic smoothing 4 mm", so for this cavity the
      thesis's value is half the drawn one; the redesign's 2.2 mm probably means 4.4 mm (MUGS Q 1202 and 1667 against 1094 and 1647).
- [ ] **Springer Nature offline since 2026-12-24** (cyber incident; still down on
      2026-12-29, no return date): SpringerLink, Nature and BMC. DOIs there cannot be
      checked or read. When it is back, try these, not yet read in full:
      [@gantenbein2011w7xprogress], [@genoud2019parasitic], [@ikeda2017jimtw],
      [@zapevalov2004aci],
      [@dumbrajs1994eccentricity], [@barroso1992te427], [@ganguly1984limiting].
      (Read through Guy since: piosczyk2006cmig and mig140ghz_jfe2010, 2027-01-01.)
      Also repeat the open-access search there: *J. Infrared Millim. THz Waves* and
      *Radiophys. Quantum Electron.* carry many gyrotron experiments.
- [ ] **Open-access experiments found 2026-12-29** (search, not yet read in full; get the
      PDF, then notes and bib entry before any use), best first:
  - [~] IAP 250 GHz, TE19,8 [@fokin2018phd]: read, data digitised, compared
        (`research/NOTES_FOKIN_2018.md`). Power within 6 percent; fields 35-75 mT too low in
        MUGS, the opposite sign to the MIT 110 GHz tube. The drawn wall and field do not fit
        each other, so no benchmark yet. EPJ Web Conf. 187, 01006 (2018) read 2026-12-29: no
        cavity drawing, does not settle the wall. Rev. Sci. Instrum. 89, 084702 (2018)
        [@denisov2018first250ghz] read 2027-01-01 (`research/NOTES_DENISOV_2018.md`): same power curve, no wall or
        field map either. Still needs a source for the wall.
  - [x] CAEP 140 GHz / 50 kW, TE7,3 [@ma2021caep140] (2026-12-29): read, digitised, compared
        (`research/NOTES_MA_2021.md`) and added as `caep-140-te7-3`: power within 4 kW of 56 over the
        whole curve, no field offset beyond 10 mT.
  - [x] CAEP 105/140 GHz (Hu et al. 2023, doi 10.11884/HPLPB202335.230114): read 2026-12-29, not usable: no
        cavity dimensions, only nominal fields (4.1 and 5.5 T). Its ref. 5 (Plasma Sci. Technol. 24, 035601,
        2022) may have the cavity.
  - [ ] IAP 230 GHz / 1 MW, TE33,13 (2025 conference paper, in Russian), read 2026-12-29: radius 17.38 mm, 9 mm
        long, 80 kV, 40 A, g 1.2: 800 kW, 25 percent, 230.1 GHz. beam 7.2 mm. No operating field, no tapers.
        Power only, a weak test. The 2022 paper (197-201.pdf at mwelectronics.etu.ru) has the 250 GHz tube's
        power against voltage.
  - [x] MIT 140 GHz, 1982-84 [@kreischer1984efficiency] (2026-12-29, `research/NOTES_KREISCHER_1984.md`): TE2,3 has no
        field offset (6 mT, 1 to 5 A), TE4,2 is 33-43 mT high, TE0,3 is held off its best field by mode competition.
        MUGS within 12 mT of MIT's own 1984 theory.
  - [x] That tube as a preset, `mit-140-te2-3`, TE2,3 at 4.1 A (2026-12-29).
  - [ ] Why that tube's power is below MUGS's.
  - [x] EPFL 8 GHz, TE0,1 [@muggli1991phd] (2026-12-30, `research/NOTES_MUGGLI_1991.md`): MUGS agrees with the author's
        code, and both put the field about 2 percent BELOW the measured one, the opposite sign to MIT 110 GHz.
  - [x] Is MUGS's lowest start current too high in low-order modes? No: full orbits in five tubes agree or are higher
        (2026-12-30, `research/NOTES_START_CURRENT_ORBITS.md`). A pitch factor above the design value explains the measurements.
  - [x] Window reflection on MIT 140 GHz (2026-12-30, `research/NOTES_WINDOW_REFLECTION.md`): explains TE2,3's slow
        frequency tuning; can explain up to 25 of TE4,2's 36 mT.
  - [x] Not the cause of MIT 110 GHz's 0.9 percent: its window reflects only 0-4 percent at TE22,6.
  - [x] Reflection checked against Muggli's chapter 6 (2026-12-30, `tools/muggli_reflection.py`): the long-line limit on the
        frequency range comes out right. Several solutions exist at strong reflection, and MUGS-3 cannot choose.
  - [ ] Reflection as an input: in MUGS-4, with the wave delayed by the line, so that the start-up picks the solution.
  - [x] Cavities with a slightly conical midsection and a long output guide (EPFL 8 GHz): `cavity.midsection` no longer
        takes the guide for the cavity (2026-12-30). All presets unchanged to the last bit.
  - [ ] French and Italian searches (2026-12-30): next is the 118 GHz TE22,6 tube for Tore Supra (OSTI 391210, only the
        abstract seen), the same mode as MIT 110 GHz. EPFL LRP 447 [@muggli1991lrp447] read 2026-12-30. Nothing usable in Italian.
  - [x] MIT 140 GHz megawatt tube [@kreischer1990megawatt], read 2026-12-31: catalogue entry `mit-148-te16-2`
        (TE16,2 at 148 GHz), not a preset (no straight length or input taper). Efficiency saturates at 20-25 percent
        above 20 A against 35-40 in theory; probed alpha falls with current. PFC/JA-90-37 [@kreischer1990pfcja9037], read 2026-12-31: a
        third, two-section cavity (1.2 MW, 32 percent), but no cavity dimensions in it either.
  - [x] MIT 250 GHz [@bajaj2007dnp], read 2026-12-29: no cavity dimensions, so not a benchmark; the authors' own
        linear theory puts the fundamental modes 0-60 mT above the measured fields.
  - [x] IAP 670 GHz (doi 10.1063/1.4757290): radius 4.54 mm, 6 mm long, 210 kW at 58 kV, 22 A;
        no field at the measured points. Weak test.
  - [x] Read 2026-12-29, not usable as benchmarks: Hughes 60 GHz (OSTI 5654022): cavity
        drawing has no dimensions, and its power-against-field curves are computed;
        Varian 140 GHz (OSTI 6721980): measured power against voltage and current at
        stated fields, but a complex TE0,2/TE0,3 cavity without dimensions.
  - [ ] **New tubes to add** (list of 2027-01-01, from Guy and @thumm2025stateoftheart; check it when new papers arrive):
    - [x] `fzk-140-te22-6` is a preset (2027-01-02), with assumed 4 mm roundings [@gantenbein1995order].
    - [ ] Its measured power is 42 percent below MUGS's. Look for Dammertz et al. 1999 (IEEE Trans. Plasma Sci. 27, 330), the
          experiment's own paper, for α, the spread and the power.
    - [ ] 17 modes with fields in that one cavity [@braz1998fzka6164]: does the field error follow the mode or the tube? (The caustic
          ratio 0.456 for TE26,6 and TE24,7 is printed so in the thesis, p. 102; theory gives 0.515 and 0.465. Our copy is right.)
    - [x] `bveri-140-te22-6` is a preset (2027-01-02) [@an2019resonator; @bentianliu2018te22].
    - [ ] BVERI modes against field: MUGS-4 never gives the measured TE-19,7 at 5.40-5.45 T (research/NOTES_BVERI_140.md).
    - [x] `kit-dband-140-te22-8` is a preset (2027-01-02), its tapers inferred from Fig. 3 [@samartsev2015dband].
    - [ ] Its nine measured modes (data/reference/samartsev2015_table2.csv): frequency and power of each in the one cavity.
    - [ ] `kit-28-te1-2-h2` to a preset: the drawing (Fig. 6.9, p. 73) gives lengths 29, 104, 47.8 and 19.35 mm, diameters
          16.06, 18.16 and 23.04 mm, angles 3.0, 6.0 and 4 degrees [@malygin2016secondharmonic]. The input angle does not fit its
          length and diameters as a full angle; settle that and the roundings first. Its gun
          outline is listed, so also a candidate for the next trajectory gun (M9).
    - [ ] KIT 170/204 GHz coaxial [@ruess2023multifrequency]: design only, no measured RF data yet.
    - [ ] Thales 118 GHz TE22,6 (Tore Supra, TCV): 0.53 MW for 5 s [@thumm2019review, p. 27]. No cavity dimensions found.
    - [ ] Entries only, no dimensions yet: CPI 117.5 GHz TE20,9 [@thumm2025stateoftheart, p. 8],
          Tsukuba 28 GHz TE8,3 [@thumm2019review, p. 27].
  - [ ] Still to open: Varian OSTI 5557047 (60 GHz) and 7272173 (140 GHz).
  - [ ] OpenAlex (2405 open works for "gyrotron starting current experiment"; first 50
        screened): page through the rest, then trace citations of the best ones.
- [~] Published TH1507 (W7-X) design values — gun, tunnel, cavity profile,
      launcher, window, collector, magnet
      ([issue #1](https://github.com/n8k/MUGS/issues/1)). Cavity wall profile
      found 2026-12-15 (all but the uptaper's exact shape) and in `reference.py`.
- [ ] Get the full text of Koppenburg et al. 2003 (W7-X long-pulse results, EC-12)
      [@w7x_longpulse_osti]: not found online 2026-12-18. Contact the
      corresponding author or request it via interlibrary loan. Cited in MODEL.md
      for the cavity type, Q.O. converter, window, grounded collector and the
      Maquette depression; the full text may settle 25 vs 26.3 kV and the
      uptaper shape (issue #1). (Nate; requested from G. Gantenbein
      2026-12-25, Outreach)
- [x] Avramides et al. 2012 (EURIDICE) read in full 2026-12-18
      (`research/NOTES_AVRAMIDES_2012.md`); set its `mugs_status` to
      `fulltext` in Zotero [@avramides2012euridice]. (Nate)
- [x] Pagonakis & Barnes 2025 read in full 2026-12-18
      (`research/NOTES_PAGONAKIS_2025.md`); set its `mugs_status` to `fulltext`
      in Zotero [@pagonakis2025phaedra]. (Nate)
- [x] Marti et al. 2024 read in full 2026-12-17 (`research/NOTES_MARTI_2024.md`);
      set its `mugs_status` to `fulltext` in Zotero [@marti2024overall]. (Nate)
- [x] Erckmann et al. 2003 (*The 10 MW ECRH and CD System for W7-X*) read in
      full 2026-12-23 from the FZK PDF (`fzk.bibliothek.kit.edu/zb/veroeff/55639.pdf`);
      set its `mugs_status` to `fulltext` in Zotero [@fzk_ecrh_w7x_10mw]. Its
      Fig. 2 gives the gyrotron's electrode potentials (MODEL.md §1.6). (Nate)
- [ ] Compare MUGS's 2nd-harmonic I–μ map
      (`research/figures/closure_map_n2.svg`, data in `closure_map_n2.csv`) with
      Danly & Temkin's Fig. 5 by eye; note any region that differs by more than
      one contour (0.1) [@danly1986generalized]. (Nate: needs the paper's figure)
- [x] M6 / R5b: total energy booked in K0 (cavity space-charge potential
      V_sc I reported as `out_cavity_potential_w`; test that a kinetic-only
      booking misses exactly that). The entrance/exit potential change of
      Marti et al. needs a space-charge model along z: post-v1.
- [ ] Read Badodi et al. 2021 in full (open access) [@badodi2021lumped]; find
      the parameter table for G2.
- [ ] Danly & Temkin follow-ups (`research/NOTES_DANLY_TEMKIN.md`):
      `mugs_status` is `fulltext` (done); re-derive Eqs. (6)–(9) for the
      sign in Eq. (7); work the 241 GHz example by hand.
- [ ] Check the TH1507 α note in `research/MIG_REFERENCES.md` ("average
      α ≈ 1.3, with a spread of about 1.2") against the full text.

- [x] Wu et al. 2025 (ROCK) read 2026-12-18 (`research/NOTES_WU_2025.md`); set
      its `mugs_status` to `fulltext` in Zotero [@wu2025rock]; import
      `kern1996coaxial` and `borie1991review` from the inbox. (Nate; done
      2026-12-24: Wu and Kern `fulltext`, Borie `summary`)
- [ ] Compute the cold resonance of ROCK's 2nd-harmonic TE₀₂ test cavity with
      MUGS-1 (≈ 96.5 GHz expected; geometry in `research/NOTES_WU_2025.md`).
- [ ] Find literature that describes the basics of waveguide modes (TE, TM,
      TE_mp indices, TE_0n vs whispering-gallery vs volume modes, cutoff,
      co- and counter-rotating modes) for a beginner. (Nate, 2026-12-18)
- [ ] Borie 1991 (KfK 4898) being read (`research/NOTES_BORIE_1991.md`);
      update its `mugs_status` (now `summary`) when finished
      [@borie1991review]. (Nate)
- [ ] Kern 1996 first pass (Chapters 1–3, 8) done 2026-12-20
      (`research/NOTES_KERN_1996.md`) [@kern1996coaxial]. Next: confirm which
      Iatrou et al. 1995 Kern cites for the 65–70 % collector figure; find
      the DOI for `iatrou1995iterfeasibility`;
      Chapters 4–7 and appendices (English translation round 2, optional).
- [ ] Fetch the free NRL memorandum reports by Fliflet et al. (DTIC down for
      maintenance on 2026-12-20 and still on 2026-12-24; retry later) (Nate):
      NRL MR-5881 (1987), self-consistent field model for the complex-cavity
      gyrotron, https://apps.dtic.mil/sti/pdfs/ADA184983.pdf, and NRL MR-6746
      (1990), time-dependent multimode simulation of gyrotron oscillators,
      https://apps.dtic.mil/sti/pdfs/ADA229861.pdf. Free stand-ins for the
      paywalled Fliflet et al. 1982 (Int. J. Electronics 53(6) 505–521,
      doi 10.1080/00207218108901545), the theory behind Borie's and Kern's
      Ch. 3; MR-6746 is for C4 (multimode). Public release; a contractor
      co-author, so paraphrase in repo notes until the terms are checked.
- [ ] State the pitch-factor convention in MODEL.md §2.6 (BeamState) and
      `reference.py`: is W7-X's α = 1.3 the cavity value after voltage
      depression or the undepressed value? It moves the W7-X limiting
      current between about 79 A and 99 A. Iatrou et al. 1995 use the
      depressed (cavity) value, which resolved Kern's 77 A example
      (`research/NOTES_KERN_1996.md`, Q4).
- [ ] Iatrou et al. 1995 (EU 170 GHz ITER design) read 2026-12-20
      (`research/NOTES_IATROU_1995.md`): complete cavity, beam and gun data;
      MUGS-1 reproduces its frequency (170.002 vs 170.004 GHz) and coupling
      peak (8.28 vs 8.29 mm) but gives Q = 1345 vs 1220 (+10 %) with sharp
      corners, and 979 (-20 %) with 4 mm smoothing centred on both corners
      (`tapered_cavity` already supports smoothing; the paper's convention is
      unclear, see the notes). Candidate second
      benchmark alongside the TH1511; it also has a self-consistent
      start-current plot (Fig. 11) and a start-up simulation (Fig. 12) for
      R18 and C4. Follow-up: work out what Iatrou's "4 mm" smoothing means.
- [ ] Rześnicki 2007 (FZKA 7299, 170 GHz coaxial TE34,19 pre-prototype)
      read 2026-12-21 (`research/NOTES_RZESNICKI_2007.md`). It gives a full
      coaxial cavity profile and a 45-mode competitor table. MUGS-1 without
      the insert gives 169.983 vs 170.024 GHz and, with its 4 mm corner
      smoothing, Q 1673 vs 1662 (+0.7 %).
      Follow-ups:
      - Add the coaxial limiting current (Eq. 3.44) to the C1 add-ons.
      - Digitise the measured and simulated mode sequences (Figs. 3.15,
        4.7–4.10) for C4.
- [ ] Franck 2017 (KIT DEMO coaxial design, TE49,29 at 237.5 GHz) read
      2026-12-21 (`research/NOTES_FRANCK_2017.md`, text CC BY-SA). It gives
      a cavity, insert and gun design (catalogue `kit-demo-238`). Annex B has
      the coaxial TE-mode theory with the surface-impedance model, the basis
      for a later coaxial eigenvalue solver.
      Follow-ups:
      - Read Rześnicki et al. 2010 (2.2 MW from the same 170 GHz coaxial
        pre-prototype; requested from the author 2026-12-25, Outreach).
- [ ] Kalaria et al. 2016 (KIT 236 GHz DEMO hollow cavity, TE43,15) read
      2026-12-21 (`research/NOTES_KALARIA_2016.md`). Full cavity with
      smoothing; MUGS-1 reproduces Q at all four multi-frequency modes within
      about 1 percent (tests). It is the best-matched published cavity so
      far, but it is a design, not a built tube. Follow-ups:
      - Kalaria's PhD thesis (`kalaria2017phd`) read: 1.5 MW TE52,18
        variant, eigenvalue limit about 125, spread tables, wall-conductivity
        model (notes).
      - Its Table 4 (power and efficiency against midsection length) is a
        target for MUGS-2 (self-consistent interaction).
- [ ] Gyrotron catalogue `data/gyrotrons.toml` (started 2026-12-20): make
      `src/mugs/reference.py` read it so W7-X values live in one place; add
      `tex.mugs_gyrotron` tags in Zotero for sources with specs; fill entries
      as sources are read (TH1511 from leggieri2026th1511, FZK coaxial from
      Kern Ch. 7, TCV, MIT 330 GHz). Possible later: a generated Markdown or
      web table, and mugs-web presets from the catalogue.
- [ ] C1 / mugs-web add-ons from Kern Ch. 2 (cheap, no new physics): Fresnel
      parameter C_F (2.13), Q_min (2.16), mean and peak wall loading (2.18)
      at a given power, limiting current (2.25) with the I_B ≤ I_lim/2 check,
      first-order and self-consistent voltage depression (2.24). W7-X values
      in `research/NOTES_KERN_1996.md` (Q4) become test targets.
- [ ] Optional MUGS-1 check: Borie's Table 1 TE0,3,q cavities (pp. 13-14);
      row 1 gave 140.224 GHz / Q 831 vs 140.23 / 851 (inputs only approximate
      in the report).

- [x] 2026-12-23 — **Cavity from points and perpendicular velocity spread** (chain
      0.5.0): `cavity_profile_m` and `velocity_spread` in `GyrotronParams`;
      spread in MUGS-3 only, continued from the cold-beam branch. Tested on the
      MIT 110 GHz tube (anderson2004psfc). Open: spread in MUGS-2 and in the
      start current shown by MUGS-2; energy spread; spread values for the W7-X
      preset (TH1507U gun: 2 percent rms, Avramidis) — preset unchanged so far.
- [x] **MUGS-3 accuracy in a long open output taper** (2026-12-28, chain 0.9.2):
      steps split where the wave turns fast, and a state whose powers differ by
      more than 5 percent is not reported (research/NOTES_BRAUNMUELLER_2016.md).
      Presets unchanged to the last digit.
- [x] **Holes and false upper ends in MUGS-3 branches** (2026-12-28, chain 0.9.3,
      research/NOTES_MUGS3.md): `selfconsistent.mend`. Four of ten presets were affected.
- [x] **The same away from the presets' settings** (2026-12-28, chain 0.9.4): 110 settings
      scanned (`tools/gap_scan.py`), one was wrong and is fixed (research/NOTES_MUGS3.md).
- [ ] Repeat that scan with 0.9.6 on the EliteDesk (about 5 h; not run with 0.9.4 and 0.9.5, which CI refused). Three curves still stop at 7 to 9
      percent efficiency.
- [ ] **The same in MUGS-4:** `timedep` needs even steps, so it does not split
      them. No preset is affected (0.40 rad per step or less); a user wall with a long
      open taper would be. Check its energy balance, or refuse such a wall.
- [ ] **Interaction after the cavity** (research/NOTES_CHOI_2007_PHD.md,
      research/NOTES_CHOI_2007_ACI.md): MAGY loses 1.58 → 1.44 MW in the MIT launcher, and
      the lowest spent-beam energy falls 37.5 → 28.5 keV, which matches the measured body-current
      onset; KIT's pre-prototype loses up to 13 percent (avramidis2021multifaceted). Needs
      B(z) in MUGS-3 and the launcher wall.
  - [ ] First step: the synchronism check of `choi2007aci` (ω − Ω_c ≈ k_z v_z along the
        uptaper, from B(z), the wall and the spent beam's velocities) as a flag per preset.
        At MIT it should land at z about 11 cm (1.2 cm past the cavity end).
        Add zapevalov2004aci Eq. 8 for the size of the loss (research/NOTES_ZAPEVALOV_2004.md):
        Δη/η from I, the coupling at the resonance, Rc/R, γ, βz and |d(ωH/c + h βz)/dz|.
        Its TE25,10 example: 8.5 percent at alpha 1.4, 4.2 at 1.2; negligible for Rout/Rc > 1.25.
  - [ ] Electron phase with B(z): use the varying averaging frequency ω0(z) ∝ B0(z)
        (avramidis2015interaction Eq. 16), which keeps the steps coarse for tapers to 30 percent.
  - [ ] A measured case: a transient signal near 159.3 GHz in the EGYC 170 GHz CW prototype,
        gone after about 500 ms (ioannidis2017cwexperiments, research/NOTES_IOANNIDIS_2017.md).
        KIT's dynamic-ACI study is [@avramidis2015aci] (research/NOTES_AVRAMIDIS_2015_ACI.md).
- [x] **EGYC 170 GHz code benchmark** (avramidis2015interaction): 79.5 kV kinetic, 40 A,
      6.78 T uniform, alpha 1.3, ideal beam: EURIDICE (floating carrier) and PIC give about
      1087 kW at 170.232 GHz (cold 170.204 GHz). Done with the cavity of [@jelonnek2013ppps]
      (tests/test_jelonnek2013.py, research/NOTES_JELONNEK_2013.md): MUGS-3 1085 kW at 170.245 GHz.
- [ ] **0.9 percent field offset** between MUGS-3 and MAGY / the MIT experiment
      at the same operating point (research/NOTES_ANDERSON_2004.md). Narrowed
      2026-12-23 to the lower end of the high-efficiency branch (MAGY reaches
      4.37 T, MUGS-3's branch ends at 4.40 T), because MUGS-2 start currents
      matched MAGY's field scale within 0.3 percent. That match used fixed-field
      start currents and has to be redone with `linear.py` for all three modes
      (research/NOTES_ANDERSON_2005.md). Fixed-field solves below it find no efficient state: the steady
      branch really folds at 4.401 T. Suspect: the weakly relativistic
      slow-variable equations at high efficiency; a first full-orbit check moves
      the edge only about 0.15 percent (research/NOTES_MUGS4.md). Tested in M8
      (2026-12-25): relativistic electrons 4.395 T (P1), time dependence nothing
      (P2), B(z) 2 mT the other way (research/NOTES_BZ.md): about 25 of the
      33 mT left. Remaining suspects: MAGY's inputs (requested: Choi et al.
      2004, Outreach) or the experiment's field calibration. Stated fields
      on two other tubes are off by 0.5 and 1.5 percent the same way, and MUGS
      agrees with the authors' codes once they are corrected (2026-12-28,
      research/NOTES_BRAUNMUELLER_2016.md, NOTES_GANTENBEIN_1993.md); the MIT
      170 GHz tube has no common shift. Choi's thesis (research/NOTES_CHOI_2007_PHD.md):
      measured start currents at 29–41 A need 24–34 mT for any alpha, at 22 A none; the
      field was set by current times 0.0976 T/A with no stated error. Check Tax's
      0.095276 T/A at its source, and whether it is the same magnet. Against the
      measured edges, TE22,6's fold is 16–32 mT high and TE23,6's 69–88 mT,
      depending on alpha's convention and the electron model
      (`tools/fine_fold.py`): no common shift explains both.
      For scale: KIT allows 0.1 percent for magnet coil-current uncertainty
      in its pre-prototype match (avramidis2021multifaceted), far below the
      0.9 percent here. But MIT's cavity field is measured only to about
      ±1 percent (tax2013startup), which covers the gap between MUGS-3's
      branch end and the measured edge (about 4.36 T, choi2005iter120 Fig. 3);
      it does not explain a MUGS–MAGY difference at the same nominal field.
      MAGY's inputs for the converter tube: alpha 1.3, 7 percent spread
      (choi2007sdc).
- [ ] **Azimuthally nonuniform emission in MUGS-3** (research/NOTES_NUSINOVICH_2001.md):
      azimuthal beamlets as extra classes with their own current weight,
      alpha and spread. Needs alpha(I) and spread(I) for the gun (EGUN data).
      Nusinovich et al. 2001 give 2–3 points of efficiency loss.

- [x] **Axial-mode start currents in MUGS-2: lobe order and spacing**
      (done 2026-12-26, chain 0.9.0, `linear.py`; research/NOTES_LINEAR_START.md).
      Not a sign error: the conventions are consistent. MUGS-2's fixed-field
      energy balance (∫f* j over ∫|f|²) is exact only for a closed cavity; the
      near-cutoff modes carry a large forward-travelling part (forward/backward
      1.27 at q = 2 in li2016thz330), and the beam reshapes the field at first
      order. The self-consistent linear start current (field equation with the
      beam's exact linear response, eigenvalue followed in current) puts q ≥ 2
      on the backward lobe at higher field: Li 2016 q = 2–4 at 21.6, 31.8,
      42.7 mA, 6.039, 6.051, 6.062 T; on W7-X it matches MUGS-3 to 0.5 percent.
      The chain's competitors use it.
  - [x] **527 GHz spacing** (2026-12-26): Fig. 7's 2–6 mT reading is right,
        but the paper's own MAGY run (Fig. 10: q = 1, 2, 3 at about 9.694,
        9.728, 9.742 T) and the measured tuning (Fig. 9) put the axial modes
        tens of mT apart, as MUGS does (about 20 mT per q). Fig. 7's fixed-field
        linear theory is the outlier (research/NOTES_JAWLA_2020.md).
  - [ ] **Velocity spread in `linear.py`** (MUGS-3's `sc_ist` has it; the
        competitors are cold-beam).
  - [ ] **W7-X high-field branch**: above about 5.69 T the followed q = 1
        eigenvalue falls to 8.5 A (5.75 T), with a 0.1 GHz frequency jump near
        5.66–5.69 T (mixing with a neighbour); not from the uptaper. Check
        against a published self-consistent start-current curve.
  - [ ] **Competitors-stage time**: 0.65 → 5.5 s on the build machine (9 modes
        followed together); measure on the EliteDesk and the Pi.

- [x] **Space-charge neutralisation input** (done 2026-12-25, chain 0.8.1,
      `neutralisation`; #103) (fraction, 0 by default): KIT/NKUA
      long-pulse designs assume about 70 percent (research/NOTES_DELIPRIMIS_2025.md);
      today `depression_v` has to be lowered by hand. MUGS's depression formula
      is within 3–6 percent of their unneutralised values. Measured support:
      QST's TE31,8 best field moved from 6.63 to 6.69 T between short and long
      pulses (kasugai2004fec), which needs about 75–80 percent neutralisation by
      MUGS's formula (`qst-170-te31-8` notes).
- [x] **Wall-conductivity factor input** (done 2026-12-25, chain 0.8.1,
      `wall_loss_factor`; published 1.7 for `ted-coax-170-2mw`; #103) for ohmic Q:
      published designs use 1.6–1.8 × ideal OFHC copper (250–350 C); QST's
      TE31,8 power balance implies about 1.8 (kasugai2008steady, an inference); Piosczyk
      2006 gives 1.7 kW/cm2 for rough Glidcop against 1 kW/cm2 for ideal copper
      (`ted-coax-170-2mw`). Changes the
      W7-X loss split (cavity 1.3 → about 2.2 percent of generated power).

- [ ] **z-dependent static field B(z) in MUGS-2/MUGS-3.** Both hold B uniform
      over the modelled length, so the beam keeps interacting with the field
      tail in the uptaper. Tax 2013 Table 5-1 shows the effect: predicted power
      moves by up to 30 percent with the modelled uptaper length
      (`research/NOTES_TAX_2013.md`). Use the magnet model's B(z) (or a
      published profile) in the detuning; then re-run the Tax and W7-X checks.
      Changes MODEL.md and probably ARCHITECTURE (needs approval).
      Prototype 2026-12-23 with Tax's digitised Fig. 3-3 (scratch, see the
      notes): removes the uptaper-length dependence; TE22,6 within 6 percent.
      Checked on MIT and W7-X with both electron models 2026-12-25
      (research/NOTES_BZ.md): under 0.6 percent in power, 2–3 mT on the MIT
      branch end; so it matters only where a long uptaper is modelled (Tax).
      W7-X profile: digitise the D-Mag paper's Figs. 4–5 (jagielski2023dmag,
      full text in hand).

- [ ] **Coaxial radial labels against KIT's** (research/NOTES_FEUERSTEIN_2023.md): with
      a corrugated insert MUGS counts the roots of each cross section; KIT labels a mode
      by following it from the thin-insert limit through the avoided crossing with the
      insert's surface wave. For Feuerstein 2023's fundamentals, KIT's TE_{m,10} is
      MUGS's TE_{m,9} up to R_out/R_in of about 4.3 (the roots agree within 0.8 GHz).
      Names only (`coax.chi` follows a mode along z). Decide whether `coax` should label
      by continuation, and check what that does to Franck's Table 3.1 and Rześnicki's
      App. A.1, which match the present labels.
- [ ] **Second-harmonic coaxial preset from Feuerstein et al. 2026** (J. Infrared Millim.
      Terahertz Waves 47:21, CC BY 4.0, doi 10.1007/s10762-026-01128-1 [@feuerstein2026tapered], read 2027-01-01): the
      170 GHz TE34,19 cavity of feuerstein2023secondharmonic with its geometry (20 mm
      midsection, 3.0/2.5 degree tapers, insert 8.5 mm at 2.5 degrees, 0.3 mm grooves on
      0.6 mm) and beam (90 keV, 70 A, alpha 1.3, 3.5 T): 1.3 MW at 21 percent, the
      competitor TE17,10's Q 957 / 495 / 297. A first harmonic-2 coaxial preset, and a P3
      test (fundamental competitors against a second-harmonic operating mode).
  - [ ] Still needed (research/NOTES_FEUERSTEIN_2026.md): second-harmonic coupling in the chain (it couples at n = 1),
        a corrugation depth that varies with z (Case II, 0.5 to 0.71 mm), and the rounding convention: MUGS gives the
        competitor TE17,10 (MUGS TE17,9) Q 410 or 639 in Case I and 1131 or 797 hollow against the paper's 495 and 957.
        Avramides et al. 2004 [@avramides2004secondharmonic] (research/NOTES_AVRAMIDES_2004.md) settles the convention
        for NTUA's cavities: MUGS's centred rounding gives its two 340 GHz TE40,15 cavities within 2 MHz and 0.4 percent
        in Q. Feuerstein's hollow TE17,10 is still off with it (683), so its taper lengths need checking.
  - [ ] First n = 2 chain benchmark, hollow: Kartikeyan et al. 2004 [@kartikeyan2004secondharmonic42]
        (research/NOTES_KARTIKEYAN_2004.md, data/reference/kartikeyan2004_fig4-6.csv), 42 GHz TE4,2, R 10.55 mm, Q 1131.
        MUGS-3 with n = 2 already matches its power curves (Figs. 4c, 6a-c) once the field is raised 4.5 mT; cold Q within
        0.4 percent, frequency 0.19 percent high (radius rounding?). Wire n into the chain, add a preset, and settle the offset.
        Also check `linear.start_current` at n = 2 against the harmonic factor (s^s/2^s s!)^2 beta-perp^(2(s-1)) of
        Borie 1994 [@borie1994secondharmonic] (research/NOTES_BORIE_1994.md), e.g. on Kartikeyan's Fig. 2.
  - [ ] Second n = 2 chain benchmark, coaxial: Avramides 2004 Table II (340 GHz, TE40,15, 6.257 T, 20 kV, 20 A, alpha 1.5;
        104 and 109 kW, eta_el 28.6 and 29.8 percent, depression 6.7 and 7.3 percent), with the 20 percent rms
        alpha-spread runs (26.7 and 27.9 percent).
  - [ ] First *measured* hollow n = 2 benchmark: Malygin 2016 [@malygin2016secondharmonic]
        (research/NOTES_MALYGIN_2016.md, catalogue `kit-28-te1-2-h2`): TE1,2 at 28.03 GHz, 22.5 kW and 43 percent
        CW at 23.4 kV, 2.23 A, alpha 1.8, 8 percent spread; MUGS cold cavity 28.038 GHz. Needs the uptaper length
        (Fig. 6.9) and the cavity field profile (coils in Table 2.1, currents not given; the 124 mm cavity is longer
        than the magnet's flat top), then a MUGS-3 n = 2 field sweep against Fig. 8.1 (0.512-0.524 T).
  - [ ] Third coaxial second-harmonic source: Peponis et al. 2023 [@peponis2023modeconverting]
        (research/NOTES_PEPONIS_2023.md), TE37,18 at 170 GHz. Its initial cavity (inner corrugation only) gives
        MUGS Q 3394 and 490 against the paper's 2845 and 452 for TE37,18 and TE17,10, not explained by the rounding.
        Iatrou 1996 [@iatrou1996modeselective] (research/NOTES_IATROU_1996.md): MUGS reproduces its Q ratios for a tapered
        insert (x2.0, x2.9, x0.2), so the absolute Q gaps are more likely geometry details than the insert model.
        Its upgraded cavities add azimuthal mode-converting corrugation on the outer wall (M 25, depth 0.05-0.1 mm),
        which needs coupled-mode eigenvalues MUGS doesn't have (low priority).
  - [ ] Second source with fuller designs: chelis2024secondharmonic (research/NOTES_CHELIS_2024.md), TE32,20 at 170 GHz
        (29.71 mm, 20 mm, insert 8.10 mm at -5 deg, 2.0 MW) and TE35,20 at 280 GHz; outer-wall taper angles not given.
        MUGS's coax eigenvalues already reproduce its Fig. 3; check `coax.coupling_factor(s=2)` against Fig. 2.
- [ ] **MUGS-4 beyond steady states: self-modulation and chaos.** `timedep.py`'s output
      condition is local (A' = +i k_out A at a carrier that follows the field), exact
      for a steady state and approximate once the spectrum widens. Two tests, neither
      run yet:
      - normalised theory [@airila2001nonstationary] (research/NOTES_AIRILA_2001.md):
        uniform cavity of length 15, f(0) = 0, exact reflectionless exit; six points in
        the text, e.g. I 0.01, Delta 0.60 steady with eta_perp 0.75; I 0.15, Delta -0.30
        chaotic (average 0.04); I 0.15, Delta -0.05 self-modulated (0.06). Needs a
        physical cavity mapped onto the normalised one.
      - measured threshold [@chang2001stationary] (research/NOTES_CHANG_2001.md):
        Ka-band TE11 gyromonotron, 100 kV, alpha 1, 13.47 kG, 10 cm at 2.66 mm radius;
        start 50 mA, sidebands (about 102 MHz) at 1.29 A, chaos at 2.0 A.
      - the original theory [@ginzburg1986nonstationary] (research/NOTES_GINZBURG_1986.md),
        same normalised problem: Delta 0.6 steady at every current (I 0.008 best, eta_perp
        about 0.78); Delta 0 steady at I 0.1, self-modulated at 0.15, chaotic at 0.2;
        Delta 0.3 at 0.15/0.2/0.25; Delta -0.6 chaotic at 0.15; settling in tau about 100.
      If MUGS-4 misses, the fix is the exact (convolution) radiation condition, a model
      change: Eq. 15 of ginzburg1986nonstationary, f + (pi i)^(-1/2) times the integral
      of (tau - tau')^(-1/2) f_zeta(tau') dtau' = 0 at the exit, one convolution per step. The FZK 165 GHz coaxial start-up crosses the self-modulation region at
      60-65 kV (airila2001nonstationary Sec. VI), so MUGS-4's ramps may meet it.

- [ ] **MIT triplet with spread: does competition move TE22,6's end down?**
      `choi2004magy`: MAGY ends TE22,6 at 4.400 T with one mode and no spread (MUGS-3:
      4.4014 T) but at 4.38 T with the triplet TE21,6/22,6/23,6 and 5.5 percent spread,
      4.37 T with nonuniform emission (measured 4.364 T). MUGS-3 with spread alone moves
      up 3.4 mT. Run MUGS-4's triplet with spread through a downward field sweep
      (4.41 to 4.36 T) and as start-ups from noise at fixed B (MAGY's way), to see
      whether competition can end TE22,6 later, against research/NOTES_MUGS4.md's
      statement that it cannot (research/NOTES_CHOI_2004.md).
      Theory says it can: nusinovich1986kfk4111 (research/NOTES_NUSINOVICH_1986.md) has
      nonlinear excitation of a mode in its hard-excitation zone by an active neighbour,
      and phase locking of an equidistant triplet (2m2 = m1 + m3, as TE21/22/23,6); the
      "earlier only" statement holds for amplitude-only competition. Check first that
      `run_modes` can show a locked triplet (its Fig. 17 case).
      Measured example (sakamoto2007hardexcitation, research/NOTES_SAKAMOTO_2007.md): JAEA TE31,8 came back at
      6.66 T instead of the single-mode 6.68 T because TE30,8 excited it nonlinearly; a MUGS-4 two-mode case once a
      cavity profile for `qst-170-te31-8` is found.

- [ ] **Magnetic field taper in the interaction stages.** MUGS-2, MUGS-3 and the linear
      stage take one field value; real tubes have B(z) (`magnet.py` already gives it from
      coils). Add Delta(z) to the electron equations, then check against
      `dumbrajs1988tapered` (research/NOTES_DUMBRAJS_1988.md): normalised maps for mu 15
      with Gaussian profiles, uniform and alpha -0.01 (31 and 68.4 percent at alpha 0; the
      oscillation region moves to larger transit angles with the taper), and the MIT long
      cavity's 10 percent loss with a 1.5 percent taper (`kreischer1990megawatt`).
      First test, linear stage: nusinovich1988taperlinear Eqs. 23-24 (Gaussian profile, linear taper): minimum start
      current about 1 + v times the untapered one, optimum transit angle shifted by about v (research/NOTES_NUSINOVICH_1988.md).

- [ ] **KfK 150 GHz TE0,3 test resonator** (borie1987startup, research/NOTES_BORIE_1987.md): `cavity.solve_mode`
      now finds its modes (10 mm at 1 deg, 19 mm midsection at 0.05 deg from 3.24 mm, 15 mm at 3 deg; the same
      values as `find_modes`, 2027-01-01, with the Borie 1986 fix); consider a catalogue entry.
      MUGS start-current edges sit 0.04-0.05 T above Fig. 1 for TE2,3, TE0,3 and TE5,2. P3 benchmark for MUGS-4:
      suppression at 5.81 T, 8 A, both modes near 11 A, start-up paths of Fig. 10; dumbrajs1988tapered uses the
      same tube for the field taper.

- [ ] **W7-X SN3a short-pulse sweep** (gantenbein2011w7xprogress, research/NOTES_GANTENBEIN_2011.md,
      data/reference/gantenbein2011_fig4.csv): MUGS-3 at 37 A matches power against voltage within about 8 percent at
      5.56 and 5.59 T below the beam-tunnel limit (2026-12-31). Make it validation rows for `th1507` once the field
      and beam radius of each of the four curves are known.

- [ ] **Limits of the trajectory approach** (avramidis2015aci, research/NOTES_AVRAMIDIS_2015_ACI.md):
      MUGS-4, like EURIDICE, SELFT and MAGY (botton1998magy), freezes the field over an electron's
      transit. When the envelope beats within the transit time (dynamic after-cavity interaction,
      self-modulation, chaos) trajectory codes and PIC codes disagree. Before trusting MUGS-4 in those
      regimes, compare with a PIC-type electron push (electrons spread along z, each moved by one time
      step), at least for one case such as the scaled TE0,3 resonator of avramidis2015aci.

- [ ] **Energy spread and spread in the start current** (zavolsky2006spread, research/NOTES_ZAVOLSKY_2006.md):
      add an independent Gaussian energy spread to MUGS-3 (test: eta = eta_max (1 - 425 dgamma^2 - 0.4 dv^2)
      for an optimised TE19,5 cavity, dv as the 1/e full width, 2.83 times rms), an option to truncate the
      v-perp Gaussian at the 1/e points as IAP does, and the spread in the linear start current (IAP: 1.5 to
      1.8 times lower at dv 0.4). Low priority for energy: real beams are under 1 percent.
  - [ ] Spread-convention audit input (kuftin1999helical, research/NOTES_KUFTIN_1999.md): IAP's measured dv-perp is the
        10-90 percent width of the cut-off curve over the median, 2.56 times rms for a Gaussian (20 percent = 7.8 percent
        rms), not the 1/e full width (2.83 times) of IAP's theory. Check each catalogue spread against the source's convention.

- [ ] **Backward waves in the cavity** (avramidis2023backward, research/NOTES_AVRAMIDIS_2023.md): TE23,7 at 126 GHz in
      `th1507` at alpha 1.4-1.5 costs 9-22 percent through energy spread put on the beam in the downtaper and spacer.
      MUGS-1 already has TE23,7 right (117.64 GHz cold). For MUGS-4: the spacer in the domain, competitors down to
      75 percent of nominal, then the two-mode case of Table III (1308/1280/1151 kW at alpha 1.3/1.4/1.5).

- [x] **Minimum-Q cavity benchmark** [@kreischer1986minimumq] (research/NOTES_SAITO_1986.md,
      data/reference/saito1986_cavity.csv).
      - Cold cavity (MUGS-1): TE0,3 at 139.581 GHz, Q 1134, against the paper's 139.58 GHz and 1150.
      - Self-consistent (MUGS-3, the chain): 60.4 percent at a fold at 5.373 T, and 59.9 percent, 194.7 kW at
        5.375 T (paper 60 percent, 195 kW at 5.37 T). 53.9 percent at 2.9 A (paper 54).
      - The platform dependence (CI's Nix seeded a dead end) is fixed by the chain's dead-end batch (2027-01-02).
      - Details: `tests/test_hard_excitation.py`; research/NOTES_MUGS4.md, "Hard excitation".
- [ ] **UESTC 250 GHz TE45,18 design as a catalogue entry?** [@jia2024demo250] (research/NOTES_JIA_2024.md): cavity
      given in full except the radius ("about 22.14 mm"); MUGS-1 Q 1538.4 against 1538.5, frequency 250.255 against
      250.028 GHz (radius 22.160 mm would match). Known MUGS-3 limit (2027-01-01, research/NOTES_MUGS4.md, "Hard
      excitation"): the single-mode branch folds at 10.0115 T (10.0027 T at 22.160 mm), with no steady state below it,
      and MUGS-4 with the paper's 55 -> 80 kV ramp loses the mode at 9.96-10.01 T; the paper's 1070 kW, 38.21 percent at
      9.96 T (22 modes) is 43 mT and 8 points of efficiency away. With the paper's 22 modes (2027-01-02)
      TE+44,18 wins at 9.96-10.00 T; competition does not carry TE45,18 past its fold. Open: the catalogue question.

## Future capabilities (post-v1, PROJECT.md G7)

Tube types MUGS cannot yet simulate. When a source covering one of these turns
up, review it and add the physics to `docs/MODEL.md` (and the source to the
bibliography), then update the item here.

- [ ] **Ohmic losses inside the insert grooves** (dumbrajs2004ohmic, research/NOTES_DUMBRAJS_2004.md;
      iatrou1996modeselective): `coax.ohmic_q` treats the corrugated insert as smooth. Add the slot losses of the
      surface-impedance model (Iatrou 1996 Eqs. 9-15, with the correction in avramides2004secondharmonic) and the
      peak insert loading; test against Dumbrajs and Zaginaylov's Table I SIM column (FZK 165 GHz, Q 1866, 2.2 MW,
      0.065 kW/cm2 mid-cavity average). Their SIE gives about 0.6 of that here; decide whether to carry it as a
      stated factor. Needs the real 165 GHz cavity (Piosczyk et al., IEEE TPS 32, June 2004).
- [ ] **Triode guns** (modulation anode): the `MagnetronInjectionGeometry`
      interface already has V_mod (MODEL.md §1); needs the electrode and
      supply model. G1 takes the cathode–anode gap voltage from the gun type
      (V_mod here, the accelerating voltage for a diode; MODEL.md §1.5). Sources so far: a 140 GHz triode MIG design
      [@mig140ghz_jfe2010]; a 2 MW TE28,12 study comparing diode and triode
      guns [@w7x_2mw_te28_12_fed2025].
- [ ] **Collector reflection criterion** (research/NOTES_CHOI_2007.md):
      `collector.max_depression_v` tests reflection on the whole kinetic
      energy, an upper bound. For the MIT converter tube at 1.5 MW it gives
      43.5 kV (7 percent spread) against MAGY's 35.6 keV minimum spent energy
      and the measured body-current onset at 25 kV (choi2007sdc). Use the
      energy along the field in the decelerating gap (magnetic moment kept),
      then compare with these three numbers and Fig. 7 (threshold against
      current).
- [ ] **Oblique incidence in `window`** (braz1998fzka6164, research/NOTES_BRAZ_1998.md): `window.slab` is normal
      incidence only; Braz's Eqs. 4.12-4.14 give both polarisations at any angle (Brewster windows: fused silica 62.87 deg,
      Si3N4 70.35 deg). Low priority: no catalogue tube uses one yet. The normal-incidence model already reproduces his
      6.58 mm fused-silica disc (4 percent at 117.8 and 162.3 GHz, 1.3 against 1.5 percent at 151.1 GHz).
- [ ] **Multi-stage depressed collectors:** K0 bookkeeping per stage, then
      trajectory-level sorting (K2). No source reviewed yet.
- [x] **`fzk-coax-165` preset: the FZK 165 GHz axial-output coaxial tube** (added 2027-01-01 at the measured point, Nate's decision) (iatrou1997coax165,
      research/NOTES_IATROU_1997.md, data/reference/iatrou1997_165ghz.csv). Full cavity and insert geometry; MUGS gives
      164.977 GHz / Q 3046 against 164.976 / 3010 (smoothing at the input corner only), the Table II design within 2 percent
      (1.484 against 1.46 MW RF) and the measured 1.17 MW point (6.63 T, 86 kV, 51 A) within 2 percent at the same field.
      Preset at the measured point; validation: cold f and Q green, measured 1.207 against 1.17 MW (+3 percent), design re-run
      1.454 against 1.46 MW at the cavity exit.
- [ ] **Low-power, very-high-frequency tubes** (e.g. 792 GHz DNP): no new
      module, but wall roughness and ohmic losses dominate; revisit the
      C1 ohmic model and fidelity choices.
- [ ] **Operating-mode selection ("Design", as in EURIDICE):** list candidate
      TE modes for a target frequency and power under constraints (wall
      loading, space charge, gun), from Danly and Temkin's normalised
      variables. Needed for new tubes, not for W7-X (MODEL.md §3.9 E2).
- [ ] **Second benchmark tube:** choose between the 792 GHz DNP gyrotron
      (operating point, frequency and start-up curve published; cavity profile
      only as a plot) [@pagonakis2025phaedra] and the TCV dual-frequency
      gyrotron [@marti2024overall]. New lead candidate (2026-12-20): the
      WEST TH1511, a 105 GHz TE-20,8 sister of the W7-X tube with a
      published design point (counter-rotating mode, reversed field)
      [@delpech2023west105]; cavity profile, beam radius and alpha still
      needed, possibly in [@leggieri2026th1511] (Nate searching).

- [ ] **KIT 165 GHz coaxial hysteresis as a P3 / MUGS-4 test** (piosczyk2004coax165, research/NOTES_PIOSCZYK_2004.md):
      measured TE31,17 boundaries against cathode voltage for rising and falling voltage at 6.66 T and 20-50 A (Fig. 3,
      hysteresis over 5 kV at 50 A), with Kern's multimode start-up at 50 A, 90 kV. Needs the cavity and insert geometry,
      which this paper does not give: next source Iatrou et al., IEEE TPS 25, 470 (1997), the 165 GHz design paper
      (also wanted for the insert-loss checks in research/NOTES_DUMBRAJS_2004.md).
- [ ] **FZK 170 GHz coaxial mode loss at 93 kV as a P3 test** (ruess2018kitcoaxial
      Fig. 2, `data/reference/ruess2018_fig2.csv`): TE34,19 with TE33,19 and TE35,19
      through a voltage ramp at 6.87 T and 75 A. Single-mode MUGS-3 matches the top of
      the sweep (2.07 against 2.00 MW at 92 kV) but starts about 2 kV late (none at
      86 kV against 1.25 MW measured) and cannot show the mode loss
      (research/NOTES_RUESS_2018.md).
      rzesnicki2010record Fig. 6 (80 A) adds KIT's multimode run (SELFT, 5 percent spread,
      10 percent internal loss), which follows the measured onset from 76 kV; MUGS-3 with the
      same 5 percent spread still gives 0.28 against 0.9 MW at 84 kV, so the gap is single
      mode against multimode or the inputs (alpha and depression per voltage), not the spread
      (research/NOTES_RZESNICKI_2010.md).
- [x] **SN6 mode switch as a P3 test** (2026-12-30, `tools/sn6_mode_switch.py`, research/NOTES_MUGS4.md): not reproduced at
      5.604 T (TE28,8 holds to 96 kV), as with KIT's codes. MUGS switches to TE27,8 at the right frequency at 5.56 T, but that field
      spoils power and frequency along the sweep.
- [ ] SN6: which loss ends TE28,8? Wider spread, reflected electrons (alpha above 1.5), uneven emission, the 130 GHz parasite.
- [ ] Read Schlaich 2015 Ch. 6 (W7-X parasitic oscillations, beam tunnel
      and after-cavity) beside `gantenbein2010parasitic`.
      PIC of the same beam tunnel: samartsev2011beamtunnel (research/NOTES_SAMARTSEV_2011.md), 2.5-5 percent alpha
      spread suppresses the gyro-BWO; with alpha 1.5 the excited mode (TE0,13, 127 GHz) matches the measured 128 GHz.

## Outreach

- [ ] **Paper requests sent 2026-12-25** (published papers only; PDFs stay
      out of the repo). Upgrade `mugs_status` and write notes as they arrive:
      - `kit_thermal_neutralization` (Schlaich et al., ICOPS 2014): answered
        by Schlaich's thesis (`schlaich2015timedependent`, read 2026-12-26):
        about 57 percent. No longer needed.
      - `avramidis2021multifaceted`: received and read 2026-12-25
        (research/NOTES_AVRAMIDIS_2021.md); no cavity profile in it.
      - `choi2004magy` (Choi et al., IVEC 2004): read 2026-12-31
        (research/NOTES_CHOI_2004.md). Spread 5.5 percent (v⊥ or α not stated);
        MAGY single mode, no spread, peaks at 4.400 T with MUGS; the 25 mT comes
        with MAGY's triplet and spread. Depression and B(z) not stated.
      - `dammertz2002tps` and `w7x_longpulse_osti` (G. Gantenbein): W7-X
        measured points and cavity; 25 vs 26.3 kV; uptaper (issue #1).
        Partly answered: Schlaich's thesis has a measured SN6 voltage sweep
        (digitised; MUGS-3 matches it, research/NOTES_SCHLAICH_2015.md). The
        uptaper, the body voltage question and long-pulse points still open.
      - `rzesnicki2010record` (Rzesnicki et al., IEEE TPS 2010): 2.2 MW
        measured benchmark for `fzk-coax-170`. Partly answered by
        `ruess2018kitcoaxial` (CC BY, read 2026-12-27): the record's 93 kV, 80 A
        and magnet 6.90 T, and its Fig. 2 sweep at 6.87 T, 75 A (digitised;
        research/NOTES_RUESS_2018.md). The record's cavity field, 6.87 T, and its
        80 A sweep come from `nusinovich2014gyrotron50` (Fig. 23, digitised;
        research/NOTES_NUSINOVICH_2014.md). Still wanted from Rzesnicki 2010:
        how α follows the voltage, and the multimode simulation.
      - `ikeda2018fed` and `oda2019firstiter` (QST, one email): hard-excitation
        start-up against a competing mode (P3); a QST ITER preset. Both read through
        Guy (research/NOTES_IKEDA_2018.md, research/NOTES_ODA_2019.md); no longer needed.

- [ ] **Contact the Badodi et al. authors about permission to use the F4E data.**
      The paper's validation data (F4E FALCON facility at EPFL, 42 shots) are
      available "from the authors only with F4E's permission"
      [@badodi2021lumped]. Corresponding author: A. Cammi (Politecnico di
      Milano); co-authors include L. Savoldi (Politecnico di Torino, also on
      Novarese et al.). Ask: whether F4E would grant use of the MIG
      shot data for an open, non-commercial learning project, and on what
      terms (attribution, no redistribution, etc.). Tip: the request is easier
      to grant once MUGS has a working G2 model to show; keep the data out of
      the public repo unless the terms allow it.
- [ ] **Find C++ code open source code.**
      Paper: Antonione et al. 2025, "Development and benchmarking of a thermal
      lumped model for the magnetron injection gun of the MW-power ITER
      European gyrotron", Nucl. Fusion 65, 036034 (doi:10.1088/1741-4326/ada8be)
      [@antonione2025thermal]. The paper says its C++ port of the model (a
      500 s pulse in ~3 s) is open source, but gives no link, and on
      2026-12-15 it was not on GitHub, GitLab, Zenodo or the authors' pages.
      Steps: (1) check the IFAC follow-up [@antonione2025control] for a link;
      (2) if still missing, contact the authors. Corresponding author:
      A. Antonione (Università di Napoli Federico II / CREATE); co-author
      G. De Tommasi. Ask: where the code lives, under what licence, and
      whether the G2 parameter set can be reused in MUGS with attribution.
- [ ] Decide whether and when to contact the PoliTo group (Novarese / Savoldi),
      Tsukuba PRC and QST (open question in `docs/PROJECT.md`).

## Bibliography hygiene

Workflow: `docs/BIBLIOGRAPHY.md`. Current checklist: `python3 tools/bib_todo.py`.

- [ ] Work through `tools/bib_todo.py` (to-verify fields, `n.d.` years, DOIs).
- [ ] Upgrade `mugs_status` as sources are actually read.
- [ ] Import anything waiting in `docs/inbox/` (one file per entry; delete the file once imported).

## Done

- [x] 2026-12-27 — **Presets open from stored results** (`sweeps/web_presets.toml`,
      `Runner.stored`): no run slot, no wait; changed inputs still run live. `validate --check` fails
      if results change without a new chain version.
- [x] 2026-12-26 — **Validation status and CI gate:** green / amber / red per row,
      `python -m mugs validate --check` in CI (PROJECT.md decision).
- [x] 2026-12-26 — **mugs-web for public visitors:** `/validation` (numbers from
      `python -m mugs validate --write`, `src/mugs/validation.json`; rerun it when the
      chain's results change), known limits, contact and citation on `/about`,
      `CITATION.cff`, security headers, robots.txt, favicon, HEAD.
- [x] 2026-12-24 — **M7 v1.1: coaxial cavity, catalogue presets, tube schematic**
      (MUGS #78–#94, chain 0.6.0–0.6.4). All PROJECT.md done-criteria met:
      (1) coaxial eigenvalues within 2e-4 of Rześnicki A.1 and 6e-7 of Franck
      SIM, Q within 1.5 % for TE34,19 and its competitors, band statistics
      held; `fzk-coax-170` and `kit-demo-238` run through the chain;
      (2) mugs-web offers the nine complete catalogue presets, each with its
      published / derived / assumed inputs; (3) every run and record shows the
      tube schematic, tested for hollow (W7-X), coaxial (KIT 238), axial (MIT)
      and custom inputs; (4) the run time is measured. Open items moved to
      "After M7".
  - [x] R23: the run-time sentence on mugs-web is measured on the serving
        host (M7 draft PR).
  - [x] R19 reference tables: Rześnicki App. A.1 (46 modes) and Franck
        Table 3.1 in `data/reference/` (2026-12-23).
  - [x] R19 coaxial solver, `src/mugs/coax.py` (2026-12-23): eigenvalues
        with smooth or corrugated (SIM) insert, surface waves separated,
        coaxial cold cavity via an equivalent hollow profile. A.1
        eigenvalues within 2e-4, Franck SIM within 6e-7; Rześnicki cavity Q
        within 1.5 % for TE34,19 and its four competitors, 32 of 46 modes
        within 5 % (`research/NOTES_COAX.md`). Q criterion and the two
        operating points: the next two items.
  - [x] R19 Q criterion amended 2026-12-23 (PROJECT.md decision): 5 % for
        TE34,19 and its four design competitors; band statistics reported
        and held by `test_rzesnicki_band_statistics` (median 2.5 %, 24/33).
  - [x] R19: `fzk-coax-170` and `kit-demo-238` run through the chain
        (chain 0.6.0, 2026-12-23): insert inputs in `GyrotronParams`,
        coaxial coupling factor and ohmic Q (Franck B.29, B.32), presets
        `fzk_coax_170_params` / `kit_demo_238_params` (`research/NOTES_COAX.md`).
        FZK cold 169.988 GHz / Q 1646; KIT 1.68 MW out against 1.9 MW
        published. ARCHITECTURE Data line for the insert inputs approved
        2026-12-24.
  - [x] R20 catalogue module, `src/mugs/catalogue.py` (2026-12-24, chain
        0.6.3): `preset(id)` reads `data/gyrotrons.toml`, marks every chain
        input published / derived / assumed with its source and what it
        affects, refuses incomplete entries (`Incomplete.missing`), and gives
        the other pitch-factor reading in `Preset.alternatives`.
        `complete_presets()` is exactly the M7 (2) list (nine since `ted-coax-170-2mw`). The coaxial
        presets now come from the catalogue (FZK gun field from the R20
        compression 24 instead of W7-X's 23.46). New catalogue fields
        (ARCHITECTURE, approved 2026-12-24): `label`, `cavity_profile_table`,
        `insert_radius_ref_z_m`, `insert_taper_start_m`, `insert_rounding_m`,
        `insert_groove_fraction`; W7-X gains `body_voltage_v` 26.3 kV. Coaxial
        space-charge depression added to `beam.space_charge_depression`
        (Kern 1.6 kV: MUGS 1.64 kV). Results per preset: `research/NOTES_CATALOGUE.md`.
  - [x] R21 (2026-12-24): mugs-web drop-down of the eight presets (nine with
        `ted-coax-170-2mw`, Piosczyk 2006)
        (`/?tube=<id>`), each preset's inputs table (published / derived /
        assumed, source, what it affects), insert fields for coaxial tubes,
        digitised walls carried through the form, the catalogue's published
        results next to MUGS's on the run page, and the other alpha reading's
        power from `sweeps/catalogue_alpha_readings.toml` (6 records, about
        1 min on 4 cores). `mugs run --tube <id>`; sweep files take a
        catalogue id as `preset`. Check on testing after deploy (Nate).
  - [x] R22 (2026-12-24, chain 0.6.4): `src/mugs/schematic.py` draws every
        run's tube from its numbers: gun (diode or triode MIG), the
        invented magnet's coils and B(z), the beam from emitter to collector,
        the cavity (and coaxial insert and cold field) to scale with a 10 mm
        bar, radial output (launcher, mirrors, side window) or axial output,
        the collector, and the run's key values and stage losses. Gun type,
        output coupling, internal mirrors and collector stages come from the
        catalogue entry of a preset (new fields `output_coupling`,
        `internal_mirrors`: W7-X radial with 3 mirrors; MIT and FZK 140 axial;
        FZK 170 and EU 170 radial); otherwise "not given". First figure of
        every run and record (full width on mugs-web). Tests: hollow
        (W7-X), coaxial (KIT 238), axial (MIT), custom.
        Not drawn yet: insert or beam offset and tilt (no catalogue entry has them).
  - [x] Presets added 2026-12-24 (R20 amendment, approved 2026-12-24):
        `mit-110-te22-6` (alpha convention assumed after depression; the
        other reading gives 1.82 instead of 1.64 MW) and `fzk-coax-140`
        (beam radius 10.0 mm from Kern, approximate). `fzk-coax-140` runs
        through the chain (`fzk_coax_140_params`, chain 0.6.1): best 1.78 MW,
        eta_el 0.416 at 5.59 T against Kern's single-mode 1.72 MW, 0.401 at
        5.60 T; beam radius plus or minus 0.3 mm moves it under 5 percent.
        MIT's digitised cavity lives in
        `reference.ANDERSON_2004_FIG2`, named by the catalogue's
        `cavity_profile_table` (done with R20, 2026-12-24).
  - [x] MUGS-3 branch fixes (2026-12-24, before presets go live): a seed
        polish with the full electron count (an isolated side root at a fold
        seeded the branch: MIT alpha 1.455422 gave 1.59 instead of 1.72 MW),
        and the lower-end refinement repeated while it gets lower (a false
        fold: alpha 1.3075 gave 1.21 instead of 1.55 MW). About +1 s per run; chain 0.6.1.
  - [x] MUGS-3 seeding, chain 0.6.2 (2026-12-24, Choi V-2005 cavity): a
        seed whose branch is a dead end gives way to the next (up to 4), and
        start values sit on every interaction-grid step from 2 below MUGS-2's
        best B to 4 above (was every other). V-2005 at alpha 1.40 had given
        0.67 MW instead of 1.68 MW. Also fixes MIT (V-2003) alpha 1.24.
        W7-X unchanged; about +0.5 s per run.
  - [x] `mit-110-te22-6-v2005` (Choi 2006) is the eighth preset (Nate,
        2026-12-24): digitised profile `reference.CHOI_2006_FIG2`, alpha
        assumed after depression. MUGS-3 1.68 MW at the design point (MAGY
        1.62), 1.69 MW at the measured point (measured 1.67). Like MIT V-2003,
        the catalogue module must point the preset at its digitised profile.

- [x] 2026-12-23 — **M6 MUGS-3 self-consistent single mode + Q0 + W1 + K0**
      (v1 done; MUGS #58–#71, chain 0.3.0–0.4.3). All PROJECT.md
      done-criteria met within the tolerance agreed 2026-12-23. W7-X at the
      branch maximum (5.537 T): Q 1110 (1100), P_rf 1.059 MW, η_el 0.352,
      P_out 1.006 MW, η_total 46.0 % at 26.3 kV; energy balance closes;
      on mugs-web in both tiers (0.5.0). Open items moved to "After M6".
  - [x] Doppler sign of the profile's travelling part fixed in the M4
        slow-variable code (`interaction._integrate` conjugated f). Found by a
        full-orbit push through a travelling Gaussian and the real W7-X cold
        profile (`research/NOTES_FULLORBIT.md`). Chain 0.2.1; M4 numbers,
        start-current table and figure regenerated.
  - [x] MUGS-3 core (C3), `src/mugs/selfconsistent.py`: field-profile equation
        with the beam as source, outgoing-wave ends, ohmic loss in k_z², steady
        state solved for real frequency and amplitude (vectorised Newton,
        continuation in B), linear start current. W7-X 5.56 T / 40 A: Q 1238
        (published 1100), 140.245 GHz, η_el 0.317, P_rf 0.955 MW; energy
        balance to 7e-10. Notes and figure: `research/NOTES_MUGS3.md`.
  - [x] Chain stage `selfconsistent` (chain 0.3.0): state at the entered B
        and the branch through it over B (stops below η_el 0.02), four
        comparison rows, Q/frequency plot, self-consistent profile and branch
        on the existing plots; mugs-web section; record table columns; sweep
        file includes the stage.
  - [x] 0.3.0 on the Pi (under heavy load): stage 36 s, run 98 s. 0.3.1
        cuts the stage from 4.7 s to 1.15 s here (one shot per Newton step,
        batched fill of the branch, 3 RK4 steps per unit ζ; NOTES_MUGS3.md).
  - [x] 2026-12-22 — mugs-web moved to the EliteDesk (x86_64, PR #57).
        Uncached W7-X run on mugs.testing with 0.3.1: 3.9 s, of which
        selfconsistent 0.97 s, cavity 0.78, orbit 0.66, plots 0.55,
        interaction 0.53 (0.3.0 there: 7.5 s, stage 4.6 s).
  - [x] 0.3.1 sweep (EliteDesk, 34 s): the self-consistent columns were
        ragged. One start value at the entered B missed states that exist
        (40 A from 5.64 T up, most of 30 A) and landed on side solutions
        (Q 455) and another axial mode (141.04 GHz). 0.3.2: a batch of start
        values at the entered B and near MUGS-2's best B, states kept only
        within 3 cold bandwidths of the cold mode, the main branch followed
        from the most efficient, the entered B's state taken from it. Same
        branch at every B of a current; stage 1.05 s here (NOTES_MUGS3.md).
  - [x] 2026-12-22 — 0.3.2 sweep (65 points, 50 s with 6 jobs, 0 stage
        errors) published to testing and production with `--delete`; same
        values as the reference run here (5.56 T / 40 A: 140.245 GHz, Q 1239,
        η_el 0.317). Publishing runs on the EliteDesk, which holds the
        `mugs-results` key; records made elsewhere are copied there first.
  - [x] Revisit M4's fixed-profile start currents (R18): the chain (0.4.1)
        follows the operating mode's self-consistent start current over B
        (continuation on one root). W7-X: 28.1 A at 5.56 T (MUGS-2 20.2 A);
        minimum 16.2 A at 5.619 T (MUGS-2 19.4 A at 5.637 T): the curve is
        shifted in B, not scaled (`research/NOTES_MUGS3.md`).
  - [x] Q0 converter, W1 window, K0 collector bookkeeping; whole-tube energy
        balance test (R5a–R5d). Chain 0.4.0, stage `output`; seven new
        parameters (form group "Converter, window and collector"); three
        plots; four comparison rows. W7-X 5.56 T / 40 A / 26.3 kV: 0.89 MW
        out, η_out 27.6 %, η_total 40.8 %, no reflected electron up to
        43.5 kV (`research/NOTES_OUTPUT.md`).
  - [x] Sweeps run by CI: `sweep` step in cd.yaml (testing) and release.yaml
        (production), `tools/ci_sweep.sh`, `mugs sweep --prune` (2026-12-22).
  - [x] First automatic sweep (0.4.0) checked on both tiers: 65 records each
        (2026-12-22).
  - [x] (1) and (2), chain 0.4.2: `reference.W7X_MEASURED`, prototype power
        budget and KIT's calculated P(I) from [@dammertz_w7x_kit] (read in
        full); `out_best_*` at the branch maximum with the lower end resolved
        to ~2 mT; `python -m mugs validate`. Maquette −10.5 % (−2.1σ),
        prototype +6.6 % (+1.3σ), KIT calculation +0.2 / +1.0 / −3.4 / −7.5 %
        at 30 / 35 / 45 / 49 A. α dominates: ±0.1 moves P_out 13–20 %, and
        α = 1.4 reproduces the Maquette (`research/NOTES_VALIDATION.md`).
  - [x] (3) Sensitivity sweep (`mugs validate --sensitivity`): α, beam
        radius, cavity length, tapers, roundings, neutralisation. The cavity
        shape matters as much as α at the branch maximum, but MUGS's
        reconstructed cavity agrees with four codes on the real W7-X cavity
        within 0.7–2.2 % (KIT's App. A.5 case). α from the diode-gun scaling
        p⊥ ∝ V brings both measured points within 1σ (−2.9 %, +4.6 %),
        without fitting (`research/NOTES_VALIDATION.md`).
  - [x] (4) Code benchmark: KIT's 236 GHz design [@kalaria2017phd], every
        input stated. MUGS-3 960.3 kW / 37.7 % against 960 kW / 38 %
        (Table 2.8); 812.5 kW / 37.2 % against 828 kW / 38.0 % (Fig. 2.6,
        −1.9 %, open). `mugs validate` prints both
        (`research/NOTES_VALIDATION.md`).
  - [x] Should the chain use the diode-gun α(V)? **No** (decided
        2026-12-23): α stays an input until the `mig` stage computes it,
        since triode guns are planned and a diode rule would be wrong for
        them. The diode values become G1's acceptance test (MODEL.md §1.5).
  - [x] The TH1507's anode is at body potential: confirmed 2026-12-23 from
        [@fzk_ecrh_w7x_10mw] (circuit, Fig. 2) and [@gantenbein_w7x_iaea]
        (MODEL.md §1.6).
  - [x] KIT's calculated P(I) curve (Fig. 4 of [@dammertz_w7x_kit]):
        re-digitised (35 A is 0.824 MW) and run with 80 keV in the cavity,
        KIT's convention in its W7-X code case. MUGS −1.9 to +2.5 %, was
        −7.7 % at 49 A. Found and fixed a branch-seeding bug on the way
        (chain 0.4.3; `research/NOTES_VALIDATION.md`).
  - [x] MUGS-3 tolerance agreed 2026-12-23 (PROJECT.md decision): code
        benchmarks ±2.5 %; W7-X design point at the branch maximum Q ±5 % of
        1100, P_out ±5 % of 1 MW, η_total 45–50 %; measured points within 1σ
        with the diode-gun α, 2σ with the fixed α. ±20 % had been rejected.
- [x] 2026-12-22 — **M5 result records + EliteDesk batch** (MUGS #50, #51,
      NixOS #194). All PROJECT.md done-criteria met; docs approved 2026-12-22:
  - [x] The chain runner writes result records (`src/mugs/results.py`:
        `params.toml`, `outputs.json`, `arrays.npz`, SVGs; id = input digest
        including the chain version); CLI `python -m mugs run|sweep|list`;
        flake `mugs-cli` stamps the git commit.
  - [x] A sweep runs in batch on the EliteDesk: `sweeps/w7x_field_current.toml`,
        65 points (B 5.54–5.78 T × I 20–60 A), `--jobs 6`, 25.0 s (about 2.1 s a
        point), no stage errors.
  - [x] Published with `tools/publish_results.sh` (rsync as `mugs-results`,
        rrsync-only key) and listed on `/results` in testing and production
        as one 65-row table, each row opening its record page.
  - [x] ~~Finding from the sweep: η_el = 0 at 5.56 T / 40 A (I_ST 242 A,
        hard-excited).~~ Withdrawn 2026-12-22: a sign error in M4 (below). With
        it fixed, 5.56 T / 40 A is soft-excited (I_ST 20 A), η_el 0.26. The
        records of this sweep are chain 0.2.0 and need re-running with 0.2.1.

- [x] 2026-12-21 — Pi run time after M4 (PRs #45, #47, #48): an uncached W7-X
      request takes 22.8 s against the 90 s timeout (58 s after #45). Stages:
      orbit 4.3 s, cavity 7.0 s, interaction 5.8 s, competitors 2.1 s, the rest
      0.7 s; plot rendering 2.8 s; process start and transfer about 0.1 s.
- [x] 2026-12-21 — **M4 MUGS-2 fixed-field interaction** (PRs #31, #32, #33, and
      this one). All PROJECT.md done-criteria met:
  - [x] Normalised core `src/mugs/interaction.py` (Danly & Temkin Eqs. 13–14,
        any harmonic, Gaussian or tabulated complex f(ζ)). Peaks with Δ
        optimised: n = 2: 0.714 at (F, μ) = (0.22, 16.0), converged peak 0.716 at
        (0.227, 16.3), target 0.72 ± 0.01; n = 3–5: 0.568 / 0.450 / 0.362 vs
        0.57 / 0.45 / 0.36 [@danly1986generalized]. 128 electrons by default (the
        paper's 32 leave η⊥(Δ) jagged, error ∝ 1/N).
  - [x] Start current: Eq. 17/18 closed form, the n/μ → 0 universal curve
        (Eq. 20), and a numerical I_ST for any profile from the small-signal
        limit; numeric vs Eq. 17 agree to 1e-3 (n = 1–3).
  - [x] Energy-balance closure F² = η⊥ I (`operating_amplitude`), and the
        I–μ map point with Δ optimised (`optimise_closure`). Check against the
        paper's I–μ map (Fig. 5) at its worked example, μ = 18.2, I = 6.35e-3:
        η⊥ = 0.421 vs 0.43 read from the figure (hard-excited). Full n = 2 map:
        `research/figures/make_closure_map.py`.
  - [x] Physical mapping (`interaction.Beam`, `couple`, `operating_point`):
        ζ, effective length from ∫|f|²dz, total Q with ideal-copper Q_ohm, coupling,
        normalised current (Eq. 16 checked against the paper's worked example),
        Δ ↔ B. W7-X, cold profile, 40 A: best η_el = 0.28 at 5.61 T (0.84 MW) vs
        design 0.35; no steady state at 5.56 T in the fixed cold field.
        *Corrected 2026-12-22 (Doppler sign, see M6): best 0.29 at 5.53 T
        (0.87 MW); 0.26 (0.78 MW) at 5.56 T.*
        Complex-momentum integrator: no singularity at n = 1.
  - [x] Full-orbit check (ROCK's test idea [@wu2025rock]): 63-electron probe
        beam around one guiding centre, relativistic Boris (exact gyration) in a
        Cartesian TE field, vs the slow-variable η⊥. Difference → 0 as β⊥²;
        +0.004 (n = 1) and +0.012 (n = 2) at β⊥ = 0.2, +0.017 at W7-X's β⊥ (n = 1).
        `src/mugs/fullorbit.py`, `research/NOTES_FULLORBIT.md`.
  - [x] Start currents I_ST(B) for TE28,8 and the six Kern neighbours, both
        rotations (`research/figures/make_start_currents.py`, table and reading in
        `research/NOTES_KERN_1996.md`). TE28,8 is hard-excited at 5.56 T (242 A);
        TE27,8 co can start there (27 A). *Corrected 2026-12-22: soft-excited,
        20 A; TE25,9 counter (27 A) and TE28,8 counter (33 A) below 40 A too;
        TE27,8 co 85 A.*
  - [x] Chain stages `interaction` and `competitors`, on mugs-web (0.2.0): steady
        state at the entered B and current (η_el, power, hard/soft excitation),
        efficiency vs B, start currents of the mode (both rotations) and of
        TE_{m±1,p}. New form fields: beam current, space-charge depression.
        W7-X preset: best η_el 0.28 at 5.62 T (0.84 MW); no steady state at
        5.56 T, start current 242 A there; TE27,8 co 27 A. *Corrected
        2026-12-22 (chain 0.2.1): see above.*
- [x] 2026-12-20 — Pi run time (PR #28): an uncached W7-X request takes 16 s
      (was 57 s) against the 90 s timeout; chain stages orbit 4.2 s (was 22–24),
      cavity 6.5 s (was 21–23), the rest about 1 s; plots and transfer about 4.5 s.
      Memory: 36 MiB idle per tier, 210 MiB after a run.
- [x] 2026-12-20 — `docs/PROJECT.md` (R18, M4 start currents, decision) and
      `docs/ARCHITECTURE.md` (M3 details, array-backed ensembles, compute hosts)
      approved. (Nate)
- [x] 2026-12-19 — **M3 mugs-web v0** (PRs #18, #24; n8k/NixOS #178, #179, #181,
      #184, #188). Testing and production deployed on the Pi and probed; both
      `/healthz` return `ok` on `0.1.0`. Form and `/api/run` run the chain to
      the cavity: W7-X 140.201 GHz, Q = 854.
- [x] 2026-12-20 — Image slimmed 835 → 811 MB: matplotlib without Tk (drops
      tcl, tk, tkinter, libX11, wayland), a variant cache.nixos.org has for both
      systems, so nothing builds from source. What is left is not worth a source
      rebuild: openblas is in the image three times (`openblas`, `blas-3`,
      `lapack-3`, ~105 MB; fixing it rebuilds NumPy and SciPy) and Pillow's AVIF
      support pulls in glib and libaom (~27 MB; no override, rebuilds Pillow).
- [x] 2026-12-18 — `docs/PROJECT.md` re-approved (R4/M4 Danly & Temkin target; G7 other
      gyrotrons; R17; future-capabilities non-goal; two decisions).
- [x] 2026-12-15 — **M2 MUGS-1 cold cavity** (PR #4). Published TH1507 profile:
      140.201 GHz, Q = 854 vs published cold-cavity 140.3 GHz, Q = 855.
- [x] 2026-12-17 — TH1507U spreads confirmed: Table 1 of Avramidis et al.
      [@avramidis_towards15mw] (2 percent rms, 0.03 percent rms, 3.6 percent uniform).
- [x] 2026-12-15 — **M1 Foundations.** Woodpecker CI green from the Gitea mirror
      (lint, pytest, `nix build .#mugs`, benchmark smoke test) on PR #2;
      flake locked to the host's nixpkgs; `mugs-pipeline.nix` merged in
      n8k/NixOS#174; repo Trusted in Woodpecker.
- [x] 2026-12-14 — Revised PROJECT.md and ARCHITECTURE.md approved (positioning vs
      Marti et al. 2024).
- [x] 2026-12-14 — MODEL.md walk-through of all six components; corrections
      applied to PROJECT.md, ARCHITECTURE.md and `reference.py`.
- [x] 2026-12-14 — Master bibliography `docs/references.bib` + citation test.
- [x] 2026-12-14 — Q0 / W1 added to v1; MIG geometry interface designed.
