#!/bin/sh
# Run every sweep in sweeps/ and every time-dependent run in timedep/ into a tier's
# results directory (CI: cd.yaml, release.yaml).
#
#   tools/ci_sweep.sh <results-dir>
#
# Points already recorded (same inputs, same chain version) are skipped, so a deploy
# that does not change the chain costs only the Nix build of mugs-cli. --prune then
# removes each sweep's records that are no longer among its points: those of an
# older chain version, or of points taken out of the sweep file. Records of single
# runs (`mugs run`, tools/publish_results.sh) are left alone.
#
# The step runs as root in a container; the records are handed to the directory's
# owner (the `mugs-results` user, NixOS: hosts/elitedesk/projects/mugs.nix) so that
# tools/publish_results.sh can still replace or prune them.
#
# Environment: MUGS_JOBS (default 6, the EliteDesk's cores).
set -eu
dir=${1:?usage: tools/ci_sweep.sh <results-dir>}
[ -d "$dir" ] || { echo "no such directory: $dir" >&2; exit 1; }
owner=$(stat -c %u:%g "$dir")
trap 'chown -R "$owner" "$dir"' EXIT
nix run .#mugs-cli -- sweep sweeps/*.toml --out "$dir" --jobs "${MUGS_JOBS:-6}" --prune
# time-dependent runs (M8 P2, R27): skipped when recorded, as the sweep points
nix run .#mugs-cli -- timedep timedep/*.toml --out "$dir" --jobs "${MUGS_JOBS:-6}" --prune
nix run .#mugs-cli -- list "$dir" | head -n 5
