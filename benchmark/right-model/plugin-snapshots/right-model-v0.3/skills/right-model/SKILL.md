---
name: right-model
description: Puts each piece of work on the cheapest Claude model that will get it right - Sonnet does the work, Opus is called in as a "director" for the judgment calls (design trade-offs, security triage, hard root causes, verifying a synthesis, reviewing sensitive changes), and Haiku "workers" take mechanical bulk work - through subagents with short briefs and compressed reports. Use it at the start of any task that needs more than a handful of tool calls - implementing features, fixing bugs, audits, design plans, reports built from many documents, large searches - and whenever the user asks to save tokens or money, use cheaper models, "use the right model", "delegate", "equipo de modelos", "ahorrar tokens" or "usa el modelo adecuado". Not needed for a quick question or a one-file change.
---

# right-model: the right model for each piece of work

A team of three models, used where each one pays off:

| Role | Agent | Model | Price vs Opus* | What it does |
|---|---|---|---|---|
| Lead | the main conversation | Sonnet (recommended) or Opus | 1/2 or 1x | Understands the goal, does the work, answers the user |
| Director | `right-model:director` | Opus | 1x | Judgment calls a Sonnet lead escalates |
| Manager | `right-model:manager` | Sonnet | 1/2 | Implementation handed off with a precise spec (optional) |
| Worker | `right-model:worker` | Haiku | 1/40 | Mechanical bulk work |

\* Claude API list prices, November 2026: Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50
per million input/output tokens.

If the plugin agents are not available, use the general-purpose agent with the `model` parameter
(`opus`, `sonnet`, `haiku`) and paste the brief and the report format into the prompt.

## What our benchmark taught us (and why the rules are what they are)

- **The model of the main conversation is the biggest lever.** Sonnet alone cost 59% less than Opus
  alone on our 17 tasks, but a blind judge preferred Opus's work 24 times to 2. The point of this
  skill is to keep most of that saving while getting Opus's judgment where it changes the result.
- **Escalating to Opus works.** On a design task, a Sonnet lead that consulted the director produced
  work the blind judge preferred to Sonnet alone in both runs.
- **Haiku is for mechanical work, not comprehension.** Handing the reading of 80 meeting minutes to
  Haiku workers saved little against a Sonnet lead and lowered quality.
- **An Opus lead should not hand reading to Sonnet managers.** In v0.2 it did, on two large
  reading tasks, and those tasks cost about twice as much with no gain in quality: every manager
  loads its own context again. With an Opus lead the plugin cannot save money; the saving comes
  from running the main conversation on Sonnet.
- **Scripts over prose miss things.** A Sonnet lead that built a table of decisions from 80
  minutes with grep missed three revocations worded in unusual ways. That is exactly what the
  director's sample check is for, even when a script produced the result.
- **Small material: do not delegate.** Each subagent starts with its own system prompt; below
  roughly 30 KB of material a hand-off costs more than it saves. And when a short script can compute
  the answer (parsing code with `ast`, aggregating a CSV), writing the script beats any delegation.

## If you are running on Sonnet (recommended)

Do the work yourself: reading, writing, coding. Call the director at these five points, and only
these:

1. **Design with real trade-offs** - before committing to an architecture or plan: send the options
   and constraints you found; follow its decision.
2. **Security audit** - before fixing: send your findings for severity triage and for anything you
   missed in the riskiest files.
3. **Stuck on a bug** - when one real attempt has not found the root cause.
4. **Synthesis of a large corpus** - before delivering a table, count or report extracted from prose
   across many documents (roughly 20+ files or 100+ KB): send your draft, the source paths and how
   you extracted it; ask it to check about 10 entries and grep for cases your method would miss, without re-reading
   the whole corpus. This
   applies even when a script or grep produced the result. Not needed when a parser reads the
   source exactly (Python's `ast`, a CSV).
5. **Sensitive changes** - before delivering changes to security-sensitive or money-handling code:
   ask for a review of the diff.

At the start of a task, check which of these points apply and put "consult the director" as a step
in your plan, so it is not forgotten at the end. Give the director what you already know (paths,
findings, your draft) so it does not re-read everything, and ask for a short answer. Use workers for
mechanical bulk work.

## If you are running on Opus

Do the work yourself; do not hand reading or writing to managers (it costs more and the quality does
not improve). Delegate only mechanical bulk work to workers. Do not call the director: you are it.
If cost matters, tell the user once, in one line at the end of the first task, that `/model sonnet`
at the start of the next session gives most of the quality for about a third less.

## Workers: mechanical only

Searching a large tree for names or patterns, running tests or commands and reporting the key
lines, listing and counting files, mechanical edits with an exact spec. Never understanding prose,
judging what matters or extracting meaning.

## How to delegate

- **Foreground, in parallel.** Launch agents in the foreground; send several in one message when
  they are independent, so they run in parallel and come back together in one turn. Do not use
  `run_in_background`: every background agent that finishes wakes you again, and each wake-up
  re-reads your whole context (in our benchmark it almost doubled the cost of a task).
- **Short brief** (5-15 lines). The subagent sees nothing of the conversation:

```
GOAL: <one sentence: what must be true when you are done>
CONTEXT: <paths, facts already found, decisions already taken>
DO / DON'T: <scope: files it may change, things not to touch>
DONE WHEN: <checkable criteria>
REPORT: <what to send back, and how long; long results go into a file>
```

- **Compressed report back.** The agents answer with status, result, evidence and confidence. Long
  content goes into files. Spot-check what matters (run the tests, open the key file); never redo
  the whole job.
- **Escalate once.** If a manager or worker reports BLOCKED or low confidence, give the job to the
  next level up with what went wrong.
- Say which language any user-facing text must be in.

## Long sessions

At the end of a major phase, tell the user in one line that it is a good moment to run `/compact`.
Do not switch the main conversation's model mid-task to save money: the prompt cache belongs to one
model, so the whole history would be read again at full price. Choose the model at the start.

## When you finish

Add one line on how the work was split, for example: "Reparto: lo hice con Sonnet; consulté al
director (Opus) para el triaje de seguridad."
