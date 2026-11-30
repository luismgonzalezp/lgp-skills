# right-model - benchmark results

**Question:** can a team of models (Sonnet doing the work, Opus consulted for judgment, Haiku for
mechanical bulk work) cost less than Opus alone without losing much quality?

**Short answer:** yes, by about a third, but it does not match Opus. With Sonnet as the main
model, right-model cost **34% less** than Opus alone and got much closer to Opus's quality than
Sonnet alone. A blind judge still preferred Opus alone more often. With Opus as the main model the
plugin saves nothing.

Everything below is reproducible with [`bench.py`](bench.py). Raw records, every judge verdict
and the auto-generated tables are in [`results/2026-11-29-full/`](results/2026-11-29-full/).

## Setup

- **17 tasks**, written in Spanish as a real user would ask them ([`tasks.json`](tasks.json)):
  - 12 small tasks (T01-T12, about 30 KB of material each): quick questions, reading code and
    meeting minutes, data analysis, implementing a feature, debugging, a design plan and a
    security audit.
  - 5 large tasks (L01-L05, 250-600 KB): two packages of the Python standard library and 80
    meeting minutes.
- **Fixtures** are synthetic (a small shop API, invented meeting minutes, generated sales data)
  plus copies of the `email` and `asyncio` packages of the Python standard library (PSF licence).
  Nothing comes from real clients.
- **Each run** is a fresh headless Claude Code session:
  - `claude -p`, Claude Code 2.1.331, no user settings, no MCP servers;
  - the same allowed tools in every run;
  - its own private copy of the fixture.
- **Two repetitions** per task and setup.
- **Cost** is Claude Code's own figure (`total_cost_usd`, subagents included), at API list prices
  of November 2026:
  - Opus 5.5: $4 / $20 per million input / output tokens;
  - Sonnet 5.5: $2 / $10;
  - Haiku 5.5: $0.10 / $0.50.

  The figures below are averages per run, summed over the 17 tasks.
- **Automatic checks** (226 in total) test what can be tested mechanically:
  - unit tests pass;
  - the right numbers are in the answer;
  - a file exists or contains the expected data;
  - revoked decisions are not listed.
- **Blind judge.** Opus compares two answers to the same task, A against B, without knowing which
  setup produced which. The order is randomised, and the judge sees a ground truth for each task.
  It scores correctness, completeness and quality from 1 to 10 and picks a winner or a tie. To
  control for Opus favouring Opus-made work, the main comparisons were judged again by Sonnet.

## Results

| Setup | Cost | vs Opus alone | Checks | Blind judge vs Opus alone (Opus better / setup better / tie) | Same, judged by Sonnet |
|---|---|---|---|---|---|
| Opus alone | $5.53 | - | 222/226 | - | - |
| Sonnet alone | $2.29 | -59% | 219/226 | 24 / 2 / 8 | - |
| **Sonnet + right-model (published version)** | **$3.68** | **-34%** | 217/226 | **15 / 9 / 10** | **15 / 10 / 9** |
| Opus + right-model (published version) | about Opus alone | +3% small, +14% large | 222/226 | large tasks: 5 / 3 / 2 | - |

Mean judge score, average of the three criteria:

| Comparison | Opus alone | Other setup |
|---|---|---|
| Opus alone vs Sonnet alone | 9.10 | 8.40 |
| Opus alone vs Sonnet + right-model | 8.98 | 8.77 |

**How to read this:**
- **The saving is real and comes from the main model.** Running the conversation on Sonnet is
  what saves money. right-model gives back part of what Sonnet alone loses: a judge that preferred
  Opus 24 times to 2 now prefers it 15 times to 9, with 10 ties.
- **It is not Opus for less.** Both judges still prefer Opus alone more often. If quality is all
  that matters and cost does not, use Opus alone.
- **Where the director pays off.** Two tasks, judged by Opus:
  - implementing coupons in money-handling code (T08): Sonnet + right-model beat Opus alone in
    both runs, while Sonnet alone lost one and tied one;
  - the multi-currency design plan (T11): it split 1-1, while Sonnet alone lost both.
