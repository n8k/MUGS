"""Parameter sweeps in batch: each point is one chain run and one result record (M5).

A sweep file is TOML::

    name = "W7-X: field and current"     # shown on mugs-web
    preset = "w7x"                       # optional; default: the W7-X preset
    stages = ["cavity", "interaction"]   # optional; default: all stages

    [params]                             # optional fixed overrides of the preset
    alpha = 1.25

    [axes]                               # the grid: every combination is run
    b_cavity_t = { start = 5.50, stop = 5.80, num = 7 }
    current_a = [30.0, 40.0, 50.0]

``alpha_from = "gun"`` (M9) takes the pitch factor and the depression from the preset's gun
(``gun.VOLTAGE_RULES``): the preset with ``[params]`` is the known point, and voltage_v
or current_a must be an axis. Each record then names the known point.

A file with ``catalogue = "presets"`` and no axes runs instead every complete
catalogue preset (``catalogue.preset``, R20); ``catalogue = "alternatives"``
runs their other pitch-factor readings, which mugs-web shows next to a
preset's live run (R21). A record belongs to one sweep, so a point that
another sweep also has (the W7-X preset is a point of the W7-X field and
current sweep) is listed under whichever ran first.
``preset`` may also name a catalogue entry by id.

Points run in parallel processes (``jobs``). A point whose record already
exists (same inputs, same chain version) and has the sweep's stages is skipped
unless ``force``, so an interrupted sweep resumes where it stopped. A record
that lacks some of the stages is run again with them; if it belongs to another
sweep it stays that sweep's. ``prune_sweep`` removes the records
of the same sweep (by name) that are no longer among its points, e.g. those of
an older chain version; records of other sweeps and single runs are kept.
"""

from __future__ import annotations

import itertools
import json
import multiprocessing as mp
import shutil
import time
import tomllib
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from .chain import STAGES, GyrotronParams, w7x_params
from .results import RECORD_ID, params_from_dict, record_path

PRESETS = {"w7x": w7x_params}
MAX_POINTS = 10_000


@dataclass(frozen=True)
class Sweep:
    name: str
    base: GyrotronParams
    axes: dict          # param name -> list of values, in file order
    stages: tuple = STAGES
    fixed: tuple = ()   # the points themselves, when the sweep has no axes
    gun: object = None  # gun.VoltageRule: alpha and depression carried from ``base``

    def points(self) -> list[GyrotronParams]:
        if self.fixed:
            return list(self.fixed)
        names = list(self.axes)
        points = [params_from_dict(dict(zip(names, combo, strict=True)), self.base)
                  for combo in itertools.product(*(self.axes[n] for n in names))]
        if self.gun is None:
            return points
        from .gun import carry

        return [carry(replace(p, voltage_v=self.base.voltage_v, current_a=self.base.current_a),
                      p.voltage_v, p.current_a, self.gun) for p in points]

    @property
    def meta(self) -> dict:
        out = {"name": self.name, "axes": list(self.axes)}
        if self.gun is not None:
            from .gun import provenance

            out["alpha_from_gun"] = provenance(self.base, self.gun)
        return out


def _axis(name, spec):
    if isinstance(spec, dict):
        extra = set(spec) - {"start", "stop", "num"}
        if extra or {"start", "stop", "num"} - set(spec):
            raise ValueError(f"axis {name}: use {{start, stop, num}} or a list of values")
        if int(spec["num"]) < 1:
            raise ValueError(f"axis {name}: num must be >= 1")
        vals = np.linspace(float(spec["start"]), float(spec["stop"]), int(spec["num"]))
        return [float(f"{v:.12g}") for v in vals]
    if isinstance(spec, list) and spec:
        return list(spec)
    raise ValueError(f"axis {name}: use {{start, stop, num}} or a non-empty list")


