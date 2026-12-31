# Notes on Dumbrajs, Nusinovich and Pavelyev 1988: mode competition with a tapered field

**Citation key:** `dumbrajs1988tapered`

O. Dumbrajs (TU Hamburg-Harburg), G. S. Nusinovich (KfK, on leave from IAP Gorky),
A. B. Pavelyev (IAP Gorky), "Mode competition in a gyrotron with tapered external
magnetic field", *Int. J. Electronics* 64(1), 137–145 (1988),
doi:10.1080/00207218808962790.
- **Licence:** Taylor & Francis, all rights reserved. These notes paraphrase and use
  values as data. Values read off figures are approximate.
- **Read in full:** 9 pages plus the download cover, 2026-12-31. The text layer drops the
  equations and the mode subscripts, so pages 3–5 and Figs. 3–4 were read as images.

## Method

- **Model:** the fixed-field-profile multimode theory of Moiseev and Nusinovich 1974.
  No space charge, no velocity spread, no spread of guiding-centre radii. Only the
  steady state of one operating mode is considered.
- **Two steps:**
  1. Stationary oscillation of the operating mode: Eq. 1 (pendulum equation for the
     complex momentum a, normalised), Eq. 6 (power through 1 − |a|² at the exit), Eq. 3
     (I0 Φ′0 = 1, the power balance that fixes the amplitude F0). Current parameter I0
     in Eq. 4, with the coupling J²(m±1)(2πR0/λ) and e/m0c³ = 0.059·10⁻³ A⁻¹.
  2. Can a parasitic mode start in the presence of that oscillation? Linearised equation
     for the parasite (Eqs. 7–12) and the start condition of Zarnitsyna and Nusinovich
     1974 (Eq. 13), with q the ratio of the two current parameters.
- **Amplitude-only interaction:** all azimuthal indices different and the spectrum not
  equidistant, so there is no phase locking and each parasite can be treated alone
  (the case `nusinovich1986kfk4111` calls amplitude coupling).
- **Taper:** linear field H = H0(1 + z/L_H), which makes the cyclotron mismatch linear
  along the normalised length: Δ = Δ0 + αζ, with α = −2β∥0λ/(πβ⊥0⁴L_H). A rising field
  is negative α.
- **Profiles:** Gaussian f(ζ) = exp[−(2ζ/μ − √3)²] for both modes, exit at ζ = √3·μ.

## Results

- **Normalised, μ = 15 (Figs. 1–3), uniform field (α = 0):**
  - At transit angle θ = Δ0μ = 3.5 the best orbital efficiency is 31 percent at
    ξ = I/I_st,min = 5; above that the parasite's start factor drops sharply.
  - At large θ (θ = 7.5, ξ = 14, 68.4 percent) only parasites below the operating
    frequency (relative transit angle θ̃ < 0) can start, in narrow regions, and small
    changes of current move those regions a lot (as Borie and Jödicke 1987 also found).
- **With a small taper (α = −0.01):**
  - the whole oscillation region moves to larger transit angles, as linear theory says
    (Nusinovich 1987);
  - the region where lower-frequency parasites start grows, in the high-efficiency part
    of the map;
  - higher-frequency parasites on the low-θ side shrink slightly.
  - Example (Fig. 3): with a parasite at θ̃ = −4, 64.5 percent orbital efficiency is
    reachable in uniform field and 67.5 percent with the taper (the label in Fig. 3b
    reads like 62.3 at this scan's resolution; the text says 67.5). With a parasite at
    θ̃ = −3 the taper makes things worse.
  - The authors' point: every tube must be checked separately.
- **KfK 150 GHz TE0,3 (Fig. 4):** 70 kV, α 1.5, guiding-centre radius 1.73 mm, L 10 mm,
  Q 1000, Gaussian f(z) = exp[−(2z/L − 1)²]; competitors TE5,2 and TE2,3.
  - **Uniform field:** map of current (to 20 A) against field (6.0 to 5.7 T); the 60
    percent island near 5.72 T, about 3–8 A. Oscillation of TE0,3 widens TE5,2's start
    region slightly but nearly removes TE2,3 from the high-efficiency zone.
  - **5 percent rise along the cavity (α = −0.068):** field 5.75 to 5.4 T, current to
    30 A, 60 percent island near 5.5 T, about 8–12 A. TE5,2 almost disappears, but
    TE2,3's start region becomes broad and covers the best-efficiency point. The
    hard-excitation zone disappears, which would make start-up simpler.
- **Conclusion:** the taper changes the operating regime strongly; real cold-cavity
  profiles, not Gaussians, should be used in practice.

## For MUGS

- **MUGS cannot do this yet:** MUGS-2, MUGS-3 and the linear stage take one field value
  (`b_t`, a scalar in `selfconsistent.shoot`); there is no B(z) in the interaction.
  `magnet.py` can already give the on-axis field of coils. A new TODO item covers it.
- **Benchmarks when it can:**
  - the normalised maps (μ = 15, Gaussian, α = 0 and −0.01) test the taper in the
    single-mode equations without any tube data: the oscillation region's shift to
    larger θ, and the efficiencies 31, 68.4, 64.5 and 67.5 percent;
  - the KfK 150 GHz TE0,3 maps need the real tube (Borie and Jödicke 1987, not in the
    bibliography) for a radius and profile; the paper's own case uses a Gaussian with
    L 10 mm.
- **Why it matters for the presets:** the MIT long cavity lost about 10 percent with a
  ±1.5 percent taper (`kreischer1990megawatt`), and KIT's EGYC field-profile analysis
  (`pagonakis2017magnetic`) assumes the profile in the cavity matters. MUGS's uniform-
  field assumption is part of every comparison with measured fields.
- **Mode competition (P3):** this is the amplitude-only case, consistent with MUGS-4's
  "competition only ends a mode earlier" for amplitude coupling
  (NOTES_NUSINOVICH_1986.md).
