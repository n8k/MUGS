# Batch runs, result records and publishing

Heavier work (sweeps) runs in batch, for example on the EliteDesk, and is stored as
result records: one directory per run with the parameters, all outputs, the arrays
and the plots (`src/mugs/results.py`). mugs-web lists and shows them at `/results`.

```bash
nix run .#mugs-cli -- run --set b_cavity_t=5.61 --out results
nix run .#mugs-cli -- sweep sweeps/w7x_field_current.toml --out results --jobs 6
nix run .#mugs-cli -- list results
nix run .#mugs-cli -- validate --jobs 6        # code benchmarks and measured W7-X points
python -m mugs validate --check --jobs 6        # what CI runs: have the /validation numbers moved?
python -m mugs validate --write --jobs 6        # store new ones (a worse status needs --accept "reason";
                                               # changed results need a new chain version)
nix run .#mugs-cli -- validate --jobs 6 --sensitivity   # plus the input sweep and α fits (~3 min)
tools/publish_results.sh testing results      # rsync to the EliteDesk (mugs.testing/results)
```

A sweep file (TOML) names a preset, fixed overrides and the axes to combine; see
`src/mugs/sweep.py` and `sweeps/`. Points already recorded are skipped, so an
interrupted sweep resumes; `--prune` removes the sweep's records that are no
longer among its points (an older chain version).

The sweeps in `sweeps/` run automatically: after each deploy to testing
(`.woodpecker/cd.yaml`) and each promotion to production (`release.yaml`), CI runs
them into that tier's results with the deployed commit (`tools/ci_sweep.sh`).
The manual commands above are for other sweeps and single runs. Don't publish
these with `--delete` from a directory that lacks the automatic sweeps' records:
that would remove them until the next deploy.

## The web app on your own machine

`HOST` and `PORT` set the address (`python -m mugs_web`, by default http://127.0.0.1:8000).

Endpoints: `/` (form), `/run?…` (HTML), `/api/run?…` (JSON), `/results` (precomputed
records), `/validation` (MUGS against published values), `/about`, `/healthz`.
