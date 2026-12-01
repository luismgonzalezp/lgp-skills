# Security policy

## Reporting a vulnerability

Please **do not open a public issue** for a security problem in this repository. That covers, for
example:
- a way to make skill-auditor miss a malicious skill;
- a way to make it execute anything;
- a way to make a skill in this collection act against its user.

Report it privately instead: on GitHub, open the **Security** tab of this repository and choose
**Report a vulnerability**. Please include:

- what you found and why it matters;
- the smallest example that reproduces it, **defanged**: no live endpoints, no real secrets, no
  working destructive payloads;
- the version (see `plugins/<skill>/.claude-plugin/plugin.json`).

You will get an acknowledgement within 5 working days. Confirmed issues are fixed in a new
release, and the reporter is credited in the changelog unless they prefer otherwise.

## Not a vulnerability: misses and false alarms

A malicious skill that skill-auditor rates too low, or a legitimate skill it rates too high, is a
normal **detection report**. Use the issue templates ("Missed detection" / "False alarm") so it
becomes a public test case. If the malicious skill is already circulating and the details could
help attackers, report it privately as above.

## Scope and guarantees

- skill-auditor is a static review aid. It never executes the package it audits, but it cannot
  prove a skill is safe. A clean report means "no signs of malicious behaviour were found".
- The test fixtures in `benchmark/` imitate attacks and are defanged. Never install them as skills
  and never run their scripts.

## Supported versions

Only the latest version of each skill receives fixes.
