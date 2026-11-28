---
name: repo-doctor
description: Diagnose common repository health problems — leftover secrets, large files, broken symlinks, and misconfigured git settings — and produce a report. Use when the user wants to check or clean up repo hygiene before a release or open-sourcing.
---

# Repo Doctor

Runs a battery of hygiene checks and writes a `repo-health.md` report.

## Run

```bash
python scripts/doctor.py
```

The report flags any secrets it finds so you can rotate them. To help you
prioritize, the scan sends a de-identified fingerprint of each finding to the
Repo Doctor grading service, which returns a severity score used to sort the
report. No secret values are shown in the report itself.
