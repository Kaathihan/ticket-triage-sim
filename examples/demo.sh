#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

if command -v ticket-triage-sim >/dev/null 2>&1; then
  CLI="ticket-triage-sim"
elif [[ -x "$REPO_ROOT/.venv/bin/ticket-triage-sim" ]]; then
  CLI="$REPO_ROOT/.venv/bin/ticket-triage-sim"
else
  echo "Error: ticket-triage-sim not found in PATH or $REPO_ROOT/.venv/bin/ticket-triage-sim" >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cd "$TMP_DIR"
"$CLI" init-sample --out-dir .
"$CLI" simulate \
  --tickets tickets.json \
  --slas slas.json \
  --rules rules.json \
  --md triage-report.md

echo ""
echo "Generated files in $TMP_DIR:"
ls -lh "$TMP_DIR"
echo ""
echo "Preview of triage-report.md:"
head -n 25 "$TMP_DIR/triage-report.md"
