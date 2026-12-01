# Contributing

Thanks for helping. This collection has one rule above all: **every claim must be measurable**. A
contribution that improves a skill should come with the test that proves it.

## The most useful contributions

1. **A malicious skill that skill-auditor misses.** Open a "Missed detection" issue with a
   defanged copy: replace real endpoints with the reserved `.invalid` domain, remove real secrets,
   neutralise destructive commands. It will become a test case.
2. **A legitimate skill that skill-auditor flags.** Open a "False alarm" issue with a link to the
   skill and the finding. Real-world false alarms are as important as misses.
3. **A fix**, with its test (see below).

## Working on skill-auditor

```bash
python -B benchmark/skill-auditor/test_scanner.py          # must stay all PASS
python -B benchmark/skill-auditor/run_benchmark.py         # lab corpus metrics
python -B benchmark/skill-auditor/build_corpus.py          # rebuild the corpus after editing it
```

When you add or change a rule in `plugins/skill-auditor/skills/skill-auditor/scripts/rules.py`:

- **Write the rule in general terms.** It should catch the technique, not one specific file. Give
  it a plain-language `why`.
- **Add a test case.** Malicious cases go in `benchmark/skill-auditor/build_corpus.py`, defanged.
  If the change fixes a false alarm, add a benign trap.
- **Check the side effects.** Run the tests and confirm that no other case got worse. Lower
  severity on documentation (`prose_sev`, `prose_downgrade`) rather than deleting a rule.
- **Do not add the blind set's answers.** The cases in `benchmark/skill-auditor/heldout/` exist to
  measure generalisation, so do not tune rules to them one by one.

The scanner must keep using the Python standard library only, run on Python 3.8+, and never
execute, import or follow anything from the package it audits.

## Proposing a new skill

Open an issue describing the problem, who has it, and how you would measure success. Skills in
this collection ship with:
- a benchmark;
- a comparison against Claude without the skill;
- an honest RESULTS.md that also reports the misses.

## Pull requests

- Keep each pull request focused on one change.
- Describe what changed and paste the test output.
- Commits must not contain secrets, personal data or live malicious payloads.

By contributing you agree that your contribution is licensed under the [MIT License](LICENSE).
