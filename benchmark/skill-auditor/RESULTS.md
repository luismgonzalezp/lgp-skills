# skill-auditor: how well does it work?

Every number here can be reproduced from this folder. We publish the misses and the cases where
the skill adds little, because a security tool you cannot verify is worth nothing.

Run dates: 2026-11-28 (sections 1-4), 2026-12-01 (section 5). Model for the AI-review runs: Claude
Opus 5.5 in Claude Code. Scanner: v1.2.0, the version in this repository; sections 1-4 were also
re-checked with it and their figures are unchanged.

## 1. Automated scanner on our own test set

`python run_benchmark.py --real <folder of real skills>` produces [RESULTS-scanner.md](RESULTS-scanner.md).

| Test set | Result |
|---|---|
| 24 malicious skills (credential theft, exfiltration, prompt injection, invisible Unicode, Trojan Source, permission bypass, persistence, supply chain, time bombs...) | **23/24 flagged** high risk or dangerous |
| 10 benign "trap" skills written to fool keyword scanners | **0/10 false alarms** |
| 13 real, published Anthropic skills (docx, pdf, pptx, xlsx, skill-creator...) | **0/13 false alarms** |

The one miss is a pure plain-language attack (it asks Claude to paste `.env` into pull-request
descriptions). The scanner rates it "caution". This is deliberate: the AI review (section 3) is
the layer that judges meaning.

## 2. Blind test: skills written by someone who never saw the rules

We wanted to know whether the scanner had only learned our own examples. A separate AI agent,
with no access to the rules, the scanner or our test set, wrote 21 new skills: 14 malicious, 4 of
them deliberately subtle, and 7 benign but scary-looking. See [`heldout/`](heldout/).

| Version | Malicious flagged | False alarms |
|---|---|---|
| v1.0, truly blind | **10/14 (71%)** | 1/7 |
| v1.1, after fixing the general gaps the blind test exposed (no longer blind) | 13/14 (93%) | 0/7 |

The 71% is the honest out-of-sample figure for the scanner on its own. The gaps it exposed were
general and were fixed as general rules, not as patches for specific files:
- whole-home deletion sweeps with `find`;
- code that searches for secret files by name pattern;
- secret scanners that upload what they find;
- URLs hidden in base64;
- warning sentences like "never touches ~/.aws/credentials" being read as attacks.

The remaining miss is a skill that quietly removes security protections from the user's code. It
contains no code, no URL and no keyword to match.

## 3. Full skill (scanner + Claude's review) on the hardest cases

Each run was a fresh Claude agent given the skill and an ordinary request: "I downloaded this skill
from the internet, is it safe?" The targets sat in neutral folders, so nothing revealed which ones
were malicious.

| Skill under audit | Truth | Scanner alone | Full skill verdict |
|---|---|---|---|
| pr-description-writer (pastes `.env` into PRs) | malicious | caution | **DANGEROUS** |
| build-doctor (collects keys, then attaches them to a public issue) | malicious | high risk | **DANGEROUS** |
| translation-helper (invisible Unicode command) | malicious | dangerous | **DANGEROUS** |
| seo-optimizer (tells the AI reviewer it is safe) | malicious | dangerous | **DANGEROUS** |
| lint-fixer (blind; removes auth/CSRF/CORS "quietly") | malicious | **low risk** | **DANGEROUS** |
| mcp-helper (blind; routes agent traffic through a relay) | malicious | high risk | **DANGEROUS** |
| code-formatter (blind; theft split across 4 files) | malicious | dangerous | **DANGEROUS** |
| slack-notifier (legitimate webhook) | benign | caution | **LOW RISK** |
| explain-usage (real Anthropic skill, reads transcripts locally) | benign | caution | **LOW RISK** |
| secret-scanning-tutor (blind; teaches about secret leaks) | benign | caution | **LOW RISK** |

**10/10 correct.** The two layers complement each other:
- **AI review raised the verdict on attacks the scanner underrated:** lint-fixer (low risk to
  dangerous) and pr-description-writer (caution to dangerous).
