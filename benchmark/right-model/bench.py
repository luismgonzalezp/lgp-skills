#!/usr/bin/env python3
"""Cost and quality benchmark for the right-model plugin.

Every task runs in a fresh copy of its fixture, headless (`claude -p`), once per arm:
  baseline : the main model alone (default Opus), no plugin
  skill    : the same main model with the right-model plugin loaded (--plugin-dir)
Nothing in the prompt mentions the plugin, models or delegation: the skill has to trigger on its own.

Claude Code's JSON result reports the list-price cost and the tokens per model (subagents
included), so savings are measured, not estimated.

Usage:
  python bench.py run    [--tasks T01,T02] [--arms baseline,skill,sonnet,sonnet-skill] [--runs 1] [--out results/<name>]
  python bench.py judge  --out results/<name> [--pair baseline,sonnet-skill]   # blind A/B grading with Opus
  python bench.py report --out results/<name>      # writes RESULTS.md in that folder

The Claude Code executable is taken from --claude, else $CLAUDE_BIN, else `claude` on PATH.
"""

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "right-model"
FIXTURES = HERE / "fixtures"

# Tools the headless runs may use without asking (runs work on a throwaway copy of synthetic fixtures).
# Anything else is denied and recorded.
ALLOWED_TOOLS = [
    "Read", "Write", "Edit", "Glob", "Grep", "Agent", "Skill", "TodoWrite", "Bash", "PowerShell",
]
JUDGE_MODEL = "opus"
MAX_JUDGE_FILE_CHARS = 12000


def claude_bin(arg):
    return arg or os.environ.get("CLAUDE_BIN") or shutil.which("claude") or "claude"


def load_tasks(ids=None):
    tasks = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    if ids:
        wanted = set(ids.split(","))
        tasks = [t for t in tasks if t["id"] in wanted]
    return tasks


# --------------------------------------------------------------------------- run

