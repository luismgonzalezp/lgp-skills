# right-model benchmark - 2026-11-29

Main model: `opus` · runs per task and arm: 1 · Claude Code 2.1.331 (Claude Code) · isolation: settings

Cost is Claude Code's own list-price figure (`total_cost_usd`), subagents included. Tokens = input + output + cache reads + cache writes, all models.

| Task | Category | Cost baseline | Cost skill | Δ cost | Opus tokens base → skill | All tokens base → skill | Subagents | Checks base / skill | Quality base / skill | Judge prefers |
|---|---|---|---|---|---|---|---|---|---|---|
| T01 | trivial | $0.098 | $0.101 | +3% | 120,076 → 122,898 | 120,076 → 122,898 | 0.0 | 2/2 / 2/2 | - | - |
| T03 | lectura | $0.336 | $0.413 | +23% | 238,781 → 294,259 | 238,781 → 294,259 | 0.0 | 13/13 / 13/13 | - | - |
| T04 | lectura | $0.203 | $0.169 | -17% | 258,238 → 171,871 | 258,238 → 171,871 | 0.0 | 4/4 / 4/4 | - | - |
| T05 | lectura | $0.297 | $0.174 | -41% | 220,904 → 213,125 | 220,904 → 213,125 | 0.0 | 2/2 / 2/2 | - | - |
| T10 | depuracion | $0.187 | $0.188 | +0% | 299,976 → 340,772 | 299,976 → 340,772 | 0.0 | 3/3 / 3/3 | - | - |

## Totals - Small tasks (T, ~30 KB of material)

| | Baseline | right-model | Change |
|---|---|---|---|
| Cost (list price) | $1.12 | $1.04 | -7% |
| Opus tokens | 1,137,975 | 1,142,925 | +0% |
| All tokens | 1,137,975 | 1,142,925 | +0% |
| Automatic checks passed | 24/24 | 24/24 | |
| Blind judge prefers | 0 | 0 | ties: 0 |

## Totals - All tasks

| | Baseline | right-model | Change |
|---|---|---|---|
| Cost (list price) | $1.12 | $1.04 | -7% |
| Opus tokens | 1,137,975 | 1,142,925 | +0% |
| All tokens | 1,137,975 | 1,142,925 | +0% |
| Automatic checks passed | 24/24 | 24/24 | |
| Blind judge prefers | 0 | 0 | ties: 0 |
