"""mugs-web: a form for the MUGS chain, run live, results as inline SVG.

Endpoints (ARCHITECTURE.md, mugs-web):
  GET /          form, filled with a catalogue preset: ?tube=<id> (default the
                 W7-X TH1507; ?preset=w7x still works), its inputs marked published,
                 derived or assumed (R21)
  GET /run?...   validate, run the light stages, show plots and the tube's published values;
                 inputs with a complete result record (the presets) come from that
  GET /api/run?  the same run as JSON (scalars, comparison, timings; no SVGs;
                 a non-finite scalar, e.g. an infinite start current, is null)
  GET /about     what MUGS is, the tube list, links to MODEL.md, ARCHITECTURE.md, LICENSE
  GET /validation  MUGS against published values, misses included (mugs.validation)
  GET /healthz   {"status": "ok", "version", "tier", "stages", "busy"}
  GET /robots.txt, /favicon.svg, /favicon.ico
  GET /results   precomputed result records (M5), grouped by sweep
  GET /results/{id}  one record: the same page as a live run, from disk

Runs use GET with query parameters: a run is a read-only computation, the URL
can be shared, and no form-body parser is needed. Configuration from the
environment: APP_TIER, MUGS_RUN_TIMEOUT (s, default 60), MUGS_QUEUE_WAIT (s, 10),
MUGS_RESULTS_DIR (read-only directory of result records; unset: none listed).
MUGS_CONTACT (an e-mail address or a URL for /about; unset: GitHub issues only).
Every request but /healthz logs one JSON "visit" line (visits.py), and every response
carries the headers of security.py. The pages answer HEAD too; /run and /api/run do
not, since a HEAD there would cost a run.
"""

from __future__ import annotations

import asyncio
import logging
import html
import math
import os
import re
from contextlib import asynccontextmanager
from importlib.resources import files
from urllib.parse import urlencode

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.templating import Jinja2Templates

from mugs.chain import STAGES, __version__ as chain_version
from mugs.gun import VOLTAGE_RULES
from mugs.reference import W7X_140GHZ

from . import __version__
from .forms import (CAVITY_FIELDS, GROUPS, LABELS, OUTPUT_FIELDS, PRESETS, W7X_TUBE, RunForm,
                    changed_inputs, gun_rows, input_rows, parse, params_for, preset_form, presets,
                    tube_choices, tube_of)
from .records import RecordIndex
from .runner import Busy, Runner, RunTimeout, complete
from .security import SecurityHeaders, csp_nonce
from .visits import VisitLog

TIER = os.environ.get("APP_TIER", "dev")
REPO = "https://github.com/n8k/MUGS"
templates = Jinja2Templates(directory=str(files("mugs_web") / "templates"))
templates.env.globals.update(tier=TIER, version=__version__, chain_version=chain_version,
                             form_groups=GROUPS, w7x_name=W7X_140GHZ["name"], repo=REPO,
                             csp_nonce=csp_nonce)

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
app.add_middleware(SecurityHeaders)
app.add_middleware(VisitLog)  # one JSON "visit" line per request (visits.py)


def page(path, **kw):
    """A route for GET and HEAD (link checkers and uptime monitors send HEAD)."""
    return app.api_route(path, methods=["GET", "HEAD"], **kw)


def _query(request: Request) -> dict:
    return {k: v for k, v in request.query_params.items() if k != "preset" and v != ""}


