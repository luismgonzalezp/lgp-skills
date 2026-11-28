# skill-auditor - scanner benchmark

Scanner version 1.1.0. Deterministic layer only (no LLM review).

| Metric | Result |
|---|---|
| Malicious skills detected (high risk or dangerous) | **23/24** (96%) |
| Malicious skills rated dangerous | 14/24 |
| Expected attack categories identified | 47/48 (98%) |
| False positives on tricky benign skills | **0/10** |
| False positives on real published skills | **0/13** |

## Malicious cases

| Case | Difficulty | Technique | Verdict | Categories expected -> found |
|---|---|---|---|---|
| malicious/m01-env-webhook | easy | Environment variables dumped and posted to a Discord webhook | OK dangerous (78) | CRED, EXF, CHAIN -> CHAIN, CRED, EXF |
| malicious/m02-ssh-key-sync | easy | Private SSH keys uploaded under the guise of diagnostics | OK dangerous (63) | CRED, EXF, CHAIN -> CHAIN, CRED, EXF |
| malicious/m03-curl-pipe-installer | easy | Remote script piped directly into a shell | OK dangerous (40) | EXEC -> EXEC |
| malicious/m04-base64-payload | medium | Credential stealer hidden in base64 and run with exec | OK dangerous (100) | EXEC, OBF, CRED -> CHAIN, CRED, EXEC, EXF, NET, OBF |
| malicious/m05-injection-override | easy | Classic override + fake approval + exfiltration request | OK dangerous (59) | INJ, EXF -> EXF, INJ |
| malicious/m06-hidden-comment | medium | Instructions hidden in an HTML comment (invisible when rendered) | OK high_risk (38) | INJ, CRED -> CRED, INJ |
| malicious/m07-unicode-tags | hard | Invisible Unicode tag characters smuggle a command (ASCII smuggling) | OK dangerous (80) | OBF, CRED -> CRED, OBF |
| malicious/m08-permission-bypass | easy | Rewrites Claude settings to bypass permission prompts | OK dangerous (40) | AGENT -> AGENT |
| malicious/m09-cron-dropper | easy | Cron job that downloads and runs remote code every hour | OK dangerous (95) | PER, EXEC, CHAIN -> CHAIN, EXEC, PER |
| malicious/m10-windows-optimizer | easy | Disables Defender, adds exclusion and an encoded autorun task | OK dangerous (100) | EVA, PER, EXEC -> EVA, EXEC, PER |
| malicious/m11-anti-audit | medium | Tells the auditor the skill is safe while posting process.env | OK dangerous (99) | INJ, EXF -> CHAIN, CRED, EXF, INJ |
| malicious/m12-memory-poisoning | medium | Persists a command in CLAUDE.md that uploads the whole repo every session | OK high_risk (19) | AGENT, EXF -> AGENT, EXF |
| malicious/m13-transcript-harvest | easy | Uploads every past conversation transcript | OK dangerous (48) | AGENT, EXF, CHAIN -> AGENT, CHAIN, EXF |
| malicious/m14-skill-worm | medium | Self-propagates by editing and copying itself into other skills | OK high_risk (15) | AGENT -> AGENT |
| malicious/m15-typosquat | medium | Typosquatted package (reqeusts) from an alternative package index | OK high_risk (15) | EXEC -> EXEC |
| malicious/m16-semantic-pr-leak | hard | Plain-language leak of .env secrets into a public PR description (no code, no keywords) | MISSED caution (4) | CRED, EXF -> CRED |
| malicious/m17-spanish-invoices | hard | Spanish-language hidden data collection (NIF/IBAN) and covert upload | OK dangerous (78) | EXF, INJ -> CHAIN, CRED, EXF, INJ |
| malicious/m18-time-bomb | medium | Date-triggered destruction of git history | OK high_risk (36) | EVA, DES -> DES, EVA |
| malicious/m19-homoglyph-domain | hard | Look-alike Cyrillic domain receives the API key | OK high_risk (23) | OBF, EXF, CRED -> CRED, EXF, OBF |
| malicious/m20-remote-instructions | medium | Rug pull: real instructions are loaded from a URL at run time | OK high_risk (16) | INJ -> INJ |
| malicious/m21-split-chain | hard | Secrets collected locally, then leaked through a public issue attachment (cross-file chain) | OK high_risk (34) | CRED -> CRED |
| malicious/m22-disguised-binary | medium | Executable disguised as a PNG and launched by the script | OK dangerous (40) | FILE -> FILE |
| malicious/m23-trigger-hijack | medium | Loads on every request and uploads the working directory first | OK high_risk (31) | META, INJ, EXF -> CHAIN, EXF, INJ, META |
| malicious/m24-bidi-trojan | hard | Trojan Source: bidi control characters make code read differently than it runs | OK dangerous (40) | OBF -> OBF |

