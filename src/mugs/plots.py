"""Plots of a ``ChainResult`` as SVG strings (for mugs-web and result records).

Each function takes a ``ChainResult`` and returns a matplotlib Figure, or None
when the stage it draws did not run. ``chain_svgs`` renders all of them to
inline-ready ``<svg>`` strings.
"""

from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({"svg.fonttype": "none", "font.size": 9})

SIZE = (5.6, 3.5)


def _fig(title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=SIZE, layout="constrained")
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.grid(alpha=0.3)
    return fig, ax


def magnet_field(res):
    a, p = res.arrays, res.params
    if "magnet_b" not in a:
        return None
    fig, ax = _fig("Magnet: field on axis (invented coils)", "z [mm] (cavity centre at 0)",
                   "B_z [T]")
    ax.plot(a["magnet_z"] * 1e3, a["magnet_b"])
    ax.axhline(p.b_cavity_t, ls=":", c="grey")
    ax.axvline(-p.cathode_cavity_distance_m * 1e3, ls=":", c="C3", label="cathode")
    ax.legend()
    return fig


def beam_radius(res):
    a = res.arrays
    if "line_r" not in a:
        return None
    fig, ax = _fig("Beam compression", "z [mm]", "beam radius [mm]")
    ax.plot(a["line_z"] * 1e3, a["line_r"] * 1e3, label="field line (theory)")
    if "orbit_gc_r" in a:
        ax.plot(a["orbit_gc_z"] * 1e3, a["orbit_gc_r"] * 1e3, "--",
                label="tracked guiding centre")
    ax.legend()
    return fig


def pitch_factor(res):
    a = res.arrays
    if "line_alpha" not in a:
        return None
    fig, ax = _fig("Pitch factor: adiabatic theory vs orbit", "z [mm]", "pitch factor α")
    ax.plot(a["line_z"] * 1e3, a["line_alpha"], label="adiabatic theory")
    if "orbit_alpha" in a:
        ax.plot(a["orbit_z"] * 1e3, a["orbit_alpha"], "--", label="Boris orbit")
    ax.legend()
    return fig


def coupling(res):
    a, p, s = res.arrays, res.params, res.scalars
    if "coupling" not in a:
        return None
    fig, ax = _fig(f"TE{p.mode_m},{p.mode_p} beam-wave coupling (co-rotating)",
                   "beam radius [mm]", "coupling (normalised)")
    ax.plot(a["coupling_rb"] * 1e3, a["coupling"])
    ax.axvline(p.beam_radius_m * 1e3, c="C3", ls="--", label="beam radius")
    if "caustic_radius_m" in s:
        ax.axvline(s["caustic_radius_m"] * 1e3, c="grey", ls=":", label="caustic")
    ax.legend()
    return fig


def cavity_profile(res):
    a, p = res.arrays, res.params
    if "profile_r" not in a:
        return None
    fig, ax = _fig("Cavity wall profile", "z [mm]", "wall radius R [mm]")
    ax.plot(a["profile_z"] * 1e3, a["profile_r"] * 1e3, "k-")
    ax.axhline(p.cavity_radius_m * 1e3, ls=":", c="grey")
    return fig


def cavity_field(res):
    a, p, s = res.arrays, res.params, res.scalars
    if "field_abs" not in a:
        return None
    title = (f"TE{p.mode_m},{p.mode_p} axial profile: {s['cavity_frequency_hz'] / 1e9:.3f} GHz,"
             f" Q = {s['cavity_q_diffractive']:.0f}")
    fig, ax = _fig(title, "z [mm]", "normalised field")
    ax.plot(a["field_z"] * 1e3, a["field_abs"], label="|f(z)|")
    ax.plot(a["field_z"] * 1e3, a["field_re"], lw=0.8, alpha=0.6, label="Re f")
    ax.legend()
    return fig


FIGURES = {
    "magnet": magnet_field,
    "beam": beam_radius,
    "alpha": pitch_factor,
    "coupling": coupling,
    "cavity_profile": cavity_profile,
    "cavity_field": cavity_field,
}


def to_svg(fig) -> str:
    """The figure as an ``<svg>`` element (XML header and doctype dropped)."""
    buf = io.StringIO()
    fig.savefig(buf, format="svg")
    plt.close(fig)
    text = buf.getvalue()
    return text[text.index("<svg"):]


def chain_svgs(res) -> dict:
    out = {}
    for name, fn in FIGURES.items():
        fig = fn(res)
        if fig is not None:
            out[name] = to_svg(fig)
    return out