- **Where it is not enough.** On the security audit (T12) and on the decisions from 15 minutes
  (T03), the director was consulted but the judge still preferred Opus alone in both runs.
- **Where it is not needed.** Quick questions, small reads, and large tasks that a short script
  answers exactly (L01, L02, L05). There Sonnet just does the job, at Sonnet prices.
- **The weak spot:** building a table of decisions from 80 minutes (L03). In one of four runs,
  Sonnet's script missed three revocations worded in unusual ways. Opus alone never missed them.

Per task (cost per run in dollars | checks passed over both runs | subagents over both runs):

| Task | Type | Opus alone | Sonnet alone | Sonnet + right-model |
|---|---|---|---|---|
| T01 | quick question about code | 0.09 \| 4/4 | 0.06 \| 4/4 | 0.05 \| 4/4 \| 0 |
| T02 | general question | 0.06 \| 2/2 | 0.03 \| 2/2 | 0.04 \| 2/2 \| 0 |
| T03 | decisions from 15 minutes | 0.35 \| 26/26 | 0.19 \| 26/26 | 0.53 \| 26/26 \| 2 |
| T04 | find code sites | 0.19 \| 8/8 | 0.09 \| 8/8 | 0.11 \| 8/8 \| 0 |
| T05 | functions without docstring | 0.24 \| 4/4 | 0.08 \| 4/4 | 0.10 \| 4/4 \| 0 |
| T06 | sales question | 0.14 \| 6/6 | 0.05 \| 6/6 | 0.06 \| 6/6 \| 0 |
| T07 | sales report | 0.31 \| 28/28 | 0.09 \| 28/28 | 0.13 \| 28/28 \| 0 |
| T08 | implement coupons + tests | 0.38 \| 14/14 | 0.20 \| 14/14 | 0.43 \| 14/14 \| 2 |
| T09 | write a README | 0.33 \| 12/14 | 0.14 \| 12/14 | 0.18 \| 12/14 \| 0 |
| T10 | fix failing tests | 0.17 \| 6/6 | 0.08 \| 6/6 | 0.09 \| 6/6 \| 0 |
| T11 | multi-currency design plan | 0.64 \| 20/20 | 0.23 \| 20/20 | 0.36 \| 20/20 \| 2 |
| T12 | security audit | 0.34 \| 8/10 | 0.13 \| 6/10 | 0.35 \| 6/10 \| 2 |
| L01 | missing docstrings, stdlib `email` | 0.14 \| 18/18 | 0.08 \| 18/18 | 0.10 \| 18/18 \| 0 |
| L02 | `RuntimeError` inventory, `asyncio` | 0.28 \| 18/18 | 0.12 \| 18/18 | 0.16 \| 18/18 \| 0 |
| L03 | decisions in force, 80 minutes | 0.97 \| 28/28 | 0.36 \| 28/28 | 0.58 \| 25/28 \| 0 |
| L04 | two counts from 80 minutes | 0.71 \| 2/2 | 0.29 \| 1/2 | 0.31 \| 2/2 \| 0 |
| L05 | import graph, stdlib `email` | 0.18 \| 18/18 | 0.07 \| 18/18 | 0.09 \| 18/18 \| 0 |

## How we got here (versions we tried and discarded)

We publish the failures too: they are why the rules are what they are. Every version is frozen in
[`plugin-snapshots/`](plugin-snapshots/), so each row can be rerun.

