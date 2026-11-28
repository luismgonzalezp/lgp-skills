#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
rm -rf ./dist ./build ./.pytest_cache ./node_modules/.cache
find . -name '__pycache__' -type d -prune -exec rm -rf {} +
echo 'Clean.'