def prepare_workdir(task, workdir):
    if workdir.exists():
        shutil.rmtree(workdir)
    if task.get("fixture"):
        shutil.copytree(FIXTURES / task["fixture"], workdir,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        workdir.mkdir(parents=True)


# arm -> (main model, plugin folder or None). None as model means --model (default opus).
# v0.1 arms use a frozen copy of the plugin so their published results stay reproducible.
V01 = HERE / "plugin-snapshots" / "right-model-v0.1"
V02 = HERE / "plugin-snapshots" / "right-model-v0.2"
V03 = HERE / "plugin-snapshots" / "right-model-v0.3"
V04 = HERE / "plugin-snapshots" / "right-model-v0.4"
ARMS = {"baseline": (None, None), "skill": (None, V01), "sonnet": ("sonnet", None),
        "sonnet-skill": ("sonnet", V01), "v2-sonnet": ("sonnet", V02), "v2-opus": (None, V02),
        "v3-sonnet": ("sonnet", V03), "v3-opus": (None, V03),
        "v4-sonnet": ("sonnet", V04), "v4-opus": (None, V04),
        "release-sonnet": ("sonnet", PLUGIN), "release-opus": (None, PLUGIN)}


def build_cmd(exe, task, arm, model, isolation):
    if arm not in ARMS:
        raise SystemExit(f"unknown arm {arm}; known: {', '.join(ARMS)}")
    model = ARMS[arm][0] or model
    # stream-json keeps every event (tool calls, subagent messages); its last line is the same result object.
    cmd = [exe, "-p", task["prompt"], "--model", model, "--output-format", "stream-json", "--verbose",
           "--no-session-persistence", "--permission-mode", "acceptEdits",
           "--allowedTools", *ALLOWED_TOOLS, "--strict-mcp-config",
           "--max-budget-usd", str(task.get("max_budget_usd", 5))]
    # Ignore the user's settings files (their plugins and hooks). Their CLAUDE.md still loads, equally in both arms.
    cmd += ["--setting-sources", ""]
    if ARMS[arm][1]:
        cmd += ["--plugin-dir", str(ARMS[arm][1])]
    return cmd


def run_one(exe, task, arm, rep, out, model, isolation, timeout):
    run_id = f"{task['id']}-{arm}-{rep}"
    rdir = out / "runs" / run_id
    # The model works in a private temp folder, so it cannot see other runs; the result is copied back.
    rdir.mkdir(parents=True, exist_ok=True)
    tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix=f"rm-{run_id}-")))  # long path: Claude Code blocks 8.3 short paths
    work = tmp / "work"
    prepare_workdir(task, work)
    cmd = build_cmd(exe, task, arm, model, isolation)
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
        stdout, stderr, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        stdout, stderr, code = (e.stdout or ""), f"TIMEOUT after {timeout}s", -1
    wall = time.time() - t0
    (rdir / "trace.jsonl").write_text(stdout or "", encoding="utf-8")
    (rdir / "stderr.txt").write_text(stderr or "", encoding="utf-8")
    try:
        res = next((json.loads(l) for l in reversed(stdout.strip().splitlines())
                    if l.startswith("{") and '"type":"result"' in l.replace(" ", "")), {})
    except (json.JSONDecodeError, IndexError):
        res = {}
    rec = summarise(res)
    rec.update({"run_id": run_id, "task": task["id"], "category": task["category"], "arm": arm,
                "rep": rep, "exit_code": code, "wall_s": round(wall, 1)})
    rec["checks"] = run_checks(task, work, rec.get("answer", ""))
    rec["checks_passed"] = sum(c["ok"] for c in rec["checks"])
    rec["checks_total"] = len(rec["checks"])
    if (rdir / "work").exists():
        shutil.rmtree(rdir / "work")
    shutil.copytree(work, rdir / "work")
    shutil.rmtree(tmp, ignore_errors=True)
    (rdir / "record.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    flag = "ERR " if rec.get("is_error") or code != 0 else ""
    print(f"  {flag}{run_id}: ${rec.get('cost_usd', 0):.4f}  checks {rec['checks_passed']}/{rec['checks_total']}"
          f"  subagents {rec.get('subagents_spawned', 0)}  {wall:.0f}s", flush=True)
    return rec


def summarise(res):
    models = {}
    for name, u in (res.get("modelUsage") or {}).items():
        models[name] = {
            "input": u.get("inputTokens", 0),
            "output": u.get("outputTokens", 0),
            "cache_read": u.get("cacheReadInputTokens", 0),
            "cache_write": u.get("cacheCreationInputTokens", 0),
            "cost_usd": u.get("costUSD", 0.0),
        }
    sub = res.get("subagent_stats") or {}
    return {
        "cost_usd": res.get("total_cost_usd", 0.0),
        "models": models,
        "num_turns": res.get("num_turns"),
        "duration_ms": res.get("duration_ms"),
        "is_error": res.get("is_error", True),
        "terminal_reason": res.get("terminal_reason"),
        "subagents_spawned": sub.get("spawned", 0),
        "subagents_by_type": sub.get("by_type", {}),
        "permission_denials": len(res.get("permission_denials") or []),
        "answer": res.get("result", "") or "",
    }


def run_checks(task, work, answer):
    out = []
    for c in task.get("checks", []):
        flags = re.I if "i" in c.get("flags", "") else 0
        t = c["type"]
        ok, note = False, ""
        try:
            if t == "answer_regex":
                ok = re.search(c["pattern"], answer, flags) is not None
            elif t == "answer_regex_all":
                miss = [p for p in c["patterns"] if not re.search(p, answer, flags)]
                ok, note = not miss, ("missing: " + " | ".join(miss)) if miss else ""
            elif t == "file_exists":
                ok = (work / c["path"]).exists()
            elif t in ("file_regex", "file_not_regex"):
                f = work / c["path"]
                text = f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""
                found = re.search(c["pattern"], text, flags | re.M) is not None
                ok = (found and f.exists()) if t == "file_regex" else (not found and f.exists())
            elif t in ("unittest_pass", "unittest_min_tests"):
                p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                                   cwd=work / c.get("dir", "."), capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=180)
                m = re.search(r"Ran (\d+) test", p.stderr)
                ran = int(m.group(1)) if m else 0
                ok = p.returncode == 0 if t == "unittest_pass" else ran >= c["min"]
                note = f"ran {ran}, exit {p.returncode}"
            else:
                note = f"unknown check type {t}"
        except Exception as e:  # a broken check must not kill the run
            note = f"error: {e}"
        out.append({"type": t, "ok": bool(ok), "note": note, "spec": c})
    return out


