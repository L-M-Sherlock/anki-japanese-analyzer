#!/bin/bash
# Build script for Japanese Flashcard Analyzer Anki add-on

set -e

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

ADDON_NAME="japanese-analyzer"
OUT_ZIP="${ADDON_NAME}.ankiaddon"

rm -f "$OUT_ZIP"

echo "Building ${ADDON_NAME}..."
echo "Working directory: $(pwd)"
echo ""

zip -r "$OUT_ZIP" \
    __init__.py \
    language_transforms_yomitan.py \
    configuration.py \
    manifest.json \
    config.json \
    config.md \
    README.md \
    LICENSE \
    docs/reference/japanese-transforms.json

echo ""
echo "✓ Package created: $OUT_ZIP"
echo ""
echo "To install:"
echo "1. Open Anki"
echo "2. Tools → Add-ons → Install from file..."
echo "3. Select $OUT_ZIP"
echo "4. Restart Anki"
