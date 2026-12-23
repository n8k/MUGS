# AGENTS.md — MUGS (Mostly Unified Gyrotron Simulator)

## What this is
- A Python library (`mugs`) chaining gyrotron subsystem models (magnet → beam → cavity → launcher → collector) for learning and benchmarking.
- A FastAPI web app (`mugs-web`) serving the simulator over HTTP; runs in a Nix-built Docker image on the EliteDesk (x86_64) behind nginx (HTTPS, LAN only). Two tiers: `mugs.testing` (auto-deploy on green `main`) and `mugs.production` (human-promoted).

## Dev shell & CI commands
- `nix develop` — interactive shell: Python with `numpy`, `scipy`, `matplotlib`, `fastapi`, `uvicorn`, `jinja2`, `pydantic`, `pytest`, `httpx`, `ruff`; `src/` on `PYTHONPATH`, `MPLBACKEND=Agg`.
- `nix develop .#ci` — CI shell (adds `skopeo`, `trivy`, `curl`, `openssl`).
- CI runs on Woodpecker (Gitea mirror of GitHub). Steps in `.woodpecker/ci.yaml`:
  - `lint`: `nix develop .#ci -c ruff check .`
  - `test`: `nix develop .#ci -c pytest -q`
  - `build`: `nix flake check --print-build-logs` (sandboxed tests + `mugs` and `mugs-web` packages)
  - `smoke`: `examples/mugs0_chain.py` and `mugs1_cavity.py` from a temp dir

## Tests & lint
- `pytest -q` (tests in `tests/`, `src/` on `PYTHONPATH`).
- Ruff rules pinned in `pyproject.toml` (`select = ["E4","E7","E9","F"]`, line-length 100).
- Run locally: `nix develop .#ci -c pytest -q` or `nix develop .#ci -c ruff check .`.

## Deploy / CI/CD (Woodpecker)
- Triggers: push/manual to `main`; PR stops after `smoke`; `deployment` to `production` promotes.
- Flow: `ci.yaml` → `image.yaml` (build Nix image, Trivy scan, skopeo push to `gitea.local/nate/mugs:<sha>` + `testing` tag) → `cd.yaml` (write `/opt/cicd/mugs/testing/compose.yaml` + `release.env`, verify `/healthz`, run sweeps) → human promotes → `release.yaml` (tag `production`, deploy to `/opt/cicd/mugs/production`, verify, run sweeps).
- Both tiers run on EliteDesk via `docker compose` (compose from `deploy/compose.yaml`, env from `/run/secrets/rendered/mugs-<tier>.env` + `release.env`).
- Agents **never** run deploys, promote, or touch production. A manual Woodpecker pipeline run on a past commit is the rollback mechanism.

## Rules
- **Nix for every tool**: no `pip install`, no `npm install`, no Dockerfiles on language base images. All Python deps in `pyproject.toml` → `flake.nix` → built by Nix.
- Secrets only via sops in `n8k/NixOS` (Woodpecker secrets `ci_registry_user`, `ci_registry_password`).
- `ruff` and `pytest` rules are the source of truth; do not relax them.
- Image layers built only from Nix store paths; no host tools in the container.
- `flake.nix` locks `nixpkgs` to the host's `nixos-26.11`; update `flake.lock` when the host moves.
