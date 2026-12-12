#!/bin/sh
# Count signed storage URLs in this repository's history.
#
#   sh maintenance/count_signed_urls.sh
#
# A signed URL carries a temporary access signature (?sig=... or &sig=...). None may be
# committed outside the test files, which hold made-up ones on purpose. The script first
# proves the search pattern works on a made-up URL, then searches every commit reachable
# from any branch, tag, stash or the reflog. It exits 0 only when the count outside test
# files is 0, 1 when it is not, and 2 when the search itself could not run.
# Adapted from the script of the same name in the combined repository this one was split from.
set -eu
PATTERN='[?&]sig=[A-Za-z0-9%+/=]{20,}'
# The made-up URL is put together from two pieces so that this file does not match itself.
printf 'https://x.blob.core.windows.net/t.tif?si%s\n' 'g=SECRETSIGNATURE1234567890&se=2026' | grep -qE "$PATTERN" \
  || { echo "ERROR: the search pattern did not match the made-up URL" >&2; exit 2; }
cd "$(git rev-parse --show-toplevel)" || { echo "ERROR: not inside a git repository" >&2; exit 2; }
REVS=$(git rev-list --all --reflog) || { echo "ERROR: could not list commits" >&2; exit 2; }
[ -n "$REVS" ] || { echo "ERROR: no commits found" >&2; exit 2; }
set +e
HITS=$(git grep -lE "$PATTERN" $REVS)
STATUS=$?
set -e
[ "$STATUS" -le 1 ] || { echo "ERROR: git grep failed with status $STATUS" >&2; exit 2; }
TOTAL=0
OUTSIDE=0
if [ -n "$HITS" ]; then
  TOTAL=$(printf '%s\n' "$HITS" | grep -c . || true)
  OUTSIDE=$(printf '%s\n' "$HITS" | grep -vcE '^[0-9a-f]+:tests/test_[A-Za-z0-9_]+\.py$' || true)
  echo "files with a match, by path (count of commits):"
  printf '%s\n' "$HITS" | cut -d: -f2- | sort | uniq -c
fi
echo "total (commit, file) pairs with a match: $TOTAL"
echo "outside test files: $OUTSIDE"
[ "$OUTSIDE" -eq 0 ]
