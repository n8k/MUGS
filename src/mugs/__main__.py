"""Command line for batch runs (M5).

    python -m mugs run   [--tube ID] [--params FILE.toml] [--set NAME=VALUE ...] --out DIR
    python -m mugs sweep SWEEP.toml [...] --out DIR [--jobs N] [--force] [--prune] [--dry-run]
    python -m mugs list  DIR
    python -m mugs validate [--jobs N] [--sensitivity | --check | --write [--accept REASON] [--no-bump REASON]]
    python -m mugs timedep RUN.toml [...] --out DIR [--jobs N] [--force] [--prune]

`run` starts from the W7-X preset (or the catalogue preset --tube, R20), applies
the TOML file and then each --set,
runs the chain and writes one result record (``mugs.results``). `sweep` runs a
sweep file (``mugs.sweep``) or several; --prune then removes that sweep's
records that are no longer among its points (an older chain version). `list`
prints the records in a directory. `validate` runs the measured W7-X operating
points (``mugs.validate``) and prints MUGS against them; --write instead recomputes
the numbers of mugs-web's /validation page (``mugs.validation``), and --check
compares them with the stored ones, as CI does. `timedep` runs
time-dependent run files (``mugs.timedep``, M8 P2), one record each, skipping
those already recorded unless --force.
With the flake: ``nix run .#mugs-cli -- sweep ...`` (records the git commit).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _cmd_run(args) -> int:
    from .chain import STAGES, run_chain, w7x_params
    from .plots import chain_svgs
    from .results import params_from_dict, params_from_toml, write_record

    if args.tube:
        from .catalogue import Incomplete, preset

        try:
            p = preset(args.tube).params
        except (KeyError, Incomplete) as exc:
            raise SystemExit(str(exc).strip('"')) from None
    else:
        p = w7x_params()
    if args.params:
        p = params_from_toml(Path(args.params).read_text(encoding="utf-8"), p)
    sets = {}
    for item in args.set or []:
        k, sep, v = item.partition("=")
        if not sep:
            raise SystemExit(f"--set expects NAME=VALUE, got {item!r}")
        sets[k.strip()] = v.strip() if k.strip() == "name" else float(v)
    if sets:
        p = params_from_dict(sets, p)
    stages = tuple(args.stages.split(",")) if args.stages else STAGES
    res = run_chain(p, stages)
    path = write_record(res, args.out, chain_svgs(res))
    print(path)
    for stage, err in res.errors.items():
        print(f"  {stage}: {err}", file=sys.stderr)
    return 1 if res.errors else 0


def _cmd_sweep(args) -> int:
    from .sweep import load_sweep, prune_sweep, run_sweep

    sweeps = [load_sweep(f) for f in args.file]   # all parsed before anything runs
    failed = False
    for sweep in sweeps:
        if args.dry_run:
            pts = sweep.points()
            over = f" over {', '.join(sweep.axes)}" if sweep.axes else ""
            print(f"{sweep.name!r}: {len(pts)} points{over}; stages {', '.join(sweep.stages)}")
            for p in pts[:10] if sweep.axes else pts:
                print("  ", p.digest(), {k: getattr(p, k) for k in sweep.axes} if sweep.axes
                      else p.name)
            if sweep.axes and len(pts) > 10:
                print(f"   ... {len(pts) - 10} more")
            continue
        summary = run_sweep(sweep, args.out, jobs=args.jobs, force=args.force)
        failed |= bool(summary["failed"])
        if args.prune:
            prune_sweep(sweep, args.out)
    return 1 if failed else 0


def _cmd_timedep(args) -> int:
    from .timedep import load_run, run_file_job

    for f in args.file:      # all parsed before anything runs
        load_run(f)
    jobs = [(f, args.out, args.force) for f in args.file]
    if args.jobs > 1:
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(args.jobs, mp_context=mp.get_context("spawn")) as pool:
            # the job function lives in mugs.timedep: spawned workers import it
            # by name, and cannot from __main__
            for line in pool.map(run_file_job, jobs):
                print(line, flush=True)
    else:
        for j in jobs:
            print(run_file_job(j), flush=True)
    if args.prune:
        from .timedep import prune_runs

        prune_runs([load_run(f) for f in args.file], args.out)
    return 0


def _cmd_list(args) -> int:
    from .results import list_records

    for r in list_records(args.dir):
        o = r.outputs
        sweep = (o.get("sweep") or {}).get("name", "")
        print(f"{r.id}  {o.get('created', '')}  {o.get('chain_version', '')}  "
              f"{r.params.name}{'  [' + sweep + ']' if sweep else ''}")
    return 0


def _cmd_validate(args) -> int:
    if (args.accept or args.no_bump) and not args.write:
        raise ValueError("--accept and --no-bump go with --write")
    if args.write:
        from . import validation

        for line in validation.write(jobs=args.jobs, reason=args.accept,
                                     no_bump=args.no_bump):
            print("changed:", line)
        print(validation.summary(validation.load()))
        return 0
    if args.check:
        from . import validation

        fresh = validation.compute(args.jobs)
        print(validation.summary(fresh))
        problems = validation.check(validation.load(), fresh)
        for line in problems:
            print(line, file=sys.stderr)
        if problems:
            print("validation.json does not describe these results. If the change is meant, run\n"
                  "  python -m mugs validate --write [--accept REASON]\n"
                  "and commit it; a worse status needs the reason. If the solver's results changed, bump\n"
                  "__version__ in src/mugs/chain.py first: mugs-web matches stored results by it.",
                  file=sys.stderr)
        return 1 if problems else 0
    from .validate import (benchmark_kalaria, benchmark_w7x_codes, budget_ratio, format_rows,
                           validate_w7x)

    print("Code benchmark: KIT's 236 GHz design, every input stated (kalaria2017phd)")
    print(format_rows(benchmark_kalaria()))
    print("\nW7-X code case: MUGS's reconstructed cavity against four codes on the real one")
    print(format_rows(benchmark_w7x_codes()))
    print("\nW7-X measured points, MUGS at its branch maximum")
    print(format_rows(validate_w7x(jobs=args.jobs)))
    print("\nThe measured points with α from the diode-gun scaling (p⊥ ∝ V, α 1.3 at 81 kV, 40 A)")
    print(format_rows(validate_w7x(jobs=args.jobs, alpha_model="diode")))
    ratio, err = budget_ratio()
    print(f"\nmeasured output / generated power (prototype, 922 kW pulse): {ratio:.3f} ± {err:.3f}")
    if args.sensitivity:
        from .validate import fit_alpha_w7x, format_sensitivity, sensitivity_w7x

        print("\nInput sensitivity at the branch maximum (one input at a time)")
        print(format_sensitivity(sensitivity_w7x(jobs=args.jobs)))
        print("\nα that reproduces each point (V_sc follows α)")
        for label, a in fit_alpha_w7x(jobs=args.jobs):
            print(f"  {label:18s} α = {a:.3f}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="mugs", description="MUGS batch runs and result records")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the chain once and write a result record")
    r.add_argument("--tube", help="start from this catalogue preset (data/gyrotrons.toml id)")
    r.add_argument("--params", help="TOML file of GyrotronParams overrides")
    r.add_argument("--set", action="append", metavar="NAME=VALUE", help="override one parameter")
    r.add_argument("--stages", help="comma-separated subset of the stages")
    r.add_argument("--out", required=True, help="results directory")
    r.set_defaults(fn=_cmd_run)
    s = sub.add_parser("sweep", help="run a sweep file, one record per point")
    s.add_argument("file", nargs="+", help="sweep file(s)")
    s.add_argument("--out", required=True, help="results directory")
    s.add_argument("--jobs", type=int, default=1, help="parallel processes (EliteDesk: 6)")
    s.add_argument("--force", action="store_true", help="rerun points already recorded")
    s.add_argument("--prune", action="store_true",
                   help="then remove this sweep's records that are no longer among its points")
    s.add_argument("--dry-run", action="store_true", help="list the points, run nothing")
    s.set_defaults(fn=_cmd_sweep)
    li = sub.add_parser("list", help="list the records in a directory")
    li.add_argument("dir")
    li.set_defaults(fn=_cmd_list)
    v = sub.add_parser("validate", help="compare with the measured W7-X operating points")
    v.add_argument("--jobs", type=int, default=1, help="parallel processes")
    mode = v.add_mutually_exclusive_group()
    mode.add_argument("--sensitivity", action="store_true",
                   help="also vary each input and fit α per point (a few minutes)")
    mode.add_argument("--write", action="store_true",
                      help="recompute src/mugs/validation.json, the /validation page's numbers")
    mode.add_argument("--check", action="store_true",
                      help="recompute them and fail if the stored ones differ (CI)")
    v.add_argument("--accept", metavar="REASON",
                   help="with --write: store a worse status, with this reason")
    v.add_argument("--no-bump", metavar="REASON",
                   help="with --write: store changed results under the same chain version")
    v.set_defaults(fn=_cmd_validate)
    td = sub.add_parser("timedep", help="time-dependent runs (M8 P2), one record each")
    td.add_argument("file", nargs="+", help="run file(s), e.g. timedep/*.toml")
    td.add_argument("--out", required=True, help="results directory")
    td.add_argument("--jobs", type=int, default=1, help="parallel processes")
    td.add_argument("--force", action="store_true", help="rerun runs already recorded")
    td.add_argument("--prune", action="store_true",
                    help="then remove older records of these runs (same name, other id)")
    td.set_defaults(fn=_cmd_timedep)
    args = ap.parse_args(argv)
    try:
        return args.fn(args)
    except (ValueError, OSError) as exc:
        print(f"mugs: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
