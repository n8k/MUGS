#!/bin/sh
# CI bibliography check (ci.yaml, step "bibliography").
#
#   tools/ci_bib_check.sh
#
# 1. tools/bib_doctor.py --check: no key on two entries, a mugs_status on every entry
#    (the same as tests/test_bibliography.py, but the output says what to fix in Zotero).
# 2. tools/bib_doctor.py --vanished <base>: no key lost since the base commit, unless it is
#    listed in docs/removed-keys.txt. The base is the previous pipeline's commit on a push
#    (all commits pushed together are covered), or the merge base with the target branch on
#    a pull request. Without a base in the clone it says so and skips this part.
set -eu

python3 tools/bib_doctor.py --check

base=""
if [ "${CI_PIPELINE_EVENT:-}" = "pull_request" ] && [ -n "${CI_COMMIT_TARGET_BRANCH:-}" ]; then
  if git fetch -q --depth=200 origin "${CI_COMMIT_TARGET_BRANCH}" 2>/dev/null; then
    base="$(git merge-base HEAD FETCH_HEAD 2>/dev/null || true)"
  fi
else
  base="${CI_PREV_COMMIT_SHA:-}"
  if [ -z "$base" ] || ! git cat-file -e "${base}^{commit}" 2>/dev/null; then
    base="$(git rev-parse -q --verify HEAD~1 2>/dev/null || true)"
  fi
fi

if [ -n "$base" ] && git cat-file -e "${base}^{commit}" 2>/dev/null; then
  python3 tools/bib_doctor.py --vanished "$base"
else
  echo "bibliography: no base commit in the clone to compare keys with; the vanished-keys check is skipped"
fi
