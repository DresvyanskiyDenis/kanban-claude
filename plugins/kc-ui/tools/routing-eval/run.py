"""Skill-routing eval: which skill does a fresh `claude -p` session invoke first?

Usage (from anywhere):
  python3 -I tools/routing-eval/run.py --model sonnet --reps 1 --out tools/routing-eval/results/x.json
  python3 -I tools/routing-eval/run.py --selftest
Run from plugins/kc-ui; each session loads kc-ui with --plugin-dir and runs as kc-ui:designer.
"""

import argparse
import json
import re
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DISALLOWED = "Write,Edit,NotebookEdit,Bash,Agent,WebFetch,WebSearch"
TIMEOUT_S = 180
MAX_TURNS = 6  # set from --max-turns in main()
# Parent-session identity vars: a child must look like a fresh session and must not
# talk to the parent's messaging socket.
STRIP_ENV = (
    "CLAUDECODE", "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_BRIDGE_SESSION_ID",
    "CLAUDE_CODE_MESSAGING_SOCKET", "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_CODE_SESSION_ATTENDED",
    "CLAUDE_PID", "AI_AGENT",
)


SKILL_READ = re.compile(r"/skills/([^/]+)/SKILL\.md$")


def parse_stream(text: str) -> dict:
    """First Skill call, first non-Skill tool before it, and the result event."""
    out = {"got": "none", "via": "skill", "tools": [], "first_other_tool": None, "tools_before_skill": 0, "result": None, "cost_usd": None, "final_text": ""}
    for line in text.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "result":
            out["result"] = ev.get("subtype")
            out["cost_usd"] = ev.get("total_cost_usd")
            out["final_text"] = str(ev.get("result") or "")[-300:]  # to tell "asked a question" from "answered"
        if ev.get("type") != "assistant" or out["got"] != "none":
            continue
        for block in ev.get("message", {}).get("content", []):
            if block.get("type") != "tool_use":
                continue
            name, inp = block.get("name"), block.get("input", {})
            out["tools"].append(name)
            if name == "Skill":
                out["got"] = inp.get("skill", "?")
                break
            # Reading a skill's SKILL.md directly is routing to it too (the main session
            # often reads the lead skill as reference instead of invoking it).
            m = SKILL_READ.search(str(inp.get("file_path", ""))) if name == "Read" else None
            if m:
                out["got"], out["via"] = m.group(1), "read"
                break
            out["tools_before_skill"] += 1
            out["first_other_tool"] = out["first_other_tool"] or block.get("name")
    return out


def passes(got: str, expected: str, also_ok: list[str]) -> bool:
    # Plugin skills come back as "plugin:skill" (eli15:eli15); compare the bare name too.
    names = {got, got.split(":")[-1]}
    return bool(names & {expected, *also_ok})


def run_one(case: dict, model: str, rep: int) -> dict:
    cmd = [
        "claude", "-p", case["prompt"], "--model", model, "--output-format", "stream-json", "--verbose",
        "--max-turns", str(MAX_TURNS), "--disallowedTools", DISALLOWED, "--no-session-persistence",
        "--plugin-dir", str(REPO), "--agent", "kc-ui:designer",  # the routing lives in designer.md
    ]
    env = {k: v for k, v in os.environ.items() if k not in STRIP_ENV}
    t0 = time.monotonic()
    status = "ok"
    try:
        proc = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, timeout=TIMEOUT_S)
        stdout, err = proc.stdout, proc.stderr
        if proc.returncode and "result" not in stdout:
            status = f"exit {proc.returncode}"
    except subprocess.TimeoutExpired as e:
        stdout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err, status = "", "timeout"
    parsed = parse_stream(stdout)
    row = {
        "id": case["id"], "rep": rep, "prompt": case["prompt"], "expected": case["expected"],
        "also_ok": case.get("also_ok", []), **parsed, "status": status,
        "seconds": round(time.monotonic() - t0, 1),
    }
    row["pass"] = passes(row["got"], row["expected"], row["also_ok"])
    if status != "ok":
        row["stderr_tail"] = err[-400:]
    print(f"{'PASS' if row['pass'] else 'FAIL'} {row['id']:<18} expected={row['expected']:<20} got={row['got']} [{status}]",
          flush=True)
    return row


def selftest() -> None:
    stream = "\n".join(json.dumps(e) for e in [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Glob", "input": {}}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "eli15:eli15"}}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "taste"}}]}},
        {"type": "result", "subtype": "error_max_turns", "total_cost_usd": 0.1},
    ]) + "\nnot json"
    p = parse_stream(stream)
    assert p["got"] == "eli15:eli15" and p["first_other_tool"] == "Glob" and p["tools_before_skill"] == 1, p
    assert p["result"] == "error_max_turns" and p["cost_usd"] == 0.1, p
    assert passes("eli15:eli15", "eli15", []) and passes("none", "none", []) and not passes("taste", "impeccable", [])
    assert parse_stream("")["got"] == "none"
    r = parse_stream(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read",
        "input": {"file_path": "/x/.claude/skills/deck/SKILL.md"}}]}}))
    assert r["got"] == "deck" and r["via"] == "read", r
    print("selftest ok")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--max-turns", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--prompts", default=str(HERE / "prompts.jsonl"))
    ap.add_argument("--out", help="results JSON path (default results/<model>-<timestamp>.json)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    global MAX_TURNS
    MAX_TURNS = a.max_turns
    if a.selftest:
        return selftest()

    cases = [json.loads(l) for l in Path(a.prompts).read_text().splitlines() if l.strip()]
    jobs = [(c, r) for r in range(a.reps) for c in cases]
    with ThreadPoolExecutor(a.jobs) as pool:
        rows = list(pool.map(lambda j: run_one(j[0], a.model, j[1]), jobs))

    n = len(rows)
    summary = {
        "model": a.model, "reps": a.reps, "max_turns": a.max_turns, "runs": n,
        "pass": sum(r["pass"] for r in rows),
        "none_fired": sum(r["got"] == "none" for r in rows),
        "errors": sum(r["status"] != "ok" for r in rows),
        "cost_usd": round(sum(r["cost_usd"] or 0 for r in rows), 2),
        "confusions": sorted(f"{r['id']}: {r['expected']} -> {r['got']}" for r in rows if not r["pass"]),
        "date": time.strftime("%Y-%m-%d %H:%M"),
    }
    out = Path(a.out) if a.out else HERE / "results" / f"{a.model}-{time.strftime('%Y%m%d-%H%M')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2) + "\n")
    print(f"\n{summary['pass']}/{n} pass, {summary['none_fired']}/{n} none fired, "
          f"{summary['errors']} errors, ${summary['cost_usd']} -> {out}")


if __name__ == "__main__":
    sys.exit(main())
