"""mugs-web: a form for the MUGS chain, run live, results as inline SVG.

Endpoints (ARCHITECTURE.md, mugs-web):
  GET /          form, filled with a catalogue preset: ?tube=<id> (default the
                 W7-X TH1507; ?preset=w7x still works), its inputs marked published,
                 derived or assumed (R21)
  GET /run?...   validate, run the light stages, show plots and the W7-X comparison
  GET /api/run?  the same run as JSON (scalars, comparison, timings; no SVGs;
                 a non-finite scalar, e.g. an infinite start current, is null)
  GET /about     what MUGS is, the tube list, links to MODEL.md, ARCHITECTURE.md, LICENSE
  GET /healthz   {"status": "ok", "version", "tier", "stages", "busy"}
  GET /results   precomputed result records (M5), grouped by sweep
  GET /results/{id}  one record: the same page as a live run, from disk

Runs use GET with query parameters: a run is a read-only computation, the URL
can be shared, and no form-body parser is needed. Configuration from the
environment: APP_TIER, MUGS_RUN_TIMEOUT (s, default 60), MUGS_QUEUE_WAIT (s, 10),
MUGS_RESULTS_DIR (read-only directory of result records; unset: none listed).
Every request but /healthz logs one JSON "visit" line (visits.py).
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
from .forms import (GROUPS, PRESETS, W7X_TUBE, RunForm, input_rows, parse, params_for,
                    preset_form, presets, tube_choices, tube_of)
from .records import RecordIndex
from .runner import Busy, Runner, RunTimeout
from .visits import VisitLog

TIER = os.environ.get("APP_TIER", "dev")
REPO = "https://github.com/n8k/MUGS"
templates = Jinja2Templates(directory=str(files("mugs_web") / "templates"))
templates.env.globals.update(tier=TIER, version=__version__, chain_version=chain_version,
                             form_groups=GROUPS, w7x_name=W7X_140GHZ["name"], repo=REPO)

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
app.add_middleware(VisitLog)  # one JSON "visit" line per request (visits.py)


def _query(request: Request) -> dict:
    return {k: v for k, v in request.query_params.items() if k != "preset" and v != ""}


# catalogue spec -> (row, MUGS scalar, scale, unit); compared on the run page
PUBLISHED = [
    ("frequency_cold_hz", "Cold-cavity frequency", "cavity_frequency_hz", 1e-9, "GHz", ".3f"),
    ("q_diffractive", "Diffractive Q, cold", "cavity_q_diffractive", 1, "", ".0f"),
    ("frequency_hz", "Operating frequency", "sc_frequency_hz", 1e-9, "GHz", ".3f"),
    ("q_self_consistent", "Q with the beam", "sc_q_diffractive", 1, "", ".0f"),
    ("efficiency_electronic", "Electronic efficiency (MUGS: branch maximum)", "sc_best_eta_el", 1,
     "", ".3f"),
    ("output_power_w", "Output power (MUGS: branch maximum)", "out_best_power_w", 1e-6, "MW", ".3f"),
    ("power_measured_max_w", "Highest measured output power (MUGS: branch maximum)",
     "out_best_power_w", 1e-6, "MW", ".3f"),
    ("efficiency_total", "Total efficiency (MUGS: branch maximum)", "out_best_eta_total", 1, "",
     ".3f"),
]


def variance(mugs: float | None, published: float) -> str:
    """MUGS against the published value, (MUGS - published) / published, as a signed
    percentage; a dash when MUGS has no value or the published one is zero."""
    if mugs is None or not published:
        return "—"
    pct = (mugs - published) / published * 100
    text = f"{pct:+.2f}" if abs(pct) < 1 else f"{pct:+.1f}"
    return ("0.00" if float(text) == 0 else text).replace("-", "−") + " %"


def published_rows(tube, scalars, cites) -> tuple[list[dict], list[dict]]:
    """The catalogue's published results for this tube next to MUGS's, and the
    sources they cite, numbered in order of first use on the page (IEEE style)."""
    from mugs import bibliography, catalogue

    entry = catalogue.entries()[tube]
    spec, cite, notes = entry.get("specs", {}), entry.get("cite", {}), entry.get("notes", {})
    rows, used = [], []
    for key, label, out, scale, unit, fmt in PUBLISHED:
        if key not in spec:
            continue
        m = scalars.get(out)
        if m is None or not math.isfinite(m) or (out.startswith("sc_") and not m):
            m = None
        keys = bibliography.split_keys(cite.get(key, cite.get("*", "")))
        used += [k for k in keys if k not in used]
        refs = [cites.number(k) for k in keys]
        rows.append(dict(quantity=label,
                         mugs="—" if m is None else f"{m * scale:{fmt}} {unit}".strip(),
                         published=f"{spec[key] * scale:.6g} {unit}".strip(),
                         variance=variance(m, spec[key]), refs=refs, note=notes.get(key, "")))
    return rows, cites.sources(used)


def _tube_context(values: dict, cites=None) -> dict:
    """What the form and the preset panel need, for the tube named in ``values``.
    ``cites`` numbers the panel's sources together with the rest of the page."""
    from mugs.bibliography import Citations

    tube = values.get("tube")
    pr = presets().get(tube) if tube else None
    cites = cites or Citations()
    rows, input_sources = input_rows(pr, cites) if pr else ([], [])
    return dict(tube=tube, preset=pr, rows=rows, input_sources=input_sources,
                choices=tube_choices(),
                coaxial=values.get("insert_radius_mm") is not None,
                profile=pr is not None and pr.params.cavity_profile_m is not None)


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
        dict(values=form_values, errors=list(errors), **_tube_context(form_values),
             run_hint=run_hint(request.app.state.runner.typical_seconds)),
        status_code=status,
    )


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, tube: str | None = None, preset: str | None = None):
    tube = tube or PRESETS.get(preset or "", W7X_TUBE)
    if tube not in presets():
        tube = W7X_TUBE
    return _form_page(request, preset_form(tube).model_dump())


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
    from mugs.bibliography import Citations

    values = form.model_dump()
    cites = Citations()
    published, sources = published_rows(values.get("tube"), out.scalars, cites) \
        if values.get("tube") else ([], [])
    ctx = _tube_context(values, cites)
    tube, reading = tube_of(out.params)
    other = None
    if tube is not None:
        pr = presets()[tube]
        if reading is None and pr.alternatives:
            other = _other_reading(request, tube, "alpha_before_depression")
        elif reading is not None:
            other = dict(back=True, url="/run?" + urlencode(_clean(
                RunForm.from_params(pr.params, tube).model_dump())))
    return templates.TemplateResponse(
        request, "run.html",
        dict(values=values, out=out, p=out.params, is_w7x=out.params.name == W7X_140GHZ["name"],
             api_url="/api/run?" + urlencode(_clean(values)), named_tube=tube, reading=reading,
             other=other, published=published, sources=sources,
             run_hint=run_hint(request.app.state.runner.typical_seconds), **ctx),
    )


