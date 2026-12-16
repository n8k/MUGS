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
    # Maquette short-pulse record: 1.15 MW at 84 kV, 40 A, 49 % total efficiency.
    # The depression for it is 25 kV in [@w7x_longpulse_osti] but 26.3 kV in
    # [@dammertz_w7x_kit]; unresolved. 25 kV reproduces 49 % exactly
    # (1.15 / (3.36 - 1.00) MW), 26.3 kV gives 50 %.
    maquette_record_power_w=1.15e6,
    maquette_record_voltage_v=84e3,
    maquette_record_depression_v=(25e3, 26.3e3),
    maquette_record_efficiency_total=0.49,  # [@w7x_longpulse_osti; @dammertz2001frequenz]
    depression_max_no_power_loss_v=33e3,    # [@dammertz2002tps; @w7x_longpulse_osti]
    # --- collector ------------------------------------------------------------
    collector_grounded=True,             # depression voltage sits on the body [@w7x_longpulse_osti]
    collector_sweep_maquette_hz=7.0,     # axial sweep, normal-conducting coils [@w7x_longpulse_osti]
    collector_sweep_series_hz=50.0,      # transverse-field sweep [@schmid_recent_w7x]
    # --- window ---------------------------------------------------------------
    window_disk_diameter_m=106e-3,       # edge-cooled single-disk CVD diamond [@dammertz_w7x_kit; @dammertz2001frequenz]
    window_aperture_m=88e-3,
    window_thickness_m=1.80e-3,
)
