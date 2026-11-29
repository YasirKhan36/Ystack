#!/usr/bin/env bash
# Find which test creates unwanted files/state.
# Usage: ./find-polluter.sh <file_or_dir_to_check> <test_pattern> [-- <runner> [args...]]
# Examples:
#   ./find-polluter.sh '.git' 'src/**/*.test.ts'
#   ./find-polluter.sh '.git' 'tests/**/test_*.py' -- pytest

set -eo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: $0 <file_to_check> <test_pattern> [-- <runner> [args...]]" >&2
  exit 2
fi

POLLUTION_CHECK="$1"
TEST_PATTERN="${2#./}"
shift 2

RUNNER=(npm test --)
if [ $# -gt 0 ]; then
  if [ "$1" != "--" ] || [ $# -lt 2 ]; then
    echo "Usage: $0 <file_to_check> <test_pattern> [-- <runner> [args...]]" >&2
    exit 2
  fi
  shift
  RUNNER=("$@")
fi

pollution_exists() {
  [ -e "$POLLUTION_CHECK" ] || [ -L "$POLLUTION_CHECK" ]
}

if pollution_exists; then
  printf 'Pollution already exists: %s\n' "$POLLUTION_CHECK" >&2
  exit 2
fi

# Try the pattern with '**/' collapsed too, to cover files at zero depth.
LIST=$(mktemp)
trap 'rm -f "$LIST"' EXIT
find . -type f \( -path "./$TEST_PATTERN" -o -path "./${TEST_PATTERN//\*\*\//}" \) -print0 | sort -z > "$LIST"
if [ ! -s "$LIST" ]; then
  printf 'No test files matched: %s\n' "$TEST_PATTERN" >&2
  exit 2
fi

while IFS= read -r -d '' TEST_FILE; do
  printf 'Testing: %s\n' "$TEST_FILE"
  rc=0
  "${RUNNER[@]}" "$TEST_FILE" || rc=$?
  if pollution_exists; then
    printf 'FOUND POLLUTER: %s created %s\n' "$TEST_FILE" "$POLLUTION_CHECK"
    ls -ld -- "$POLLUTION_CHECK"
    exit 1
  fi
  if [ "$rc" -ne 0 ]; then
    printf 'Test runner exited %s for %s. Search inconclusive.\n' "$rc" "$TEST_FILE" >&2
    exit 2
  fi
done < "$LIST"

echo "No polluter found - all tests clean!"
