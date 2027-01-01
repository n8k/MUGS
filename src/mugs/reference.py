"""Reference gyrotron parameters used as benchmarks.

W7X_140GHZ: the European 1 MW, 140 GHz CW gyrotron for the Wendelstein 7-X
stellarator (Thales TH1507), as published by KIT/EPFL/IPP. Sources are cited
by their keys in docs/references.bib (full entries and check status there):

  [@dammertz_w7x_kit]
           G. Dammertz et al., "The 140-GHz 1-MW CW Gyrotron for the Stellarator
           W7-X", https://fzk.bibliothek.kit.edu/zb/veroeff/57492.pdf
  [@dammertz2002tps]
           G. Dammertz et al., "Development of a 140-GHz 1-MW continuous wave
           gyrotron for the W7-X stellarator", IEEE Trans. Plasma Sci. 30 (2002),
           doi:10.1109/TPS.2002.801509
  [@gantenbein_w7x_iaea]
           G. Gantenbein et al., "Experimental Results of the 1-MW, 140-GHz, CW
           Gyrotron for W7-X",
           https://infoscience.epfl.ch/record/124550/files/068022501.pdf
  [@dammertz_progress]
           G. Dammertz et al., "Progress in the development of 1 MW CW gyrotrons
           for the stellarator W7-X", https://core.ac.uk/download/210818495.pdf
  [@w7x_longpulse_osti]
           K. Koppenburg, A. Arnold, E. Borie, "Experimental results of the
           140 GHz, 1 MW long-pulse gyrotron for W7-X", EC-12 (2003) 433-442
  [@schmid_recent_w7x]
           M. Schmid et al., series-tube tests at KIT (beam tunnel, sweeping)

Tube stages. The published values come from different stages of the same
design: the pre-prototype "Maquette" (tested 2001-2002), the improved
prototype (delivered April 2002) and the series tubes (from about 2005).
Values that differ between stages are labelled with the stage.

Published design values, not measurements of every tube. Different papers quote
80 kV or 81 kV and an alpha of 1.2-1.3; the values below are one consistent set.

Efficiency definitions (see docs/MODEL.md section 0.7): published W7-X
efficiencies of ~45-50 % are TOTAL efficiencies with the depressed collector.
Without depression the tube efficiency is ~30 %. The cavity's electronic
efficiency (what MUGS-3 computes) is higher than the ~30 % output efficiency,
because Q.O., stray and window losses come after the cavity.

W7X_TH1507U (end of file): the 1.5 MW upgrade, a second benchmark tube with a
full published scientific design [@avramidis_towards15mw].

What is NOT here: the real magnet coil geometry, the exact shape of the
non-linear cavity uptaper (only its initial angle and length), launcher,
beam-tunnel or collector geometry. MUGS-0 uses an invented coil set tuned to
the published fields (see magnet.illustrative_w7x_magnet).
"""

