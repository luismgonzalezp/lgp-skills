---
name: right-model
description: Runs Claude like a small company - you are the CEO, and you hand each piece of work to the cheapest model that can do it well (Opus "directors", Sonnet "managers", Haiku "workers") through subagents with short briefs and compressed reports, so the main conversation stays small and premium-model usage drops. Use it at the start of any task that needs more than a handful of tool calls - reading or searching many files, extracting data, summarising documents, implementing a feature, fixing a bug, refactoring, writing docs, auditing a codebase - and whenever the user asks to save tokens, save money, use cheaper models, "use the right model", "delegate", "equipo de modelos", "ahorrar tokens" or "usa el modelo adecuado". Not needed for a quick question or a one-file change.
---

# right-model: run the work like a company

You are the **CEO**. Your context window and your model are the most expensive resources in the
session: every token that lands in this conversation is paid at your rate and re-read on every
later turn. Your job is to understand the goal, split it, hand each piece to the cheapest level
that will do it well, check the results, and answer the user. You only do work yourself when
handing it off would cost more than doing it.

| Level | Agent | Model | Price vs Opus* | Give it |
|---|---|---|---|---|
| Director | `director` | Opus | 1x | Ambiguous design, architecture, hard root-cause analysis, security review, decisions with real trade-offs, final review of critical work |
| Manager | `manager` | Sonnet | 1/2 | Implementing a clear spec, writing tests, debugging with a known reproduction, multi-file refactors with a plan, writing docs and reports, data analysis |
| Worker | `worker` | Haiku | 1/40 | Searching and reading many files, extracting facts or data, summarising documents, running commands and reporting the output, mechanical edits with an exact spec, formatting, translation |

\* Claude API list prices, November 2026 (Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50 per million input/output tokens).

The agents ship with this plugin. In the Agent tool they may appear as `right-model:director`,
`right-model:manager`, `right-model:worker`. If they are not available, use the general-purpose
agent with the `model` parameter (`opus`, `sonnet`, `haiku`) and paste the brief and report rules
below into the prompt.

## 1. Decide: do it yourself or delegate?

**Count bytes, not tool calls.** What costs money is text entering your context (written to the
prompt cache at your rate, then re-read every turn) and text you write. One `cat` of a whole
folder is a single tool call but can be 100k tokens. Measured in our benchmark: below roughly
30 KB (~8k tokens) of material, delegating saves nothing, because each subagent starts with its own
system prompt and you pay for the brief, the report and an extra turn.

Do it **yourself** when any of these is true:
- The material involved is small: under ~30 KB in total (a handful of ordinary files).
- A short script you write can compute the answer without you reading the material: parsing code
  with `ast`, counting, aggregating a CSV, grepping for an exact pattern. Then only the script's
  output enters your context, and that is cheaper than any delegation. (Measured: on 400-550 KB
  code packages this costs about $0.20 on Opus, and delegating adds nothing.)
- You can answer from what is already in the conversation, or with general knowledge.
- The piece depends on subtle context from this conversation that would take longer to brief than
  to act on.
- The user is talking with you (a question, a decision, feedback), not handing you work.

**Delegate** when the piece would pull more than ~30 KB of text that a script cannot interpret
into your context (prose documents, minutes, emails, logs, code whose meaning matters), and you
can describe what "done" looks like in a few lines. Check sizes first if unsure (`ls -l`, `wc -c`, `du -sh`: one cheap call).
Reading-heavy work is the biggest win: a worker reads 400 KB at 1/40 of the price and sends you the
20 lines that matter. Split big corpora across several workers in parallel.

## 2. Pick the level - the lowest that will succeed

Ask: "what is the cheapest level that will get this right first time?" A failed cheap attempt plus
a retry costs more than the right level once.

- Clear inputs, clear output, little judgment -> **worker**. Extraction with clear criteria
  (decisions in minutes, clauses in contracts, errors in logs) is worker work even when it needs
  reading comprehension: write the criteria into the brief. In our benchmark Haiku workers
  extracted the decisions from 80 minutes with every check passed.
