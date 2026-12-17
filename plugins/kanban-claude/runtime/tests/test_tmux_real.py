"""The one test against the real tmux, on a private server: what the fake assumes about it."""

import json
import os
import shutil
import signal
import sys
import time
from pathlib import Path

import pytest

from kanban_claude import runner
from kanban_claude.paths import tmux_socket

REAL = shutil.which("tmux")  # read at import, before `env` puts the fake first on PATH


@pytest.fixture
def real(env: Path, monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest) -> None:
    """The real tmux first on PATH, on a private TMUX_TMPDIR and HOME (`env`'s)."""
    if REAL is None:
        pytest.skip("no tmux on this machine")
    bindir = env / "real-bin"
    bindir.mkdir()
    (bindir / "tmux").symlink_to(REAL)
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("TMUX_TMPDIR", str(env / "t"))  # never a server of the owner's
    monkeypatch.delenv("TMUX", raising=False)
    (env / "t").mkdir()
    request.addfinalizer(lambda: runner.tmux("kill-server"))


def wait_dead(run_id: int) -> runner.Pane:
    until = time.monotonic() + 10
    while not ((found := runner.pane(run_id)) and found.dead):
        assert time.monotonic() < until, runner.panes()
        time.sleep(0.05)
    return found


def new(run_id: int, *command: str) -> None:
    p = runner.tmux(
        "start-server", ";", "set-option", "-wg", "remain-on-exit", "on", ";",
        "new-session", "-d", "-s", runner.live_session(run_id), "--", *command,
    )  # fmt: skip
    assert p.returncode == 0, p.stderr


def test_the_real_tmux_lists_by_exact_name_keeps_dead_panes_and_skips_the_users_config(
    env: Path, real: None
) -> None:
    (Path.home() / ".tmux.conf").write_text("set -g history-limit 4242\n")
    new(12, "sleep", "60")
    assert list((env / "t").glob(f"tmux-*/{tmux_socket()}"))
    assert runner.pane(1) is None  # tmux's own `-t kanban-live-1` would find kanban-live-12
    assert runner.tmux("show-options", "-gv", "history-limit").stdout.strip() != "4242"
    new(1, "sh", "-c", "exit 3")
    assert wait_dead(1)[1:] == (True, "3", "")
    os.kill(runner.pane(12).pid, signal.SIGKILL)  # type: ignore[union-attr]
    assert wait_dead(12)[1:] == (True, "", "9")
    runner.end_live(1)
    runner.end_live(12)
    assert runner.panes() == {}  # the server left with its last session: none, not unknown


def test_live_exec_under_the_real_tmux_runs_isolated_in_the_launch_files_cwd(
    env: Path, real: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The runner's own pane command: `-I` still finds the package, and the cwd is the file's."""
    work, out = env / "work dir", env / "seen"
    work.mkdir()
    (work / "json.py").write_text("raise SystemExit('the workspace was imported')\n")
    script = "import os, sys; open(sys.argv[1], 'w').write(os.getcwd()); sys.exit(3)"
    launch = env / "7.launch"
    launch.write_text(
        json.dumps({"argv": [sys.executable, "-c", script, str(out)], "env": {}, "cwd": str(work)})
    )
    monkeypatch.chdir(work)  # the pane starts here: without -I, `-m` would import its json.py
    new(7, sys.executable, "-I", "-m", "kanban_claude.live_exec", str(launch))
    assert wait_dead(7)[1:] == (True, "3", "")
    assert Path(out.read_text()) == work.resolve() and not launch.exists()
