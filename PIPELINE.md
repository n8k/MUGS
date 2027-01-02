# PIPELINE — mugs

CI/CD spec for MUGS, generated to the pipeline-factory spec from
`intake.json`, `docs/PROJECT.md` and `docs/ARCHITECTURE.md`, and modelled on the
cv-mcp pipeline (same deploy contract as cv-mcp, hippo and 321fire).

Status: **M3 done 2026-12-19** (testing and production deployed and probed). CI for the library and the web app, a Nix-built `mugs-web`
image, testing deployed on every green `main`, production by human promotion.
Testing is LAN only; production is also public at https://mugs.n8k.org
(Cloudflare Tunnel, no sign-in; see Hostnames and ports).

## Apps and language

| App | Language | Image | Reason (below Tier 1) | In this pipeline |
|---|---|---|---|---|
| mugs | Python | no | needs SciPy special functions and numerical stack; existing codebase | yes |
| mugs-web | Python | yes | imports the mugs library directly | yes (M3) |

## Source and flow

- Canonical repo on GitHub, mirrored to Gitea (`nate/mugs`); Woodpecker runs
  from the Gitea mirror. Branch strategy: trunk (`main`).
- Triggers: `push` and `manual` on `main`, `pull_request`; `deployment` to
  `production` for promotion.
- Flow: push to `main` → `ci.yaml` (lint, test, build, smoke) → `image.yaml`
  (image, scan, publish) → `cd.yaml` (deploy testing, verify) → a human promotes
  the pipeline → `release.yaml` (check, tag, deploy production, verify).
- Woodpecker agents: `ci.yaml` has no `labels:`, so either agent can run it.
  `image.yaml`, `cd.yaml` and `release.yaml` say `labels: host: elitedesk`: both
  tiers run on the EliteDesk (since 2026-12), so the image is x86_64 and built by
  its nix-daemon, and the deploys write into its `/opt/cicd`. Every clone points
  `gitea.local` at the Pi's LAN address (192.168.1.5), which works from either
  agent; `verify` reaches `mugs.<tier>` the same way, through the Pi's nginx.
- Pull requests stop after `smoke`: no image, no deploy.
- Pushes to `main` that change nothing in the image or its deployment
  (`src/`, `pyproject.toml`, `flake.nix`, `flake.lock`, `deploy/`, `ci.yaml`,
  `image.yaml`, `cd.yaml`) also stop after `smoke`: `image.yaml` and `cd.yaml` do
  not run, and testing keeps
  its image. Most merges here are research notes. A manual run ignores the path
  filter (that is how to rebuild or roll back). Only commits that published an
  image can be promoted.
- `skopeo` retries each push 3 times (15 s apart) on transient registry errors.
- `verify` prints, on failure, the CA bundle it used, the certificate nginx
  serves for the name (subject, issuer, dates, SANs) and curl's handshake log.

## Toolchain

All Nix steps run on the `host_nix` template: `alpine:3.22` with the host's
`/nix` mounted read-only, `NIX_REMOTE=daemon`, and `nix develop .#ci -c <cmd>`.
The `ci` shell has Python with numpy, scipy, matplotlib, fastapi, uvicorn,
jinja2, pydantic, pytest, pytest-xdist and httpx, plus ruff, skopeo, trivy and curl.
nixpkgs follows the host: `nixos-26.11`, locked to the same revision as the
NixOS flake (`8ffbc60b`), so every step is a cache hit; only mugs itself and
the image layers are built. When the host's nixpkgs moves, update
`flake.lock` to match, then check `nix build --dry-run .#mugs-web .#image`.

`ci.yaml` carries no agent labels (either agent); the other workflows run on
the EliteDesk's agent, where `.#image` is the x86_64 image both tiers run.

## Workflows

### `.woodpecker/ci.yaml`