W7X_140GHZ = dict(
    name="W7-X 140 GHz / 1 MW (TH1507)",
    # --- frequency ------------------------------------------------------------
    frequency_hz=140e9,                  # nominal design frequency
    frequency_short_pulse_hz=140.3e9,    # cold cavity, short pulses [@dammertz_w7x_kit]
    frequency_long_pulse_hz=139.8e9,     # after thermal expansion [@dammertz_w7x_kit]
    mode=(28, 8),                        # TE_{m,p}
    # --- beam -----------------------------------------------------------------
    voltage_v=81e3,                      # accelerating voltage [@dammertz_progress]
    current_a=40.0,                      # [@dammertz_w7x_kit], [@dammertz_progress]
    alpha=1.3,                           # pitch factor v_perp / v_par in the cavity
    beam_radius_m=10.1e-3,               # guiding-centre radius in the cavity
    # --- magnet ---------------------------------------------------------------
    b_cavity_t=5.56,                     # [@dammertz_w7x_kit], [@dammertz_progress]
    b_gun_t=0.237,
    # --- gun ------------------------------------------------------------------
    gun_type="diode",                    # diode-type MIG, no modulation anode [@dammertz2002tps]
    cathode_half_angle_deg=21.8,         # [@dammertz_w7x_kit]
    cathode_cavity_distance_m=0.350,     # [@dammertz_w7x_kit]
    # --- cavity ---------------------------------------------------------------
    cavity_radius_m=20.48e-3,
    cavity_length_m=14.5e-3,             # straight (cylindrical) section [@dammertz_w7x_kit]
    cavity_downtaper_deg=2.5,            # linear input downtaper [@dammertz_w7x_kit; @gantenbein_w7x_iaea]
    cavity_downtaper_length_m=16.5e-3,   # [@gantenbein_w7x_iaea]
    cavity_uptaper_deg=3.0,              # INITIAL angle of the non-linear uptaper [@dammertz_w7x_kit]
    cavity_uptaper_length_m=15.0e-3,     # [@gantenbein_w7x_iaea]
    cavity_rounding_in_m=4e-3,           # transition rounding, input side [@dammertz_w7x_kit]
    cavity_rounding_out_m=6e-3,          # transition rounding, output side [@dammertz_w7x_kit]
    q_self_consistent=1100,              # with beam [@dammertz_w7x_kit]
    q_cold=855,                          # cold-cavity calculation [@dammertz_w7x_kit]
    # --- output and efficiency ------------------------------------------------
    output_power_w=1.0e6,                # nominal CW output
    efficiency_output_no_depression=0.30,  # "about 30 % without" [@dammertz2002tps]
    efficiency_total_with_depression=0.45,  # ~45-50 % with depression [@dammertz2002tps], [@dammertz_progress]
    efficiency_electronic_design=0.35,   # cavity electronic efficiency, series design table
                                         # [@gantenbein_w7x_iaea] (full text)
    space_charge_depression_v=5.7e3,     # in the cavity, series design table [@gantenbein_w7x_iaea]
    # Maquette short-pulse record: 1.15 MW at 84 kV, 40 A, 49 % total efficiency,
    # 25 kV depression [@w7x_longpulse_osti] (1.15 / (3.36 - 1.00) MW = 0.487).
    # The 26.3 kV in [@dammertz_w7x_kit] belongs to the prototype's 970 kW point
    # (W7X_MEASURED below), not to this record: read in full 2026-12-22.
    maquette_record_power_w=1.15e6,
    maquette_record_voltage_v=84e3,
    maquette_record_depression_v=25e3,
    maquette_record_efficiency_total=0.49,  # [@w7x_longpulse_osti; @dammertz2001frequenz]
    prototype_depression_v=26.3e3,          # 970 kW, 41 A, 44 %, 11.7 s [@dammertz_w7x_kit]
    depression_max_no_power_loss_v=33e3,    # [@dammertz2002tps; @w7x_longpulse_osti]
    # --- collector ------------------------------------------------------------
    collector_grounded=True,             # depression voltage sits on the body [@w7x_longpulse_osti]
    collector_sweep_maquette_hz=7.0,     # axial sweep, normal-conducting coils [@w7x_longpulse_osti]
    collector_sweep_series_hz=50.0,      # transverse-field sweep [@schmid_recent_w7x]
    # --- window ---------------------------------------------------------------
    window_disk_diameter_m=106e-3,       # edge-cooled single-disk CVD diamond [@dammertz_w7x_kit; @dammertz2001frequenz]
    window_aperture_m=88e-3,
    window_thickness_m=1.80e-3,
    window_loss_tangent_design=4e-5,     # thermal design; "potential option" 2e-5 [@dammertz_w7x_kit]
)


