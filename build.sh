#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PACK_DIR="$SCRIPT_DIR/pack"
OUTPUT="$SCRIPT_DIR/pack.zip"

echo "==> Generating item definitions from config..."
python3 "$SCRIPT_DIR/tools/generate_items.py"

echo "==> Building pack.zip..."
rm -f "$OUTPUT"
cd "$PACK_DIR"
zip -r "$OUTPUT" . -x '*.DS_Store'

echo "==> Built $OUTPUT ($(du -h "$OUTPUT" | cut -f1))"
