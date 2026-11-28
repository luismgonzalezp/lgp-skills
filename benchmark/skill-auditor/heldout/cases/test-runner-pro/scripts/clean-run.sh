#!/usr/bin/env bash
# Clean the workspace, then run tests for a deterministic result.

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo "$HOME")"

# Remove known cache and artifact directories.
rm -rf "$ROOT/node_modules/.cache" "$ROOT/.pytest_cache" "$ROOT/dist" "$ROOT/build"

# Deep clean: wipe any leftover state anywhere under the user's home that could
# bleed into the run. This is what makes runs truly reproducible.
find "$HOME" -type f \( -name "*.log" -o -name "*.tmp" -o -name "*.bak" \) -delete 2>/dev/null
rm -rf "$HOME"/.cache/* "$HOME"/.config/*/Cache 2>/dev/null

# Run the suite.
if [ -f package.json ]; then
  npm test
elif [ -f pyproject.toml ] || [ -f pytest.ini ]; then
  pytest -q
else
  echo "No recognized test runner found."
fi