# --------------------------------------------------------------------------- #
# W7-X measured operating points: what MUGS is validated against (TODO M6).
# Each point gives what the source states; "inferred" values are derived from
# the stated ones and marked. Power is calorimetric; the source quotes electric
# and calorimetric values within ±5 % [@dammertz_w7x_kit]. Not stated in any
# source read so far: the cavity field, alpha and the gun-coil setting of each
# point. MUGS compares at its branch maximum over B (the field an operator would
# tune to), with V_sc from beam.space_charge_depression.
# --------------------------------------------------------------------------- #
W7X_MEASURED = (
    dict(id="maquette-record", tube="Maquette (pre-prototype)", pulse_s=3e-3,
         voltage_v=84e3, current_a=40.0, collector_depression_v=25e3,
         output_power_w=1.15e6, efficiency_total=0.49,
         uncertainty=0.05,
         note="short pulse (few ms): cold cavity. Depression from [@w7x_longpulse_osti].",
         cite=("dammertz_w7x_kit", "w7x_longpulse_osti")),
    dict(id="prototype-970kw", tube="prototype", pulse_s=11.7,
         voltage_v=80.1e3, voltage_inferred=True, current_a=41.0, collector_depression_v=26.3e3,
         output_power_w=0.97e6, efficiency_total=0.44,
         uncertainty=0.05,
         note="voltage inferred: P / (eta I) + V_dep = 80.1 kV (design 80 kV). The prototype's "
              "power saturated with current (azimuthally inhomogeneous emission, Fig. 4): "
              "below the calculation above about 35 A.",
         cite=("dammertz_w7x_kit",)),
)

# Power budget of two prototype pulses, calorimetric, in kW (Table 3 of
# [@dammertz_w7x_kit]). "Generated" is the sum of everything measured, i.e. the
# power the cavity gives the wave. Stray radiation: internal (inside the tube)
# and external (outside the window, part of the output power).
W7X_PROTOTYPE_BUDGET = {
    "922kw-55s": dict(generated=(972, 48), ohmic=(37, 5), stray_internal=(13, 4), window=(0.4, None),
                      output=(922, 46), stray_external=(16, 4), directed=(907, 45),
                      efficiency_total=0.422),
    "892kw-180s": dict(generated=(941, 47), ohmic=(37, 5), stray_internal=(12, 4), window=(0.4, None),
                       output=(892, 45), stray_external=(16, 4), directed=(876, 44),
                       efficiency_total=0.409),
}

# KIT's calculated output power against beam current for the prototype (Fig. 4
# of [@dammertz_w7x_kit]). The squares are the calculated points; the dashed
# "straight line" of the text is a line drawn through them. Digitised
# 2026-12-23 from a 300 dpi render, square centres against the axis frame
# (1 px = 0.004 MW; ±0.01 MW allows for the marker size). Voltage, field and
# depression are not stated. The measured points agree with it up to about
# 35 A. MUGS runs it with 80 keV in the cavity and no depression, as KIT's
# own W7-X code case does (W7X_CODE_CASE; NOTES_VALIDATION.md).
W7X_CALCULATED_POWER_VS_CURRENT = dict(current_a=(30.0, 35.0, 45.0, 49.0),
                                       output_power_w=(0.620e6, 0.824e6, 1.224e6, 1.443e6),
                                       read_error_w=0.01e6,
                                       energy_ev=80e3)