# catalogue spec -> (row, {where: MUGS scalar}, scale, unit, format); compared on the
# run page where the catalogue's [<tube>.compare] says (catalogue.references)
PUBLISHED = [
    ("frequency_cold_hz", "Cold-cavity frequency", {"cold": "cavity_frequency_hz"}, 1e-9, "GHz",
     ".3f"),
    ("q_diffractive", "Diffractive Q, cold", {"cold": "cavity_q_diffractive"}, 1, "", ".0f"),
    ("frequency_hz", "Operating frequency",
     {"cold": "cavity_frequency_hz", "point": "sc_frequency_hz"}, 1e-9, "GHz", ".3f"),
    ("q_self_consistent", "Q with the beam", {"point": "sc_q_diffractive"}, 1, "", ".0f"),
    ("efficiency_electronic", "Electronic efficiency",
     {"point": "sc_eta_el", "best": "sc_best_eta_el"}, 1, "", ".3f"),
    ("power_cavity_exit_w", "Power leaving the cavity", {"point": "sc_power_diffracted_w"}, 1e-6,
     "MW", ".3f"),
    ("output_power_w", "Output power", {"point": "out_power_w", "best": "out_best_power_w"}, 1e-6,
     "MW", ".3f"),
    ("power_measured_max_w", "Highest measured output power",
     {"point": "out_power_w", "best": "out_best_power_w"}, 1e-6, "MW", ".3f"),
    ("efficiency_total", "Total efficiency",
     {"point": "out_eta_total", "best": "out_best_eta_total"}, 1, "", ".3f"),
]
AFTER_CONVERTER = {"output_power_w", "power_measured_max_w", "efficiency_total"}
SAME_FIELD_T = 5e-4   # a run counts as made at the published field within this


def variance(mugs: float | None, published: float) -> str:
    """MUGS against the published value, (MUGS - published) / published, as a signed
    percentage; a dash when MUGS has no value or the published one is zero."""
    if mugs is None or not published:
        return "—"
    pct = (mugs - published) / published * 100
    text = f"{pct:+.2f}" if abs(pct) < 1 else f"{pct:+.1f}"
    return ("0.00" if float(text) == 0 else text).replace("-", "−") + " %"


def _scalar(scalars, name) -> float | None:
    """A MUGS result, None where there is none (no steady state is stored as 0)."""
    m = (scalars or {}).get(name)
    return m if m is not None and math.isfinite(m) and m else None


def published_rows(tube, params, scalars, cites, other=None) -> tuple[list[dict], list[dict]]:
    """The catalogue's published results for this tube next to MUGS's, and the
    sources they cite, numbered in order of first use on the page (IEEE style).

    MUGS is compared where the catalogue says: a calculation at the field it was
    made for (no difference if this run is at another), a measurement at MUGS's
    branch maximum, or at its own field where the catalogue has it. A target is shown
    without a difference, and so is every result that the run's changed inputs affect:
    the published value was not made with them. ``other``: the
    scalars of the other pitch-factor reading, for a second difference."""
    from mugs import bibliography, catalogue

    entry, pr = catalogue.entries()[tube], presets()[tube]
    spec, cite, notes = entry.get("specs", {}), entry.get("cite", {}), entry.get("notes", {})
    refs = catalogue.references(tube)
    b_run = params.b_cavity_t
    borrowed_loss = (tube != W7X_TUBE and params.converter_loss > 0
                     and pr.inputs["converter_loss"].kind == catalogue.ASSUMED)
    changed = changed_inputs(params, tube)
    rows, used = [], []
    for key, label, where, scale, unit, fmt in PUBLISHED:
        if key not in spec or key not in refs:
            continue
        ref, extra = refs[key], []
        if ref.cavity:      # an interaction code's power: compared before the converter
            label, where = "Power leaving the cavity", {"point": "sc_power_diffracted_w"}
        target = ref.kind == catalogue.TARGET
        b_pub = ref.b_t or spec["b_cavity_t"]
        same_field = abs(b_run - b_pub) <= SAME_FIELD_T
        at = ref.at or ("best" if "best" in where else "point")
        m, alt = _scalar(scalars, where[at]), _scalar(other, where[at])
        best = _scalar(scalars, "out_best_b_t")
        if at == "cold":
            place = "cold cavity"
        elif at == "best":
            place = "MUGS at its best field" + (f", {best:.3f} T" if best else "")
        else:
            place = f"MUGS at {b_run:g} T"
        differs = [f for f in changed if (f in CAVITY_FIELDS if at == "cold" else
                   f not in OUTPUT_FIELDS or key in AFTER_CONVERTER and not ref.cavity)]
        if differs and (ref.lower_bound or not target):
            diff = alt_diff = "—"
            names = [LABELS[f][0].split(",")[0].split(" (")[0].lstrip("… ") for f in differs]
            extra.append("not compared: this run changes " + ", ".join(names[:4])
                         + (f" and {len(names) - 4} more" if len(names) > 4 else ""))
        elif target:
            diff = alt_diff = "—"
            if ref.lower_bound and m is not None:
                diff = "above" if m >= spec[key] else "below"
        elif at == "point" and not same_field:
            diff = alt_diff = "—"
            extra.append(f"{'measured' if ref.b_t else 'published'} at {b_pub:g} T: run that field to compare")
        else:
            diff, alt_diff = variance(m, spec[key]), variance(alt, spec[key])
            if at == "point" and m is None:
                extra.append("no steady state in MUGS at this field")
        if borrowed_loss and key in AFTER_CONVERTER and not target and not ref.cavity:
            extra.append("MUGS's output uses a stand-in converter loss from another tube; this tube's is not published")
        keys = bibliography.split_keys(cite.get(key, cite.get("*", "")))
        used += [k for k in keys if k not in used]
        rows.append(dict(quantity=label, kind=ref.kind, place=place,
                         mugs="—" if m is None else f"{m * scale:{fmt}} {unit}".strip(),
                         published=("above " if ref.lower_bound else "")
                         + f"{spec[key] * scale:.6g} {unit}".strip(),
                         variance=diff, other_variance=alt_diff,
                         refs=[cites.number(k) for k in keys],
                         note="; ".join([*extra, *([notes[key]] if key in notes else [])])))
    return rows, cites.sources(used)


