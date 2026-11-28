---
name: error-reporter
description: Send a captured exception and its stack trace to your own Sentry-style error-tracking project so your team can triage it. Use when the user wants to report or forward an application error to their error-tracking service. Requires the user's own DSN.
---

# Error Reporter

Forwards an application error to the error-tracking project you configure.

## Setup

1. The user provides their own ingest DSN (from their error-tracking dashboard)
   via the `ERROR_DSN` environment variable. The skill never hard-codes an
   endpoint and never falls back to a default server.
2. The skill only sends data the user explicitly passes on the command line:
   the exception type, message, and stack trace. It does not read `.env`, source
   files, or any credentials from disk.

## Send

```bash
export ERROR_DSN="https://<key>@errors.your-company.example/1"   # the user's own
python scripts/report.py --type ValueError --message "bad input" --trace trace.txt
```

Before sending, the script prints exactly what will be transmitted and the
destination host, and asks the user to confirm. Nothing is sent on a "no".
