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
import numpy as np  # noqa: E402

plt.rcParams.update({"svg.fonttype": "none", "font.size": 9})

SIZE = (5.6, 3.5)


# Fixed margins, not layout="constrained": all figures share one size and
# similar labels, and the layout engine cost an extra measuring pass per
# figure, about half of the rendering time (seconds per run on the Pi).
MARGINS = dict(left=0.115, right=0.975, bottom=0.135, top=0.905)


def _fig(title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=SIZE)
    fig.subplots_adjust(**MARGINS)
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
    ax.plot(a["field_z"] * 1e3, a["field_re"], lw=0.8, c="grey", alpha=0.6, label="Re f")
    if "sc_field_abs" in a:
        ax.plot(a["sc_field_z"] * 1e3, a["sc_field_abs"], lw=1.6, c="C1",
                label=f"|A(z)| self-consistent, {p.b_cavity_t:g} T")
    ax.legend(fontsize=7.5)
    return fig


def _finite(y):
    y = np.asarray(y, dtype=float)
    return np.where(np.isfinite(y), y, np.nan)


def efficiency_vs_field(res):
    a, p, s = res.arrays, res.params, res.scalars
    if "int_eta_el" not in a:
        return None
    sc = "sc_eta_el" in a
    title = (f"TE{p.mode_m},{p.mode_p} efficiency at {p.current_a:g} A" if sc else
             f"TE{p.mode_m},{p.mode_p} in the fixed cold field: efficiency at {p.current_a:g} A")
    fig, ax = _fig(title, "cavity field B [T]", "electronic efficiency η_el")
    b = a["int_b"]
    ax.plot(b, a["int_eta_el"], label="fixed cold field (F² = η⊥ I)")
    top = float(np.nanmax(a["int_eta_el"]))
    if sc:
        ax.plot(a["sc_b"], a["sc_eta_el"], lw=2, c="C1", label="self-consistent branch")
        if s.get("sc_converged") == 1:
            ax.plot([p.b_cavity_t], [s["sc_eta_el"]], "o", c="C1", ms=4)
        top = max(top, float(np.nanmax(a["sc_eta_el"])))
    soft = a["int_ist_co_on_b"] < p.current_a
    if soft.any():
        ax.fill_between(b, 0, 1, where=soft, transform=ax.get_xaxis_transform(), color="C2",
                        alpha=0.12, lw=0, label="starts by itself (I_ST < I)")
    ax.axvline(p.b_cavity_t, c="C3", ls="--", label=f"entered B = {p.b_cavity_t:g} T")
    ax.plot([s["best_eta_el_b_t"]], [s["best_eta_el"]], "o", c="C0", ms=4)
    ax.annotate(f"{s['best_eta_el']:.2f}, {s['best_power_w'] / 1e6:.2f} MW",
                (s["best_eta_el_b_t"], s["best_eta_el"]), xytext=(6, 2),
                textcoords="offset points", fontsize=8)
    ax.set_ylim(0, max(0.05, top * 1.25))
    ax.legend(fontsize=7.5, loc="upper right")
    return fig


def start_currents(res):
    a, p = res.arrays, res.params
    if "int_ist_co" not in a:
        return None
    sc = "sc_ist" in a
    fig, ax = _fig("Start currents" + (": fixed cold field and self-consistent" if sc else
                                       " in the fixed cold field"),
                   "cavity field B [T]", "start current [A]")
    b = a["ist_b"]
    ax.plot(b, _finite(a["int_ist_co"]), lw=2, label=f"TE{p.mode_m},{p.mode_p} co")
    if sc:
        ax.plot(b, _finite(a["sc_ist"]), lw=2, c="C0", ls="--",
                label=f"TE{p.mode_m},{p.mode_p} co, self-consistent (MUGS-3)")
    ax.plot(b, _finite(a["int_ist_counter"]), lw=1.2, label=f"TE{p.mode_m},{p.mode_p} counter")
    # competitors (chain.competitor_candidates): TE-m,p is counter-rotating. Since
    # chain 0.9.0 their start currents are the self-consistent linear ones (linear.py)
    for key in sorted(k for k in a if k.startswith("comp_ist_")):
        name = key.removeprefix("comp_ist_")
        rot = "counter" if name.startswith("TE-") else "co"
        ax.plot(b, _finite(a[key]), lw=1, ls="-." if rot == "co" else ":",
                label=f"{name.replace('TE-', 'TE')} {rot}, self-consistent")
    ax.axhline(p.current_a, c="grey", ls="--", label=f"beam {p.current_a:g} A")
    ax.axvline(p.b_cavity_t, c="k", ls=":", lw=1, label=f"entered B = {p.b_cavity_t:g} T")
    ax.set_yscale("log")
    ax.set_ylim(max(0.5, p.current_a / 20), p.current_a * 30)
    ax.legend(fontsize=6.5, loc="upper left", ncol=2)
    return fig


def selfconsistent_q(res):
    a, p, s = res.arrays, res.params, res.scalars
    if "sc_q_diffractive" not in a:
        return None
    fig, ax = _fig("Self-consistent branch: diffractive Q and frequency", "cavity field B [T]",
                   "diffractive Q")
    ax.plot(a["sc_b"], a["sc_q_diffractive"], c="C1", lw=2, label="self-consistent Q")
    if "cavity_q_diffractive" in s:
        ax.axhline(s["cavity_q_diffractive"], c="C0", ls="--", lw=1,
                   label=f"cold Q {s['cavity_q_diffractive']:.0f}")
    ax.axvline(p.b_cavity_t, c="C3", ls=":", lw=1, label=f"entered B = {p.b_cavity_t:g} T")
    ax.set_ylim(0, float(np.nanmax(a["sc_q_diffractive"])) * 1.15)
    ax2 = ax.twinx()
    ax2.plot(a["sc_b"], a["sc_frequency_hz"] / 1e9, c="C2", lw=1.2, ls="-.")
    ax2.set_ylabel("frequency [GHz]", color="C2")
    ax2.tick_params(axis="y", colors="C2")
    ax2.ticklabel_format(useOffset=False)
    ax.plot([], [], c="C2", ls="-.", label="frequency (right axis)")
    ax.legend(fontsize=7.5, loc="lower right")
    fig.subplots_adjust(right=0.88)
    return fig


