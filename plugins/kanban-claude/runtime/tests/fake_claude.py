#!python
"""Stands in for `claude` in the tests: replays a stream-json fixture, then optionally calls the
real `kanban` CLI (the worker's terminal verb) and lingers. Everything is driven by FAKE_CLAUDE_*.
Under `--remote-control` it is the interactive form instead: see `live`."""

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
# every flag the runner, `auth_probe`, setup's probes and the isolation flags pass; a typo fails loudly
VALUED = {
    "-p", "--agent", "--model", "--effort", "--permission-mode", "--permission-prompts", "--settings",
    "--mcp-config", "--output-format", "--name", "--max-turns", "--resume",
    "--session-id", "--tools", "--setting-sources", "--plugin-dir", "--remote-control",
    "--system-prompt-snapshot",
}  # fmt: skip
SWITCHES = {"--verbose", "--no-chrome", "--no-session-persistence", "--strict-mcp-config"}


def unknown_flag(argv: list[str]) -> str | None:
    """The first flag that is not in the allowed set, skipping the value of a valued flag."""
    skip = False
    for arg in argv:
        if arg == "--" and not skip:  # the rest is the prompt
            return None
        if skip:
            skip = False
        elif arg in VALUED:
            skip = True
        elif arg.startswith("-") and arg not in SWITCHES:
            return arg
    return None


def live(argv: list[str], env: dict[str, str]) -> None:
    """The interactive form a live phase runs: play the FAKE_CLAUDE_LIVE steps, then wait for the
    owner until stopped. Steps: "turn" (the Stop hooks run), "clear" (the `/clear` SessionStart
    hooks run), {"kanban": [...]} (a verb), {"sleep": s}, {"exit": code} (`/exit` is 0) and
    {"kill": signal} (claude killed by it).
    Like claude, it exits 143 on SIGTERM."""
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    hooks = json.loads(argv[argv.index("--settings") + 1])["hooks"]

    def run_hooks(event: str, matcher: str | None = None) -> None:
        for entry in hooks.get(event, []):
            if matcher is None or entry.get("matcher") == matcher:
                for hook in entry["hooks"]:
                    subprocess.run(hook["command"], shell=True, check=True)  # noqa: S602 - as claude runs hooks

    for step in json.loads(env.get("FAKE_CLAUDE_LIVE", "[]")):
        if step == "turn":
            run_hooks("Stop")
        elif step == "clear":
            run_hooks("SessionStart", "clear")
        elif "kanban" in step:
            subprocess.run([sys.executable, "-m", "kanban_claude", *step["kanban"]], check=True)
        elif "sleep" in step:
            time.sleep(step["sleep"])
        elif "kill" in step:
            os.kill(os.getpid(), step["kill"])
        else:
            sys.exit(step["exit"])
    while True:
        time.sleep(60)


def with_plugins(line: str, argv: list[str]) -> str:
    """An init event lists the fixture's plugins plus every plugin `--settings` turns on, as claude
    loads them; a fixture with no plugin list keeps its line."""
    try:
        ev = json.loads(line)
        on = json.loads(argv[argv.index("--settings") + 1]).get("enabledPlugins", {})
    except (ValueError, IndexError):
        return line
    if not (ev.get("subtype") == "init" and isinstance(ev.get("plugins"), list)):
        return line
    ev["plugins"] += [{"name": k.partition("@")[0]} for k, v in on.items() if v]
    return json.dumps(ev)


def main() -> None:
    argv = sys.argv[1:]
    # a probe runs under a scrubbed environment, so knobs may also sit in a file beside the script
    conf = HERE / "claude.json"
    env = {**os.environ, **(json.loads(conf.read_text()) if conf.exists() else {})}
    if argv == ["--version"]:
        print(env.get("FAKE_CLAUDE_VERSION", "2.1.286 (Claude Code)"))
        return
    if bad := unknown_flag(argv):
        sys.exit(f"error: unknown option '{bad}'")
    if log := env.get("FAKE_CLAUDE_LOG"):
        with open(log, "a") as f:
            f.write(json.dumps({"argv": argv, "cwd": os.getcwd(), "env": dict(os.environ)}) + "\n")
    if out := env.get("FAKE_CLAUDE_OUT"):
        dump = {"argv": sys.argv[1:], "cwd": os.getcwd(), "env": dict(env)}
        Path(out, f"{env.get('KANBAN_RUN_ID', 'x')}.json").write_text(json.dumps(dump))
    if pidfile := env.get("FAKE_CLAUDE_GRANDCHILD"):
        Path(pidfile).write_text(str(subprocess.Popen(["sleep", "300"]).pid))
    if made := env.get("FAKE_CLAUDE_MKDIR"):  # something the owner changes while the run goes on
        Path(made).mkdir(parents=True)
    if "--remote-control" in argv:
        live(argv, env)
    fixtures = Path(env.get("FAKE_CLAUDE_FIXTURES", HERE / "fixtures"))
    name = env.get("FAKE_CLAUDE_FIXTURE", "success")
    if "--agent" in argv:  # FAKE_CLAUDE_FIXTURE_AGENT answers only an `--agent` call
        name = env.get("FAKE_CLAUDE_FIXTURE_AGENT", name)
        if name == "no_agent":  # the real CLI refuses an unknown agent before any event, on stderr
            agent = argv[argv.index("--agent") + 1]
            sys.exit(f"--agent '{agent}' not found. Available agents: general-purpose")
    if "--model" in argv:  # FAKE_CLAUDE_FIXTURE_OPUS answers only `--model opus`
        name = env.get(f"FAKE_CLAUDE_FIXTURE_{argv[argv.index('--model') + 1].upper()}", name)
    text = (fixtures / f"{name}.jsonl").read_text()
    lines = text.replace("__COST__", env.get("FAKE_CLAUDE_COST", "0.12")).splitlines()
    if argv[-2:] == ["--output-format", "json"]:  # one result object, as `-p` prints it
        lines = lines[-1:]
    for line in lines:
        print(with_plugins(line, argv), flush=True)
    if verb := env.get("FAKE_CLAUDE_TERMINAL"):
        subprocess.run([sys.executable, "-m", "kanban_claude", *json.loads(verb)], check=True)
    time.sleep(float(env.get("FAKE_CLAUDE_SLEEP", "0")))
    sys.exit(int(env.get("FAKE_CLAUDE_EXIT", "0")))


if __name__ == "__main__":
    main()