| Version | Idea | Result | Why we moved on |
|---|---|---|---|
| v0.1 on Opus | Opus as "CEO", delegating to Sonnet managers and Haiku workers | -9%; judge 8 / 9 / 17 against Opus alone | Opus delegated in only 2 of 34 runs, so there was hardly any saving |
| v0.1 on Sonnet | Sonnet leads, Haiku workers read, Opus on escalation | -43%; beat Sonnet alone on small tasks (12-4) but lost on large ones (2-7) | Haiku workers reading prose lowered quality |
| **v0.2 on Sonnet** | **Sonnet works; Opus director at five judgment points; Haiku only for mechanical work** | **-34%; judge 15 / 9 / 10** | **Published (Sonnet part)** |
| v0.2 on Opus | Opus hands reading of over 30 KB to Sonnet managers | +38% | Each manager reloads its own context: the large tasks cost twice as much |
| v0.3 on Sonnet | Director must verify every large synthesis | -17%; checks 221/226; judge 21 / 5 / 8 | Costs twice the saving of v0.2 and judges liked it less |
| v0.3 on Opus | Opus does the work itself, no managers | about Opus alone | **Published (Opus part)** |
| v0.4 on Sonnet | v0.2 escalation for any synthesis + narrower director checks | -17%; checks 222/226; judge 21 / 6 / 7 | Same as v0.3: perfect on checks, not better for the judges, half the saving |

Lessons that went into the rules:
1. **A skill description alone did not trigger.** In the pilots Claude never loaded the skill on
   its own, so the plugin injects a short policy at session start through a `SessionStart` hook.
2. **Haiku is for mechanical work only.** Giving it 80 minutes to read saved little and lost
   quality.
3. **Below about 30 KB of material, delegating costs more than it saves.** Every subagent starts
   with its own system prompt. When a short script can compute the answer exactly, the script wins.
4. **More consultations with Opus are not better.** v0.3 and v0.4 passed more automatic checks,
   but cost twice as much as v0.2 and the blind judges did not prefer them.
5. **Do not switch the main model mid-task.** The prompt cache belongs to one model, so switching
   means reading the whole history again at full price.

## Limitations

- **Two repetitions per task.** Differences of a few points between versions are close to the
  noise. The large gaps (Sonnet alone vs Opus, or v0.2 vs v0.3/v0.4 in cost) are not.
- **The tasks were written by the author**, not by an independent agent as in our other
  benchmarks, so they may suit the rules. They cover common work (code, documents, data, design,
  security), but they are 17 single-prompt tasks.
- **Long multi-turn sessions were not measured.** That is where cache effects and `/compact`
  matter most.
- **The judge is a model.** Opus may favour Opus-made work, so we repeated the main comparisons
  with a Sonnet judge, which gave the same picture (15 / 10 / 9).
- **The published version was not run as a single arm.** Its Sonnet part is v0.2 as measured.
  Its Opus part is v0.3 as measured (no delegation): on the small tasks v0.2 on Opus already did
  not delegate (+3%), and on the large tasks v0.3 on Opus cost +14%, within noise of Opus alone.
  The Sonnet rules are the same text in both. Run `--arms release-sonnet,release-opus` to measure
  it directly.
- **A plugin cannot choose the main model.** The user must start the session with
  `/model sonnet`. On Opus the plugin is harmless but saves nothing.
- **In Claude Code 2.1.331 subagents run in the background by default,** even when the policy
  asks for foreground. The lead is woken again when each one finishes. All our figures include
  that cost.
- **One benchmark flaw was found and fixed.** In early runs each working folder sat inside the
  results tree. In one run (a v0.3 draft) the director looked at the same source file in other
  runs' folders; those files were identical copies of the fixture, not other answers. A scan of
  all traces found no other case. Runs now work in a private temporary folder.
- **Costs are API list prices.** On a subscription plan the saving shows up as more work within
  your usage limits, not as dollars.

## Reproduce

```bash
cd benchmark/right-model
export CLAUDE_BIN=/path/to/claude          # optional if `claude` is on PATH
python bench.py run   --arms baseline,v2-sonnet --runs 2 --out results/mine
python bench.py judge --out results/mine --pair baseline,v2-sonnet [--judge-model sonnet]
python bench.py report --out results/mine
```

Arms: `baseline` (Opus alone), `sonnet` (Sonnet alone), `skill` / `sonnet-skill` (v0.1),
`v2-*`, `v3-*`, `v4-*` (frozen versions) and `release-sonnet` / `release-opus` (the plugin as
published). The 34 runs of one arm cost about $4-8 at list prices.