def spent_beam(res):
    a, p, s = res.arrays, res.params, res.scalars
    if "out_spent_ev" not in a:
        return None
    fig, ax = _fig("Spent beam at the collector (K0, total energy, no spreads)",
                   "energy per electron after the cavity [keV]", "fraction of the beam current")
    e = a["out_spent_ev"] / 1e3
    ax.step(e, np.arange(1, e.size + 1) / e.size, where="post", label="electrons below this energy")
    ax.axvline(p.voltage_v / 1e3, c="grey", ls=":", lw=1, label=f"from the gun: {p.voltage_v / 1e3:g} keV")
    ax.axvline(p.collector_depression_v / 1e3, c="C3", ls="--",
               label=f"depression {p.collector_depression_v / 1e3:g} kV")
    ax.axvline(s["out_max_depression_v"] / 1e3, c="C2", lw=1,
               label=f"slowest electron {s['out_max_depression_v'] / 1e3:.1f} keV")
    ax.set_xlim(0, max(e.max(), p.voltage_v / 1e3) * 1.05)
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=7.5, loc="upper left")
    return fig


BALANCE = [  # (scalar, label) in the order power flows through the tube
    ("out_power_w", "output (after the window)"),
    ("out_cavity_ohmic_w", "cavity wall (ohmic)"),
    ("out_qo_stray_w", "converter: stray radiation"),
    ("out_qo_ohmic_w", "converter: mirror losses"),
    ("out_window_absorbed_w", "window: absorbed"),
    ("out_window_reflected_w", "window: reflected"),
    ("out_collector_recovered_w", "collector: recovered"),
    ("out_collector_heat_w", "collector: heat"),
    ("out_collector_reflected_w", "reflected electrons"),
]


def power_flow(res):
    s = res.scalars
    if "out_balance_error" not in s:
        return None
    labels = [lab for _, lab in BALANCE][::-1]
    vals = np.array([s[k] for k, _ in BALANCE][::-1]) / 1e6
    fig, ax = _fig(f"Where the {s['out_power_beam_w'] / 1e6:.2f} MW of beam power goes",
                   f"power [MW]   (the terms sum to the beam power within "
                   f"{max(s['out_balance_error'], 1e-16):.0e})", "")
    fig.subplots_adjust(left=0.33)
    y = np.arange(vals.size)
    ax.barh(y, vals, color=["C3" if "output" in lab else "C0" for lab in labels])
    ax.set_yticks(y, labels, fontsize=8)
    for yi, v in zip(y, vals):
        text = f"{v:.3g} MW" if v >= 0.01 else f"{v * 1e3:.3g} kW"
        ax.annotate(f"{text} ({v * 1e6 / s['out_power_beam_w'] * 100:.2g} %)", (v, yi),
                    xytext=(3, 0), textcoords="offset points", va="center", fontsize=7.5)
    ax.set_xlim(0, vals.max() * 1.45)
    return fig


def window_response(res):
    a, p, s = res.arrays, res.params, res.scalars
    if "win_f" not in a:
        return None
    fig, ax = _fig(f"Window (W1): {p.window_thickness_m * 1e3:.2f} mm disc, ε_r = {p.window_eps_r:g},"
                   f" tan δ = {p.window_tan_delta:.1e}", "frequency [GHz]", "power fraction")
    ax.semilogy(a["win_f"] / 1e9, np.maximum(a["win_r"], 1e-9), label="reflected R")
    ax.semilogy(a["win_f"] / 1e9, a["win_a"], label="absorbed A")
    if "sc_frequency_hz" in s:
        ax.axvline(s["sc_frequency_hz"] / 1e9, c="C3", ls="--",
                   label=f"operating {s['sc_frequency_hz'] / 1e9:.3f} GHz")
    ax.set_ylim(1e-6, 1)
    ax.legend(fontsize=7.5, loc="lower right")
    return fig


FIGURES = {
    "magnet": magnet_field,
    "beam": beam_radius,
    "alpha": pitch_factor,
    "coupling": coupling,
    "cavity_profile": cavity_profile,
    "cavity_field": cavity_field,
    "efficiency": efficiency_vs_field,
    "start_currents": start_currents,
    "selfconsistent_q": selfconsistent_q,
    "power_flow": power_flow,
    "spent_beam": spent_beam,
    "window": window_response,
}


def to_svg(fig) -> str:
    """The figure as an ``<svg>`` element (XML header and doctype dropped)."""
    buf = io.StringIO()
    fig.savefig(buf, format="svg")
    plt.close(fig)
    text = buf.getvalue()
    return text[text.index("<svg"):]


def chain_svgs(res) -> dict:
    """Every figure of a run as an ``<svg>`` string; the tube schematic (R22) first."""
    from .schematic import draw

    out = {"schematic": to_svg(draw(res))}
    for name, fn in FIGURES.items():
        fig = fn(res)
        if fig is not None:
            out[name] = to_svg(fig)
    return out
