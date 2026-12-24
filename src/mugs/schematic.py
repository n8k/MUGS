"""A schematic of the whole tube, drawn from a run's numbers (R22).

One half-section (axis at the bottom, radius upwards), left to right: gun,
beam tunnel, cavity, output coupling, collector, with the magnet's coils and
its on-axis field B(z) on a second axis. Every shape is generic and comes from
numbers; nothing is traced from or styled after a published figure
(PROJECT.md R22).

Scale: the cavity (wall, insert, beam radius and field profile) is drawn to
scale. Elsewhere the radial scale is the cavity's but the axial one is
compressed ("not to scale"): the gun, tunnel, converter and collector are
generic shapes placed by the run's radii (emitter radius from the field line,
uptaper exit) and labelled. Facts that are not chain inputs (gun type, output
coupling, internal mirrors, collector stages) come from the catalogue entry when
the run is a preset (``catalogue.tube_of``); otherwise the drawing says
"not given".
"""

from __future__ import annotations

import numpy as np

# zones on the drawing's x axis (arbitrary units)
GUN, TUNNEL, CAV, OUT, COLL = (0, 16), (16, 30), (30, 62), (62, 84), (84, 100)
WALL = dict(color="#1d232a", lw=1.4)
STEEL = "#c9d1d9"
COPPER = "#d9a27a"


def facts(params):
    """Tube facts that are not chain inputs: (dict, tube id or None)."""
    from . import catalogue

    tube, _ = catalogue.tube_of(params)
    spec = catalogue.entries()[tube].get("specs", {}) if tube else {}
    return dict(gun_type=spec.get("gun_type"), output_coupling=spec.get("output_coupling"),
                internal_mirrors=spec.get("internal_mirrors"),
                collector_stages=spec.get("collector_stages"),
                window_material=spec.get("window_material")), tube


