# routing-eval

Measures skill routing: for a realistic first prompt, which skill does a fresh headless `kc-ui:designer` session (`--plugin-dir` this plugin, `--agent kc-ui:designer`) route to first? A `Skill` call counts, and so does a `Read` of `skills/<name>/SKILL.md` (row field `via`: `skill` | `read`), because the main session often reads the lead skill as a reference instead of invoking it. Each case in `prompts.jsonl` names the `expected` lead skill (per the routing table in `agents/designer.md`; `taste` leads new builds), with optional `also_ok`. `none` means no Skill call is the right answer.

Run from `plugins/kc-ui` (stdlib only, about $0.25 per prompt run, 4 in parallel; the full set at `--reps 2` is about $8–9):

    python3 -I tools/routing-eval/run.py --model sonnet --reps 2 --max-turns 6 --out tools/routing-eval/results/<label>-sonnet.json
    python3 -I tools/routing-eval/run.py --selftest

Each run is `claude -p` with stream-json, `--max-turns` (default 6), write/exec/web tools disallowed, no session persistence and the parent session's env stripped. The JSON keeps per prompt: got, via, the tools called up to the route, result subtype, the last 300 chars of the answer, cost. Prompts that need a page use `fixture/index.html`.

Limits:
- Only the first Skill call counts; support skills loaded later are not scored.
- A `none` is often a session that explored or asked for missing inputs (a deck with no data) before routing. Check `result`, `tools` and `final_text` before you read it as a routing miss.
- Two reps, one model: a single flip is noise. Don't trust a change of one or two passes.
