# PIPELINE — mugs

CI/CD spec for MUGS, generated to the pipeline-factory spec from
`intake.json`, `docs/PROJECT.md` and `docs/ARCHITECTURE.md`.

Status: **M1, CI only.** The `mugs` library has no deploy tiers. Image build,
scan, promotion, `cd.yaml`, hostnames and MCP endpoints arrive with `mugs-web`
(M3) and are listed under "Deferred to M3".

## Apps and language

| App | Language | Image | Reason (below Tier 1) | In this pipeline |
|---|---|---|---|---|
| mugs | Python | no | needs SciPy special functions and numerical stack; existing codebase | yes (M1) |
| mugs-web | Python | yes | imports the mugs library directly | no, M3 |

## Source and flow

- Canonical repo on GitHub, mirrored to Gitea; Woodpecker runs from the Gitea
  mirror. Branch strategy: trunk (`main`).
- Triggers: `push`, `pull_request`, `manual`.
- Source in `/opt/cicd/mugs/repo/` once the mirror is set up. No deployed
  tiers yet.

## Toolchain

All steps run on the `host_nix` template: `alpine:3.22` with the host's `/nix`
mounted read-only, `NIX_REMOTE=daemon`, and `nix develop .#ci -c <cmd>`.
Python, numpy, scipy, matplotlib, pytest and ruff come from the flake's
`devShells.<system>.ci`. nixpkgs follows the host: `nixos-26.11`, locked to the
same revision as the NixOS flake (`8ffbc60b`), so every step is a cache hit.
When the host's nixpkgs moves, update `flake.lock` to match.

## Workflows

### `.woodpecker/ci.yaml`

| Step | Command | Notes |
|---|---|---|
| clone | `woodpeckerci/plugin-git` | `extra_hosts: gitea.local:host-gateway` |
| lint | `nix develop .#ci -c ruff check .` | rules pinned in `pyproject.toml` (`E4,E7,E9,F`) |
| test | `nix develop .#ci -c pytest -q` | MUGS-0 validation and bibliography tests |
| build | `nix build --print-build-logs .#mugs` | builds into the host store; checkPhase re-runs pytest in the sandbox |
| smoke | `python examples/mugs0_chain.py` from a temp dir | W7-X benchmark report; temp dir keeps the committed figure untouched |

Artifact: `result/` (the `mugs` Python package in the Nix store).

### `.woodpecker/cd.yaml`

Not generated: no `env_tiers` in M1.

## Exceptions (steps not on Nix)

None.

## Woodpecker repo settings and secrets

| Setting | Value | Why |
|---|---|---|
| Trusted → Network | on | `extra_hosts` on the clone step |
| Trusted → Volumes | on | `/nix` mount in every step |

| Woodpecker secret | Used by |
|---|---|
| none in M1 | `CI_REGISTRY_USER`, `CI_REGISTRY_PASSWORD` arrive with the image publish step (M3) |

These settings live in Woodpecker's database, not in Nix.

## Runtime secrets (sops-nix)

None in M1 (PROJECT.md: "Secrets: none needed for v1").

## NixOS module

`hosts/nixos/projects/mugs-pipeline.nix` in the NixOS config repo, not this
repo. M1 content: `services.cicdCenter.projects = [ "mugs" ];` only.

## Hostnames

None in M1, so there is no `modules/domains/mugs-domains.nix` yet.

| Name | Tier | Port | Kind |
|---|---|---|---|
| (M3) `mugs.testing` | testing | from reserved block | nginx vhost |
| (M3) `mugs.production` | production | from reserved block | nginx vhost |

## MCP endpoints

Project: none (ARCHITECTURE.md: no MCP endpoint in v1).
Host-level endpoints (Gitea, Grafana, Woodpecker) belong to `cicd.nix`.

## Deployed commit per tier

| Tier | Commit SHA | Deployed |
|---|---|---|
| — | CI only, nothing deployed | — |

## Rollback

Not applicable in M1. From M3: redeploy a previous `${CI_COMMIT_SHA}` image
tag; never rebuild.

## Deferred to M3 (mugs-web)

- `packages.mugs-web` and `packages.mugs-web-image` in `flake.nix`
  (`streamLayeredImage`, aarch64).
- `ci.yaml`: publish (`skopeo` to `gitea.local/cicd/mugs:${CI_COMMIT_SHA}`,
  with `extra_hosts`), Trivy scan (HIGH/CRITICAL fail), promote tier tag;
  `skopeo` and `trivy` added to `devShells.ci`.
- `cd.yaml`: testing on green `main`, production on manual approval.
- Ports from the reserved block, `GET /healthz` probes, nginx vhosts,
  `modules/domains/mugs-domains.nix`, `intake.json` fields `env_tiers`, `health_url`,
  `containers`, `deploy_method`.

## Pre-flight status

Checked while generating (in a cloud container, not on the Pi):

- [x] Flake locked to the host's nixpkgs (NAR hash matches the NixOS flake's lock).
- [x] Flake evaluates on both systems (`nix flake check --all-systems
      --no-build`) and has `devShells.<system>.ci`.
- [x] All four step commands ran green locally against the pinned flake.
- [x] `woodpecker-cli lint` (3.14.1): config valid.
- [x] Module parses; statix, deadnix and nixfmt clean.
- [x] Python's below-Tier-1 reason is recorded in PROJECT.md.

On the host:

- [x] Gitea mirror of the GitHub repo exists; Woodpecker activated for it;
      webhook delivered.
- [x] Repo marked Trusted (Network and Volumes) in Woodpecker.
- [x] Module copied to `hosts/nixos/projects/` (n8k/NixOS#174), `git add`ed,
      `nixos-rebuild dry-build` then `switch`.
- [ ] First pipeline green, including the clone step.
