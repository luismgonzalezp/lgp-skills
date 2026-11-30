"""Prints, for one run's trace.jsonl, every tool call of the main agent and of subagents,
with the size of each tool result, so you can see where the main model's tokens went."""
import json, sys
for path in sys.argv[1:]:
    print("=" * 20, path)
    pending = {}
    for line in open(path, encoding="utf-8"):
        if not line.startswith("{"):
            continue
        e = json.loads(line)
        who = "SUB " if e.get("parent_tool_use_id") else "MAIN"
        msg = e.get("message") or {}
        if e.get("type") == "assistant":
            model = msg.get("model", "")
            u = msg.get("usage") or {}
            for b in msg.get("content", []):
                if b.get("type") == "tool_use":
                    inp = b["input"]
                    desc = inp.get("description") or inp.get("command") or inp.get("file_path") or inp.get("pattern") or inp.get("prompt", "")
                    pending[b["id"]] = (who, model, b["name"], str(desc)[:90].replace("\n", " "))
                elif b.get("type") == "text" and who == "MAIN" and b["text"].strip():
                    print(f"  {who} text out ~{len(b['text'])} chars")
        elif e.get("type") == "user":
            for b in msg.get("content", []) if isinstance(msg.get("content"), list) else []:
                if b.get("type") == "tool_result" and b.get("tool_use_id") in pending:
                    c = b.get("content")
                    size = len(json.dumps(c)) if not isinstance(c, str) else len(c)
                    w, m, n, d = pending.pop(b["tool_use_id"])
                    if w == "MAIN" or size > 20000:
                        print(f"  {w} {m[-9:]:9} {n:10} result {size:>7} chars | {d}")
        elif e.get("type") == "result":
            print("  RESULT cost", e.get("total_cost_usd"), "turns", e.get("num_turns"))