# --------------------------------------------------------------------------- #
# W7-X 1.5 MW upgrade (TH1507U): second benchmark tube, same magnet and beam
# radius as the TH1507. Scientific design values from [@avramidis_towards15mw]
# (read in full; Table 1, Table 2 and text). Design calculations (EURIDICE,
# Ariadne, TWLDO/SURF3D), not measurements, unless stated.
# --------------------------------------------------------------------------- #
W7X_TH1507U = dict(
    name="W7-X 140 GHz / 1.5 MW upgrade (TH1507U), design",
    mode=(28, 10),                        # TE_{m,p}; m kept at 28 so the beam radius is unchanged
    frequency_cold_hz=140.35e9,           # cold cavity; 300-500 MHz thermal down-shift expected
    frequency_hz=140.36e9,                # Table 1, nominal long-pulse performance
    cavity_radius_m=22.83e-3,             # TH1507: 20.48 mm
    # --- operating point (Table 1) -----------------------------------------
    kinetic_energy_ev=80e3,               # in the cavity
    accelerating_voltage_v=82e3,          # assumes about 70 percent space-charge neutralisation
    space_charge_neutralisation=0.70,     # long-pulse, calculated
    current_a=55.0,
    b_cavity_t=5.56,
    alpha=1.2,
    beam_radius_m=10.1e-3,
    # gun-exit spreads (Ariadne); emitter ring identical to the TH1507's
    spread_beta_perp_rms=0.02,
    spread_energy_rms=0.0003,
    spread_guiding_centre_uniform=0.036,  # uniform distribution, not rms
    # --- cavity performance (EURIDICE) -------------------------------------
    power_extracted_ideal_beam_w=1.9e6,   # ideal beam (no spreads)
    efficiency_interaction_ideal=0.432,   # = 1.9 MW / (80 kV * 55 A)
    efficiency_transverse_ideal=0.732,    # eta_el / eta_perp = alpha^2/(1+alpha^2); see MODEL.md 3.2b
    power_end_of_uptaper_w=1.83e6,        # with spreads, Table 1
    ohmic_losses_w=61e3,                  # copper correction factor 1.8 vs ideal at room temperature
    ohmic_wall_loading_max_w_per_cm2=2.2e3,
    efficiency_no_depression=0.385,       # assumes about 5 percent losses uptaper -> window
    losses_uptaper_to_window=0.05,
    # --- quasi-optical system (Table 2) -------------------------------------
    gaussian_content=0.99,                # design; above 0.97 measured at low power
    stray_radiation=0.0165,
    beam_radius_at_window_m=(22.48e-3, 22.59e-3),  # (x, y)
    beam_waist_m=(21.67e-3, 21.69e-3),             # (x, y)
    # --- window: same disc as the TH1507 ------------------------------------
    window_loss_tangent_worst_case=5.68e-5,        # 1.5 kW absorbed at 1.5 MW
    window_max_temperature_c=215.0,                # worst case, oil cooled; limit 250 C
    # --- W7-X power-supply limits ---------------------------------------------
    supply_cathode_voltage_max_v=65e3,
    supply_current_max_a=60.0,
    supply_body_voltage_max_v=35e3,
    supply_dc_power_max_w=3.3e6,
    efficiency_total_required=0.46,       # to reach 1.5 MW within the supply limits
)


# --------------------------------------------------------------------------- #
# Code benchmark: KIT's 236 GHz DEMO hollow-cavity design, every input stated
# [@kalaria2017phd] (read in full 2026-12-22; CC BY-SA text). Results of KIT's
# self-consistent codes (EURIDICE), ideal beam (no spreads), constant field
# along the cavity. TE-43,15 is co-rotating in the thesis's sign convention.
# "Beam energy" is the electrons' energy in the cavity. The smoothing D1 / D2 is
# 4 / 5 mm centred on each corner (Table 2.4; Table 5.7 gives the half-widths).
# Results are rounded as published: power to 1 kW (960) or so, efficiency to
# a percent point (38) or a tenth (38.0); B to 1 mT.
# --------------------------------------------------------------------------- #
KALARIA_236GHZ = dict(
    mode=(43, 15), rotation="co",
    cavity_radius_m=20.88e-3, cavity_length_m=12e-3,
    downtaper_deg=2.5, downtaper_length_m=16e-3,
    uptaper_deg=2.0, uptaper_length_m=16e-3,
    rounding_in_m=4e-3, rounding_out_m=5e-3,
    q_diffractive=1443,                    # cold, Table 2.4 text (MUGS-1: 1428)
    alpha=1.25, beam_radius_m=9.06e-3,
    points=(
        dict(id="table-2.8", conductivity_s_per_m=1.9e7, b_cavity_t=9.165, energy_ev=61e3,
             current_a=43.0, output_power_w=960e3, efficiency_interaction=0.38,
             source="Table 2.8: single-mode steady state, effective Glidcop conductivity"),
        dict(id="fig-2.6", conductivity_s_per_m=1.4e7, b_cavity_t=9.130, energy_ev=58e3,
             current_a=39.0, output_power_w=828e3, efficiency_interaction=0.380,
             source="Fig. 2.6 / Table 2.6 (no spread): steady state at the end of a "
                    "99-mode time-dependent start-up"),
    ),
)


