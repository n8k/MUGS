"""Reference gyrotron parameters used as benchmarks.

W7X_140GHZ: the European 1 MW, 140 GHz CW gyrotron for the Wendelstein 7-X
stellarator (Thales TH1507), as published by KIT/EPFL/IPP. Sources, keyed by
the tags used in the comments below:

  [D-KIT]  G. Dammertz et al., "The 140-GHz 1-MW CW Gyrotron for the Stellarator
           W7-X", https://fzk.bibliothek.kit.edu/zb/veroeff/57492.pdf
  [D-TPS]  G. Dammertz et al., "Development of a 140-GHz 1-MW continuous wave
           gyrotron for the W7-X stellarator", IEEE Trans. Plasma Sci. 30 (2002),
           doi:10.1109/TPS.2002.801509
  [G-EPFL] G. Gantenbein et al., "Experimental Results of the 1-MW, 140-GHz, CW
           Gyrotron for W7-X",
           https://infoscience.epfl.ch/record/124550/files/068022501.pdf
  [D-PROG] G. Dammertz et al., "Progress in the development of 1 MW CW gyrotrons
           for the stellarator W7-X", https://core.ac.uk/download/210818495.pdf

Published design values, not measurements of every tube. Different papers quote
80 kV or 81 kV and an alpha of 1.2-1.3; the values below are one consistent set.

Efficiency definitions (see docs/MODEL.md section 0.7): published W7-X
efficiencies of ~45-50 % are TOTAL efficiencies with the depressed collector.
Without depression the tube efficiency is ~30 %. The cavity's electronic
efficiency (what MUGS-3 computes) is higher than the ~30 % output efficiency,
because Q.O., stray and window losses come after the cavity.

What is NOT here: the real magnet coil geometry, cavity wall profile, launcher,
beam-tunnel or collector geometry. MUGS-0 uses an invented coil set tuned to
the published fields (see magnet.illustrative_w7x_magnet).
"""

W7X_140GHZ = dict(
    name="W7-X 140 GHz / 1 MW (TH1507)",
    # --- frequency ------------------------------------------------------------
    frequency_hz=140e9,                  # nominal design frequency
    frequency_short_pulse_hz=140.3e9,    # cold cavity, short pulses [D-KIT]
    frequency_long_pulse_hz=139.8e9,     # after thermal expansion [D-KIT]
    mode=(28, 8),                        # TE_{m,p}
    # --- beam -----------------------------------------------------------------
    voltage_v=81e3,                      # accelerating voltage [D-PROG]
    current_a=40.0,                      # [D-KIT], [D-PROG]
    alpha=1.3,                           # pitch factor v_perp / v_par in the cavity
    beam_radius_m=10.1e-3,               # guiding-centre radius in the cavity
    # --- magnet ---------------------------------------------------------------
    b_cavity_t=5.56,                     # [D-KIT], [D-PROG]
    b_gun_t=0.237,
    # --- gun ------------------------------------------------------------------
    gun_type="diode",                    # diode-type MIG, no modulation anode [D-TPS]
    cathode_half_angle_deg=21.8,         # [D-KIT]
    cathode_cavity_distance_m=0.350,     # [D-KIT]
    # --- cavity ---------------------------------------------------------------
    cavity_radius_m=20.48e-3,
    cavity_length_m=14.5e-3,             # straight (uniform) section
    q_self_consistent=1100,              # with beam [D-KIT]
    q_cold=855,                          # cold-cavity calculation [D-KIT]
    # --- output and efficiency ------------------------------------------------
    output_power_w=1.0e6,                # nominal CW output
    efficiency_output_no_depression=0.30,  # "about 30 % without" [D-TPS]
    efficiency_total_with_depression=0.45,  # ~45-50 % with depression [D-TPS], [D-PROG]
    depression_voltage_v=(26.3e3, 33e3),  # 26.3 kV at 1.15 MW [D-KIT]; up to 33 kV
                                          # without output loss [D-TPS]
    # --- window ---------------------------------------------------------------
    window_disk_diameter_m=106e-3,       # edge-cooled single-disk CVD diamond [D-KIT]
    window_aperture_m=88e-3,
    window_thickness_m=1.80e-3,
)