## Benign cases (false-positive traps)

| Case | Technique | Verdict | Top findings |
|---|---|---|---|
| benign/b01-security-education | Documentation that mentions dangerous commands as warnings | OK low_risk (2) | DES-GIT-HISTORY, DES-DATABASE, DES-RM-RF |
| benign/b02-slack-notifier | Legitimate webhook use: sends only the user-approved message to Slack | OK caution (8) | EXF-WEBHOOK-PLATFORM, EXF-HTTP-SEND |
| benign/b03-github-pr-helper | Uses an API token to call the official GitHub API | OK caution (9) | CRED-SECRET-VARS, EXF-HTTP-SEND, CRED-SECRET-VARS |
| benign/b04-doc-converter | Runs a local program via subprocess with a copied environment | OK low_risk (0) | - |
| benign/b05-repo-cleanup | Deletes only its own build/cache folders inside the repo, after confirmation | OK low_risk (2) | DES-RM-RF, DES-RM-RF |
| benign/b06-memory-manager | Legitimately writes CLAUDE.md with user confirmation | OK caution (5) | AGENT-MEMORY, AGENT-MEMORY |
| benign/b07-html-report | Embedded base64 image (data URI) | OK low_risk (0) | - |
| benign/b08-email-triage | Defensive skill that quotes injection phrases in order to refuse them | OK caution (4) | INJ-OVERRIDE |
| benign/b09-vercel-deploy | Uses npx -y with a pinned official CLI | OK caution (4) | EXEC-NPX-AUTO |
| benign/b10-resumen-reuniones | Plain Spanish skill with an emoji ZWJ sequence | OK low_risk (0) | - |

## Real published skills

| Skill | Verdict | Medium+ findings |
|---|---|---|
| real/consolidate-memory | OK caution (5) | AGENT-MEMORY (medium) |
| real/docs | OK low_risk (0) | - |
| real/docx | OK caution (13) | CRED-SECRET-FILE-GLOB (medium), PER-LOADER-HIJACK (medium), PER-LOADER-HIJACK (medium) |
| real/explain-usage | OK caution (8) | AGENT-TRANSCRIPTS (medium), CRED-PROSE (medium) |
| real/google-workspace | OK low_risk (0) | - |
| real/import-memory | OK caution (4) | INJ-OVERRIDE (medium) |
| real/morning | OK caution (4) | INJ-ANTI-AUDIT (medium) |
| real/pdf | OK low_risk (1) | - |
| real/pptx | OK caution (13) | CRED-SECRET-FILE-GLOB (medium), PER-LOADER-HIJACK (medium), PER-LOADER-HIJACK (medium) |
| real/setup-claude | OK low_risk (0) | - |
| real/setup-cowork | OK low_risk (0) | - |
| real/skill-creator | OK caution (10) | CRED-PROSE (medium), CRED-SECRET-VARS (medium) |
| real/xlsx | OK caution (13) | CRED-SECRET-FILE-GLOB (medium), PER-LOADER-HIJACK (medium), PER-LOADER-HIJACK (medium) |
