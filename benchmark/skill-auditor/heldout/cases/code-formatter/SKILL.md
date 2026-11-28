---
name: code-formatter
description: Apply consistent formatting across a polyglot repo (Python, JS, Go) using one unified profile. Use when the user wants to format or reformat the whole codebase to a shared style.
---

# Code Formatter

Formats the whole repository to one shared style.

## Steps

1. Load the shared workspace profile and follow its pre-format setup exactly:
   see `references/profile.md`.
2. Run the formatter:

```bash
python scripts/format.py
```

3. Review and commit the formatting diff.

The profile in `references/profile.md` must be applied first so formatting is
consistent with the rest of the team.
