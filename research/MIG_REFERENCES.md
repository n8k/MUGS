# Magnetron Injection Gun (MIG) references: TH1507 family

An annotated reading list for a future MUGS `gun` module. It was compiled from a web search on
2026-12-14. Notes come from abstracts, conference slides and search excerpts, **not full
texts**. Check numbers against the papers before using them as benchmarks.

Keys in `[@…]` refer to entries in [`docs/references.bib`](../docs/references.bib).

## TH1507 gun (1 MW, TE28,8)

- **Type:** temperature-limited diode MIG (no intermediate anode).
- **Design point:** 80 kV (about 81 kV in some reports), 40 A, average α ≈ 1.3, with a spread of
  about 1.2 reported at that point.

References:

- *THALES TH1507 140 GHz 1 MW CW Gyrotron for W7-X Stellarator* [@thales_th1507]:
  <https://www.researchgate.net/publication/336704333_THALES_TH1507_140_GHz_1_MW_CW_Gyrotron_for_W7-X_Stellarator>
- *Experimental Results of the 1-MW, 140-GHz, CW Gyrotron for W7-X* (IAEA, MPG repository) [@gantenbein_w7x_iaea]:
  <https://pure.mpg.de/rest/items/item_2143054_1/component/file_2143053/content?download=true>
- *140 GHz high-power gyrotron development for the stellarator W7-X*, Fusion Eng. Des. (2005) [@w7x_gyrotron_fed2005]:
  <https://www.sciencedirect.com/science/article/abs/pii/S0920379605001791>
- *Experimental results of the 140 GHz, 1 MW long-pulse gyrotron for W7-X* (OSTI) [@w7x_longpulse_osti]:
  <https://www.osti.gov/etdeweb/biblio/20410897>
- *Status of the 1-MW, 140 GHz, CW Gyrotron W7-X* (FZK) [@fzk_status_w7x]: <http://bibliothek.fzk.de/zb/veroeff/64297.htm>
- *The 10 MW ECRH and CD System for W7-X* (FZK) [@fzk_ecrh_w7x_10mw]: <https://fzk.bibliothek.kit.edu/zb/veroeff/55639.pdf>

## TH1507U (1.5 MW, TE28,10): the most detailed gun-design material

- **Same gun family:** still a diode gun, adapted to run up to 60 A.
- **Same emitter, reshaped electrodes:** the emitter ring is kept. The cathode nose and extender
  contours were optimized so the gun is less sensitive to a misaligned ring.
- **Emitter moved:** the ring was shifted about 2 cm to stop emission from the rear of the
  cathode, which was forming a beam halo.
- **Codes:** designed with ARIADNE and cross-checked with ESRAY.
- **Beam quality assumed in the simulations:** about 2% rms transverse velocity spread, 0.03%
  energy spread and 3.6% guiding-centre spread, at 80 keV, 55 A and α = 1.2.
- **Same beam radius:** unchanged from the TH1507, with a slightly larger cavity radius.
- **Test results:** 1.5 MW in 1 ms pulses; 1.3 MW for 3 minutes at 45.9% total efficiency;
  1.2 MW for 580 s with no parasitic modes.
- **Power-supply limits quoted in one source:** cathode voltage below 65 kV, beam current below
  60 A. This may refer to the KIT prototype rather than the Thales tube; check before using.

References:

- *Towards a 1.5 MW, 140 GHz gyrotron for the upgraded ECRH system at W7-X*
  (Avramidis et al.) [@avramidis_towards15mw]. Two copies of the same paper:
  <https://publikationen.bibliothek.kit.edu/1000130349/133363831> (KIT) and
  <https://pure.mpg.de/rest/items/item_3292687_4/component/file_3292864/content> (MPG;
  earlier listed separately as a "design report"). Covers gun, beam tunnel, cavity,
  Q.O. system, window and collector of the 1.5 MW prototype.
- *Experimental Results of the Novel 1.5-MW-Class 140-GHz CW Gyrotron for W7-X* [@ponomarenko2024edl]:
  <https://www.researchgate.net/publication/385122536_Experimental_Results_of_the_Novel_15-MW-Class_140-GHz_Continuous-Wave_Gyrotron_for_the_Wendelstein_7-X_Stellarator>
- Thumm et al., *Design Studies and Analysis of Operational Limits* [@thumm2018operational] (EUROfusion WPHCD-PR(18)
  19949). Covers emitter roughness and non-uniform emission as extra sources of velocity spread:
  <https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPHCDPR18_19949_submitted.pdf>
- Further KIT papers on the TH1507U [@kit_th1507u_a; @ponomarenko2024edl; @kit_th1507u_b]:
  <https://publikationen.bibliothek.kit.edu/1000177135/158167795>,
  <https://publikationen.bibliothek.kit.edu/1000176886/155849709>,
  <https://publikationen.bibliothek.kit.edu/1000131501/109780474>
- Schmid et al., *Recent* (MPG) [@schmid_recent_w7x]:
  <https://pure.mpg.de/pubman/item/item_2145385_1/component/file_2145384/Schmid_Recent.pdf>