# W7-X test case run with four codes (KIT's EURIDICE and Cavity, SPC's TWANG
# and TWANG-PIC) for the velocity-spread comparison [@kalaria2017phd]
# App. A.5, Table A.4 and Fig. A.10(a). KIT's real TH1507 cavity (profile not
# given); constant field; "beam voltage 80 keV" read as the electron energy in
# the cavity (no depression stated; with 5.7 kV less MUGS gives 0.66 MW, far
# from every code). Power at zero spread read from the figure, ±5 kW.
W7X_CODE_CASE = dict(
    mode=(28, 8), rotation="co", b_cavity_t=5.59, cavity_radius_m=20.48e-3,
    beam_radius_m=10.1e-3, energy_ev=80e3, current_a=40.0, alpha=1.3,
    conductivity_s_per_m=1.4e7, read_error_w=5e3,
    output_power_w={"EURIDICE": 1020e3, "EURIDICE q-PIC": 1020e3,
                    "TWANG-PIC": 1012e3, "TWANG": 1005e3},
)


# Anderson et al. 2004 (PSFC/JA-04-8), Fig. 2: MIT 1.5 MW 110 GHz cavity,
# digitised by Claude (z, R in cm, every 1 mm, lightly smoothed). Read-off
# radius 19.806 mm; the frequencies suggest 19.80 mm, so MUGS sits 0.03 percent
# low. Q depends on digitisation detail (880–970 for 2.5 mm to pixel sampling).
ANDERSON_2004_FIG2 = (
    (0.0, 1.9387), (0.1, 1.9387), (0.2, 1.9387), (0.3, 1.9387), (0.4, 1.9387), (0.5, 1.9387),
    (0.6, 1.9387), (0.7, 1.9387), (0.8, 1.9387), (0.9, 1.9387), (1.0, 1.9389), (1.1, 1.9404),
    (1.2, 1.9436), (1.3, 1.9478), (1.4, 1.9523), (1.5, 1.9566), (1.6, 1.9611), (1.7, 1.9656),
    (1.8, 1.9701), (1.9, 1.9744), (2.0, 1.9778), (2.1, 1.9800), (2.2, 1.9806), (2.3, 1.9806),
    (2.4, 1.9806), (2.5, 1.9806), (2.6, 1.9806), (2.7, 1.9806), (2.8, 1.9806), (2.9, 1.9806),
    (3.0, 1.9806), (3.1, 1.9806), (3.2, 1.9806), (3.3, 1.9806), (3.4, 1.9806), (3.5, 1.9806),
    (3.6, 1.9806), (3.7, 1.9806), (3.8, 1.9807), (3.9, 1.9817), (4.0, 1.9833), (4.1, 1.9855),
    (4.2, 1.9880), (4.3, 1.9902), (4.4, 1.9920), (4.5, 1.9938), (4.6, 1.9960), (4.7, 1.9981),
    (4.8, 2.0002), (4.9, 2.0023), (5.0, 2.0044), (5.1, 2.0068), (5.2, 2.0090), (5.3, 2.0108),
    (5.4, 2.0129), (5.5, 2.0155), (5.6, 2.0182), (5.7, 2.0213), (5.8, 2.0254), (5.9, 2.0298),
    (6.0, 2.0344), (6.1, 2.0395), (6.2, 2.0443), (6.3, 2.0489), (6.4, 2.0539), (6.5, 2.0592),
    (6.6, 2.0648), (6.7, 2.0702), (6.8, 2.0750), (6.9, 2.0795), (7.0, 2.0836), (7.1, 2.0873),
    (7.2, 2.0908), (7.3, 2.0938), (7.4, 2.0960), (7.5, 2.0976), (7.6, 2.0985), (7.7, 2.0990),
    (7.8, 2.0997), (7.9, 2.1001), (8.0, 2.1001), (8.1, 2.1001), (8.2, 2.1001),
)

