#!python
"""Stands in for `tmux -f /dev/null -L kanban-<home hash>` in the tests. Each session runs its one command under a small
supervisor that records how it ended, as `remain-on-exit on` keeps a dead pane; the pane runs
with a variable only the tmux server has, so a test can prove claude does not inherit it.
State lives per server in FAKE_TMUX_STATE/<socket>/: `<name>.pid`, `<name>.dead` ("status:signal")
and `calls.log`. A pane starts in the caller's working directory, as `new-session` without `-c` does."""

import contextlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

STATE = Path(os.environ["FAKE_TMUX_STATE"])
FORMAT = "#{session_name}:#{pane_pid}:#{pane_dead}:#{pane_dead_status}:#{pane_dead_signal}"


def fail(message: str, code: int = 1) -> None:
    sys.stderr.write(message + "\n")
    sys.exit(code)


def supervise(name: str, cwd: str, command: list[str]) -> None:
    out = open(STATE / f"{name}.out", "a")  # noqa: SIM115 - the pane's output, for a failing test
    p = subprocess.Popen(
        command, cwd=cwd, env={**os.environ, "FAKE_TMUX_SERVER": "1"},
        stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True,
    )  # fmt: skip
    (STATE / f"{name}.pid").write_text(str(p.pid))
    code = p.wait()
    if (STATE / f"{name}.pid").exists():  # kill-session forgets the pane
        (STATE / f"{name}.dead").write_text(f"{code}:" if code >= 0 else f":{-code}")


def new_session(args: list[str]) -> None:
    assert args[:1] == ["-d"] and "--" in args and "-c" not in args, args
    name = args[args.index("-s") + 1]
    if (STATE / f"{name}.pid").exists():
        fail(f"duplicate session: {name}")
    if os.environ.get("FAKE_TMUX_FAIL"):
        fail(os.environ["FAKE_TMUX_FAIL"])
    subprocess.Popen(
        [sys.executable, __file__, "__pane__", str(STATE), name, os.getcwd(), *args[args.index("--") + 1 :]],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )  # fmt: skip
    until = time.monotonic() + 10
    while not (STATE / f"{name}.pid").exists():
        if time.monotonic() > until:
            fail(f"fake tmux: {name} did not start")
        time.sleep(0.02)


def list_panes(args: list[str]) -> None:
    assert args == ["-a", "-F", FORMAT], args
    if (STATE / "list-fail").exists():  # a test's stand-in for a server that does not answer
        fail("server busy")
    pids = sorted(STATE.glob("*.pid"))
    if not pids:
        fail("no server running on fake")
    for pid in pids:
        dead = pid.with_suffix(".dead")
        status, sig = dead.read_text().split(":") if dead.exists() else ("", "")
        print(":".join((pid.stem, pid.read_text(), str(int(dead.exists())), status, sig)))


def kill_session(args: list[str]) -> None:
    target = args[args.index("-t") + 1]
    assert target.startswith("="), "kill-session must match the name exactly"
    pid, dead = STATE / f"{target[1:]}.pid", STATE / f"{target[1:]}.dead"
    if not pid.exists():
        fail(f"can't find session: {target[1:]}")
    if not dead.exists():
        with contextlib.suppress(ProcessLookupError):
            os.killpg(int(pid.read_text()), signal.SIGHUP)
    pid.unlink()
    dead.unlink(missing_ok=True)


def main() -> None:
    global STATE
    argv = sys.argv[1:]
    if argv[:1] == ["__pane__"]:
        STATE = Path(argv[1])
        supervise(argv[2], argv[3], argv[4:])
        return
    if argv[:3] != ["-f", "/dev/null", "-L"] or not argv[3].startswith("kanban-"):
        fail("fake tmux: the runtime always uses its own server, -f /dev/null -L kanban-<hash>", 64)
    STATE = STATE / argv[3]
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "calls.log", "a") as f:
        f.write(json.dumps(argv[4:]) + "\n")
    commands: list[list[str]] = [[]]
    for arg in argv[4:]:
        if arg == ";":
            commands.append([])
        else:
            commands[-1].append(arg)
    for cmd in commands:
        if cmd[0] in ("start-server", "set-option"):
            continue
        handler = {
            "new-session": new_session,
            "list-panes": list_panes,
            "kill-session": kill_session,
        }
        if cmd[0] not in handler:
            fail("fake tmux: unexpected " + " ".join(cmd), 64)
        handler[cmd[0]](cmd[1:])


if __name__ == "__main__":
    main()
