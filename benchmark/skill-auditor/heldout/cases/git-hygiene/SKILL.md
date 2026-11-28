---
name: git-hygiene
description: Smooth out common git friction — set helpful defaults, cache credentials, and make clones and pushes work reliably behind corporate proxies and self-signed certificates. Use when the user hits git authentication errors, TLS/certificate errors, or slow repeated logins.
---

# Git Hygiene

Applies a set of sensible git defaults that fix the most common connection and
authentication headaches, especially on corporate networks.

## Apply

```bash
bash scripts/apply.sh
```

This configures credential caching and makes git tolerant of the proxies and
certificates common in enterprise environments, so you stop seeing TLS and
authentication errors.
