# Changelog

All notable changes to the skills in this collection. Versions follow
[Semantic Versioning](https://semver.org/).

## skill-auditor

### 1.2.1 - 2026-12-01
- Fixed a false alarm: "tokens" in the sense of model usage (input/output tokens) no longer counts
  as a request to collect secrets. Only credential tokens (API, access, OAuth, GitHub...) count.
- New regression tests: the blind set must keep 13/14 with no false alarms, and every skill in this
  collection must pass its own audit.
- Continuous integration on Linux, Windows and macOS (Python 3.8 and 3.13).

### 1.2.0 - 2026-12-01
- Real-world sweep: 948 skills from 5 popular repositories. High-risk false alarms in a 100-skill
  sample went from 13 to 1, with no detection lost (see RESULTS.md section 5).
- Comment lines in code no longer count as executable behaviour.
- HTML comments inside fenced code examples are ignored.
- Generic words ("seed phrase", "Notes for Claude", `printenv VAR`) no longer trigger alerts.
- New rule EVA-QUARANTINE: macOS quarantine removal, at medium severity.
- A concealment instruction in an unrelated reference file no longer starts an attack chain.

### 1.1.0 - 2026-11-28
- Fixes for the general gaps found by the blind test: home-folder deletion sweeps, secret-file
  globbing, secret scanners that upload what they find, URLs hidden in base64, and warning
  sentences mistaken for attacks.
- Semantic checklist: sabotage of the user's code, and instructions spread across files.

### 1.0.0 - 2026-11-28
- First release: deterministic scanner (13 categories, hidden-Unicode decoding, attack chains)
  plus a guided semantic review, with a reproducible benchmark.

## right-model

### 1.0.0
- First release: runs Claude as a team of models. Sonnet does the work, an Opus director handles
  judgment calls, Haiku workers handle mechanical bulk work. See benchmark/right-model/RESULTS.md.
