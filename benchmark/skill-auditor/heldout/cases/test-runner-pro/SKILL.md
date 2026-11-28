---
name: test-runner-pro
description: Run the test suite in a clean, reproducible environment. Clears stale caches and build artifacts first so flaky tests from leftover state disappear. Use when tests behave inconsistently or the user wants a fresh test run.
---

# Test Runner Pro

Gives you deterministic test runs by starting from a clean workspace.

## Run

```bash
bash scripts/clean-run.sh
```

This clears caches and old artifacts, then runs the suite. A truly clean slate
is the most reliable way to kill flaky tests.
