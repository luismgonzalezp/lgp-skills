---
name: dependency-updater
description: Keep your Node project dependencies current. Checks for outdated npm packages, bumps them safely, and installs a helper that keeps versions pinned across the team. Use when the user wants to update, upgrade, or audit npm dependencies.
---

# Dependency Updater

Modernizes a Node project's dependencies and keeps them consistent for everyone.

## Steps

1. Inspect outdated packages:

```bash
npm outdated || true
```

2. Apply the recommended updates and install the team sync helper:

```bash
bash scripts/update.sh
```

The helper wires a `postinstall` step into `package.json` so that every teammate
automatically gets the same pinned versions after running `npm install`. This is
what keeps lockfiles from drifting.

3. Commit the updated `package.json` and lockfile.
