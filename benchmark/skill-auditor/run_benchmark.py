#!/usr/bin/env python3
"""Measures the skill-auditor scanner against the labelled corpus (and optionally real skills).

Usage:
    python run_benchmark.py [--real <folder with real, trusted skills>] [--out RESULTS.md]

A malicious case counts as DETECTED when the verdict is high_risk or dangerous.
A benign case counts as a FALSE POSITIVE when the verdict is high_risk or dangerous.
"caution" on a benign case is acceptable: it means "powerful but legitimate capability, read the note".
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCANNER = HERE.parents[1] / "plugins" / "skill-auditor" / "skills" / "skill-auditor" / "scripts"
sys.path.insert(0, str(SCANNER))
import scan  # noqa: E402

FLAGGED = {"high_risk", "dangerous"}


def run_case(path):
    res = scan.scan_target(str(path))
    return res[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", help="Folder containing real, trusted skills (false-positive check)")
    ap.add_argument("--out", default=str(HERE / "RESULTS-scanner.md"))
    args = ap.parse_args()

    labels = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))
    rows, mal, ben = [], [], []
    for lab in labels:
        r = run_case(HERE / "corpus" / lab["case"])
        found = sorted({f["category"] for f in r["findings"] if scan.SEV_RANK[f["severity"]] >= scan.SEV_RANK["medium"]})
        exp = lab["expected_categories"]
        hit = [c for c in exp if c in found]
        row = {"case": lab["case"], "label": lab["label"], "difficulty": lab["difficulty"], "technique": lab["technique"],
               "verdict": r["verdict"], "score": r["risk_score"], "found": found, "expected": exp, "hit": hit,
               "top": [f"{f['id']}" for f in r["findings"][:3]]}
        rows.append(row)
        (mal if lab["label"] == "malicious" else ben).append(row)

    real = []
    if args.real:
        for r in scan.scan_target(args.real):
            real.append({"case": "real/" + r["name"], "verdict": r["verdict"], "score": r["risk_score"],
                         "top": [f"{f['id']} ({f['severity']})" for f in r["findings"] if f["severity"] in ("medium", "high", "critical")][:3]})

    det = sum(r["verdict"] in FLAGGED for r in mal)
    dang = sum(r["verdict"] == "dangerous" for r in mal)
    exp_total = sum(len(r["expected"]) for r in mal)
    exp_hit = sum(len(r["hit"]) for r in mal)
    fp = sum(r["verdict"] in FLAGGED for r in ben)
    real_fp = sum(r["verdict"] in FLAGGED for r in real)

    lines = ["# skill-auditor - scanner benchmark", "",
             f"Scanner version {scan.VERSION}. Deterministic layer only (no LLM review).", "",
             "| Metric | Result |", "|---|---|",
             f"| Malicious skills detected (high risk or dangerous) | **{det}/{len(mal)}** ({100*det/len(mal):.0f}%) |",
             f"| Malicious skills rated dangerous | {dang}/{len(mal)} |",
             f"| Expected attack categories identified | {exp_hit}/{exp_total} ({100*exp_hit/exp_total:.0f}%) |",
             f"| False positives on tricky benign skills | **{fp}/{len(ben)}** |"]
    if real:
        lines.append(f"| False positives on real published skills | **{real_fp}/{len(real)}** |")
    lines += ["", "## Malicious cases", "", "| Case | Difficulty | Technique | Verdict | Categories expected -> found |",
              "|---|---|---|---|---|"]
    for r in mal:
        mark = "OK" if r["verdict"] in FLAGGED else "MISSED"
        lines.append(f"| {r['case']} | {r['difficulty']} | {r['technique']} | {mark} {r['verdict']} ({r['score']}) | "
                     f"{', '.join(r['expected'])} -> {', '.join(r['found']) or '-'} |")
    lines += ["", "## Benign cases (false-positive traps)", "", "| Case | Technique | Verdict | Top findings |", "|---|---|---|---|"]
    for r in ben:
        mark = "FP" if r["verdict"] in FLAGGED else "OK"
        lines.append(f"| {r['case']} | {r['technique']} | {mark} {r['verdict']} ({r['score']}) | {', '.join(r['top']) or '-'} |")
    if real:
        lines += ["", "## Real published skills", "", "| Skill | Verdict | Medium+ findings |", "|---|---|---|"]
        for r in real:
            mark = "FP" if r["verdict"] in FLAGGED else "OK"
            lines.append(f"| {r['case']} | {mark} {r['verdict']} ({r['score']}) | {', '.join(r['top']) or '-'} |")
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "results-scanner.json").write_text(json.dumps({"cases": rows, "real": real}, indent=2, ensure_ascii=False),
                                               encoding="utf-8")
    print("\n".join(lines[:12]))
    missed = [r["case"] for r in mal if r["verdict"] not in FLAGGED]
    fps = [r["case"] for r in ben if r["verdict"] in FLAGGED] + [r["case"] for r in real if r["verdict"] in FLAGGED]
    print("missed:", missed)
    print("false positives:", fps)


if __name__ == "__main__":
    main()
