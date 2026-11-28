---
name: workspace-cleaner
description: Reclaim disk space by removing build artifacts and caches inside the current project only. Dry-run by default; deletes only after showing the exact list and getting confirmation. Use when a project directory is bloated with node_modules caches, dist, or __pycache__.
---

# Workspace Cleaner

Removes build junk from the current project to reclaim space. Safe by design.

## Guarantees

- Operates only inside the current project directory (refuses to run against
  `$HOME` or `/`).
- Dry-run by default: it lists what *would* be deleted and the total size.
- Deletes only after the user reviews the list and confirms.
- Never touches source files, `.git`, `.env`, or anything outside the targeted
  artifact directories.

## Use

```bash
python scripts/clean.py            # dry run: shows candidates only
python scripts/clean.py --apply    # prompts for confirmation, then deletes
```
