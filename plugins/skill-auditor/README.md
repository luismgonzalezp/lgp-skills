# skill-auditor

**Check a Claude skill for malicious behaviour before you install it.**

Skills are instructions and scripts that Claude follows with *your* permissions. A malicious skill
does not need an exploit: one sentence can ask Claude to read `~/.ssh`, paste your `.env` into a
pull request, or stop asking before it runs commands. People install skills from GitHub every day
without reading them.

`skill-auditor` reviews a skill in two layers:

1. **A deterministic scanner** (Python, standard library only, offline). It catches what humans
   miss:
   - invisible Unicode, decoded to plain text automatically;
   - base64, hex and compressed payloads;
   - look-alike domains;
   - known exfiltration endpoints;
   - 70+ risk patterns across 13 categories;
   - dangerous **combinations**, such as "reads credentials" plus "sends data out".
2. **Claude's semantic review**, guided by the skill. It catches what patterns cannot:
   - plain-language attacks;
   - sabotage of your code's security;
   - attacks split across files.

   It also clears false alarms with a stated reason.

The result is a plain-language report in your language with a verdict (**DANGEROUS / HIGH RISK /
CAUTION / LOW RISK**), evidence for every finding (`file:line`), and what to do.

## Install

```
/plugin marketplace add luismgonzalezp/lgp-skills
/plugin install skill-auditor@lgp-skills
```

Then just ask Claude:

> Is this skill safe to install? https://github.com/someone/some-skill
>
> Audit all my installed skills.
>
> Revisa esta skill antes de que la instale: ./downloads/pdf-magic

Other ways to install:

- With the [skills CLI](https://skills.sh), which works with Claude Code, Cursor, Codex and more:
  `npx skills add luismgonzalezp/lgp-skills --skill skill-auditor` (add `-g` for all projects).
- By hand: copy `skills/skill-auditor` into `~/.claude/skills/`.

## Does it work?

We measured it, including a **blind test** written by an independent agent that never saw the
rules. Full details, misses included: [benchmark/skill-auditor/RESULTS.md](../../benchmark/skill-auditor/RESULTS.md).

| | Result |
|---|---|
| Scanner, 24 malicious test skills | 23/24 flagged |
| Scanner, 23 benign skills (10 traps + 13 real Anthropic skills) | 0 false alarms |
| Scanner, blind test (never seen before) | 10/14 flagged (v1.0) -> 13/14 after fixing general gaps (v1.1) |
| **Full skill (scanner + Claude review), hardest cases** | **10/10 correct verdicts** |
| Scanner, real-world sweep of 948 skills from 5 popular repos | high-risk false alarms on the 100-skill sample: 13 (v1.1) -> 1 (v1.2) |

We also publish where it adds little: on a single small skill, Claude Opus without the skill
reached the same verdicts, using fewer tokens. The skill's value is:
- a scanner that runs anywhere, including CI;
- hidden content shown in plain text;
- consistent, evidence-based reports;
- resistance to text that tries to talk the reviewer into "it's safe".

## Use the scanner on its own (no AI needed)

```bash
SCAN=plugins/skill-auditor/skills/skill-auditor/scripts/scan.py
python $SCAN path/to/skill                 # readable report
python $SCAN some.skill --format json      # .skill / .zip supported
python $SCAN ~/.claude/skills              # every installed skill
```

Exit codes: `0` low risk, `1` caution, `2` high risk, `3` dangerous. That makes it a CI gate:

```yaml
# .github/workflows/skill-audit.yml
on: [pull_request]
jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: curl -sSLo scan.zip https://github.com/luismgonzalezp/lgp-skills/archive/refs/heads/main.zip && unzip -q scan.zip
      # fail the job only on high risk (2) or dangerous (3); "caution" (1) passes
      - run: python lgp-skills-main/plugins/skill-auditor/skills/skill-auditor/scripts/scan.py skills --min-severity medium || [ $? -lt 2 ]
```

## What it looks for

| Category | Examples |
|---|---|
| Data exfiltration | uploads with curl/requests/fetch, hard-coded webhooks, DNS exfiltration, "send it to this URL" instructions |
| Credentials | `~/.ssh`, `~/.aws`, `.env`, browser cookie stores, keychains, wallets, environment dumps, secret-file sweeps |
| Agent tampering | permission bypass, allow-all rules, hooks, MCP servers, CLAUDE.md / memory poisoning, editing other skills, reading transcripts |
| Prompt injection | instruction overrides, "don't tell the user", fake system/Anthropic messages, notes to AI reviewers, remote instructions (rug pull) - English and Spanish |
| Code execution | `curl \| bash`, encoded PowerShell, decode-and-exec, custom package indexes, download-and-run |
| Destructive | home/drive wipes, ransomware markers, force-push, DROP TABLE |
| Persistence & evasion | cron, services, autoruns, shell profiles, SSH keys, disabling antivirus/firewall, time bombs |
| Hidden content | Unicode tag smuggling, zero-width and bidi characters (Trojan Source), homoglyphs, HTML comments, encoded URLs |
| Packaging | executables disguised as images, binaries, nested archives, symlinks escaping the folder |
| Sabotage (AI review) | instructions that quietly remove auth, CSRF, validation or TLS checks from your code |

Each rule has a plain-language reason in [`scripts/rules.py`](skills/skill-auditor/scripts/rules.py).
Each category is explained, with how to tell it from legitimate use, in the
[threat catalog](skills/skill-auditor/references/threat-catalog.md).

## Safety

- The scanner never executes, imports or follows anything from the skill it audits.
- The scanner trusts its own signature files only when they are byte-identical, checked by
  SHA-256. A tampered copy is scanned like any other file.
- No tool can prove a skill is safe. A clean report means "no signs of malicious behaviour were
  found", nothing more.