def _clean(values: dict) -> dict:
    """Query values without the empty optional fields."""
    return {k: v for k, v in values.items() if v is not None}


def _other_reading(request, tube, key) -> dict:
    """The other pitch-factor reading (R20): its result record if the catalogue
    sweep has one, and the live-run link either way."""
    alt = presets()[tube].alternatives[key]
    rec = _records(request).get(alt.digest())
    s = rec.scalars if rec is not None else None
    return dict(back=False, alpha=alt.alpha, depression_kv=alt.depression_v / 1e3,
                url="/run?" + urlencode(_clean(RunForm.from_params(alt, tube).model_dump())),
                record=None if rec is None else f"/results/{rec.id}",
                power_w=None if s is None else s.get("out_best_power_w"),
                power_rf_w=None if s is None else s.get("sc_best_power_w"),
                eta_el=None if s is None else s.get("sc_best_eta_el"))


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
        tube=dict(zip(("id", "reading"), tube_of(out.params), strict=True)),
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
    tube, _ = tube_of(rec.params)
    try:
        if tube is None and (rec.params.insert_radius_m is not None
                             or rec.params.cavity_profile_m is not None):
            raise ValueError("not a catalogue tube: the form cannot hold this cavity")
        run_url = "/run?" + urlencode(_clean(RunForm.from_params(rec.params, tube).model_dump()))
    except ValueError:  # outside the form's bounds: batch only
        run_url = None
    return templates.TemplateResponse(
        request, "record.html",
        dict(rec=rec, o=o, out=out, p=rec.params, run_url=run_url,
             is_w7x=rec.params.name == W7X_140GHZ["name"]))


@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse(request, "about.html", dict(repo=REPO))


@app.get("/healthz")
async def healthz(request: Request):
    return dict(status="ok", version=__version__, chain=chain_version, tier=TIER,
                stages=list(STAGES), busy=request.app.state.runner.busy)
