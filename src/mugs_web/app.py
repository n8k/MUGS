"""mugs-web: a form for the MUGS chain, run live, results as inline SVG.

Endpoints (ARCHITECTURE.md, mugs-web):
  GET /          form, filled with the W7-X preset (or ?preset=w7x)
  GET /run?...   validate, run the light stages, show plots and the W7-X comparison
  GET /api/run?  the same run as JSON (scalars, comparison, timings; no SVGs;
                 a non-finite scalar, e.g. an infinite start current, is null)
  GET /healthz   {"status": "ok", "version", "tier", "stages", "busy"}
  GET /results   precomputed result records (M5), grouped by sweep
  GET /results/{id}  one record: the same page as a live run, from disk

Runs use GET with query parameters: a run is a read-only computation, the URL
can be shared, and no form-body parser is needed. Configuration from the
environment: APP_TIER, MUGS_RUN_TIMEOUT (s, default 60), MUGS_QUEUE_WAIT (s, 10),
MUGS_RESULTS_DIR (read-only directory of result records; unset: none listed).
"""

from __future__ import annotations

import asyncio
import logging
import math
import os
from contextlib import asynccontextmanager
from importlib.resources import files
from urllib.parse import urlencode

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from mugs.chain import STAGES, __version__ as chain_version
from mugs.reference import W7X_140GHZ

from . import __version__
from .forms import GROUPS, PRESETS, RunForm, parse, params_for, preset_form
from .records import RecordIndex
from .runner import Busy, Runner, RunTimeout

TIER = os.environ.get("APP_TIER", "dev")
templates = Jinja2Templates(directory=str(files("mugs_web") / "templates"))
templates.env.globals.update(tier=TIER, version=__version__, chain_version=chain_version,
                             groups=GROUPS, w7x_name=W7X_140GHZ["name"])

logging.basicConfig(level=logging.INFO, format="%(message)s")


def make_runner() -> Runner:
    return Runner(timeout=float(os.environ.get("MUGS_RUN_TIMEOUT", "60")),
                  queue_wait=float(os.environ.get("MUGS_QUEUE_WAIT", "10")))


@asynccontextmanager
async def lifespan(app: FastAPI):
    if getattr(app.state, "runner", None) is None:
        app.state.runner = make_runner()
    # warm the run forkserver in the background; /healthz answers meanwhile
    warm = asyncio.create_task(asyncio.to_thread(app.state.runner.warm))
    yield
    await warm


app = FastAPI(title="mugs-web", version=__version__, lifespan=lifespan, docs_url=None,
              redoc_url=None, openapi_url=None)


def _query(request: Request) -> dict:
    return {k: v for k, v in request.query_params.items() if k != "preset"}


def run_hint(typical: float | None) -> str:
    """The sentence under the Run button, with a time measured on this server."""
    if typical is None:
        return "Results of previous runs are cached."
    if typical < 1.5:
        return "A run takes about a second, and results of previous runs are cached."
    if typical < 10:
        return f"A run takes about {round(typical)} seconds, and results of previous runs are cached."
    low, high = 5 * int(typical // 5), 5 * int(typical // 5) + 10
    return f"A run takes about {low}–{high} seconds, and results of previous runs are cached."


def _form_page(request, form_values, errors=(), status=200):
    return templates.TemplateResponse(
        request, "index.html",
        dict(values=form_values, errors=list(errors), presets=list(PRESETS),
             run_hint=run_hint(request.app.state.runner.typical_seconds)),
        status_code=status,
    )


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, preset: str = "w7x"):
    if preset not in PRESETS:
        preset = "w7x"
    return _form_page(request, preset_form(preset).model_dump())


async def _run(request: Request):
    form, errors = parse(_query(request))
    if form is None:
        return None, None, errors
    params = params_for(form)
    out = await request.app.state.runner.run(params, STAGES)
    return form, out, []


@app.get("/run", response_class=HTMLResponse)
async def run(request: Request):
    try:
        form, out, errors = await _run(request)
    except Busy as exc:
        return _form_page(request, _query(request), [("server", str(exc))], status=503)
    except RunTimeout as exc:
        return _form_page(request, _query(request), [("run", str(exc))], status=504)
    except RuntimeError as exc:
        return _form_page(request, _query(request), [("run", str(exc))], status=500)
    if form is None:
        return _form_page(request, _query(request), errors, status=422)
    values = form.model_dump()
    return templates.TemplateResponse(
        request, "run.html",
        dict(values=values, out=out, p=out.params, is_w7x=out.params.name == W7X_140GHZ["name"],
             api_url="/api/run?" + urlencode(values),
             run_hint=run_hint(request.app.state.runner.typical_seconds)),
    )


@app.get("/api/run")
async def api_run(request: Request):
    try:
        form, out, errors = await _run(request)
    except Busy as exc:
        return JSONResponse({"error": str(exc)}, status_code=503)
    except RunTimeout as exc:
        return JSONResponse({"error": str(exc)}, status_code=504)
    except RuntimeError as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)
    if form is None:
        return JSONResponse({"errors": [dict(field=f, message=m) for f, m in errors]},
                            status_code=422)
    return dict(
        params=out.params.physics(), preset=out.params.name, digest=out.digest,
        scalars={k: (v if math.isfinite(v) else None) for k, v in out.scalars.items()}, comparison=out.comparison, timings=out.timings,
        errors=out.errors, seconds=out.seconds, cached=out.cached, version=chain_version,
    )


def _records(request: Request) -> RecordIndex:
    idx = getattr(request.app.state, "records", None)
    if idx is None:
        idx = request.app.state.records = RecordIndex(os.environ.get("MUGS_RESULTS_DIR"))
    return idx


@app.get("/results", response_class=HTMLResponse)
async def results(request: Request):
    idx = _records(request)
    groups = await asyncio.to_thread(idx.groups)
    return templates.TemplateResponse(request, "results.html",
                                      dict(groups=groups, configured=idx.root is not None))


@app.get("/results/{rid}", response_class=HTMLResponse)
async def result_record(request: Request, rid: str):
    idx = _records(request)
    rec = await asyncio.to_thread(idx.get, rid)
    if rec is None:
        return templates.TemplateResponse(request, "results.html",
                                          dict(groups=[], configured=idx.root is not None,
                                               missing=rid), status_code=404)
    o = rec.outputs
    out = dict(scalars={k: (math.inf if v is None else v) for k, v in rec.scalars.items()},
               comparison=o.get("comparison", []), svgs=await asyncio.to_thread(rec.svgs),
               timings=o.get("timings", {}), errors=o.get("errors", {}))
    try:
        run_url = "/run?" + urlencode(RunForm.from_params(rec.params).model_dump())
    except ValueError:  # outside the form's bounds: batch only
        run_url = None
    return templates.TemplateResponse(
        request, "record.html",
        dict(rec=rec, o=o, out=out, p=rec.params, run_url=run_url,
             is_w7x=rec.params.name == W7X_140GHZ["name"]))


@app.get("/healthz")
async def healthz(request: Request):
    return dict(status="ok", version=__version__, chain=chain_version, tier=TIER,
                stages=list(STAGES), busy=request.app.state.runner.busy)