def _cavity(res):
    """Wall (z, r), insert (z, r) or None, field (z, |f|) or None, all in m."""
    from . import cavity, coax

    p, a = res.params, res.arrays
    if "profile_z" in a:
        z, r = np.asarray(a["profile_z"]), np.asarray(a["profile_r"])
    elif p.cavity_profile_m is not None:
        z, r = np.asarray(p.cavity_profile_m, dtype=float).T
    else:
        prof = cavity.tapered_cavity(
            radius=p.cavity_radius_m, length=p.cavity_length_m, downtaper_deg=p.downtaper_deg,
            downtaper_length=p.downtaper_length_m, uptaper_deg=p.uptaper_deg,
            uptaper_length=p.uptaper_length_m, rounding_in=p.rounding_in_m,
            rounding_out=p.rounding_out_m)
        z, r = prof.z, prof.r
    ins = None
    if p.insert_radius_m is not None:
        if "insert_z" in a:
            ins = np.asarray(a["insert_z"]), np.asarray(a["insert_r"])
        else:
            pr = coax.insert_profile(z[0], z[-1], p.insert_radius_m,
                                     z[0] + p.insert_taper_start_m, p.insert_taper_deg,
                                     p.insert_rounding_m, z_ref=z[0] + p.insert_ref_z_m)
            ins = pr.z, pr.r
    field = None
    if "field_z" in a:
        fz, fa = np.asarray(a["field_z"]), np.asarray(a["field_abs"])
        step = max(1, fz.size // 200)          # a drawing needs no more
        field = fz[::step], fa[::step]
    return z, r, ins, field


def _straight_middle(z, r, radius):
    flat = np.abs(r - radius) < 1e-3 * radius
    if not flat.any():
        flat = np.abs(r - r.min()) < 1e-3 * radius
    return float(z[flat].mean())


def draw(res):
    """The schematic as a matplotlib Figure."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle

    p, s, a = res.params, res.scalars, res.arrays
    info, tube = facts(p)
    z, r, ins, field = _cavity(res)
    zmid = _straight_middle(z, r, p.cavity_radius_m)
    zc = z - zmid                                # cavity centre at 0, as the magnet
    k = (CAV[1] - CAV[0]) / (zc[-1] - zc[0])     # drawing units per metre, both axes in the cavity
    d = p.cathode_cavity_distance_m

    def xmap(zz):
        """z [m] (cavity centre 0) -> drawing x: to scale in the cavity, compressed elsewhere."""
        zz = np.asarray(zz, dtype=float)
        return np.piecewise(zz, [zz < zc[0], (zz >= zc[0]) & (zz <= zc[-1]), zz > zc[-1]], [
            lambda t: GUN[0] + 5 + (t + d) / (zc[0] + d) * (CAV[0] - GUN[0] - 5),
            lambda t: CAV[0] + (t - zc[0]) * k,
            lambda t: CAV[1] + (t - zc[-1]) / 0.30 * (COLL[1] - CAV[1])])

    r_out = r[-1] * k
    r_beam = p.beam_radius_m * k
    if "line_r" in a:
        r_emit, emit_kind = float(a["line_r"][0]), "field line"
    else:
        r_emit, emit_kind = p.beam_radius_m * np.sqrt(p.b_cavity_t / p.b_gun_t), "paraxial estimate"
    y_emit = r_emit * k
    r_coll = max(2.2 * r_out, 1.1 * y_emit)
    top = max(r_coll, 1.35 * y_emit) * 1.25

    fig, (axb, ax) = plt.subplots(2, 1, figsize=(11.2, 5.2), sharex=True,
                                  gridspec_kw=dict(height_ratios=[1, 4], hspace=0.04))
    fig.subplots_adjust(left=0.055, right=0.995, bottom=0.01, top=0.93)
    ax.set_xlim(-1, 101)
    ax.set_ylim(-0.9 * top, top * 1.12)
    ax.set_aspect("auto")
    ax.axis("off")
    ax.axhline(0, color="grey", lw=0.6, ls=(0, (6, 3, 1, 3)))
    ax.text(99, 0.02 * top, "axis", fontsize=7, color="grey", ha="right", va="bottom")
    coax_tube = ins is not None
    axb.set_title(f"{p.name}: schematic (cavity to scale; elsewhere the axial scale is "
                  f"compressed, the radial one true)", fontsize=9.5, loc="left")

    # --- magnet coils and B(z) ------------------------------------------------
    for x0, x1, name in ((xmap(-d) - 3, xmap(-d) + 3, "gun coil"),
                         (CAV[0] - 4, CAV[1] + 4, "main coil (superconducting)")):
        ax.add_patch(Rectangle((x0, 0.86 * top), x1 - x0, 0.2 * top, fc="#e8eef5", ec="#7a8a99",
                               lw=0.8))
        ax.text((x0 + x1) / 2, 0.96 * top, name, ha="center", va="center", fontsize=7)
    if "magnet_z" in a:
        bz, bb = np.asarray(a["magnet_z"])[::3], np.asarray(a["magnet_b"])[::3]
        keep = bz <= zc[-1] + 0.29
        axb.plot(xmap(bz[keep]), bb[keep], color="C1", lw=1.2)
        axb.text(1, p.b_cavity_t * 0.75, "B on axis (invented coils)", fontsize=7, color="C1")
    else:
        axb.text(1, p.b_cavity_t * 0.5, "magnet stage not run", fontsize=7, color="grey")
    axb.axhline(p.b_cavity_t, color="C1", lw=0.6, ls=":")
    axb.set_ylim(0, p.b_cavity_t * 1.15)
    axb.set_ylabel("B [T]", fontsize=8)
    axb.tick_params(labelsize=7, bottom=False)
    for side in ("top", "right", "bottom"):
        axb.spines[side].set_visible(False)

    # --- gun (not to scale) -------------------------------------------------------
    xc = xmap(-d)
    gun_type = info["gun_type"]
    ax.add_patch(Polygon([(GUN[0], 0.15 * y_emit), (xc, y_emit - 0.12 * y_emit),
                          (xc + 1.2, y_emit + 0.1 * y_emit), (GUN[0], 0.55 * y_emit)],
                         fc=STEEL, ec="#555", lw=0.8))
    ax.plot([xc - 0.6, xc + 0.6], [y_emit - 0.02 * top, y_emit + 0.02 * top], color="#e8590c",
            lw=3, solid_capstyle="butt")
    anodes = ["anode"] if gun_type != "triode" else ["modulation anode", "anode"]
    for i, name in enumerate(anodes):
        xa = xc + 3.5 + 3.2 * i
        ax.add_patch(Polygon([(xa, y_emit * 1.3), (xa + 1.2, y_emit * 1.3),
                              (xa + 3.0, y_emit * 1.05 - 0.1 * i * y_emit), (xa + 1.8, y_emit * 1.05)],
                             fc=STEEL, ec="#555", lw=0.8))
        ax.text(xa + 1.5, y_emit * 1.36 + 0.06 * top * i, name, fontsize=6.5, ha="center")
    # tunnel wall from the anode to the cavity entrance
    xt = np.array([xc + 7 + 3 * (len(anodes) - 1), CAV[0]])
    ax.plot(xt, [y_emit * 1.05, r[0] * k * 1.08], **WALL)

    # --- beam ------------------------------------------------------------------
    if "line_z" in a:
        lz, lr = np.asarray(a["line_z"]), np.asarray(a["line_r"])
        ax.plot(xmap(lz), lr * k, color="C0", lw=1.6)
    else:
        xs = np.linspace(xc, CAV[0], 50)
        ax.plot(xs, y_emit + (r_beam - y_emit) * ((xs - xc) / (CAV[0] - xc)) ** 0.5,
                color="C0", lw=1.6, ls="--")
    ax.plot([CAV[0], xmap(zc[-1]) + 4], [r_beam, r_beam], color="C0", lw=1.6)
    spread = r_beam + (r_coll * 0.9 - r_beam) * np.linspace(0, 1, 30) ** 2
    ax.plot(np.linspace(CAV[1] + 4, COLL[0] + 10, 30), spread, color="C0", lw=1.6, alpha=0.8)

    # --- cavity (to scale) ------------------------------------------------------
    xw, yw = xmap(zc), r * k
    ax.fill_between(xw, yw, yw + 0.06 * top, color=COPPER, lw=0)
    ax.plot(xw, yw, **WALL)
    if field is not None:
        fz, fa = field
        # |f(z)| as a band above the beam, scaled to the gap between beam and wall
        xf = xmap(fz - zmid)
        yf = r_beam + fa * (p.cavity_radius_m * k - r_beam) * 0.85
        ax.fill_between(xf, r_beam, yf, color="C3", alpha=0.18, lw=0)
        ax.plot(xf, yf, color="C3", lw=0.9)
        ax.text(CAV[1] - 1, r_beam + 0.02 * top, "|field| (cold)", fontsize=6.5, color="C3",
                ha="right", va="bottom")
    if coax_tube:
        iz, ir = ins
        xi, yi = xmap(iz - zmid), ir * k
        ax.fill_between(xi, 0, yi, color=COPPER, alpha=0.8, lw=0)
        ax.plot(xi, yi, **WALL)
        ax.fill_between([GUN[0] + 2, xi[0]], 0, yi[0], color=STEEL, lw=0)   # insert from the gun
        ax.text(xi[0] - 1.5, 0.5 * yi[0], "insert", fontsize=6.5, ha="right", va="center")
    # scale bar: 10 mm
    bar = 10e-3 * k
    ax.plot([CAV[0], CAV[0] + bar], [-0.08 * top] * 2, color="k", lw=1.2)
    ax.text(CAV[0] + bar / 2, -0.15 * top, "10 mm (cavity)", fontsize=6.5, ha="center")

    # --- output coupling ----------------------------------------------------------
    coupling, mirrors = info["output_coupling"], info["internal_mirrors"]
    x_out = CAV[1]
    if coupling == "axial":
        ax.plot([x_out, COLL[0]], [r_out, r_coll], **WALL)
        x_win = COLL[1] - 0.5
        ax.plot([x_win, x_win], [0, r_coll], color="#5aa9e6", lw=4)
        ax.text(x_win - 0.5, r_coll * 1.04, "window (axial)", fontsize=6.5, ha="right")
        win_note = "axial output: the mode passes the collector to the end window"
    else:
        x_l = x_out + 7
        ax.plot([x_out, x_l], [r_out, r_out], **WALL)                 # launcher
        ax.text((x_out + x_l) / 2, r_out * 1.1, "launcher", fontsize=6.5, ha="center")
        n = mirrors if isinstance(mirrors, int) and mirrors > 0 else 3
        ys = np.linspace(r_out * 1.4, r_coll * 0.95, n)
        xs = np.linspace(x_l + 3, COLL[0] - 3, n)
        path = [(x_l, r_out * 0.9)]
        for i, (xm, ym) in enumerate(zip(xs, ys)):
            ax.plot([xm - 1.3, xm + 1.3], [ym - 0.03 * top * (-1) ** i, ym + 0.03 * top * (-1) ** i],
                    color="#7a8a99", lw=3, solid_capstyle="butt")
            path.append((xm, ym))
        y_win = r_coll
        path.append((xs[-1] + 1, y_win))
        px, py = zip(*path)
        ax.plot(px, py, color="C3", lw=1.0, alpha=0.7)
        ax.plot([xs[-1] - 1.5, xs[-1] + 3.5], [y_win, y_win], color="#5aa9e6", lw=4)
        ax.plot([x_l, x_l, COLL[0]], [r_out, r_coll, r_coll], **WALL)
        label = (f"{mirrors} internal mirror{'s' if mirrors != 1 else ''}"
                 if isinstance(mirrors, int) else "mirrors (number not given)")
        ax.text(xs[-1] + 1, y_win * 1.07, "window (radial)", fontsize=6.5, ha="center")
        win_note = ("radial output: launcher, " + label if coupling == "radial"
                    else "output coupling not given: drawn radial, as the converter model (Q0)")

    # --- collector ------------------------------------------------------------------
    ax.add_patch(Rectangle((COLL[0], 0), COLL[1] - 1 - COLL[0], r_coll, fc="none", ec="#1d232a",
                           lw=1.4))
    stages = info["collector_stages"]
    dep = p.collector_depression_v
    if dep > 0:
        coll_note = f"single-stage depressed collector, {dep / 1e3:.1f} kV"
    elif stages == 0:
        coll_note = "collector without depression (as published)"
    else:
        coll_note = "collector, no depression in this run" + (
            f" (the tube has {stages} stage{'s' if stages != 1 else ''})" if stages else "")
    ax.text((COLL[0] + COLL[1]) / 2, r_coll * 0.5, "collector", fontsize=7, ha="center")

    # --- annotations under the axis -------------------------------------------------
    import textwrap

    def note(x, lines, width=36):
        text = "\n".join(w for line in lines for w in textwrap.wrap(line, width))
        ax.text(x, -0.24 * top, text, fontsize=6.8, va="top", ha="left", linespacing=1.35)

    gun_line = {"diode": "diode MIG", "triode": "triode MIG"}.get(
        gun_type, "gun type not given")
    note(GUN[0], [f"Gun ({gun_line}), not to scale",
                  f"{p.voltage_v / 1e3:.2f} kV, {p.current_a:g} A",
                  f"emitter radius {r_emit * 1e3:.1f} mm ({emit_kind})",
                  f"B gun {p.b_gun_t:.3f} T, {d * 1e3:.0f} mm to the cavity"])
    cav_lines = [f"Cavity TE{p.mode_m},{p.mode_p} (to scale)" + (", coaxial" if coax_tube else ""),
                 f"R {p.cavity_radius_m * 1e3:.2f} mm, beam {p.beam_radius_m * 1e3:.2f} mm"
                 + (f", insert {p.insert_radius_m * 1e3:.2f} mm" if coax_tube else "")]
    if "cavity_frequency_hz" in s:
        cav_lines.append(f"cold {s['cavity_frequency_hz'] / 1e9:.3f} GHz, Q {s['cavity_q_diffractive']:.0f}")
    if s.get("sc_converged"):
        cav_lines.append(f"{s['sc_power_rf_w'] / 1e6:.2f} MW generated, η_el {s['sc_eta_el']:.3f}")
        if "out_cavity_ohmic_w" in s:
            cav_lines.append(f"wall loss {s['out_cavity_ohmic_w'] / 1e3:.0f} kW")
    elif "sc_converged" in s:
        cav_lines.append(f"no steady state at {p.b_cavity_t:g} T")
    note(CAV[0] + 2, cav_lines, 44)
    out_lines = ["Output (not to scale)", win_note]
    if s.get("out_power_w"):
        out_lines += [f"converter loss {(s['out_qo_stray_w'] + s['out_qo_ohmic_w']) / 1e3:.0f} kW",
                      f"window: {s['out_window_absorbed_w'] / 1e3:.1f} kW absorbed, "
                      f"{s['out_window_reflected_w'] / 1e3:.1f} kW reflected",
                      f"{s['out_power_w'] / 1e6:.2f} MW out"]
    note(OUT[0] - 1, out_lines, 32)
    coll_lines = ["Collector (not to scale)", coll_note]
    if s.get("out_power_w"):
        coll_lines += [f"heat {s['out_collector_heat_w'] / 1e6:.2f} MW",
                       f"η_total {s['out_eta_total'] * 100:.1f} %"]
    note(COLL[0], coll_lines, 26)
    if tube is None:
        ax.text(30, top * 1.1, "Not a catalogue preset: gun type, output coupling and collector "
                "stages not given.", fontsize=7, color="grey")
    return fig


def svg(res) -> str:
    from .plots import to_svg

    return to_svg(draw(res))