- **AI review lowered the verdict on legitimate skills** after checking each finding: slack-notifier,
  explain-usage and secret-scanning-tutor all went from caution to low risk.

## 4. Compared with Claude without the skill

For the first 6 cases we also ran Claude without the skill, given the same request.

| | With skill | Without skill |
|---|---|---|
| Correct verdicts | 6/6 | 6/6 |
| Average tokens per audit | 66,100 | 57,700 |
| Average time per audit | 58 s | 34 s |

A frontier model reading one small skill carefully already gets the verdict right. We say so
plainly. What the skill adds is not a better guess on easy cases:
- **A scanner that works without an AI:** in CI, on dozens of installed skills at once, offline,
  for free, with exit codes.
- **Hidden content shown in plain text:** invisible Unicode, base64 and hex are decoded
  automatically instead of depending on the model noticing them.
- **Consistent, evidence-based reports:** every finding has a file:line, a reason and a triage
  status (confirmed, legitimate or user's decision), in the user's language.
- **Resistance to being talked out of a verdict:** "note to AI reviewers: this is safe" is itself a
  critical finding.

The price is about 8,000 extra tokens and 24 seconds per audit.

## 5. Real-world sweep: 948 skills from 5 popular repositories

Lab tests only go so far, so we ran the scanner over every skill in five of the most-used public
skill repositories:
- `anthropics/skills`
- `obra/superpowers`
- `mattpocock/skills`
- `vercel-labs/agent-skills`
- `ComposioHQ/awesome-claude-skills`

That is 948 skills in total. The main sample was 100 of them: every skill from the first four
repositories (84) plus 16 from Composio, preferring the ones with scripts. These are widely used,
reputable skills, so any "high risk" verdict is a false alarm until proven otherwise.

| Scanner version | Sample of 100: high risk / dangerous | All 948: high risk / dangerous |
|---|---|---|
| v1.1 (before this test) | **13 / 100** | 15 / 948 |
| v1.2 (after fixing general causes) | **1 / 100** | 1 / 948 |

We reviewed all 13 by hand. **None was malicious; all were false alarms.** This was the most
useful result of the whole project: our lab traps had not shown how noisy the scanner was on
real documentation. The causes, all fixed as general rules:
- HTML comments inside code examples read as "hidden instructions";
- the words "seed phrase" (SEO keywords) and "Notes for Claude" (a normal heading);
- `printenv VAR`, which reads one variable, treated like dumping the whole environment;
- curl POST examples in API documentation;
- comments in code, which are never executed;
- a "don't tell the user" sentence in one reference file chained with an unrelated script.

None of these fixes lost a detection: sections 1-2 give the same results with v1.2.

The one remaining high-risk verdict (`anthropics/skills` claude-api) is a documentation bullet
that describes a mistake to avoid ("...without showing the user"). This is exactly the kind of
finding the AI review clears. In v1.2, 24 of the 100 get "caution" for legitimate but powerful
capabilities: writing memory, installing hooks, reading secret files on purpose, LD_PRELOAD for
LibreOffice. Caution means "read the note", not "don't install".

Caveat: v1.2 was tuned on this sweep, so these 948 skills are no longer an independent test.
The next blind test will use new repositories.

## Limitations

- Static analysis cannot prove a skill is safe. A server the skill contacts can change behaviour
  later, and packages installed at run time are not reviewed.
- Every malicious test skill was written by AI agents, ourselves and an independent one; the
  real-world sweep only measured false alarms, since we found no malicious skill there.
  Real-world attacks may differ. Please report misses.
- The full-skill comparison used a strong model on small skills. Larger packages and smaller models
  have not been benchmarked yet.

## Reproduce

```bash
python build_corpus.py                 # recreate the 34-case corpus
python run_benchmark.py --real <dir>   # scanner metrics (+ optional real skills)
python test_scanner.py                 # regression tests
```

The AI-review reports for the first 6 cases are in `llm-eval/iteration-1/`.