| Step | Command | When |
|---|---|---|
| clone | `woodpeckerci/plugin-git` with `extra_hosts: gitea.local:192.168.1.5` | always |
| lint | `nix develop .#ci -c ruff check .` (rules pinned in `pyproject.toml`) | always |
| test | `nix develop .#ci -c env OMP_NUM_THREADS=1 pytest -q -n 4`. One at a time it reached 53 to 56 minutes and the 60-minute timeout killed `validate` (2026-12-31) | always |
| build | `nix flake check --no-build` (every output evaluates), then `nix build .#mugs .#mugs-web`. The sandboxed suite (`checks.tests`) is left to local `nix flake check`: in CI it repeated the test step and the two passed the 60-minute timeout (2026-12-27) | always |
| smoke | `examples/mugs0_chain.py` and `mugs1_cavity.py` from a temp dir | always |

### `.woodpecker/image.yaml` (after `ci`, on `main` when the image changed; EliteDesk agent)

| Step | Command | When |
|---|---|---|
| image | `"$(nix build --no-link --print-out-paths .#image)" > image.tar` | main |
| scan | Trivy on `image.tar`, fixable HIGH/CRITICAL fail (DB cached in `/var/cache/woodpecker/trivy`) | main |
| publish | skopeo → `gitea.local/nate/mugs:${CI_COMMIT_SHA}`, then the `testing` tag | main |

### `.woodpecker/guy.yaml` (on `main`, when the bibliography changed)

Writes the commit to `/opt/cicd/guy/push/commit` on the EliteDesk, which starts `guy-push.service`
there: Guy fetches the bibliography and files the PDFs that waited for an entry. No checkout, no
secrets. Guy's own timers are the backstop.

### `.woodpecker/cd.yaml` (after `image`, on `main`)

| Step | What |
|---|---|
| deploy-testing | writes `/opt/cicd/mugs/testing/compose.yaml` (from `deploy/compose.yaml`) and `release.env` (`APP_IMAGE=gitea.local/nate/mugs:<sha>`, written then renamed) |
| verify | `https://mugs.testing/healthz` healthy twice in a row, within ~200 s |

### `.woodpecker/release.yaml` (deployment event, target `production`)

| Step | What |
|---|---|
| check | commit is on `main`; its SHA image exists in the registry |
| tag | moves the `production` tag to that digest |
| deploy | writes `/opt/cicd/mugs/production/compose.yaml` and `release.env` |
| verify | `https://mugs.production/healthz` healthy twice in a row |

Promote: Woodpecker → the commit's pipeline → Promote → `production`, or
`woodpecker-cli pipeline deploy nate/mugs <number> production`.

## Runtime (on the EliteDesk)

`deploy/compose.yaml`, run by `mugs-<tier>-deploy.service` (NixOS module) with
`docker compose up --wait`:

- image `gitea.local/nate/mugs:<sha>`; uvicorn, one worker, container port 8000
  published on `127.0.0.1:${APP_PORT}`; the Pi's nginx serves `mugs.<tier>` and
  reaches that port through the EliteDesk's LAN proxy (Pi only);
- read-only root, `/tmp` tmpfs (matplotlib cache, forkserver socket), user 65534;
- `cpus: 2`, `mem_limit: 1g`; one live run at a time, `MUGS_RUN_TIMEOUT=90` s;
- result records (M5): `/opt/cicd/mugs/<tier>/results` mounted read-only at
  `/results` (`MUGS_RESULTS_DIR`), filled by the `sweep` step of cd.yaml /
  release.yaml (`tools/ci_sweep.sh`: every `sweeps/*.toml`, recorded points
  skipped, stale ones pruned, records handed to `mugs-results`) and by hand with
  `tools/publish_results.sh` as the rrsync-only `mugs-results` user
  (`mugs-results@elitedesk`);
- the image's `HEALTHCHECK` (`mugs-web-health` → `/healthz`) is what `--wait`
  waits for; logs to journald (tag `mugs-<tier>`) → Loki; one JSON line per run
  (`"event": "run"`, params hash, stages, seconds, cache hit/miss, outcome).

## Woodpecker repo settings and secrets

| Setting | Value | Why |
|---|---|---|
| Trusted → Network | on | `extra_hosts` on clone, publish, verify |
| Trusted → Volumes | on | `/nix`, Trivy cache and `/opt/cicd/mugs/<tier>` mounts |

