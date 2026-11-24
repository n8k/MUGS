"""MUGS-0 chain: magnet -> beam compression -> orbit check -> cavity mode.

Run from the repo root:   python examples/mugs0_chain.py
Writes: mugs0_chain.png and prints a benchmark report against W7-X.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import argrelmax

from mugs import beam, magnet, modes, orbit
from mugs.reference import W7X_140GHZ as W

Z_GUN = -W["cathode_cavity_distance_m"]

# 1. Magnet ---------------------------------------------------------------------
mag = magnet.illustrative_w7x_magnet(W["b_cavity_t"], W["b_gun_t"], Z_GUN)
z = np.linspace(Z_GUN - 0.05, 0.25, 600)
b_axis = mag.on_axis(z)

# 2. Beam compression (theory): follow the field line back from the cavity
z_line = np.linspace(Z_GUN, 0.0, 120)
r_line = mag.field_line_radius(W["beam_radius_m"], 0.0, z_line)
b_line = np.linalg.norm(mag.field_xyz(np.c_[r_line, 0 * r_line, z_line]), axis=1)
alpha_line = beam.adiabatic_alpha(W["alpha"], b_line[-1], b_line)

# 3. Orbit (brute force) from the gun-end of the same field line
x0, u0 = orbit.electron_on_field_line(mag, r_line[0], Z_GUN, W["voltage_v"], alpha_line[0])
res = orbit.track(mag, x0, u0, z_stop=0.0)

# 4. Cavity mode
m, p = W["mode"]
R = W["cavity_radius_m"]
rb = np.linspace(0.3 * R, 0.9 * R, 3000)
coupling = modes.coupling_factor(m, p, R, rb, rotation="co")
rb_best = rb[argrelmax(coupling)[0][0]]
res_chk = modes.resonance_check(m, p, R, W["cavity_length_m"], W["voltage_v"],
                                W["alpha"], W["b_cavity_t"])

# ---- Report -------------------------------------------------------------------
print(f"MUGS-0 benchmark vs {W['name']}")
print("Magnet (invented geometry, tuned):")
for c in mag.coils:
    print(f"  {c.name:5s} coil  {c.ampere_turns/1e3:9.1f} kA-turns")
print(f"Gun-end beam radius (field line)   {r_line[0]*1e3:6.2f} mm")
print(f"Gun-end pitch factor (adiabatic)   {alpha_line[0]:6.3f}")
print(f"Mirror field for alpha={W['alpha']}        {beam.mirror_field(W['alpha'], b_line[-1]):6.2f} T")
print("Orbit tracking at cavity centre:      tracked   target")
print(f"  pitch factor alpha                 {res['alpha'][-1]:7.3f}  {W['alpha']:7.3f}")
print(f"  guiding-centre radius [mm]         {res['gc_r'][-1]*1e3:7.3f}  {W['beam_radius_m']*1e3:7.3f}")
print(f"  relative energy drift              {np.ptp(res['gamma'])/res['gamma'][0]:.1e}")
print(f"TE{m},{p} cutoff                       {res_chk['f_cutoff']/1e9:7.2f} GHz (design {W['frequency_hz']/1e9:.0f})")
print(f"Caustic radius                       {modes.caustic_radius(m, p, R)*1e3:7.2f} mm")
print(f"First coupling maximum (co-rot.)     {rb_best*1e3:7.2f} mm (design beam {W['beam_radius_m']*1e3:.1f})")
print(f"Cyclotron frequency in cavity        {res_chk['f_cyclotron']/1e9:7.2f} GHz")
print(f"omega / Omega_c                      {res_chk['omega_over_s_omega_c']:7.3f}  (positive detuning: next module)")

# ---- Figure -------------------------------------------------------------------
fig, ax = plt.subplots(2, 2, figsize=(11, 7.5))
ax[0, 0].plot(z * 1e3, b_axis)
ax[0, 0].axhline(W["b_cavity_t"], ls=":", c="grey")
ax[0, 0].set(xlabel="z [mm] (cavity centre at 0)", ylabel="B_z on axis [T]",
             title="1. Magnet: illustrative coils tuned to W7-X fields")

ax[0, 1].plot(z_line * 1e3, r_line * 1e3, label="field line (theory)")
ax[0, 1].plot(res["gc"][:, 2] * 1e3, res["gc_r"] * 1e3, "--", label="tracked guiding centre")
ax[0, 1].set(xlabel="z [mm]", ylabel="beam radius [mm]", title="2. Beam compression")
ax[0, 1].legend()

ax[1, 0].plot(z_line * 1e3, alpha_line, label="adiabatic theory")
ax[1, 0].plot(res["x"][:, 2] * 1e3, res["alpha"], "--", label="Boris orbit")
ax[1, 0].set(xlabel="z [mm]", ylabel="pitch factor alpha", title="3. Pitch factor: theory vs orbit")
ax[1, 0].legend()

ax[1, 1].plot(rb * 1e3, coupling / coupling.max())
ax[1, 1].axvline(W["beam_radius_m"] * 1e3, c="C3", ls="--", label="W7-X beam radius")
ax[1, 1].axvline(modes.caustic_radius(m, p, R) * 1e3, c="grey", ls=":", label="caustic")
ax[1, 1].set(xlabel="beam radius [mm]", ylabel="coupling (normalised)",
             title=f"4. TE{m},{p} beam-wave coupling")
ax[1, 1].legend()
fig.suptitle("MUGS-0: magnet -> beam -> cavity mode (W7-X 140 GHz benchmark)")
fig.tight_layout()
fig.savefig("mugs0_chain.png", dpi=130)
print("Saved mugs0_chain.png")
