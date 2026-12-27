"""Run the chain in a child process: one at a time, with a hard timeout, cached.
Inputs with a complete result record (every catalogue preset, once the tier's sweeps
have run) are answered from it instead (``Runner.stored``).

The child does the physics and renders the SVGs, so a stuck or slow run can be
killed without touching the web server, and the server's event loop (and
/healthz) stays responsive while it runs. A forkserver with mugs preloaded
makes each child start in milliseconds instead of re-importing SciPy.
"""

from __future__ import annotations

import asyncio
import json
import logging
import math
import multiprocessing as mp
import time
from collections import OrderedDict, deque
from statistics import median
from dataclasses import dataclass, field

from mugs.chain import STAGES, GyrotronParams

log = logging.getLogger("mugs_web.run")


class Busy(Exception):
    """Another run holds the slot for longer than the queue wait."""


class RunTimeout(Exception):
    pass


@dataclass
class RunOutput:
    params: GyrotronParams
    digest: str
    scalars: dict
    comparison: list
    svgs: dict
    timings: dict
    errors: dict
    seconds: float
    cached: bool = False
    stages: list = field(default_factory=list)
    record: str | None = None    # id of the stored record this came from, instead of a run
    created: str = ""            # when that record was computed


def _child(params, stages, conn):
    """Runs in the child process: chain + comparison + SVGs -> plain data."""
    try:
        from mugs.chain import run_chain, w7x_comparison
        from mugs.plots import chain_svgs

        import time

        res = run_chain(params, stages)
        t0 = time.perf_counter()
        svgs = chain_svgs(res)
        timings = {**res.timings, "plots": time.perf_counter() - t0}  # not a stage
        out = dict(scalars=res.scalars, comparison=w7x_comparison(res),
                   svgs=svgs, timings=timings, errors=res.errors)
        conn.send(("ok", out))
    except BaseException as exc:  # noqa: BLE001 - sent to the parent, which reports it
        conn.send(("error", f"{type(exc).__name__}: {exc}"))
    finally:
        conn.close()


def _noop():
    pass


def complete(rec) -> bool:
    """Whether a result record has everything a run page shows: every stage, no errors."""
    return rec is not None and not rec.outputs.get("errors") \
        and set(STAGES) <= set(rec.outputs.get("stages", []))


class Runner:
    def __init__(self, timeout=60.0, queue_wait=10.0, cache_size=32, start_method="forkserver"):
        self.timeout = timeout
        self.queue_wait = queue_wait
        self.cache_size = cache_size
        self._cache: OrderedDict[str, RunOutput] = OrderedDict()
        self._slot = asyncio.Semaphore(1)
        self._recent: deque[float] = deque(maxlen=20)  # seconds of recent fresh, successful runs
        self._ctx = mp.get_context(start_method)
        if start_method == "forkserver":
            self._ctx.set_forkserver_preload(["mugs_web.preload"])

    def warm(self) -> None:
        """Start the forkserver (and its preload) now, by running one empty child.

        Otherwise the first run after a restart pays for it: about 1 s here,
        several seconds on a slow host such as the Pi. Called in the background at app start-up.
        """
        proc = self._ctx.Process(target=_noop, daemon=True)
        proc.start()
        proc.join(120)

    @property
    def typical_seconds(self) -> float | None:
        """Median duration of the recent fresh, successful runs on this server.

        None until a run has completed, so the page never states a time that
        was not measured here (runs got much faster when mugs-web moved from
        the Pi to the EliteDesk).
        """
        return median(self._recent) if self._recent else None

    @property
    def busy(self) -> bool:
        return self._slot.locked()

    def _run_blocking(self, params, stages) -> dict:
        parent, child = self._ctx.Pipe(duplex=False)
        proc = self._ctx.Process(target=_child, args=(params, stages, child), daemon=True)
        proc.start()
        child.close()
        try:
            if not parent.poll(self.timeout):
                raise RunTimeout(f"the run took longer than {self.timeout:.0f} s and was stopped")
            status, payload = parent.recv()
        except EOFError:
            status, payload = "error", f"the run process exited (code {proc.exitcode})"
        finally:
            parent.close()
            if proc.is_alive():
                proc.terminate()
            proc.join(5)
            if proc.is_alive():
                proc.kill()
                proc.join()
        if status != "ok":
            raise RuntimeError(payload)
        return payload

    async def run(self, params: GyrotronParams, stages=STAGES) -> RunOutput:
        key = f"{params.digest()}:{','.join(stages)}"
        t0 = time.perf_counter()
        hit = self._cache.get(key)
        if hit is not None:
            self._cache.move_to_end(key)
            out = RunOutput(**{**hit.__dict__, "cached": True, "params": params})
            self._log(params, stages, time.perf_counter() - t0, "hit", "ok")
            return out
        try:
            await asyncio.wait_for(self._slot.acquire(), self.queue_wait)
        except TimeoutError:
            self._log(params, stages, time.perf_counter() - t0, "miss", "busy")
            raise Busy("another run is in progress; try again in a moment") from None
        outcome = "error"
        try:
            payload = await asyncio.to_thread(self._run_blocking, params, list(stages))
            outcome = "ok" if not payload["errors"] else "stage-error"
        except RunTimeout:
            outcome = "timeout"
            raise
        finally:
            self._slot.release()
            self._log(params, stages, time.perf_counter() - t0, "miss", outcome)
        out = RunOutput(params=params, digest=params.digest(), seconds=time.perf_counter() - t0,
                        stages=list(stages), **payload)
        if outcome == "ok":
            self._recent.append(out.seconds)
        self._cache[key] = out
        while len(self._cache) > self.cache_size:
            self._cache.popitem(last=False)
        return out

    def stored(self, params: GyrotronParams, rec) -> RunOutput | None:
        """The result record ``rec`` as a run's output, or None if it is not a complete,
        error-free run of ``params`` (then the caller runs them). Takes no run slot."""
        t0 = time.perf_counter()
        try:
            o = rec.outputs
            if rec.id != params.digest() or not complete(rec):
                return None
            out = RunOutput(
                params=params, digest=rec.id, svgs=rec.svgs(), timings=o["timings"], errors={},
                scalars={k: (math.inf if v is None else v) for k, v in rec.scalars.items()},
                comparison=o["comparison"], seconds=sum(o["timings"].values()), cached=True,
                stages=list(o["stages"]), record=rec.id, created=o["created"])
        except (OSError, KeyError, TypeError, AttributeError):   # e.g. pruned meanwhile
            return None
        if set(out.svgs) != set(o["plots"]):
            return None
        self._log(params, STAGES, time.perf_counter() - t0, "stored", "ok")
        return out

    @staticmethod
    def _log(params, stages, seconds, cache, outcome):
        log.info(json.dumps(dict(event="run", params=params.digest(), stages=list(stages),
                                 seconds=round(seconds, 3), cache=cache, outcome=outcome)))