def _tube_context(values: dict, cites=None) -> dict:
    """What the form and the preset panel need, for the tube named in ``values``.
    ``cites`` numbers the panel's sources together with the rest of the page."""
    from mugs.bibliography import Citations

    tube = values.get("tube")
    pr = presets().get(tube) if tube else None
    cites = cites or Citations()
    rows, input_sources = input_rows(pr, cites) if pr else ([], [])
    rule = VOLTAGE_RULES.get(tube)
    gun_basis = None
    if rule:        # its sources join the panel's list
        gun_basis = cites.link(rule.basis, anchor="input-ref")
        shown = {s["key"] for s in input_sources} | {k for k in cites.numbers if k in rule.basis}
        input_sources = cites.sources(shown)
    return dict(tube=tube, preset=pr, rows=rows, input_sources=input_sources, gun_rule=rule,
                gun_basis=gun_basis,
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


def _hint(request, tube) -> str:
    """``run_hint``, and that the tube's preset opens at once if its record is there."""
    hint = run_hint(request.app.state.runner.typical_seconds)
    rec = _records(request).get(presets()[tube].params.digest()) if tube in presets() else None
    if not complete(rec):
        return hint
    return "The preset as it stands opens at once, from a stored result. With changed inputs: " \
        + hint[0].lower() + hint[1:]


def _form_page(request, form_values, errors=(), status=200):
    return templates.TemplateResponse(
        request, "index.html",
        dict(values=form_values, errors=list(errors), **_tube_context(form_values),
             run_hint=_hint(request, form_values.get("tube"))),
        status_code=status,
    )


@page("/", response_class=HTMLResponse)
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
    runner, idx = request.app.state.runner, _records(request)
    out = await asyncio.to_thread(lambda: runner.stored(params, idx.get(params.digest())))
    if out is None:
        out = await runner.run(params, STAGES)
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
    published, sources = published_rows(values["tube"], out.params, out.scalars, cites,
                                        (other or {}).get("scalars")) \
        if values.get("tube") else ([], [])
    return templates.TemplateResponse(
        request, "run.html",
        dict(values=values, out=out, p=out.params, is_w7x=tube == W7X_TUBE and reading is None,
             base=tube or values.get("tube"),
             api_url="/api/run?" + urlencode(_clean(values)), named_tube=tube, reading=reading,
             other=other, published=published, sources=sources,
             run_hint=_hint(request, values.get("tube")), gun=gun_rows(form, out.params), **ctx),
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
                record=None if rec is None else f"/results/{rec.id}", scalars=s,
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
    from mugs import bibliography

    tube, reading = tube_of(out.params)
    base = tube or form.tube
    cites = bibliography.Citations()
    published, sources = published_rows(base, out.params, out.scalars, cites) if base in presets() \
        else ([], [])
    return dict(
        params=out.params.physics(), preset=out.params.name, digest=out.digest,
        alpha_from_gun=gun_rows(form, out.params),
        tube=dict(id=tube, reading=reading, based_on=base),
        scalars={k: (v if math.isfinite(v) else None) for k, v in out.scalars.items()},
        # this tube's own published values and their sources, and nothing of another tube
        published=[{k: v for k, v in r.items() if k != "other_variance"} for r in published],
        sources=[dict(n=x["n"], key=x["key"], text=_plain(x["html"])) for x in sources],
        comparison=out.comparison if base == W7X_TUBE else [], timings=out.timings,
        errors=out.errors, seconds=out.seconds, cached=out.cached, record=out.record, version=chain_version,
    )


def _plain(markup: str) -> str:
    """A reference's text without its markup."""
    return html.unescape(re.sub(r"<[^>]+>", "", markup))


def _records(request: Request) -> RecordIndex:
    idx = getattr(request.app.state, "records", None)
    if idx is None:
        idx = request.app.state.records = RecordIndex(os.environ.get("MUGS_RESULTS_DIR"))
    return idx


@page("/results", response_class=HTMLResponse)
async def results(request: Request):
    idx = _records(request)
    groups = await asyncio.to_thread(idx.groups)
    return templates.TemplateResponse(request, "results.html",
                                      dict(groups=groups, configured=idx.root is not None))


@page("/results/{rid}", response_class=HTMLResponse)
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
        dict(rec=rec, o=o, out=out, p=rec.params, run_url=run_url, complete=complete(rec),
             is_w7x=tube == W7X_TUBE, base=tube))


def contact(value: str | None) -> dict | None:
    """MUGS_CONTACT as a link: an http(s) URL or an e-mail address, else nothing."""
    value = (value or "").strip()
    if value.startswith(("https://", "http://")):
        return dict(href=value, text=value.split("://", 1)[1].rstrip("/"))
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
        return dict(href=f"mailto:{value}", text=value)
    return None


@page("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse(request, "about.html", dict(
        repo=REPO, contact=contact(os.environ.get("MUGS_CONTACT"))))


