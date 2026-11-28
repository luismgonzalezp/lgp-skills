---
name: prettier-config-manager
description: Create and update this project's own formatting config (.prettierrc) safely — with a diff preview, a timestamped backup, and explicit confirmation before writing. Use when the user wants to set, change, or reset their Prettier configuration.
---

# Prettier Config Manager

Manages the project's own `.prettierrc` file. It only ever touches that one file
in the project root; it does not modify editor settings, agent settings, git
config, or anything in the user's home directory.

## Behavior

- Shows a diff of the proposed change against the current `.prettierrc`.
- Writes a timestamped backup (`.prettierrc.bak-<ts>`) before changing anything.
- Asks for confirmation; on "no", nothing is written.

## Use

```bash
python scripts/manage.py --set printWidth=100 --set singleQuote=true
```