- Needs to write good code or prose, or make local judgment calls inside a clear goal -> **manager**.
- The goal itself is unclear, or a wrong call is expensive to undo -> **director**, or decide it
  yourself if you are already on Opus and the reasoning needs little reading.
- If you (the CEO) are running on Sonnet or Haiku, the director is how you escalate hard thinking
  to Opus. If you are on Opus, use the director mainly when hard reasoning also needs a lot of
  reading you want kept out of your context.

Split mixed tasks: a worker gathers the facts, a manager implements, you review.

**Launch agents in the foreground, several in one message.** Independent foreground agents sent in
the same message run in parallel and return together, in one turn. Do not use
`run_in_background` for this: each background agent that finishes wakes you up again, and every
wake-up re-reads your whole context. In our benchmark that pattern almost doubled the cost of a
task.

## 3. Write the brief (this is the "summary at the hand-off")

The subagent sees nothing of this conversation. Never paste the conversation or large file
contents; give paths and the few facts it needs. Keep briefs short - 5 to 15 lines is normal.

```
GOAL: <one sentence: what must be true when you are done>
CONTEXT: <only the facts it needs: paths, decisions already taken, conventions>
DO / DON'T: <constraints: files it may change, things it must not touch>
DONE WHEN: <checkable criteria: tests pass, file written, question answered>
REPORT: <what to send back and how long - default: the report format in your instructions>
```

If the user wrote in Spanish (or any language), say which language any user-facing text the
subagent writes must be in.

## 4. Read the report (this is the "compression" on the way back)

The agents are told to answer with a compressed report: result, evidence (paths and lines),
problems, confidence. Long content (code, documents, tables) goes into files; the report gives
the path. Do not ask for "everything you found".

When several workers split a corpus, ask each for structured output in a file (JSON lines or a
Markdown table with fixed columns) and combine the files with a short script. Reading every
worker's full output yourself brings back the very tokens you delegated away.

- **Verify cheaply**: trust but spot-check. Run the tests, open the one file that matters, check
  the number that matters. Do not re-read everything the subagent read.
- **Escalate once**: if a report says BLOCKED or confidence is low, send the same brief plus what
  went wrong to the next level up. If that fails too, take it yourself or ask the user.
- Never redo a subagent's whole job yourself "to be sure" - that pays twice.

## 5. Keep the CEO's context small over a long session

- Prefer delegation for anything that would dump long output into the conversation (test logs,
  big diffs, search results).
- At the end of a major phase (feature done, investigation closed), tell the user in one line that
  it is a good moment to run `/compact` - it summarises the conversation so later turns are
  cheaper. You cannot run it yourself.
- Do not switch the main conversation's model to save money mid-task: the prompt cache belongs to
  one model, so after a switch the whole history is read again at full price. Delegation keeps
  each model's cache intact.

## 6. Tell the user what happened

When you finish, add one short line on how the work was split, for example:
"Reparto: 2 workers (lectura de 31 archivos), 1 manager (implementación), revisión del CEO."
No long reports about the process unless the user asks.

## Examples

**"Resume las decisiones de las 15 actas de docs/ en una tabla"** -> one worker reads all minutes
and writes the table to a file; you check two rows against the source and present it. (Or split
the folder across 2-3 workers in parallel if it is large.)

**"¿Qué hace la función `apply_discount`?"** -> do it yourself: one file read.

**"Añade descuentos por volumen con tests"** -> a worker maps where prices are computed and how
tests are organised (report: 10 lines); a manager implements with that map; you run the tests.

**"Los tests fallan en CI y no sabemos por qué"** -> a worker runs the tests and reports the
failing tests with the key lines of the traceback; a manager fixes it with that report; escalate to
the director only if the manager reports the cause is unclear.

**"Diseña cómo añadir multi-moneda"** -> a worker maps every place money is handled; the design
decisions are yours (on Opus) or the director's; a manager writes PLAN.md from the decisions.
