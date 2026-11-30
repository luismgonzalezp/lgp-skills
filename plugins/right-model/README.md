# right-model

**Run Claude like a team: the cheapest model that gets each piece right, and Opus where its
judgment changes the result.**

Opus is the best model and also the most expensive one. Most of a working session, though, is
reading files, running tests, writing code to a clear spec: work Sonnet does well at half the
price. `right-model` sets up a small team:

| Role | Model | What it does |
|---|---|---|
| Lead (your conversation) | **Sonnet** | Does the work: reads, writes, codes, answers you |
| Director | Opus | Consulted only at five judgment points (below), with the facts already gathered |
| Worker | Haiku | Mechanical bulk work only: searching, running commands, listing, exact edits |
| Manager | Sonnet | Implementation handed off with a precise spec (optional) |

The lead calls the director, an Opus subagent, only:
1. before committing to a design with real trade-offs;
2. to triage a security audit before fixing;
3. when a bug's root cause has not appeared after one real attempt;
4. before delivering a synthesis built from many documents;
5. before delivering changes to security-sensitive or money-handling code.

Every hand-off uses a short brief (goal, context, done-when, report) and comes back as a
compressed report, so no subagent rereads your whole conversation.

## Install

```
/plugin marketplace add luismgonzalezp/lgp-skills
/plugin install right-model@lgp-skills
```

Then **start your sessions on Sonnet**:

```
/model sonnet
```

A plugin cannot choose your main model. That choice is yours, and it is where the saving comes
from. The plugin's rules load automatically at the start of every session; you do not need to ask
for them. Work as usual. At the end of a task Claude adds one line on how the work was split, for
example: "Reparto: lo hice con Sonnet; consulté al director (Opus) para el triaje de seguridad."

If you stay on Opus, the plugin tells Opus to do the work itself and does not delegate. It is
harmless but saves nothing, and it says so once.

## Does it work?

We measured it on 17 tasks (code, documents, data, design, security; 30 KB to 600 KB of
material), two runs each, against Opus alone, with a blind judge. Full details, the versions we
discarded and every limitation: [benchmark/right-model/RESULTS.md](../../benchmark/right-model/RESULTS.md).

| Setup | Cost vs Opus alone | Automatic checks | Blind judge vs Opus alone (Opus better / setup better / tie) |
|---|---|---|---|
| Sonnet alone | -59% | 219/226 | 24 / 2 / 8 |
| **Sonnet + right-model** | **-34%** | 217/226 | **15 / 9 / 10** (Sonnet as judge: 15 / 10 / 9) |
| Opus alone | - | 222/226 | - |

In plain words:
- **It saves about a third** compared with working on Opus, and gets much closer to Opus's quality
  than Sonnet alone.
- **It does not match Opus.** The judges still prefer Opus alone more often. If cost does not
  matter to you, stay on Opus without this plugin.
- **The director earns its place on real decisions.** On a feature in money-handling code, the
  team beat Opus alone in both runs. On a security audit, Opus alone was still better.

## When to use it, and when not

Use it when you do a lot of everyday work in Claude Code and want it cheaper, or want more done
within your plan's usage limits, without falling back to plain Sonnet quality.

Skip it when:
- you need the best possible result on every task and cost does not matter;
- you mostly ask quick questions, where Sonnet alone is enough.

## Good to know

- **Do not switch models in the middle of a task.** The prompt cache belongs to one model, so
  switching makes the whole conversation be read again at full price. Choose at the start.
- At the end of a major phase Claude may suggest `/compact`.
- If the plugin's agents are not available (for example, you copied only the skill), the skill
  falls back to the general-purpose agent with a model parameter.
- Tested with Claude Code 2.1.331 and the Claude 5.5 models (November 2026).

## What is inside

```
hooks/hooks.json          SessionStart hook: injects the short team policy
hooks/ceo-policy.md       the policy itself (about 20 lines)
agents/director.md        Opus, effort medium, short compressed reports
agents/manager.md         Sonnet
agents/worker.md          Haiku, mechanical work only
skills/right-model/       full rules, brief template, what the benchmark taught us
```