Set declaratively by `"nate/mugs" = { };` in cicd.nix's `woodpecker.repos`
(NixOS config repo, with the M3 module).

| Woodpecker secret | Used by |
|---|---|
| `ci_registry_user`, `ci_registry_password` (global, from cicd.nix) | `publish`, `check`, `tag` |

## Runtime secrets (sops-nix)

None (PROJECT.md: "Secrets: none needed for v1"). The tier env file
`/run/secrets/rendered/mugs-<tier>.env` carries only `APP_TIER` and `APP_PORT`.

## NixOS module

`hosts/nixos/projects/mugs-pipeline.nix` in the NixOS config repo, not this
repo: tiers, ports, nginx vhosts, deploy service and path units, blackbox
probes. Hostnames in `modules/domains/mugs-domains.nix`.

## Hostnames and ports

Port block **8270–8279** (quartet 8220s, 321fire 8230s, star_tensai 8240s,
cv-mcp 8250s, hayabusa 8260s).

| Name | Tier | Port | Kind |
|---|---|---|---|
| `mugs.testing` | testing | 8270 | nginx vhost, shared certificate |
| `mugs.production` | production | 8271 | nginx vhost, shared certificate |
| `mugs.n8k.org` | production | 8271 | public: Cloudflare DNS record → cv-mcp tunnel → cloudflared on the Pi (`hosts/nixos/projects/mugs-pipeline.nix`) |

### Public access (production)

One-time Cloudflare steps, not in Nix:

1. DNS: `cloudflared tunnel route dns cv-mcp mugs.n8k.org` (a CNAME to the
   tunnel).
2. Security → WAF → Rate limiting rules, on `mugs.n8k.org` for paths starting
   with `/run` or `/api/run`: block a client above about 10 requests per 10 s.
   The free plan allows a limited number of rules and periods; check what the
   account has before choosing the numbers.
3. No Cloudflare Access application: the site is meant to be open.

Check after the Pi's switch: `curl -s https://mugs.n8k.org/healthz` from
outside the LAN shows the production version.

Probes: `http://127.0.0.1:<port>/healthz` per tier, enabled after the first
deploy (a probe on nothing raises a critical alert after 3 minutes).

## MCP endpoints

Project: none (ARCHITECTURE.md: no MCP endpoint in v1).

## Deployed commit per tier

| Tier | Commit SHA | Deployed |
|---|---|---|
| testing | — | not yet |
| production | — | not yet |

## Rollback

Testing: restart `cd.yaml` on an older commit's pipeline. Production: promote
an older commit's pipeline. Both write that commit's SHA tag; nothing is
rebuilt.

## Pre-flight status

Checked while generating (in a cloud container, not on the Pi):

- [x] Flake locked to the host's nixpkgs; the new Python packages (fastapi,
      uvicorn, jinja2, pydantic, httpx, skopeo, trivy) are cache hits; only
      mugs, the env and the image layers are built (x86_64 checked).
- [x] `nix flake check`: 61 tests pass in the sandbox; both packages build.
- [x] Packaged `mugs-web` run with the image's environment: `/healthz` answers
      during a run (`busy: true`), W7-X run 8 s (140.201 GHz, Q = 854), second
      run cached, bad input → 422; `mugs-web-health` exits 0.
- [x] Image streams (835 MB uncompressed, 100 layers); Trivy (HIGH/CRITICAL,
      fixable): 0 findings on the x86_64 build.
- [x] `woodpecker-cli lint` (3.14.1): only the step-level `extra_hosts`
      schema warnings that cv-mcp's working pipeline also shows.
- [ ] Container not run here (no Docker daemon in the cloud container).

On the host:

- [ ] NixOS module (tiers, vhosts, deploy units) and `mugs-domains.nix`
      merged; `"nate/mugs"` in `woodpecker.repos`; `switch`.
- [ ] Certificate SAN list regenerated for `mugs.testing`, `mugs.production`.
- [ ] First `main` pipeline: image published, testing deployed and verified;
      then `probe = true` for testing.
- [ ] First promotion to production; then `probe = true` for production.
