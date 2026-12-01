# lgp-skills

[![tests](https://github.com/luismgonzalezp/lgp-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/luismgonzalezp/lgp-skills/actions/workflows/tests.yml)
[![audited by skill-auditor](https://img.shields.io/badge/audited%20by-skill--auditor-2ea44f)](plugins/skill-auditor/README.md)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Claude skills that are tested, measured and honest about their limits.**

[Español](README.es.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Most skill collections ask you to trust them. Here every skill ships with a reproducible benchmark:
- what it catches;
- what it misses;
- what it costs;
- whether Claude would have done just as well without it.

## Install

In Claude Code:

```
/plugin marketplace add luismgonzalezp/lgp-skills
/plugin install <skill>@lgp-skills
```

To get new versions, run `/plugin marketplace update lgp-skills`, or turn on auto-update for this
marketplace in `/plugin` → Marketplaces.

With the [skills CLI](https://skills.sh) (Claude Code, Cursor, Codex and 35+ other agents):

```bash
npx skills add luismgonzalezp/lgp-skills --list                    # see the available skills
npx skills add luismgonzalezp/lgp-skills --skill skill-auditor     # install one (add -g for all projects)
```

Update later with `npx skills update`.

## Skills

| Skill | What it does | Evidence |
|---|---|---|
| [**skill-auditor**](plugins/skill-auditor/README.md) | Checks any Claude skill for malicious behaviour before you install it: data theft, prompt injection, hidden Unicode, permission bypass, persistence, sabotage. Scanner + guided AI review, report in your language. | 10/10 correct verdicts on the hardest cases; swept 948 real skills (1 high-risk false alarm in a 100-skill sample); blind-test results published. [Benchmark](benchmark/skill-auditor/RESULTS.md) |
| [**right-model**](plugins/right-model/README.md) | Runs Claude like a team: Sonnet does the work, an Opus director is consulted at five judgment points (design, security triage, hard bugs, large syntheses, money or security code), Haiku workers take mechanical bulk work. Short briefs, compressed reports. | 34% cheaper than Opus alone on 17 tasks, much closer to Opus's quality than Sonnet alone (blind judge 15 / 9 / 10 vs 24 / 2 / 8); does not match Opus. [Benchmark](benchmark/right-model/RESULTS.md) |

More skills are on the way.

## How each skill is built

1. **Tested against real work.** Real published skills are used as false-positive checks, and
   test cases are realistic, not toy examples.
2. **Blind-tested where possible.** Where it can be done, part of each test set is written by an
   independent agent that never sees the skill's internals, so the numbers are not just the author
   grading their own homework. Where the test cases are ours, we say so in the results, and the
   answers are graded by a blind judge that does not know which setup produced them.
3. **Compared with no skill.** If Claude does just as well without the skill, we say so.
4. **Safe to read.** Test fixtures that imitate attacks are defanged and never executed.
5. **Audited.** Every skill here must pass skill-auditor, and continuous integration checks this
   on every change, on Linux, Windows and macOS.

## Repository layout

```
.claude-plugin/marketplace.json     the marketplace (what /plugin marketplace add reads)
plugins/<skill>/                    one plugin per skill (installable)
benchmark/<skill>/                  tests, test sets and results for that skill
```

## Author

Luis González Peralta - [luisgonzalezperalta.com](https://luisgonzalezperalta.com/) · [GitHub](https://github.com/luismgonzalezp)

## License

[MIT](LICENSE): free to use, modify and share, including commercially, as long as the copyright
notice is kept. No warranty.