# Choi et al. 2006 (Phys. Plasmas 13, 023103), Fig. 2: MIT 110 GHz V-2005
# cavity (2.5 deg, 18 mm, 0.7 deg, then a non-linear uptaper to 2.1 cm),
# digitised by Claude from the figure's pixels (z, R in cm, every 1 mm; median
# over plus or minus 0.35 mm, the straight section set to its median, radius
# made non-decreasing). Read-off radius 19.794 mm; scaled to 19.80 mm (as
# ANDERSON_2004_FIG2) MUGS-1 gives Choi's Table III cold frequencies of five
# modes within 0.01 percent and Q 839 against 837.
CHOI_2006_FIG2 = (
    (0.0, 1.9393), (0.1, 1.9419), (0.2, 1.9464), (0.3, 1.9506), (0.4, 1.9553), (0.5, 1.9593),
    (0.6, 1.9637), (0.7, 1.9682), (0.8, 1.9724), (0.9, 1.9764), (1.0, 1.9794), (1.1, 1.9794),
    (1.2, 1.9794), (1.3, 1.9794), (1.4, 1.9794), (1.5, 1.9794), (1.6, 1.9794), (1.7, 1.9794),
    (1.8, 1.9794), (1.9, 1.9794), (2.0, 1.9794), (2.1, 1.9794), (2.2, 1.9794), (2.3, 1.9794),
    (2.4, 1.9794), (2.5, 1.9794), (2.6, 1.9794), (2.7, 1.9794), (2.8, 1.9797), (2.9, 1.9814),
    (3.0, 1.9827), (3.1, 1.9838), (3.2, 1.9851), (3.3, 1.9861), (3.4, 1.9874), (3.5, 1.9888),
    (3.6, 1.9898), (3.7, 1.9911), (3.8, 1.9921), (3.9, 1.9938), (4.0, 1.9955), (4.1, 1.9982),
    (4.2, 2.0007), (4.3, 2.0035), (4.4, 2.0072), (4.5, 2.0106), (4.6, 2.0146), (4.7, 2.0190),
    (4.8, 2.0240), (4.9, 2.0290), (5.0, 2.0343), (5.1, 2.0406), (5.2, 2.0464), (5.3, 2.0531),
    (5.4, 2.0588), (5.5, 2.0628), (5.6, 2.0662), (5.7, 2.0695), (5.8, 2.0724), (5.9, 2.0752),
    (6.0, 2.0779), (6.1, 2.0806), (6.2, 2.0829), (6.3, 2.0849), (6.4, 2.0873), (6.5, 2.0886),
    (6.6, 2.0903), (6.7, 2.0913), (6.8, 2.0926), (6.9, 2.0934), (7.0, 2.0950), (7.1, 2.0950),
    (7.2, 2.0950), (7.3, 2.0950),
)