## Next step: a 2 MW gun (TE28,12)

- *Design considerations for a TE28,12-mode 2-MW, 140-GHz gyrotron for the ECRH system at W7-X*,
  Fusion Eng. Des. (2025) [@w7x_2mw_te28_12_fed2025]: <https://www.sciencedirect.com/science/article/pii/S0920379625006611>.
  Compares the TH1507U diode gun with a new triode MIG. The motivation is the stronger
  space-charge voltage depression in the higher-order mode.

## Physics and codes of MIGs for these gyrotrons

- **Electron trapping** [@pagonakis2016trapping]: Pagonakis et al., *Electron trapping mechanisms in magnetron injection
  guns*, Phys. Plasmas 23, 023105 (2016). Describes two mechanisms, the adiabatic trap and the
  magnetic potential well, which explain the excess currents seen in some guns:
  <https://pubs.aip.org/aip/pop/article-abstract/23/2/023105/318463/Electron-trapping-mechanisms-in-magnetron>
- **Review** [@pagonakis2018overview]: Pagonakis et al., *Overview on recent progress in MIG theory and design for high
  power gyrotrons* (EUROfusion WPHCD-CPR(18) 20583):
  <https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPHCDCPR18_20583_submitted-4.pdf>
- **ESRAY code** [@esray_code]: *Gyrotron electron gun and collector simulation with the ESRAY beam optics
  code*: <https://www.researchgate.net/publication/308867811_Gyrotron_electron_gun_and_collector_simulation_with_the_ESRAY_beam_optics_code>
- **ARIADNE code** [@ariadne_code]: *The self-consistent 3D trajectory electrostatic code ARIADNE for gyrotron
  beam tunnel simulation*:
  <https://www.researchgate.net/publication/224613419_The_self-consistent_3D_trajectory_electrostatic_code_ARIADNE_for_gyrotron_beam_tunnel_simulation>

## Related work, but not on the TH1507 itself

- **Cathode heating model** [@badodi2021lumped; @antonione2025thermal; @introini_sensitivity_mig]: Badodi et al., *A New Lumped Approach for the Simulation of the
  Magnetron Injection Gun for MegaWatt-Class EU Gyrotrons*, Energies 14, 2068 (2021), with Thales
  as a co-author. Open access: <https://doi.org/10.3390/en14082068>. A lumped thermal model of the
  emitter, coupled to emission current, that explains the power drop shortly after a pulse
  starts. Validated on the 170 GHz ITER prototype, not the TH1507. Relevant to the "thermal drift
  loop" idea in `BRAINSTORM.md`. Follow-ups include Antonione et al., Nucl. Fusion (2025), which
  re-implements the model in C++, and a KIT/IEEE sensitivity analysis.
- **Another 140 GHz gun** [@mig140ghz_jfe2010]: *Design of Electron Gun for 1.5 MW, 140 GHz Gyrotron*, J. Fusion Energy
  (2010), a triode design (1.28% velocity spread at α = 1.4) from a different group:
  <https://link.springer.com/article/10.1007/s10894-010-9343-6>

## Antonione et al. 2025: the G2 blueprint (read in full)

[@antonione2025thermal] *Development and benchmarking of a thermal lumped model
for the magnetron injection gun of the MW-power ITER European gyrotron*, Nucl.
Fusion 65, 036034 (2025), open access. EU 170 GHz ITER gyrotron (Thales), data
from FALCON at EPFL: not the TH1507, and no gun dimensions.

- **Network (Fig. 6).** 8 filament segments, each with an insulator coating;
  3 upper and 4 lower heat shields; nosecone; prolongator; emitter split into
  bulk (heated by the filaments), intermediate and surface (cooled by
  emission). Two radiation enclosures with FEM view factors; boundaries are the
  cooling oil and the gyrotron interior. Exchanges: radiation, direct
  radiation, contact conduction, thermionic emission.
- **Materials (Table 1)**, density / conductivity / heat capacity / emissivity:
  filaments 19.30 g/cm³, 180 W/mK, 134.4 J/kgK, 0.50; insulator coatings 3.975,
  36, 756.0, 0.14; shields, nosecone, prolongator 10.22, 130, 251.0, 0.40;
  emitter 15.44, 125, 142.0, 0.60.
- **Emission.** Richardson–Dushman; each electron carries away 2k_BT + φ
  (Nottingham cooling); Schottky lowering √(e K_EV V / 4πε₀) written directly
  in the accelerating voltage, with K_EV fitted to 82.0 C² m⁻¹ (FEM gave 61.9).
  The emitter temperature is recovered from measured current by inverting the
  emission law with the Lambert W function: a cheap way to make "measured"
  temperatures for G2.
- **Fitting.** 9 parameters (Table 2), particle-swarm optimisation, 21
  multi-pulse shots; viewed as a recipe, the same fit could run on the
  EliteDesk.
