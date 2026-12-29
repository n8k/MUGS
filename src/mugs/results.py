"""Result records: a ChainResult on disk, for batch runs and mugs-web (M5).

A record is a directory ``<root>/<id>/`` (ARCHITECTURE.md, Data):

  params.toml   the GyrotronParams (flat TOML, SI units)
  outputs.json  scalars, timings, errors, the W7-X comparison rows (that tube only), plot names,
                provenance (chain version, MUGS git commit, UTC time, host) and,
                for a sweep point, the sweep's name and axes
  arrays.npz    the stage arrays (profiles, curves)
  <plot>.svg    the plots, as mugs-web shows them

``<id>`` is ``GyrotronParams.digest()``: a hash of the physical inputs and the
chain version, so running the same inputs again (same version) rewrites the
same record, and records of different versions never collide.

Records are written by the batch host (``python -m mugs``) and read by mugs-web
from a read-only directory. Writing is atomic per record (a temporary
directory renamed into place), so a reader never sees half a record.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import socket
import subprocess
import tempfile
import tomllib
from dataclasses import dataclass, fields
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .catalogue import tube_of
from .chain import ChainResult, GyrotronParams, w7x_comparison

RECORD_ID = re.compile(r"^[0-9a-f]{16}$")
FORMAT = 1  # bump when the layout changes incompatibly


# --------------------------------------------------------------------------- #
# Parameters as TOML
# --------------------------------------------------------------------------- #
def params_to_toml(p: GyrotronParams) -> str:
    lines = ["# MUGS GyrotronParams (SI units)"]
    for f in fields(p):
        v = getattr(p, f.name)
        if v is None:
            continue                      # optional input left unset
        if f.name == "cavity_profile_m":
            pts = ", ".join(f"[{float(z)!r}, {float(r)!r}]" for z, r in v)
            lines.append(f"{f.name} = [{pts}]")
        elif isinstance(v, str):
            lines.append(f"{f.name} = {json.dumps(v)}")
        elif isinstance(v, bool):
            raise TypeError(f"{f.name}: booleans are not parameters")
        elif isinstance(v, int):
            lines.append(f"{f.name} = {v}")
        else:
            lines.append(f"{f.name} = {float(v)!r}")
    return "\n".join(lines) + "\n"


def params_from_dict(data: dict, base: GyrotronParams | None = None) -> GyrotronParams:
    """GyrotronParams from a flat dict (unknown keys rejected, ints kept int)."""
    base = base or GyrotronParams()
    known = {f.name: f for f in fields(GyrotronParams)}
    unknown = set(data) - set(known)
    if unknown:
        raise ValueError(f"unknown parameter(s): {', '.join(sorted(unknown))}")
    values = {}
    for k, v in data.items():
        current = getattr(base, k)
        if k == "cavity_profile_m":
            values[k] = None if v is None else tuple((float(z), float(r)) for z, r in v)
        elif isinstance(current, str):
            values[k] = str(v)
        elif isinstance(current, int):
            if float(v) != int(v):
                raise ValueError(f"{k} must be an integer, got {v!r}")
            values[k] = int(v)
        else:
            values[k] = float(v)
    return GyrotronParams(**{**{f: getattr(base, f) for f in known}, **values})


def params_from_toml(text: str, base: GyrotronParams | None = None) -> GyrotronParams:
    return params_from_dict(tomllib.loads(text), base)


# --------------------------------------------------------------------------- #
# Provenance
# --------------------------------------------------------------------------- #
def git_commit() -> str:
    """The MUGS commit: $MUGS_GIT_COMMIT (set by the flake's CLI), else the
    checkout this module runs from (with "-dirty" for local changes), else
    "unknown"."""
    env = os.environ.get("MUGS_GIT_COMMIT")
    if env:
        return env
    here = Path(__file__).resolve().parent
    try:
        rev = subprocess.run(["git", "-C", str(here), "rev-parse", "HEAD"], capture_output=True,
                             text=True, timeout=5, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(here), "status", "--porcelain", "--", "."],
                               capture_output=True, text=True, timeout=5).stdout.strip()
        return rev + ("-dirty" if dirty else "")
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _finite_or_none(v):
    if isinstance(v, float) and not math.isfinite(v):
        return None
    return v


# --------------------------------------------------------------------------- #
# Writing and reading
# --------------------------------------------------------------------------- #
def write_record(res: ChainResult, root, svgs: dict | None = None, sweep: dict | None = None,
                 commit: str | None = None, rid: str | None = None) -> Path:
    """Write ``res`` as ``<root>/<id>/`` and return that path.

    svgs: name -> SVG text (``plots.chain_svgs(res)``); None renders them here.
    sweep: {"name": ..., "axes": [param names]} for a sweep point.
    rid: the record id (default the parameters' digest; a time-dependent run
    adds its settings, ``timedep.RunSpec.digest``).
    An existing record with the same id is replaced.
    """
    if svgs is None:
        from .plots import chain_svgs

        svgs = chain_svgs(res)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    rid = rid or res.params.digest()
    outputs = dict(
        format=FORMAT,
        id=rid,
        name=res.params.name,
        chain_version=res.version,
        mugs_commit=commit or git_commit(),
        created=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        host=socket.gethostname(),
        sweep=sweep,
        stages=res.stages,
        scalars={k: _finite_or_none(float(v)) for k, v in res.scalars.items()},
        timings=res.timings,
        errors=res.errors,
        comparison=w7x_comparison(res) if tube_of(res.params)[0] == "th1507" else [],
        plots=list(svgs),
    )
    tmp = Path(tempfile.mkdtemp(prefix=f".{rid}.", dir=root))
    try:
        (tmp / "params.toml").write_text(params_to_toml(res.params), encoding="utf-8")
        (tmp / "outputs.json").write_text(json.dumps(outputs, indent=1), encoding="utf-8")
        np.savez_compressed(tmp / "arrays.npz", **{k: np.asarray(v) for k, v in res.arrays.items()})
        for name, text in svgs.items():
            (tmp / f"{name}.svg").write_text(text, encoding="utf-8")
        os.chmod(tmp, 0o755)
        final = root / rid
        # Another writer (a parallel worker) may write the same record meanwhile:
        # retry the swap; if it keeps losing, the other writer's record stands.
        for _ in range(20):
            old = None
            try:
                if final.exists():
                    old = Path(tempfile.mkdtemp(prefix=f".{rid}.old.", dir=root))
                    old.rmdir()
                    final.rename(old)
                tmp.rename(final)
                break
            except OSError:
                continue
            finally:
                if old is not None:
                    shutil.rmtree(old, ignore_errors=True)
        else:
            if not final.exists():
                raise OSError(f"could not write record {rid}")
            shutil.rmtree(tmp, ignore_errors=True)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return final


@dataclass(frozen=True)
class Record:
    id: str
    path: Path
    params: GyrotronParams
    outputs: dict

    @property
    def scalars(self) -> dict:
        return self.outputs.get("scalars", {})

    def svgs(self) -> dict:
        """name -> SVG text, in the order the plots were made."""
        out = {}
        for name in self.outputs.get("plots", []):
            f = self.path / f"{name}.svg"
            if f.is_file():
                out[name] = f.read_text(encoding="utf-8")
        return out

    def arrays(self) -> dict:
        with np.load(self.path / "arrays.npz") as z:
            return {k: z[k] for k in z.files}


def record_path(root, rid: str) -> Path:
    """The directory of record ``rid`` under ``root``; ValueError for a malformed id."""
    if not RECORD_ID.match(rid or ""):
        raise ValueError("not a record id")
    return Path(root) / rid


def read_record(root, rid: str) -> Record:
    path = record_path(root, rid)
    outputs = json.loads((path / "outputs.json").read_text(encoding="utf-8"))
    params = params_from_toml((path / "params.toml").read_text(encoding="utf-8"))
    return Record(rid, path, params, outputs)


def list_records(root) -> list[Record]:
    """All readable records under ``root``, newest first. Unreadable or
    half-written entries (and anything that is not a record id) are skipped."""
    root = Path(root)
    if not root.is_dir():
        return []
    out = []
    for entry in os.scandir(root):
        if not (entry.is_dir() and RECORD_ID.match(entry.name)):
            continue
        try:
            out.append(read_record(root, entry.name))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return sorted(out, key=lambda r: r.outputs.get("created", ""), reverse=True)