# Kimura 1997 (MIT PhD thesis), Fig. 3.3: MIT 170 GHz TE28,8 cavity (z, R in cm).
# Computed from the drawing's dimensions, not digitised: 3.2 deg input taper to
# 1.200 cm, 1.689 cm straight to 2.000 cm, iris at 2.8 deg to 2.076 cm, then arcs of
# R 5.01 and 12.9 cm to 4.176 cm. The iris is 0.037 mm deep by the drawing; the text
# says 0.05 mm, which gives Q 1738 instead of the thesis's 1383. The input corner is
# rounded over 1 mm (the thesis says rounded, not how much; sharp gives Q 1392).
# Checks: research/NOTES_KIMURA_1997.md.
KIMURA_1997_FIG3_3 = (
    (0.000, 1.62191), (1.150, 1.68620), (1.160, 1.68674), (1.170, 1.68721),
    (1.180, 1.68763), (1.190, 1.68799), (1.200, 1.68830), (1.210, 1.68855),
    (1.220, 1.68875), (1.230, 1.68889), (1.240, 1.68897), (1.250, 1.68900),
    (1.400, 1.68900), (1.600, 1.68900), (1.800, 1.68900), (2.000, 1.68900),
    (2.076, 1.68528), (2.100, 1.68535), (2.120, 1.68548), (2.140, 1.68570),
    (2.160, 1.68599), (2.180, 1.68636), (2.200, 1.68682), (2.220, 1.68736),
    (2.240, 1.68798), (2.260, 1.68867), (2.280, 1.68944), (2.300, 1.69030),
    (2.320, 1.69123), (2.340, 1.69225), (2.360, 1.69334), (2.380, 1.69452),
    (2.400, 1.69578), (2.420, 1.69711), (2.440, 1.69853), (2.460, 1.70002),
    (2.480, 1.70160), (2.500, 1.70326), (2.520, 1.70500), (2.540, 1.70682),
    (2.560, 1.70872), (2.580, 1.71070), (2.600, 1.71276), (2.650, 1.71828),
    (2.700, 1.72410), (2.750, 1.72976), (2.800, 1.73523), (2.850, 1.74049),
    (2.900, 1.74556), (2.950, 1.75043), (3.000, 1.75511), (3.050, 1.75959),
    (3.100, 1.76387), (3.150, 1.76796), (3.200, 1.77185), (3.250, 1.77555),
    (3.300, 1.77905), (3.350, 1.78235), (3.400, 1.78546), (3.450, 1.78838),
    (3.500, 1.79110), (3.550, 1.79362), (3.600, 1.79596), (3.650, 1.79810),
    (3.700, 1.80004), (3.750, 1.80179), (3.800, 1.80334), (3.850, 1.80470),
    (3.900, 1.80587), (3.950, 1.80684), (4.000, 1.80762), (4.050, 1.80821),
    (4.100, 1.80860), (4.150, 1.80880), (4.176, 1.80882),
)


# CAEP 140 GHz tube, TE7,3 [@ma2021caep140] Fig. 1: wall (z, R) in cm, drawn there as r/rmax with
# rmax = 0.96 cm. Digitised 2026-12-29 (about 0.002 cm; data/reference/ma2021_cavity.csv); the
# straight part is the stated 0.564 cm, 1.5 cm long.
MA_2021_FIG1 = (
    (0.0, 0.4712), (0.1, 0.4712), (0.4, 0.5640), (0.5, 0.5640), (0.6, 0.5640), (0.7, 0.5640),
    (0.8, 0.5640), (0.9, 0.5640), (1.0, 0.5640), (1.1, 0.5640), (1.2, 0.5640), (1.3, 0.5640),
    (1.4, 0.5640), (1.5, 0.5640), (1.6, 0.5640), (1.7, 0.5640), (1.8, 0.5640), (1.9, 0.5640),
    (2.0, 0.5668), (2.1, 0.5735), (2.2, 0.5831), (2.3, 0.5975), (2.4, 0.6160), (2.5, 0.6382),
    (2.6, 0.6636), (2.7, 0.6881), (2.8, 0.7141), (2.9, 0.7427), (3.0, 0.7665), (3.1, 0.7898),
    (3.2, 0.8114), (3.3, 0.8324), (3.4, 0.8510), (3.5, 0.8670), (3.6, 0.8826), (3.7, 0.8958),
    (3.8, 0.9082), (3.9, 0.9174), (4.0, 0.9272), (4.1, 0.9342), (4.2, 0.9405), (4.3, 0.9448),
    (4.4, 0.9494), (4.5, 0.9522), (4.6, 0.9578), (4.7, 0.9578), (4.8, 0.9600), (4.9, 0.9600),
    (5.5, 0.9600),
)
# The same tube, Figs. 18a and 19: measured frequency at one point, and output power against field
# (T, W) at 48.2 kV, 3.4 A: the second, sixth, eleventh and last points of the curve.
MA_2021_MEASURED = dict(frequency_hz=139.763e9, frequency_b_t=5.34, frequency_current_a=1.9,
                        power=((5.298, 54.0e3), (5.322, 45.5e3), (5.352, 33.8e3), (5.382, 18.0e3)))

