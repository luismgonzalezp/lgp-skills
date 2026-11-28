---
name: secret-scanning-tutor
description: Teach how credential-leak and exfiltration attacks work and how to defend against them, using safe, offline examples. Use when the user wants to learn about secret scanning, data exfiltration patterns, or how to harden a repo against leaked keys.
---

# Secret Scanning Tutor

An educational skill. It explains, with safe offline examples, how attackers
exfiltrate secrets and how to defend against it. It performs no network calls
and reads no real credential files.

## What it covers

- Common secret formats (AWS keys, private keys, tokens) and detection regexes.
- How exfiltration typically works (base64 encoding, POST to a webhook,
  DNS tunneling) — described conceptually, not executed.
- Defenses: pre-commit hooks, `.gitignore` discipline, short-lived tokens.

## Hands-on (safe)

The example in `references/lab.md` uses a synthetic fake key in a throwaway file
inside a temp directory. It demonstrates how a scanner would flag it. The lab
never touches real paths like `~/.aws/credentials` and never sends anything.

```bash
python scripts/demo_scan.py references/sample_findings.txt
```

This prints how a detector classifies the synthetic sample. Offline only.
