#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="$HOME/er-api/raw"
mkdir -p "$OUT_DIR"
TS=$(date -u +%Y%m%dT%H%M%SZ)

curl -sS --fail --max-time 30 -X POST 'https://info.nhi.gov.tw/api/inae4000/inae4001s01/SQL0002' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: NTUST-student-project (allen131559@gmail.com)' \
  -d '{"AREA_NO":"","CONT_TYPE":""}' \
  -o "$OUT_DIR/$TS.json"

"$HOME/.local/bin/uv" run --project "$HOME/er-api" python "$HOME/er-api/import_raw.py" "$OUT_DIR/$TS.json"
