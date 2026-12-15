"""MUGS-1 cold cavity: W7-X TH1507 TE28,8 cavity -> frequency, diffractive Q, f(z).

Run from the repo root:   python examples/mugs1_cavity.py
Writes: mugs1_cavity.png and prints a report against the published cold-cavity values.

Geometry from the papers (reference.W7X_140GHZ): 2.5 deg / 16.5 mm downtaper,
14.5 mm cylindrical part at R = 20.48 mm, 15 mm uptaper starting at 3 deg,
roundings over 4 mm / 6 mm. Modelled (not published): the uptaper's shape
after its initial angle, and how "rounded over a length of" is drawn; the
sensitivity tables below show how much each matters.
"""

import matplotlib.pyplot as plt
import numpy as np

from mugs import cavity as cv
from mugs.constants import C
from mugs.modes import chi_prime
from mugs.reference import W7X_140GHZ as W

M, P = W["mode"]
prof = cv.w7x_cavity()
mode = cv.solve_mode(prof, M, P)

print(f"MUGS-1 cold cavity: {prof.name}, TE{M},{P}")
print("                                   MUGS-1   published (cold cavity)")
print(
    f"Frequency [GHz]                   {mode.frequency / 1e9:8.3f}"
    f"   {W['frequency_short_pulse_hz'] / 1e9:8.1f}  (short pulse)"
)
print(f"Diffractive Q                     {mode.q_diffractive:8.0f}   {W['q_cold']:8.0f}")
print(f"Q from energy balance (check)     {mode.q_energy():8.0f}")
print(f"  (Q with the beam, for MUGS-3: {W['q_self_consistent']})")

lo = 0.998 * cv.estimate_frequency(prof, M, P, q=0)
spectrum = cv.find_modes(prof, M, P, lo, 142e9)
print("\nAll eigenmodes found near cutoff (operating mode = highest Q):")
for md in spectrum:
    tag = "  <- operating" if abs(md.omega - mode.omega) < 1e-9 * abs(mode.omega) else ""
    print(f"  {md.frequency / 1e9:8.3f} GHz   Q = {md.q_diffractive:6.0f}{tag}")

print("\nSensitivity to what is NOT published:")
print("  uptaper shape                  f [GHz]       Q")
shapes = [(None, "linear 3 deg"), (2.0, "3 -> 2 deg"), (5.0, "3 -> 5 deg")]
shape_modes = []
for end, label in shapes:
    md = cv.solve_mode(cv.w7x_cavity(uptaper_end_deg=end), M, P)
    shape_modes.append(md)
    print(f"  {label:28s} {md.frequency / 1e9:9.3f}  {md.q_diffractive:6.0f}")
print("  rounding in/out [mm]")
round_modes = []
for r_in, r_out in [(0, 0), (3e-3, 5e-3), (4e-3, 6e-3), (5e-3, 7e-3)]:
    md = cv.solve_mode(cv.w7x_cavity(rounding_in=r_in, rounding_out=r_out), M, P)
    round_modes.append(md)
    label = f"{r_in * 1e3:.0f} / {r_out * 1e3:.0f}" + ("  (published)" if r_in == 4e-3 else "")
    print(f"  {label:28s} {md.frequency / 1e9:9.3f}  {md.q_diffractive:6.0f}")

# ---- Figure -------------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
z_mm = mode.z * 1e3
ax[0].plot(prof.z * 1e3, prof.r * 1e3, "k-", label="published (rounded)")
sharp = cv.w7x_cavity(rounding_in=0, rounding_out=0)
ax[0].plot(sharp.z * 1e3, sharp.r * 1e3, "k:", lw=0.8, label="sharp corners")
ax[0].axhline(chi_prime(M, P) * C / (2 * np.pi * mode.frequency) * 1e3, ls="--", c="gray")
ax[0].text(33, 20.40, "cutoff radius at f", color="gray", va="top")
ax[0].set(xlabel="z [mm]", ylabel="wall radius R [mm]", title="TH1507 cavity profile")
ax[0].legend(loc="upper left")

ax[1].plot(z_mm, np.abs(mode.f), label="|f(z)|")
ax[1].plot(z_mm, mode.f.real, lw=0.8, alpha=0.6, label="Re f")
ax[1].set(
    xlabel="z [mm]",
    ylabel="normalised field",
    title=f"TE{M},{P} axial profile: {mode.frequency / 1e9:.3f} GHz, Q = {mode.q_diffractive:.0f}",
)
ax[1].legend()

for md in spectrum:
    ax[2].semilogy(md.frequency / 1e9, md.q_diffractive, "o", c="C0")
for md in shape_modes + round_modes:
    ax[2].semilogy(md.frequency / 1e9, md.q_diffractive, "x", c="C1")
ax[2].semilogy(W["frequency_short_pulse_hz"] / 1e9, W["q_cold"], "*", c="C3", ms=12)
ax[2].set(
    xlabel="frequency [GHz]",
    ylabel="diffractive Q",
    title="Spectrum (o), sensitivity (x), published cold (*)",
)
fig.tight_layout()
fig.savefig("mugs1_cavity.png", dpi=130)
print("\nSaved mugs1_cavity.png")