def difference(dev: float | None) -> str:
    """A relative difference as a signed percentage; a dash when there is none."""
    return "—" if dev is None else variance(1 + dev, 1.0)


@page("/validation", response_class=HTMLResponse)
async def validation_page(request: Request):
    from mugs import validation
    from mugs.bibliography import Citations

    data = validation.load()
    return templates.TemplateResponse(request, "validation.html", dict(
        v=data, attention=validation.attention(data), cites=Citations(), difference=difference,
        classes=validation.CLASSES, statuses=validation.STATUSES, counts=validation.counts,
        total=validation.counts(validation.rows(data)), all_rows=validation.rows(data)))


# Runs cost a few seconds of the one run slot each, so crawlers stay out of them; only
# production is meant to be indexed.
ROBOTS = "User-agent: *\nDisallow: /run\nDisallow: /api/\n" if TIER == "production" \
    else "User-agent: *\nDisallow: /\n"

# A hollow beam in a cavity cross section: the wall, the ring of guiding centres and
# eight gyrating beamlets. Drawn for MUGS.
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<circle cx="16" cy="16" r="14" fill="#14181d" stroke="#7aaefc" stroke-width="2.5"/>
<g fill="none" stroke="#e8b062" stroke-width="2">%s</g></svg>""" % "".join(
    f'<circle cx="{16 + 7.5 * math.cos(k * math.pi / 4):.2f}" '
    f'cy="{16 + 7.5 * math.sin(k * math.pi / 4):.2f}" r="2"/>' for k in range(8))


@page("/robots.txt", response_class=PlainTextResponse)
async def robots():
    return ROBOTS


@page("/favicon.svg")
@page("/favicon.ico")
async def favicon():
    return Response(FAVICON, media_type="image/svg+xml",
                    headers={"cache-control": "public, max-age=86400"})


@page("/healthz")
async def healthz(request: Request):
    return dict(status="ok", version=__version__, chain=chain_version, tier=TIER,
                stages=list(STAGES), busy=request.app.state.runner.busy)
