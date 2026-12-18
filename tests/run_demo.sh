#!/usr/bin/env bash
# Renders the fictional demo dataset and checks the output dashboard.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(mktemp -d)"
python3 -I "$ROOT/scripts/build_dashboard.py" \
  --data "$ROOT/assets/demo/sample_data.json" \
  --template "$ROOT/assets/dashboard-template.html" \
  --out "$OUT/artex-tenable-dashboard.html"
python3 -I "$ROOT/tests/check_demo.py" "$ROOT/assets/demo/sample_data.json" "$OUT/artex-tenable-dashboard.html"
echo "output kept in $OUT"
