"""MUGS-1 cold cavity: W7-X-like TE28,8 cavity -> frequency, diffractive Q, f(z).

Run from the repo root:   python examples/mugs1_cavity.py
Writes: mugs1_cavity.png and prints a report against the published W7-X values.

The midsection (radius 20.48 mm, length 14.5 mm) is from the papers; the
input/output tapers are ASSUMED typical values, so the taper sweep below shows
how much the answer depends on them.
"""

import matplotlib.pyplot as plt
import numpy as np

from mugs import cavity as cv
from mugs.constants import C
from mugs.modes import chi_prime
from mugs.reference import W7X_140GHZ as W

M, P = W["mode"]
prof = cv.illustrative_w7x_cavity()
mode = cv.solve_mode(prof, M, P)

f_cut = C * chi_prime(M, P) / (2 * np.pi * W["cavity_radius_m"])
lam = C / mode.frequency
q_min = 4 * np.pi * (W["cavity_length_m"] / lam) ** 2  # textbook minimum diffractive Q

print(f"MUGS-1 cold cavity: {prof.name}, TE{M},{P}")
print("                                     MUGS-1   published (cold)")
print(
    f"Frequency [GHz]                     {mode.frequency / 1e9:8.3f}"
    f"   {W['frequency_short_pulse_hz'] / 1e9:8.1f}  short pulse, before thermal expansion"
)
print(f"Diffractive Q                       {mode.q_diffractive:8.0f}   {W['q_cold']:8.0f}")
print(f"  (Q with the beam, for later: {W['q_self_consistent']})")
print(f"Q from energy balance (check)       {mode.q_energy():8.0f}")
print(f"Midsection cutoff [GHz]             {f_cut / 1e9:8.3f}")
print(f"Textbook Q_min = 4 pi (L/lambda)^2  {q_min:8.0f}   (rough lower bound)")

lo = 0.998 * cv.estimate_frequency(prof, M, P, q=0)
spectrum = cv.find_modes(prof, M, P, lo, 142e9)
print("\nAll eigenmodes found near cutoff (operating mode = highest Q):")
for md in spectrum:
    tag = "  <- operating" if abs(md.omega - mode.omega) < 1e-9 * abs(mode.omega) else ""
    print(f"  {md.frequency / 1e9:8.3f} GHz   Q = {md.q_diffractive:6.0f}{tag}")

print("\nSensitivity to the ASSUMED tapers (midsection fixed):")
print("  input deg  output deg    f [GHz]       Q")
sweep = []
for a_in, a_out in [(2.0, 3.0), (3.0, 3.0), (2.5, 2.0), (2.5, 2.5), (2.5, 3.0), (2.5, 3.5)]:
    md = cv.solve_mode(cv.illustrative_w7x_cavity(angle_in_deg=a_in, angle_out_deg=a_out), M, P)
    sweep.append((a_in, a_out, md))
    print(f"  {a_in:9.1f}  {a_out:10.1f}  {md.frequency / 1e9:9.3f}  {md.q_diffractive:6.0f}")

# ---- Figure -------------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
z_mm = mode.z * 1e3
ax[0].plot(prof.z * 1e3, prof.r * 1e3, "k-")
ax[0].axhline(chi_prime(M, P) * C / (2 * np.pi * mode.frequency) * 1e3, ls="--", c="gray")
ax[0].text(31, 20.40, "cutoff radius at f", color="gray", va="top")
ax[0].set(xlabel="z [mm]", ylabel="wall radius R [mm]", title="Cavity profile (tapers assumed)")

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
for *_, md in sweep:
    ax[2].semilogy(md.frequency / 1e9, md.q_diffractive, "x", c="C1")
ax[2].semilogy(W["frequency_short_pulse_hz"] / 1e9, W["q_cold"], "*", c="C3", ms=12)
ax[2].set(
    xlabel="frequency [GHz]",
    ylabel="diffractive Q",
    title="Spectrum (o), taper sweep (x), W7-X cold (*)",
)
fig.tight_layout()
fig.savefig("mugs1_cavity.png", dpi=130)
print("\nSaved mugs1_cavity.png")