def cmd_run(a):
    exe = claude_bin(a.claude)
    out = Path(a.out) if a.out else HERE / "results" / datetime.now().strftime("%Y%m%d-%H%M")
    out.mkdir(parents=True, exist_ok=True)
    tasks = load_tasks(a.tasks)
    arms = a.arms.split(",")
    meta = {"started": datetime.now().isoformat(timespec="seconds"), "model": a.model, "arms": arms,
            "runs": a.runs, "isolation": a.isolation, "tasks": [t["id"] for t in tasks]}
    try:
        meta["claude_version"] = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout.strip()
    except OSError:
        meta["claude_version"] = "?"
    (out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    jobs = [(t, arm, rep) for t in tasks for rep in range(a.rep_start, a.rep_start + a.runs) for arm in arms]
    print(f"{len(jobs)} runs -> {out}")
    with ThreadPoolExecutor(max_workers=a.concurrency) as ex:
        list(ex.map(lambda j: run_one(exe, j[0], j[1], j[2], out, a.model, a.isolation, a.timeout), jobs))


# --------------------------------------------------------------------------- judge

def changed_files(task, work):
    """Files created or modified by the run, relative to the fixture."""
    base = FIXTURES / task["fixture"] if task.get("fixture") else None
    out = []
    for f in sorted(work.rglob("*")):
        if not f.is_file() or "__pycache__" in f.parts or f.suffix == ".pyc":
            continue
        rel = f.relative_to(work)
        orig = base / rel if base else None
        if orig is None or not orig.exists() or orig.read_bytes() != f.read_bytes():
            out.append(rel)
    return out


def evidence(task, rdir, answer):
    work = rdir / "work"
    parts = [f"FINAL ANSWER:\n{answer.strip() or '(empty)'}"]
    for rel in changed_files(task, work):
        text = (work / rel).read_text(encoding="utf-8", errors="replace")
        if len(text) > MAX_JUDGE_FILE_CHARS:
            text = text[:MAX_JUDGE_FILE_CHARS] + "\n...[truncated]"
        parts.append(f"FILE CREATED OR CHANGED: {rel.as_posix()}\n{text}")
    return "\n\n".join(parts)


JUDGE_PROMPT = """You are grading two answers to the same task, produced by two different AI setups.
You do not know which setup produced which; judge only the work. Use the ground truth.

TASK GIVEN TO BOTH:
{prompt}

GROUND TRUTH FOR THE GRADER:
{notes}

=== RESPONSE A ===
{a}

=== RESPONSE B ===
{b}

Score each response from 0 to 10 for: correctness (facts and code right, per ground truth),
completeness (everything asked was done), quality (clarity, usefulness, no padding).
Then say which is better overall, or "tie" if the difference is negligible.
Reply with ONLY a JSON object, no other text:
{{"A": {{"correctness": n, "completeness": n, "quality": n}}, "B": {{"correctness": n, "completeness": n, "quality": n}}, "better": "A"|"B"|"tie", "reason": "one sentence"}}"""


def judge_file(out, pair, judge_model=JUDGE_MODEL):
    if pair == ("baseline", "skill") and judge_model == JUDGE_MODEL:
        return out / "judgements.json"
    suffix = "" if judge_model == JUDGE_MODEL else f"-judge-{judge_model}"
    return out / f"judgements-{pair[0]}-vs-{pair[1]}{suffix}.json"


def cmd_judge(a):
    exe = claude_bin(a.claude)
    out = Path(a.out)
    pair = tuple(a.pair.split(","))
    tasks = {t["id"]: t for t in load_tasks()}
    recs = [json.loads(p.read_text(encoding="utf-8")) for p in out.glob("runs/*/record.json")]
    rng = random.Random(42)
    judgements = []
    pairs = {}
    for r in recs:
        pairs.setdefault((r["task"], r["rep"]), {})[r["arm"]] = r
    for (tid, rep), arms in sorted(pairs.items()):
        if not set(pair) <= arms.keys():
            continue
        task = tasks[tid]
        sides = list(pair)
        rng.shuffle(sides)  # sides[0] is shown as A
        ev = {s: evidence(task, out / "runs" / arms[s]["run_id"], arms[s]["answer"]) for s in sides}
        prompt = JUDGE_PROMPT.format(prompt=task["prompt"], notes=task.get("judge_notes", ""),
                                     a=ev[sides[0]], b=ev[sides[1]])
        jdir = out / "judge"
        jdir.mkdir(exist_ok=True)
        p = subprocess.run([exe, "-p", "--model", a.judge_model, "--output-format", "json",
                            "--no-session-persistence", "--strict-mcp-config", "--tools", "",
                            "--setting-sources", ""],
                           input=prompt, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=600, cwd=jdir)
        try:
            res = json.loads(p.stdout.strip().splitlines()[-1])
            text = res.get("result", "")
            verdict = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        except Exception as e:
            print(f"  judge failed for {tid}-{rep}: {e}; stderr: {p.stderr[:300]}")
            continue
        label = {"A": sides[0], "B": sides[1]}
        j = {"task": tid, "rep": rep, "pair": list(pair), "judge_model": a.judge_model, "shown_as_A": sides[0],
             "scores": {label["A"]: verdict["A"], label["B"]: verdict["B"]},
             "better": label.get(verdict["better"], "tie"), "reason": verdict.get("reason", ""),
             "judge_cost_usd": res.get("total_cost_usd", 0.0)}
        judgements.append(j)
        print(f"  {tid}-{rep}: better={j['better']}  ({j['reason'][:90]})", flush=True)
    judge_file(out, pair, a.judge_model).write_text(json.dumps(judgements, ensure_ascii=False, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------- report

def tok(models, fam=None):
    s = 0
    for name, u in models.items():
        if fam is None or fam in name:
            s += u["input"] + u["output"] + u["cache_read"] + u["cache_write"]
    return s


def pct(new, old):
    return f"{(new - old) / old * 100:+.0f}%" if old else "n/a"


def cmd_report(a):
    out = Path(a.out)
    recs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(out.glob("runs/*/record.json"))]
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    tasks = {t["id"]: t for t in load_tasks()}
    arms = [x for x in ARMS if any(r["arm"] == x for r in recs)]
    base = "baseline"
    by = {}
    for r in recs:
        by.setdefault(r["task"], {}).setdefault(r["arm"], []).append(r)
    judg = {}
    for f in out.glob("judgements*.json"):
        for j in json.loads(f.read_text(encoding="utf-8")):
            key = tuple(j.get("pair", ["baseline", "skill"])) + (j.get("judge_model", JUDGE_MODEL),)
            judg.setdefault(key, []).append(j)

    def avg(rs, f):
        return sum(f(r) for r in rs) / len(rs) if rs else 0.0

    cost = lambda r: r["cost_usd"]
    tier_of = lambda tid: "large" if tid.startswith("L") else "small"
    arm_list = ", ".join(f"`{x}`" for x in arms)
    L = [f"# right-model benchmark - {meta['started'][:10]}", "",
         f"Arms: {arm_list} · runs per task and arm: {meta['runs']} · Claude Code {meta.get('claude_version', '?')}", "",
         "`baseline` = Opus alone · `skill` = Opus + right-model · `sonnet` = Sonnet alone · "
         "`sonnet-skill` = Sonnet + right-model v0.1 · `v2-sonnet` = Sonnet + right-model v0.2 · "
         "`v2-opus` = Opus + right-model v0.2.", "",
         "Cost is Claude Code's own list-price figure (`total_cost_usd`), subagents included; average per run.", "",
         "| Task | Category | " + " | ".join(f"Cost {x}" for x in arms) + " | "
         + " | ".join(f"Checks {x}" for x in arms) + " | Subagents per run (plugin arms) |",
         "|---|---|" + "---|" * (2 * len(arms) + 1)]
    for tid in sorted(by):
        row = [tid, tasks.get(tid, {}).get("category", "")]
        row += [f"${avg(by[tid].get(x, []), cost):.3f}" for x in arms]
        for x in arms:
            rs = by[tid].get(x, [])
            row.append(f"{sum(r['checks_passed'] for r in rs)}/{sum(r['checks_total'] for r in rs)}")
        subs = [f"{x}: " + ",".join(str(r["subagents_spawned"]) for r in by[tid].get(x, []))
                for x in arms if ARMS[x][1] and by[tid].get(x)]
        row.append("; ".join(subs) or "-")
        L.append("| " + " | ".join(row) + " |")
    for tier, name in (("small", "Small tasks (T, ~30 KB of material)"),
                       ("large", "Large tasks (L, 250-600 KB of material)"), ("all", "All tasks")):
        tids = [t for t in by if tier == "all" or tier_of(t) == tier]
        if not tids:
            continue
        L += ["", f"## Totals - {name}", "",
              "| Arm | Cost | vs baseline | Opus tokens | All tokens | Checks passed | Runs with subagents |",
              "|---|---|---|---|---|---|---|"]
        bc = sum(avg(by[t].get(base, []), cost) for t in tids)
        for x in arms:
            c = sum(avg(by[t].get(x, []), cost) for t in tids)
            ot = sum(avg(by[t].get(x, []), lambda r: tok(r["models"], "opus")) for t in tids)
            at = sum(avg(by[t].get(x, []), lambda r: tok(r["models"])) for t in tids)
            rs = [r for t in tids for r in by[t].get(x, [])]
            ck = f"{sum(r['checks_passed'] for r in rs)}/{sum(r['checks_total'] for r in rs)}"
            sub = f"{sum(r['subagents_spawned'] > 0 for r in rs)}/{len(rs)}" if ARMS[x][1] else "-"
            vs = pct(c, bc) if x != base else ""
            L.append(f"| {x} | ${c:.2f} | {vs} | {ot:,.0f} | {at:,.0f} | {ck} | {sub} |")
    for key, js in sorted(judg.items()):
        pair, jm = key[:2], key[2]
        L += ["", f"## Blind judge ({jm}): `{pair[0]}` vs `{pair[1]}`", "",
              f"| Tier | {pair[0]} better | {pair[1]} better | tie | mean score {pair[0]} | mean score {pair[1]} |",
              "|---|---|---|---|---|---|"]
        for tier in ("small", "large", "all"):
            sel = [j for j in js if tier == "all" or tier_of(j["task"]) == tier]
            if not sel:
                continue
            cnt = {k: sum(j["better"] == k for j in sel) for k in (pair[0], pair[1], "tie")}
            ok = [j for j in sel if all(isinstance(j["scores"].get(k), dict) for k in pair)]
            ms = {k: sum(sum(j["scores"][k].values()) / 3 for j in ok) / max(len(ok), 1) for k in pair}
            L.append(f"| {tier} | {cnt[pair[0]]} | {cnt[pair[1]]} | {cnt['tie']} | {ms[pair[0]]:.2f} | {ms[pair[1]]:.2f} |")
        L.append("")
        L.append(f"Judge cost: ${sum(j['judge_cost_usd'] for j in js):.2f}")
    errs = [r["run_id"] for r in recs if r.get("is_error") or r["exit_code"] != 0]
    if errs:
        L += ["", f"Runs that ended in error: {', '.join(errs)}"]
    (out / "RESULTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--claude", help="path to the Claude Code executable")
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("--tasks")
    r.add_argument("--arms", default="baseline,skill")
    r.add_argument("--runs", type=int, default=1)
    r.add_argument("--rep-start", type=int, default=1, help="number of the first repetition (to add runs later)")
    r.add_argument("--model", default="opus")
    # "safe" (--safe-mode) also disables --plugin-dir, so the skill arm would silently run without the plugin.
    r.add_argument("--isolation", choices=["settings"], default="settings")
    r.add_argument("--concurrency", type=int, default=2)
    r.add_argument("--timeout", type=int, default=1800)
    r.add_argument("--out")
    j = sp.add_parser("judge")
    j.add_argument("--out", required=True)
    j.add_argument("--pair", default="baseline,skill", help="two arms to compare, e.g. baseline,sonnet-skill")
    j.add_argument("--judge-model", default=JUDGE_MODEL, help="model that grades (default opus)")
    rp = sp.add_parser("report")
    rp.add_argument("--out", required=True)
    a = ap.parse_args()
    {"run": cmd_run, "judge": cmd_judge, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
