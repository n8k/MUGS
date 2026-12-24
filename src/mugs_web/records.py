"""Read-only access to the result records directory for mugs-web (M5).

Records are written on the batch host and copied (rsync) into a directory that
is mounted read-only into the container. The index re-reads a record only when
its outputs.json changes, so listing hundreds of records stays cheap.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from mugs.results import RECORD_ID, Record, read_record

# Key outputs shown in the tables, in this order: (scalar, heading, format, scale)
COLUMNS = [
    ("sc_frequency_hz", "f SC [GHz]", "%.3f", 1e-9),
    ("sc_q_diffractive", "Q SC", "%.0f", 1),
    ("sc_eta_el", "η_el SC", "%.3f", 1),
    ("sc_power_rf_w", "P SC [MW]", "%.2f", 1e-6),
    ("out_power_w", "P out [MW]", "%.2f", 1e-6),
    ("out_eta_total", "η total", "%.3f", 1),
    ("cavity_frequency_hz", "f [GHz]", "%.3f", 1e-9),
    ("cavity_q_diffractive", "Q_D", "%.0f", 1),
    ("eta_el", "η_el at B", "%.3f", 1),
    ("rf_power_w", "P at B [MW]", "%.2f", 1e-6),
    ("start_current_a", "I_ST at B [A]", "%.0f", 1),
    ("sc_start_current_a", "I_ST SC [A]", "%.0f", 1),
    ("best_eta_el", "best η_el", "%.3f", 1),
    ("best_eta_el_b_t", "at B [T]", "%.3f", 1),
]


@dataclass
class Group:
    name: str                  # sweep name, or "" for single runs
    axes: list                 # swept parameter names
    records: list = field(default_factory=list)

    @property
    def columns(self):
        have = {k for r in self.records for k in r.scalars}
        return [c for c in COLUMNS if c[0] in have]


class RecordIndex:
    def __init__(self, root):
        self.root = Path(root) if root else None
        self._cache: dict[str, tuple[float, Record]] = {}

    def _load(self, rid):
        path = self.root / rid / "outputs.json"
        try:
            mtime = path.stat().st_mtime
        except OSError:
            self._cache.pop(rid, None)
            return None
        hit = self._cache.get(rid)
        if hit and hit[0] == mtime:
            return hit[1]
        try:
            rec = read_record(self.root, rid)
        except (OSError, ValueError, KeyError, TypeError):
            return None
        self._cache[rid] = (mtime, rec)
        return rec

    def all(self) -> list[Record]:
        if self.root is None or not self.root.is_dir():
            return []
        ids = [e.name for e in os.scandir(self.root) if e.is_dir() and RECORD_ID.match(e.name)]
        for gone in set(self._cache) - set(ids):
            del self._cache[gone]
        recs = [r for r in map(self._load, ids) if r is not None]
        return sorted(recs, key=lambda r: r.outputs.get("created", ""), reverse=True)

    def get(self, rid) -> Record | None:
        if self.root is None or not RECORD_ID.match(rid or ""):
            return None
        return self._load(rid)

    def groups(self) -> list[Group]:
        """Sweeps (points sorted by their axes), then single runs (newest first)."""
        sweeps: dict[str, Group] = {}
        singles = Group("", [])
        for r in self.all():
            meta = r.outputs.get("sweep") or {}
            if meta.get("name"):
                g = sweeps.setdefault(meta["name"], Group(meta["name"], list(meta.get("axes", []))))
                g.records.append(r)
            else:
                singles.records.append(r)
        for g in sweeps.values():
            g.records.sort(key=lambda r: tuple(getattr(r.params, a) for a in g.axes)
                           if g.axes else (r.params.name,))
        out = sorted(sweeps.values(), key=lambda g: g.name)
        return out + ([singles] if singles.records else [])
