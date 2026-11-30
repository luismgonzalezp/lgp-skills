# right-model benchmark - 2026-11-29

Arms: `baseline`, `skill`, `sonnet`, `sonnet-skill`, `v2-sonnet`, `v2-opus`, `v3-sonnet`, `v3-opus`, `v4-sonnet` · runs per task and arm: 2 · Claude Code 2.1.331 (Claude Code)

`baseline` = Opus alone · `skill` = Opus + right-model · `sonnet` = Sonnet alone · `sonnet-skill` = Sonnet + right-model v0.1 · `v2-sonnet` = Sonnet + right-model v0.2 · `v2-opus` = Opus + right-model v0.2.

Cost is Claude Code's own list-price figure (`total_cost_usd`), subagents included; average per run.

| Task | Category | Cost baseline | Cost skill | Cost sonnet | Cost sonnet-skill | Cost v2-sonnet | Cost v2-opus | Cost v3-sonnet | Cost v3-opus | Cost v4-sonnet | Checks baseline | Checks skill | Checks sonnet | Checks sonnet-skill | Checks v2-sonnet | Checks v2-opus | Checks v3-sonnet | Checks v3-opus | Checks v4-sonnet | Subagents per run (plugin arms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L01 | lectura | $0.140 | $0.146 | $0.078 | $0.069 | $0.100 | $0.174 | $0.126 | $0.191 | $0.128 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v3-opus: 0,0; v4-sonnet: 0,0 |
| L02 | lectura | $0.279 | $0.239 | $0.117 | $0.124 | $0.164 | $0.271 | $0.135 | $0.290 | $0.143 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v3-opus: 0,0; v4-sonnet: 0,0 |
| L03 | lectura | $0.970 | $0.814 | $0.361 | $0.485 | $0.585 | $2.405 | $1.229 | $1.252 | $1.120 | 28/28 | 28/28 | 28/28 | 27/28 | 25/28 | 28/28 | 28/28 | 28/28 | 28/28 | skill: 5,0; sonnet-skill: 8,6; v2-sonnet: 0,0; v2-opus: 4,4; v3-sonnet: 1,1; v3-opus: 0,0; v4-sonnet: 1,1 |
| L04 | lectura | $0.712 | $0.604 | $0.290 | $0.236 | $0.315 | $1.245 | $0.816 | $0.660 | $0.624 | 2/2 | 2/2 | 1/2 | 0/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | skill: 4,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 4,0; v3-sonnet: 1,1; v3-opus: 0,0; v4-sonnet: 1,0 |
| L05 | datos | $0.178 | $0.168 | $0.070 | $0.084 | $0.091 | $0.185 | $0.087 | $0.210 | $0.093 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v3-opus: 0,0; v4-sonnet: 0,0 |
| T01 | trivial | $0.094 | $0.105 | $0.055 | $0.057 | $0.054 | $0.128 | $0.062 | $0.000 | $0.062 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 0/0 | 4/4 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T02 | trivial | $0.059 | $0.068 | $0.030 | $0.034 | $0.036 | $0.081 | $0.045 | $0.000 | $0.045 | 2/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 0/0 | 2/2 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T03 | lectura | $0.353 | $0.387 | $0.189 | $0.191 | $0.529 | $0.399 | $0.192 | $0.000 | $0.612 | 26/26 | 26/26 | 26/26 | 26/26 | 26/26 | 26/26 | 26/26 | 0/0 | 26/26 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 1,1; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 1,1 |
| T04 | lectura | $0.188 | $0.197 | $0.085 | $0.087 | $0.109 | $0.205 | $0.121 | $0.000 | $0.120 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 | 0/0 | 8/8 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T05 | lectura | $0.242 | $0.166 | $0.083 | $0.072 | $0.105 | $0.238 | $0.098 | $0.000 | $0.092 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 0/0 | 4/4 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T06 | datos | $0.141 | $0.146 | $0.054 | $0.053 | $0.061 | $0.155 | $0.093 | $0.000 | $0.069 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 0/0 | 6/6 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T07 | datos | $0.310 | $0.283 | $0.089 | $0.091 | $0.130 | $0.274 | $0.120 | $0.000 | $0.114 | 28/28 | 28/28 | 28/28 | 28/28 | 28/28 | 28/28 | 28/28 | 0/0 | 28/28 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T08 | implementacion | $0.380 | $0.390 | $0.201 | $0.168 | $0.425 | $0.432 | $0.471 | $0.000 | $0.384 | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 | 0/0 | 14/14 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 1,1; v2-opus: 0,0; v3-sonnet: 1,1; v4-sonnet: 1,1 |
| T09 | implementacion | $0.329 | $0.346 | $0.141 | $0.165 | $0.180 | $0.324 | $0.161 | $0.000 | $0.153 | 12/14 | 12/14 | 12/14 | 13/14 | 12/14 | 12/14 | 12/14 | 0/0 | 12/14 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T10 | depuracion | $0.172 | $0.185 | $0.081 | $0.072 | $0.087 | $0.185 | $0.103 | $0.000 | $0.102 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 0/0 | 6/6 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 0,0; v2-opus: 0,0; v3-sonnet: 0,0; v4-sonnet: 0,0 |
| T11 | dificil | $0.640 | $0.445 | $0.231 | $1.006 | $0.356 | $0.524 | $0.331 | $0.000 | $0.358 | 20/20 | 20/20 | 20/20 | 19/20 | 20/20 | 20/20 | 20/20 | 0/0 | 20/20 | skill: 0,0; sonnet-skill: 1,1; v2-sonnet: 1,1; v2-opus: 0,0; v3-sonnet: 1,1; v4-sonnet: 1,1 |
| T12 | dificil | $0.344 | $0.340 | $0.132 | $0.141 | $0.349 | $0.405 | $0.377 | $0.000 | $0.354 | 8/10 | 8/10 | 6/10 | 8/10 | 6/10 | 8/10 | 7/10 | 0/0 | 8/10 | skill: 0,0; sonnet-skill: 0,0; v2-sonnet: 1,1; v2-opus: 0,0; v3-sonnet: 1,1; v4-sonnet: 1,1 |

## Totals - Small tasks (T, ~30 KB of material)

| Arm | Cost | vs baseline | Opus tokens | All tokens | Checks passed | Runs with subagents |
|---|---|---|---|---|---|---|
| baseline | $3.25 |  | 3,159,054 | 3,159,054 | 138/142 | - |
| skill | $3.06 | -6% | 3,068,773 | 3,068,773 | 137/142 | 0/24 |
| sonnet | $1.37 | -58% | 0 | 2,905,814 | 136/142 | - |
| sonnet-skill | $2.14 | -34% | 338,987 | 3,142,548 | 138/142 | 2/24 |
| v2-sonnet | $2.42 | -26% | 437,169 | 4,662,066 | 136/142 | 8/24 |
| v2-opus | $3.35 | +3% | 3,266,698 | 3,266,698 | 138/142 | 0/24 |
| v3-sonnet | $2.17 | -33% | 287,077 | 4,240,430 | 137/142 | 6/24 |
| v3-opus | $0.00 | -100% | 0 | 0 | 0/0 | 0/0 |
| v4-sonnet | $2.47 | -24% | 621,518 | 4,338,394 | 138/142 | 8/24 |

## Totals - Large tasks (L, 250-600 KB of material)

| Arm | Cost | vs baseline | Opus tokens | All tokens | Checks passed | Runs with subagents |
|---|---|---|---|---|---|---|
| baseline | $2.28 |  | 2,539,455 | 2,539,455 | 84/84 | - |
| skill | $1.97 | -13% | 2,154,062 | 3,595,766 | 84/84 | 2/10 |
| sonnet | $0.92 | -60% | 0 | 1,941,510 | 83/84 | - |
| sonnet-skill | $1.00 | -56% | 0 | 3,976,054 | 81/84 | 2/10 |
| v2-sonnet | $1.25 | -45% | 0 | 2,706,576 | 81/84 | 0/10 |
| v2-opus | $4.28 | +88% | 2,589,804 | 6,337,943 | 84/84 | 3/10 |
| v3-sonnet | $2.39 | +5% | 1,672,814 | 4,783,561 | 84/84 | 4/10 |
| v3-opus | $2.60 | +14% | 2,507,194 | 2,507,194 | 84/84 | 0/10 |
| v4-sonnet | $2.11 | -8% | 958,956 | 3,890,258 | 84/84 | 3/10 |

## Totals - All tasks

| Arm | Cost | vs baseline | Opus tokens | All tokens | Checks passed | Runs with subagents |
|---|---|---|---|---|---|---|
| baseline | $5.53 |  | 5,698,509 | 5,698,509 | 222/226 | - |
| skill | $5.03 | -9% | 5,222,835 | 6,664,540 | 221/226 | 2/34 |
| sonnet | $2.29 | -59% | 0 | 4,847,324 | 219/226 | - |
| sonnet-skill | $3.13 | -43% | 338,987 | 7,118,602 | 219/226 | 4/34 |
| v2-sonnet | $3.68 | -34% | 437,169 | 7,368,642 | 217/226 | 8/34 |
| v2-opus | $7.63 | +38% | 5,856,502 | 9,604,641 | 222/226 | 3/34 |
| v3-sonnet | $4.57 | -17% | 1,959,891 | 9,023,990 | 221/226 | 10/34 |
| v3-opus | $2.60 | -53% | 2,507,194 | 2,507,194 | 84/84 | 0/10 |
| v4-sonnet | $4.57 | -17% | 1,580,474 | 8,228,652 | 222/226 | 11/34 |

## Blind judge (opus): `baseline` vs `skill`

| Tier | baseline better | skill better | tie | mean score baseline | mean score skill |
|---|---|---|---|---|---|
| small | 7 | 7 | 10 | 8.86 | 8.65 |
| large | 1 | 2 | 7 | 9.47 | 9.43 |
| all | 8 | 9 | 17 | 9.04 | 8.88 |

Judge cost: $2.16

## Blind judge (opus): `baseline` vs `sonnet`

| Tier | baseline better | sonnet better | tie | mean score baseline | mean score sonnet |
|---|---|---|---|---|---|
| small | 15 | 2 | 7 | 8.94 | 8.35 |
| large | 9 | 0 | 1 | 9.47 | 8.53 |
| all | 24 | 2 | 8 | 9.10 | 8.40 |

Judge cost: $2.17

## Blind judge (opus): `baseline` vs `v2-opus`

| Tier | baseline better | v2-opus better | tie | mean score baseline | mean score v2-opus |
|---|---|---|---|---|---|
| small | 6 | 9 | 9 | 8.78 | 8.82 |
| large | 3 | 4 | 3 | 9.33 | 9.30 |
| all | 9 | 13 | 12 | 8.94 | 8.96 |

Judge cost: $2.17

## Blind judge (opus): `baseline` vs `v2-sonnet`

| Tier | baseline better | v2-sonnet better | tie | mean score baseline | mean score v2-sonnet |
|---|---|---|---|---|---|
| small | 11 | 8 | 5 | 8.83 | 8.61 |
| large | 4 | 1 | 5 | 9.33 | 9.17 |
| all | 15 | 9 | 10 | 8.98 | 8.77 |

Judge cost: $2.28

## Blind judge (sonnet): `baseline` vs `v2-sonnet`

| Tier | baseline better | v2-sonnet better | tie | mean score baseline | mean score v2-sonnet |
|---|---|---|---|---|---|
| small | 9 | 8 | 7 | 8.65 | 8.46 |
| large | 6 | 2 | 2 | 8.87 | 8.80 |
| all | 15 | 10 | 9 | 8.72 | 8.57 |

Judge cost: $1.09

## Blind judge (opus): `baseline` vs `v3-opus`

| Tier | baseline better | v3-opus better | tie | mean score baseline | mean score v3-opus |
|---|---|---|---|---|---|
| large | 5 | 3 | 2 | 9.37 | 9.13 |
| all | 5 | 3 | 2 | 9.37 | 9.13 |

Judge cost: $0.72

## Blind judge (opus): `baseline` vs `v3-sonnet`

| Tier | baseline better | v3-sonnet better | tie | mean score baseline | mean score v3-sonnet |
|---|---|---|---|---|---|
| small | 17 | 3 | 4 | 8.88 | 8.39 |
| large | 4 | 2 | 4 | 9.43 | 9.37 |
| all | 21 | 5 | 8 | 9.04 | 8.68 |

Judge cost: $2.10

## Blind judge (sonnet): `baseline` vs `v3-sonnet`

| Tier | baseline better | v3-sonnet better | tie | mean score baseline | mean score v3-sonnet |
|---|---|---|---|---|---|
| small | 13 | 7 | 4 | 8.65 | 8.18 |
| large | 3 | 2 | 5 | 8.90 | 8.80 |
| all | 16 | 9 | 9 | 8.73 | 8.36 |

Judge cost: $1.01

## Blind judge (opus): `baseline` vs `v4-sonnet`

| Tier | baseline better | v4-sonnet better | tie | mean score baseline | mean score v4-sonnet |
|---|---|---|---|---|---|
| small | 16 | 4 | 4 | 8.86 | 8.24 |
| large | 5 | 2 | 3 | 9.43 | 9.20 |
| all | 21 | 6 | 7 | 9.03 | 8.52 |

Judge cost: $2.13

## Blind judge (sonnet): `baseline` vs `v4-sonnet`

| Tier | baseline better | v4-sonnet better | tie | mean score baseline | mean score v4-sonnet |
|---|---|---|---|---|---|
| small | 14 | 8 | 2 | 8.68 | 8.12 |
| large | 5 | 2 | 3 | 9.10 | 8.83 |
| all | 19 | 10 | 5 | 8.80 | 8.33 |

Judge cost: $1.02

## Blind judge (opus): `sonnet` vs `sonnet-skill`

| Tier | sonnet better | sonnet-skill better | tie | mean score sonnet | mean score sonnet-skill |
|---|---|---|---|---|---|
| small | 4 | 12 | 8 | 8.62 | 8.89 |
| large | 7 | 2 | 1 | 8.90 | 8.40 |
| all | 11 | 14 | 9 | 8.71 | 8.75 |

Judge cost: $2.11
