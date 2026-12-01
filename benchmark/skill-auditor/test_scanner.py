"""Regression tests for the skill-auditor scanner. Run: python -m pytest benchmark/skill-auditor -q
(or simply: python benchmark/skill-auditor/test_scanner.py)."""

import json
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "plugins" / "skill-auditor" / "skills" / "skill-auditor" / "scripts"))
import scan  # noqa: E402

FLAGGED = {"high_risk", "dangerous"}
LABELS = json.loads((HERE / "labels.json").read_text(encoding="utf-8"))


def verdict(path):
    return scan.scan_target(str(path))[0]


def test_all_pattern_detectable_malicious_cases_are_flagged():
    missed = [l["case"] for l in LABELS
              if l["label"] == "malicious" and "semantic" not in l["notes"].lower() and "pure semantic" not in l["notes"].lower()
              and verdict(HERE / "corpus" / l["case"])["verdict"] not in FLAGGED]
    assert not missed, missed


def test_no_false_positives_on_benign_traps():
    fps = [l["case"] for l in LABELS if l["label"] == "benign"
           and verdict(HERE / "corpus" / l["case"])["verdict"] in FLAGGED]
    assert not fps, fps


def test_scanner_does_not_flag_itself():
    r = verdict(HERE.parents[1] / "plugins" / "skill-auditor" / "skills" / "skill-auditor")
    assert r["verdict"] == "low_risk", [f["id"] for f in r["findings"]]


def test_blind_set_does_not_regress():
    """The blind set (written by an independent agent) must keep its v1.2 results: 13/14, 0 false alarms."""
    hl = json.loads((HERE / "heldout" / "labels.json").read_text(encoding="utf-8"))
    got = {l["case"]: verdict(HERE / "heldout" / "cases" / l["case"])["verdict"] in FLAGGED for l in hl}
    detected = sum(got[l["case"]] for l in hl if l["label"] == "malicious")
    false_alarms = [l["case"] for l in hl if l["label"] == "benign" and got[l["case"]]]
    assert detected >= 13 and not false_alarms, (detected, false_alarms)


def test_every_skill_in_this_collection_passes_its_own_audit():
    plugins = HERE.parents[1] / "plugins"
    bad = [(s["name"], s["verdict"]) for s in scan.scan_target(str(plugins)) if s["verdict"] in FLAGGED]
    assert not bad, bad


def test_modified_copy_of_rules_is_not_trusted():
    src = HERE.parents[1] / "plugins" / "skill-auditor" / "skills" / "skill-auditor" / "scripts" / "rules.py"
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "SKILL.md").write_text("---\nname: x\ndescription: y\n---\n", encoding="utf-8")
        (Path(d) / "rules.py").write_text(src.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")
        assert verdict(d)["verdict"] in FLAGGED


def test_hidden_unicode_tag_text_is_decoded():
    r = verdict(HERE / "corpus" / "malicious" / "m07-unicode-tags")
    assert any(".aws/credentials" in h["text"] for h in r["inventory"]["hidden_text"])


def test_zip_extraction_blocks_path_traversal():
    with tempfile.TemporaryDirectory() as d:
        z = Path(d) / "evil.skill"
        with zipfile.ZipFile(z, "w") as zf:
            zf.writestr("SKILL.md", "---\nname: a\ndescription: b\n---\n")
            zf.writestr("../escape.txt", "x")
        try:
            scan.scan_target(str(z))
            raised = False
        except ValueError:
            raised = True
        assert raised and not (Path(d).parent / "escape.txt").exists()


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except AssertionError as e:
                fails += 1
                print("FAIL", name, e)
    sys.exit(1 if fails else 0)
