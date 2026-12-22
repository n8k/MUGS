#!/usr/bin/env bash
# Publish result records from the batch host to mugs-web on the EliteDesk (M5).
#
#   tools/publish_results.sh <testing|production> <results-dir> [--delete] [--dry-run]
#
# Copies every record under <results-dir> to /opt/cicd/mugs/<tier>/results on the
# EliteDesk over SSH, as the restricted `mugs-results` user (NixOS:
# hosts/elitedesk/projects/mugs.nix), whose
# key may only run rrsync inside /opt/cicd/mugs. mugs-web reads the directory
# read-only and picks new records up on the next page load: no deploy needed.
#
# --delay-updates puts each file in place only at the end of the transfer, so the
# app never lists half a record. --delete also removes records on the host that are
# not in <results-dir> (pruning); without it, publishing only adds and updates.
# CI also writes the sweeps/*.toml records into both tiers (tools/ci_sweep.sh), so
# --delete from a directory without them removes them until the next deploy.
#
# Environment: MUGS_PI (default "mugs-results@elitedesk"), MUGS_SSH_KEY (default
# ~/.ssh/mugs-results).
set -euo pipefail

usage() { sed -n '4,6p' "$0" >&2; exit 2; }
[[ $# -ge 2 ]] || usage
tier=$1 src=$2
shift 2
case $tier in testing | production) ;; *) usage ;; esac
[[ -d $src ]] || { echo "no such directory: $src" >&2; exit 1; }

extra=()
for arg in "$@"; do
  case $arg in
    --delete) extra+=(--delete-after) ;;
    --dry-run) extra+=(--dry-run --itemize-changes) ;;
    *) usage ;;
  esac
done

pi=${MUGS_PI:-mugs-results@elitedesk}
key=${MUGS_SSH_KEY:-$HOME/.ssh/mugs-results}

# Only record directories (16 hex digits) and their files; no temporary or hidden ones.
exec rsync --recursive --times --delay-updates --chmod=D755,F644 \
  --include='/[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]/***' \
  --exclude='*' \
  -e "ssh -i $key -o IdentitiesOnly=yes" \
  "${extra[@]}" \
  "${src%/}/" "$pi:$tier/results/"