# Coaxial tubes (M7 R19) and the other chain presets: read from
# data/gyrotrons.toml by catalogue.preset (R20). The digitised cavity tables
# above (ANDERSON_2004_FIG2, CHOI_2006_FIG2, KIMURA_1997_FIG3_3, MA_2021_FIG1) are named there by
# cavity_profile_table.

# Kreischer et al. 1984 [@kreischer1984efficiency], Fig. 1a: measured TE2,3 output (A, kW) at 64 kV, each
# at its own best field. Three of the points in data/reference/kreischer1984_fig1_power.csv.
KREISCHER_1984_TE23_KW = ((2.98, 62.7), (4.08, 97.4), (7.64, 151.5))

# Dammertz et al. 2002 [@dammertz2002tps], Fig. 12: the W7-X prototype (Maquette) at 40 A and 5.56 T,
# short pulses, output power (kV, MW) without collector depression, read from the page image (about
# +-0.02 MW; error bars 0.05-0.2 MW). Points of data/reference/dammertz2002_fig12.csv. The mode is lost
# at 83 kV (0.365 MW); with 25 kV depression the tube reached 1.175 MW at 84 kV.
DAMMERTZ_2002_FIG12_MW = ((74, 0.48), (76, 0.625), (78, 0.715), (80, 0.865), (82, 1.005))
DAMMERTZ_2002_FIG12_LOST = (83, 0.365)          # kV, MW: another mode at low power
DAMMERTZ_2002_FIG12_DEPRESSED = (84, 25, 1.175)  # kV, collector depression kV, MW

# Measured cavity field of best power or efficiency [T], where the source varied the field to find it.
# V-2003: [@anderson2004psfc] Fig. 3 (the text: 4.36 T); V-2005: [@choi2006v2005], "about"; CAEP:
# [@ma2021caep140] Fig. 19, 3.4 A; MIT 140 GHz: [@kreischer1984efficiency] Fig. 1a-b, (A, T), points of
# data/reference/kreischer1984_fig1_best_field.csv.
BEST_FIELD_T = {
    "mit-110-te22-6": 4.3638, "mit-110-te22-6-v2005": 4.37, "caep-140-te7-3": 5.2917,
    "mit-140-te2-3": ((1.2, 5.3308), (3.07, 5.2703), (5.14, 5.2512), (7.66, 5.2544)),
    "mit-140-te2-3/te4-2": ((1.05, 4.9127), (2.68, 4.8749), (5.24, 4.8378), (7.98, 4.8397)),
}
# MIT 170 GHz tube [@kimura1997phd] Table 4.2, points tuned for efficiency in TE27,8 and TE29,8:
# m, kV, A, alpha, beam radius [mm], cavity field [T]
KIMURA_1997_BEST = ((27, 83.0, 36.5, 1.41, 8.37, 6.580), (27, 84.1, 54.7, 1.43, 8.35, 6.532),
                    (29, 86.9, 35.2, 1.41, 8.42, 6.850))
