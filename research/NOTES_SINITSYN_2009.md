# Notes on Sinitsyn and Nusinovich 2009: after-cavity interaction in gyrotrons

**Citation key:** `sinitsyn2009aftercavity`

O. V. Sinitsyn and G. S. Nusinovich, "Analysis of aftercavity interaction in gyrotrons", *Phys. Plasmas* 16,
023101 (2009), doi:10.1063/1.3072978 (DOI confirmed on the paper).
- **Licence:** AIP, all rights reserved. Paraphrased, numbers only.
- **Read in full 2027-01-01** through Guy (9 pages; figures described from the text).

## What it reports

- **After-cavity interaction (ACI):** spent electrons meet the outgoing travelling wave in the uptaper or
  launcher where ω − k_z v_z equals the (falling) cyclotron frequency. Simple model: parabolic field
  B = B₀(1 − β z²) (their symbol for the field-taper parameter), sin² wall uptaper with relative growth δ,
  adiabatic electrons (v⊥² ∝ B, guiding centre ∝ 1/√B). Resonance function F₁(z), coupling argument F₂(z),
  and a transit-angle criterion F₃ for the width of the resonance zone.
- **Rule of thumb:** moving R_b/R_w by about π/(2m) shifts the coupling from the caustic peak to a zero;
  for TE22,6 that is 0.0714. For an 80 kV, α 1.4 beam the optimum cavity detuning is about 0.042; ACI
  resonance after the cavity appears for δ 0.1–0.15 at β 2.5e-3 and is avoided with stronger field taper;
  Fig. 6 gives the wall taper that both meets resonance and kills coupling, against β.
- **MAGY on the CPI 110 GHz, 1.3 MW tube** (96 kV, 91.4 keV after depression; β 2.423e-3): efficiency 40 percent
  at the cavity exit, 45 percent at the uptaper end, falling to 36 percent in the launcher's first part. With
  β optimised to 2.72e-3, 41 to 48 percent (ideal beam) or 40 to 44 percent (5 percent rms v⊥ spread). ACI in
  the launcher lowers the minimum spent-beam energy from 35 to 25 keV (5 percent spread), so the ideal
  single-stage wall-plug efficiency falls from 64.8 to 60.5 percent (49.5 percent with the original field).

## MUGS checks (2027-01-01)

- π/(2 × 22) = 0.0714: as printed. 96 kV with 4.6 kV depression gives 91.4 keV: consistent.
- MUGS-3 integrates with one uniform field, so any ACI it sees in the uptaper comes only from the wall
  taper, with the resonance detuning frozen at its cavity value; a real field falls by about β z² there.
  This matters for the tapered-field TODO (Muggli 1991, Malygin 2016) and for comparing MUGS's
  "cavity exit" and "end of uptaper" powers with codes that include the field profile.

## For MUGS

- Background for adding B(z) to `selfconsistent`; a quick check would be MUGS with and without a parabolic
  field fall-off through the uptaper on `th1507`. `mugs_status` can become fulltext.
