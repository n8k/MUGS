# Tax 2013 — MIT step-tunable MW gyrotron (PhD thesis)

**Citation key:** `tax2013phd`

Source: D. S. Tax, *Experimental Study of a High Efficiency Step-Tunable MW
Gyrotron Oscillator*, PhD thesis, MIT EECS, 2013
(`tax2013phd`, https://hdl.handle.net/1721.1/84896). MIT theses are under
copyright: everything below is paraphrased, and figures are described, not
copied. Catalogue entry: `mit-dual-110-124`.

## What is usable

| Part | Use in MUGS |
|---|---|
| Table 5-1, dual-frequency cavity | MUGS-1 benchmark (frequency; Q only roughly, see below) |
| Table 3-1, gun design | operating point 96 kV, 40 A, alpha 1.4, beam radius 10.24 mm, compression 22.13 |
| Ch. 2.2 (Danly–Temkin normalized theory, Fig. 2-5 coordinates) | cross-check of the MUGS-2 single-electron equations; cgs units |
| Ch. 4 coupling coefficient vs beam radius (Fig. 4-1) | check for the coupling-factor plot |
| Sec. 5.2.2 design method | worked example of choosing cavity length and uptaper angle |
| Mode maps (Figs. 5-18 and later) | qualitative mode-competition check (TE21,6, TE20,7, TE18,7 neighbours) |
| Fig. 3-8 tube layout | generic reference for the M7 schematic (to be redrawn, never traced) |

## Section 5.2.2 — cavity design and mode competition (paraphrase)

- The mode converter had already been built, so the cavity's entrance and exit
  positions were fixed. Every geometric choice therefore traded against another.
- Radius (19.8 mm) and downtaper (2.5 deg) were kept from the earlier V-2005
  cavity: the same beam radius and compression had worked at the higher mode,
  and earlier design work had shown 2.5 deg was needed for efficient operation.
  Only the straight-section length and the uptaper angle were varied.
- Rough design rules: normalized length mu about 15–18 (ideally about 16) for
  peak efficiency, and diffractive Q 800–1000 as in earlier MIT tubes. A
  cold-cavity scan (Fig. 5-10) pointed to 17 mm and 1.0 deg.
- MAGY single-mode runs (96 kV, 40 A, alpha 1.4, real field profile, field
  tuned for maximum power) showed power barely depends on the uptaper angle
  but drops sharply from 17 mm to 16 mm (mu too short), while 18 mm gains
  little (higher Q means more ohmic loss).
- Multi-mode runs: below about 0.8 deg uptaper, TE24,7 became unstable,
  mostly with the 18 mm cavity but also with 17 mm. So 17 mm and 1.0 deg were
  chosen as a safety margin.
- The linear uptaper is 10 mm, then a cubic spline joins the launcher. The
  spline geometry is not given.

Lesson for MUGS: this is the same trade-off MUGS can show with its own tools
(Q from MUGS-1, mu and efficiency from MUGS-2, competition from MUGS-3), and a
good tutorial example once M6 exists.

## MUGS-1 check (2026-12-23)

`tapered_cavity(19.8e-3, 17e-3, 2.5, L_down, 1.0, L_up)`; the cubic spline is
replaced by an outgoing boundary at the end of the linear uptaper.

| Mode | Published f / Q | MUGS-1, L_up 10 mm, sharp | L_up 20 mm | L_up 30 mm |
|---|---|---|---|---|
| TE22,6 | 110.09 GHz / 830 | 110.078 / 827 | 110.085 / 771 | 110.085 / 836 |
| TE24,7 | 124.57 GHz / 1060 | 124.567 / 998 | 124.575 / 1031 | 124.572 / 1009 |

- Frequencies agree within 0.011 percent whatever the assumptions, inside the
  agreed 0.1 percent tolerance. `tests/test_mugs1.py::test_tax_dual_cavity_frequency`
  checks this.
- Q swings by 5–8 percent with where the uptaper is cut off, because the
  spline is unknown and the cut reflects. The downtaper length (10 or 20 mm)
  makes no difference; 2 mm corner smoothing lowers Q by about 2 percent.
  So Q is **not** a benchmark here until the spline is known; TE24,7 comes out
  3–6 percent low in every variant tried.

## Open points

- The pitch factor's convention (before or after depression) is not stated.
- Velocity spread 2.5 percent: which velocity is not stated.
- Whether this is the configuration behind Thumm's "step tuning" row for MIT
  (catalogue `mit-110-te22-6`) is likely but unchecked.