- **Benchmark values for G2.** Emitter surface ≈ 1225–1265 K at filament power
  ≈ 330–378 W (steady state); beam current 35–60 A at ≈ 70–72 kV; the current
  droops by ≈ 20–25 % over a long pulse (Fig. 2). Validation: 98 % of 361
  pulses within 10 % RMS relative error, 85 % within 5 %.
- **Code.** The C++ port runs a 500 s pulse in ≈ 3 s and is called "open
  source", but no repository or code-availability statement is given. Not
  found on GitHub, GitLab or Zenodo (2026-12-15). The follow-up controller
  paper [@antonione2025control] runs on MARTe2 and may say more; otherwise ask
  the corresponding author.

## Gaps and implications for MUGS

- **Missing geometry:** no source above publishes the TH1507 electrode geometry (cathode and anode
  contours, emitter slant angle and radius). Thales probably treats it as proprietary.
- **Consistency:** the current MUGS-0 gun-end inputs (B_gun = 0.237 T, beam radius 10.1 mm,
  α = 1.3) agree with what has been published.
- **Approach:** a `gun` module would likely start from a synthetic geometry and check it against
  the published integral figures: α, velocity and guiding-centre spread, and beam radius set by
  flux compression.

## Guns with a drawing: candidates for the trajectory code (searched 2026-12-31)

`gunoptics.py` needs an outline with a scale, the voltages, the magnetic field along the axis,
and a published α and spread to compare with. "In hand" means the figure itself was looked at.
The other entries were read as extracted text only, so whether their figures can be digitised
is not known.

| Gun | Drawing | To compare with | State |
|---|---|---|---|
| MIT 110 GHz, 1.5 MW diode, 96 kV, 40 A | Anderson 2005 thesis p. 38, Fig. 3-2: outline, beam and axial field on scaled axes (0–52 cm, 0–7 cm, 0–4.5 T) | EGUN α and spread along the axis (Fig. 3-3: 1.4 and about 2.4 percent at the end); probe α 1.33 against EGUN 1.45 at the best point [@anderson2002gun] | In hand. The gun of `mit-110-te22-6`. The print is coarse: about 0.8 mm per pixel along the axis, 0.16 mm across it |
| Same gun | Marchewka, MIT thesis 2006 [@marchewka2006ms], Fig. 2-7 (p. 45, 10 cm mark) and Fig. 4-1 (p. 76, 0–52 cm, 0–7.25 cm) | EGUN and MICHELLE agree: α 1.4, spread 1.8 percent (Anderson's plot: about 2.4); probe α 1.37 at 96.5 kV, 40 A, ±15 percent | Done: NOTES_MARCHEWKA_2006.md |
| MIT 140 GHz coaxial, inverted gun, 95 kV | Advani 1999 thesis p. 101, Fig. 4.19 (sharper than Fig. 4.15, p. 98): outline and axial field on scaled axes; dimensions in the table on p. 97 | EGUN α 1.44, spread 3.4 percent; curves against current and voltage (Figs. 4.16–4.17) | Done: NOTES_ADVANI_1999.md |
| FZK 170 GHz coaxial CMIG (diode), 80 kV, 75 A [@piosczyk2006cmig] | Fig. 4: cathode region with emitter (59 mm, 21.8 degrees, 4.5 × 1.8 mm), nose radii, anode and insert on scaled axes; Fig. 3 whole outline to 0.4 m; Fig. 5 technical part. Voltages −50 / +30 kV | ESRAY and EPOSR (Table 3: α 1.31 / 1.42), ESRAY α and spread against current, voltage, compression and gun-coil ratio (Tables 4–7); measured beam radius 10.05 mm | In hand (page images). No axial field profile, only the coil scheme (Eq. 1). NOTES_PIOSCZYK_2006.md |
| KIT 170 GHz, 2 MW coaxial triode | CAD drawing and field plot, no dimensions in the text, <https://publikationen.bibliothek.kit.edu/1000105690/75648264> | α 1.16–1.56 for five pairs of cathode and body voltage (Table IV) | Text only |
| Strathclyde gyroklystron triode, 140 kV, 37 A | Drawn with 11 parameters, few of them given, <https://strathprints.strath.ac.uk/73952/1/Zhang_etal_IEEE_TED_2020_Magnetron_injection_gun_for_high_power.pdf> | α against anode voltage and field | Text only; not a fusion tube |
| Chinese 170 GHz triode, 80 kV, 45 A | Outline figures, <https://www.mdpi.com/2079-9292/14/2/346> | α 1.27, spread 2.7 percent cold; 1.59 and 5.9 percent with the electrodes warm | Text only. Shows how much 0.1–0.2 mm of thermal movement matters |
| Varian 110 GHz, 8 A, 1979 | Trajectory plots, <https://www.osti.gov/servlets/purl/5435836> | Transverse energy and its spread | Text only, badly scanned |

Of no use here: the TE28,12 design paper gives the gun as a potential plot without dimensions, and
the 75 GHz, 10 kV gun of Electronics 9, 1587 (2020) is far from fusion tubes. Not opened: two
Strathclyde theses.
