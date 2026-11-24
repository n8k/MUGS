"""Reference gyrotron parameters used as benchmarks.

W7X_140GHZ: the European 1 MW, 140 GHz CW gyrotron for the Wendelstein 7-X
stellarator (Thales TH1507), as published by KIT/EPFL/IPP. Values from:

  - G. Dammertz et al., "The 140-GHz 1-MW CW Gyrotron for the Stellarator W7-X"
    https://fzk.bibliothek.kit.edu/zb/veroeff/57492.pdf
  - G. Gantenbein et al., "Experimental Results of the 1-MW, 140-GHz, CW Gyrotron
    for W7-X", https://infoscience.epfl.ch/record/124550/files/068022501.pdf

Published design values, not measurements of every tube. Different papers quote
80 kV or 81 kV and an alpha of 1.2-1.3; the values below are one consistent set.

What is NOT here: the real magnet coil geometry. MUGS-0 uses an invented
coil set that is tuned to hit the published fields (see magnet.illustrative_w7x_magnet).
"""

W7X_140GHZ = dict(
    name="W7-X 140 GHz / 1 MW (TH1507)",
    frequency_hz=140e9,          # nominal (stabilised ~139.8 GHz)
    mode=(28, 8),                # TE_{m,p}
    voltage_v=81e3,              # accelerating voltage -> beam kinetic energy ~81 keV
    current_a=40.0,
    alpha=1.3,                   # velocity (pitch) ratio v_perp / v_par in the cavity
    b_cavity_t=5.56,
    b_gun_t=0.237,
    beam_radius_m=10.1e-3,       # guiding-centre radius in the cavity
    cavity_radius_m=20.48e-3,
    cavity_length_m=14.5e-3,
    cathode_cavity_distance_m=0.350,
    q_factor=1100,               # self-consistent diffractive Q
    efficiency=0.45,             # design value; see sources for definition
)