def load_sweep(path) -> Sweep:
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    extra = set(data) - {"name", "preset", "stages", "params", "axes", "catalogue", "alpha_from"}
    if extra:
        raise ValueError(f"unknown sweep key(s): {', '.join(sorted(extra))}")
    stages = tuple(data.get("stages", STAGES))
    if unknown := set(stages) - set(STAGES):
        raise ValueError(f"unknown stage(s): {', '.join(sorted(unknown))}")
    stages = tuple(s for s in STAGES if s in stages)
    if "catalogue" in data:
        if "name" not in data or set(data) & {"axes", "preset", "params", "alpha_from"}:
            raise ValueError("a catalogue sweep has a name (and stages) only")
        if data["catalogue"] not in ("presets", "alternatives"):
            raise ValueError('catalogue = "presets" or "alternatives"')
        from .catalogue import complete_presets, preset

        fixed = []
        for t in complete_presets():
            pr = preset(t)
            fixed += ([pr.params] if data["catalogue"] == "presets"
                      else list(pr.alternatives.values()))
        return Sweep(str(data["name"]), fixed[0], {}, stages, tuple(fixed))
    if "name" not in data or "axes" not in data or not data["axes"]:
        raise ValueError("a sweep needs a name and at least one axis")
    preset_id = data.get("preset", "w7x")
    if preset_id in PRESETS:
        base = PRESETS[preset_id]()
    else:
        from .catalogue import complete_presets, preset

        if preset_id not in complete_presets():
            raise ValueError(f"unknown preset {preset_id!r} (known: w7x and the catalogue's "
                             f"{', '.join(complete_presets())})")
        base = preset(preset_id).params
    base = params_from_dict(data.get("params", {}), base)
    base = replace(base, name=str(data["name"]))
    axes = {k: _axis(k, v) for k, v in data["axes"].items()}
    params_from_dict({k: v[0] for k, v in axes.items()}, base)   # names and types valid
    rule = None
    if "alpha_from" in data:
        from .gun import VOLTAGE_RULES

        if data["alpha_from"] != "gun":
            raise ValueError('alpha_from = "gun", or leave it out')
        rule = VOLTAGE_RULES.get({"w7x": "th1507"}.get(preset_id, preset_id))
        if rule is None:
            raise ValueError(f"no gun model for {preset_id!r} (known: {', '.join(VOLTAGE_RULES)})")
        fixed_by_gun = {"alpha", "depression_v", "beam_radius_m", "cavity_radius_m", "insert_radius_m"}
        if not set(axes) & {"voltage_v", "current_a"} or set(axes) & fixed_by_gun:
            raise ValueError("alpha_from = \"gun\" needs voltage_v or current_a as an axis, and none of "
                             + ", ".join(sorted(fixed_by_gun)))
    sweep = Sweep(str(data["name"]), base, axes, stages, gun=rule)
    n = int(np.prod([len(v) for v in axes.values()]))
    if n > MAX_POINTS:
        raise ValueError(f"{n} points; the limit is {MAX_POINTS}")
    if rule is not None:
        sweep.points()      # a point outside the gun model's range fails here, not halfway
    return sweep


def _recorded(out, rid) -> tuple[set, dict | None]:
    """(stages, sweep) of the record ``rid`` under ``out``; no stages if there is none."""
    try:
        o = json.loads((record_path(out, rid) / "outputs.json").read_text(encoding="utf-8"))
        return set(o["stages"]), o.get("sweep")
    except (OSError, ValueError, KeyError, TypeError):
        return set(), None


def run_point(params: GyrotronParams, out, stages=STAGES, sweep_meta=None, commit=None):
    """Run one point and write its record. Returns (id, seconds, errors)."""
    from .chain import run_chain
    from .plots import chain_svgs
    from .results import write_record

    t0 = time.perf_counter()
    res = run_chain(params, stages)
    write_record(res, out, chain_svgs(res), sweep=sweep_meta, commit=commit)
    return params.digest(), time.perf_counter() - t0, res.errors


def run_sweep(sweep: Sweep, out, jobs=1, force=False, log=print, commit=None) -> dict:
    """Run every point not already recorded. Returns counts and failures."""
    from .results import git_commit

    commit = commit or git_commit()
    out = Path(out)
    points = sweep.points()
    have = {p.digest(): _recorded(out, p.digest()) for p in points}
    todo = [p for p in points if force or not set(sweep.stages) <= have[p.digest()][0]]
    meta = {rid: owner or sweep.meta for rid, (_, owner) in have.items()}
    log(f"sweep {sweep.name!r}: {len(points)} points, {len(points) - len(todo)} already "
        f"recorded, running {len(todo)} on {jobs} process(es)")
    done, failed, t0 = 0, {}, time.perf_counter()
    if jobs <= 1:
        results = (run_point(p, out, sweep.stages, meta[p.digest()], commit) for p in todo)
        for rid, secs, errs in results:
            done += 1
            if errs:
                failed[rid] = errs
            log(f"  [{done}/{len(todo)}] {rid} {secs:.1f} s{' ERRORS ' + str(errs) if errs else ''}")
    else:
        with ProcessPoolExecutor(jobs, mp_context=mp.get_context("spawn")) as pool:
            futs = [pool.submit(run_point, p, out, sweep.stages, meta[p.digest()], commit)
                    for p in todo]
            for fut in as_completed(futs):
                rid, secs, errs = fut.result()
                done += 1
                if errs:
                    failed[rid] = errs
                log(f"  [{done}/{len(todo)}] {rid} {secs:.1f} s"
                    f"{' ERRORS ' + str(errs) if errs else ''}")
    log(f"done in {time.perf_counter() - t0:.1f} s; {len(failed)} point(s) with stage errors")
    return dict(points=len(points), ran=done, skipped=len(points) - len(todo), failed=failed)


def prune_sweep(sweep: Sweep, out, log=print) -> list[str]:
    """Remove the records under ``out`` that belong to ``sweep`` (same name) but
    are not among its current points. Returns the removed ids.

    Each record is first renamed to a hidden name, so mugs-web never lists half
    of one, then deleted."""
    out = Path(out)
    keep = {p.digest() for p in sweep.points()}
    removed = []
    if not out.is_dir():
        return removed
    for entry in sorted(out.iterdir()):
        if not (entry.is_dir() and RECORD_ID.match(entry.name)) or entry.name in keep:
            continue
        try:
            meta = json.loads((entry / "outputs.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if (meta.get("sweep") or {}).get("name") != sweep.name:
            continue
        gone = out / f".{entry.name}.pruned"
        shutil.rmtree(gone, ignore_errors=True)
        entry.rename(gone)
        shutil.rmtree(gone)
        removed.append(entry.name)
    log(f"sweep {sweep.name!r}: pruned {len(removed)} record(s) no longer in the sweep")
    return removed
