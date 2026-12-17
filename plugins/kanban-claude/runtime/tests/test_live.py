"""The live phase's runner: claude in a tmux session (the fake), polled every QUIET_POLL_S."""

import json
import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from kanban_claude import runner, store
from kanban_claude.paths import tmux_socket
from kanban_claude.procs import Procs

from .conftest import FAST_RUN


def trust(path: str, on: bool = True) -> None:
    (Path.home() / ".claude.json").write_text(
        json.dumps({"projects": {str(Path(path).resolve()): {"hasTrustDialogAccepted": on}}})
    )


@pytest.fixture
def live(
    conn: Any, wcard: Callable[..., str], repo: Path, origin: Path, fake_claude: Path
) -> Callable[[], tuple[str, int]]:
    """A worktree card blocked with a question, its live phase requested and claimed, its repo
    root trusted (the worktree inside it is not listed: the root's trust covers it)."""

    def make() -> tuple[str, int]:
        tid = wcard()
        first = store.claim(conn, tid)
        assert first
        store.block(conn, first, "needs_input", "A or B?", live=True)
        run = store.claim_live(conn, tid)
        assert run
        trust(str(repo))
        return tid, run

    return make


Start = Callable[..., "subprocess.Popen[str]"]


@pytest.fixture
def start(env: Path) -> Iterator[Start]:
    started: list[subprocess.Popen[str]] = []

    def go(run: int, *steps: Any) -> "subprocess.Popen[str]":
        extra = {"FAKE_CLAUDE_LIVE": json.dumps(steps), "FAKE_CLAUDE_LOG": str(env / "claude.log")}
        p = subprocess.Popen(
            [sys.executable, "-c", FAST_RUN, str(run)], env={**os.environ, **extra},
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )  # fmt: skip
        started.append(p)
        return p

    yield go
    for p in started:
        if p.poll() is None:
            p.kill()


def wait_for(check: Callable[[], Any], timeout: float = 20) -> Any:
    until = time.monotonic() + timeout
    while not (found := check()):
        assert time.monotonic() < until, "timed out"
        time.sleep(0.05)
    return found


def finished(p: "subprocess.Popen[str]") -> str:
    out, _ = p.communicate(timeout=30)
    assert p.returncode == 0, out
    return out


def events(conn: Any, tid: str, kind: str) -> list[dict[str, Any]]:
    q = "SELECT payload FROM task_events WHERE task_id = ? AND kind = ? ORDER BY id"
    return [json.loads(r[0]) for r in conn.execute(q, (tid, kind))]


def row(conn: Any, run: int) -> Any:
    return conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()


def server(env: Path) -> Path:
    """The fake tmux's state for this home's server."""
    return env / "tmux" / tmux_socket()


def panes(env: Path) -> list[str]:
    return sorted(p.stem for p in server(env).glob("*.pid"))


def test_claude_runs_in_tmux_with_the_launch_files_env_and_stop_parks_it(
    conn: Any, env: Path, repo: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    p = start(run, "turn")
    wait_for(lambda: events(conn, tid, "live_started"))
    [call] = [json.loads(line) for line in (env / "claude.log").read_text().splitlines()]
    assert call["argv"][call["argv"].index("--remote-control") + 1] == f"kanban live {tid} smith"
    assert call["cwd"] == str((repo / ".worktrees" / tid).resolve())  # live_exec's chdir
    assert "FAKE_TMUX_SERVER" not in call["env"]  # nothing from the tmux server reaches claude
    assert call["env"]["TERM"] == "tmux-256color"
    assert call["env"]["KANBAN_RUN_ID"] == str(run)
    assert not list((env / "kb-home" / "live").glob("*.launch"))  # live_exec deleted it
    r = row(conn, run)
    assert r["stream_path"] is None
    assert r["claude_pid"] == int((server(env) / f"kanban-live-{run}.pid").read_text())
    assert Procs().alive(r["claude_pid"], r["claude_started"])
    assert events(conn, tid, "live_started") == [
        {"run_id": run, "role": "smith", "session_name": f"kanban live {tid} smith"}
    ]
    store.stop(conn, tid)
    finished(p)
    assert not Procs().alive(r["claude_pid"], r["claude_started"])
    assert panes(env) == []
    assert not list((env / "kb-home" / "live").iterdir())
    assert store.get_task(conn, tid)["status"] == "blocked"
    assert [e["reason"] for e in events(conn, tid, "live_parked")] == ["stopped by the owner"]
    assert events(conn, tid, "live_failed") == []


def test_resolved_stops_claude_when_the_turn_that_ran_it_ends(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    store.config_set(conn, "worker.terminal_grace_s", 600)
    resolved = {"kanban": ["resolved", tid, "--decision", "B, and keep A's tests"]}
    p = start(run, resolved, "turn")  # both within one poll: the stamp is newer than the verb
    finished(p)
    assert row(conn, run)["outcome"] == "resolved"
    assert store.get_task(conn, tid)["status"] == "ready"
    assert panes(env) == []
    assert events(conn, tid, "live_failed") == []  # claude's 143 is the runner's own stop


def test_resolved_without_a_turn_end_stops_claude_after_the_grace(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    store.config_set(conn, "worker.terminal_grace_s", 1)
    p = start(run, {"kanban": ["resolved", tid, "--decision", "B"]})
    finished(p)
    assert row(conn, run)["outcome"] == "resolved"
    assert panes(env) == []


@pytest.mark.parametrize(
    ("steps", "outcome", "kind", "reason"),
    [
        ([{"exit": 0}], "parked", "live_parked", "exited from the app"),
        (["clear"], "parked", "live_parked", "cleared from the app"),
        ([{"exit": 3}], "live_failed", "live_failed", "claude exited with status 3"),
    ],
)
def test_the_app_ending_the_session_parks_the_card_and_a_failure_fails_it(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start,
    steps: list[Any], outcome: str, kind: str, reason: str,
) -> None:  # fmt: skip
    tid, run = live()
    finished(start(run, *steps))
    assert row(conn, run)["outcome"] == outcome
    t = store.get_task(conn, tid)
    assert (t["status"], t["block_kind"]) == ("blocked", "needs_input")
    [ev] = events(conn, tid, kind)
    assert ev["reason"] == reason
    assert panes(env) == []


def test_a_live_phase_is_reminded_at_20_hours_and_parked_at_24(
    conn: Any, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    p = start(run)
    wait_for(lambda: events(conn, tid, "live_started"))

    def age(hours: int) -> None:  # the runner times the phase from claude's start
        with store.tx(conn):
            conn.execute(
                "UPDATE task_runs SET claude_started = claude_started - ? WHERE id = ?",
                (hours * 3600, run),
            )

    age(20)
    wait_for(lambda: events(conn, tid, "live_reminder"))
    time.sleep(0.5)
    assert events(conn, tid, "live_reminder") == [{"run_id": run, "hours_left": 4}]
    age(4)
    finished(p)
    assert [e["reason"] for e in events(conn, tid, "live_parked")] == ["24-hour limit"]


def test_an_untrusted_repo_root_fails_the_live_phase_before_tmux(
    conn: Any, env: Path, repo: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    trust(str(repo), on=False)
    finished(start(run))
    [ev] = events(conn, tid, "live_failed")
    assert "is not trusted" in ev["reason"]
    assert store.get_task(conn, tid)["status"] == "blocked"
    assert not server(env).exists()


def ended(conn: Any, tid: str, run: int, kind: str = "live_failed") -> str:
    """The reason the phase ended with, after checking claude, its pane and its files are gone."""
    r = row(conn, run)
    assert r["outcome"] == ("parked" if kind == "live_parked" else "live_failed")
    t = store.get_task(conn, tid)
    assert (t["status"], t["block_kind"]) == ("blocked", "needs_input")
    if r["claude_pid"]:
        assert not Procs().alive(r["claude_pid"], r["claude_started"])
    [ev] = events(conn, tid, kind)
    return str(ev["reason"])


def test_a_claude_killed_by_a_signal_fails_the_phase_with_the_signal(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    finished(start(run, {"kill": 9}))
    assert ended(conn, tid, run) == "claude was killed by signal 9"
    assert panes(env) == []


def test_a_session_killed_from_outside_fails_the_phase(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    p = start(run)
    wait_for(lambda: events(conn, tid, "live_started"))
    runner.tmux("kill-session", "-t", f"=kanban-live-{run}")
    finished(p)
    assert ended(conn, tid, run) == "its tmux session is gone"


@pytest.mark.parametrize("how", ["fails", "duplicate"])
def test_a_session_tmux_cannot_start_fails_the_phase(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start, how: str
) -> None:
    tid, run = live()
    extra = {}
    if how == "fails":
        extra["FAKE_TMUX_FAIL"] = "server exploded"
    else:  # a session of that name already there, its process long gone
        server(env).mkdir(parents=True)
        (server(env) / f"kanban-live-{run}.pid").write_text("999999")
        (server(env) / f"kanban-live-{run}.dead").write_text("0:")
    p = subprocess.Popen(
        [sys.executable, "-c", FAST_RUN, str(run)], env={**os.environ, **extra},
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )  # fmt: skip
    p.communicate(timeout=30)
    assert p.returncode == 1  # the run could not start
    want = "server exploded" if how == "fails" else f"duplicate session: kanban-live-{run}"
    assert ended(conn, tid, run) == f"cannot start claude in tmux: {want}"
    assert panes(env) == [] and not (env / "claude.log").exists()
    assert not list((env / "kb-home" / "live").iterdir())


def test_a_signalled_runner_stops_claude_and_fails_the_phase(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    p = start(run)
    wait_for(lambda: events(conn, tid, "live_started"))
    p.send_signal(signal.SIGTERM)
    finished(p)
    assert ended(conn, tid, run) == "the runner was signalled"
    assert panes(env) == []


def test_a_tmux_that_does_not_answer_is_asked_again_not_read_as_gone(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    p = start(run)
    wait_for(lambda: events(conn, tid, "live_started"))
    (server(env) / "list-fail").touch()
    time.sleep(0.6)  # six polls
    (server(env) / "list-fail").unlink()
    assert row(conn, run)["status"] == "running" and p.poll() is None
    store.stop(conn, tid)
    finished(p)
    assert ended(conn, tid, run, "live_parked") == "stopped by the owner"


def test_a_tmux_that_stays_silent_does_not_lift_the_24_hour_limit(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    p = start(run)
    wait_for(lambda: events(conn, tid, "live_started"))
    (server(env) / "list-fail").touch()
    with store.tx(conn):
        conn.execute(
            "UPDATE task_runs SET claude_started = claude_started - 86400 WHERE id = ?", (run,)
        )
    finished(p)
    assert ended(conn, tid, run, "live_parked") == "24-hour limit"
    assert panes(env) == []


def test_a_tmux_silent_for_too_long_fails_the_phase(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]]
) -> None:
    tid, run = live()
    code = FAST_RUN.replace(
        "runner.KILL_GRACE_S = 2;", "runner.KILL_GRACE_S = 2; runner.TMUX_SILENT_S = 1;"
    )
    p = subprocess.Popen(
        [sys.executable, "-c", code, str(run)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, env={**os.environ, "FAKE_CLAUDE_LIVE": "[]"},
    )  # fmt: skip
    wait_for(lambda: events(conn, tid, "live_started"))
    (server(env) / "list-fail").touch()
    finished(p)
    assert ended(conn, tid, run) == "tmux did not answer for 1 s"


def test_what_claude_left_running_in_its_group_is_reaped_with_the_pane(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start
) -> None:
    tid, run = live()
    pidfile = env / "grandchild.pid"
    p = subprocess.Popen(
        [sys.executable, "-c", FAST_RUN, str(run)],
        env={**os.environ, "FAKE_CLAUDE_LIVE": json.dumps([{"exit": 0}]),
             "FAKE_CLAUDE_GRANDCHILD": str(pidfile)},
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )  # fmt: skip
    finished(p)
    assert ended(conn, tid, run, "live_parked") == "exited from the app"
    wait_for(lambda: not Procs().alive(int(pidfile.read_text()), None), timeout=5)


def test_a_runner_crash_kills_claude_and_fails_the_phase(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    tid, run = live()
    r = runner.Runner(conn, run)

    def boom() -> None:
        raise RuntimeError("disk on fire")

    monkeypatch.setattr(r, "supervise_live", boom)
    monkeypatch.setattr(runner.signal, "signal", lambda *_: None)
    monkeypatch.setattr(runner, "Runner", lambda c, i: r)
    assert runner.run(run) == 1
    assert "disk on fire" in ended(conn, tid, run)
    assert row(conn, run)["claude_pid"] and panes(env) == []


@pytest.mark.parametrize("claude_pid", ["reused", None])
def test_a_runner_crash_kills_claude_only_by_a_pid_it_can_trust(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], monkeypatch: pytest.MonkeyPatch,
    claude_pid: str | None,
) -> None:  # fmt: skip
    tid, run = live()
    r = runner.Runner(conn, run)
    killed: list[int | None] = []

    def boom() -> None:  # claude's pid is reused by now, or its launch never recorded it
        found = runner.pane(run)
        assert found
        killed.append(found.pid)
        with store.tx(conn):
            if claude_pid:
                conn.execute("UPDATE task_runs SET claude_started = 1 WHERE id = ?", (run,))
            else:
                conn.execute("UPDATE task_runs SET claude_pid = NULL WHERE id = ?", (run,))
        raise RuntimeError("disk on fire")

    sent: list[tuple[int | None, int]] = []
    monkeypatch.setattr(r, "supervise_live", boom)
    monkeypatch.setattr(runner, "signal_group", lambda pid, sig: sent.append((pid, sig)))
    monkeypatch.setattr(runner.signal, "signal", lambda *_: None)
    monkeypatch.setattr(runner, "Runner", lambda c, i: r)
    assert runner.run(run) == 1
    assert [s for s in sent if s[0]] == ([] if claude_pid else [(killed[0], signal.SIGKILL)])
    assert panes(env) == []


def test_stopping_a_live_phase_never_signals_a_pid_another_process_now_has(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], monkeypatch: pytest.MonkeyPatch
) -> None:
    tid, run = live()
    r = runner.Runner(conn, run)

    def reused() -> tuple[str, str, None]:
        with store.tx(conn):
            conn.execute("UPDATE task_runs SET claude_started = 1 WHERE id = ?", (run,))
        return "parked", "stopped by the owner", None

    sent: list[tuple[int | None, int]] = []
    monkeypatch.setattr(r, "supervise_live", reused)
    monkeypatch.setattr(runner, "KILL_GRACE_S", 0.2)
    monkeypatch.setattr(runner, "signal_group", lambda pid, sig: sent.append((pid, sig)))
    monkeypatch.setattr(runner.signal, "signal", lambda *_: None)
    monkeypatch.setattr(runner, "Runner", lambda c, i: r)
    assert runner.run(run) == 0
    assert [s for s in sent if s[0]] == [] and panes(env) == []


def test_two_homes_on_one_account_have_their_own_tmux_servers(
    conn: Any, env: Path, live: Callable[[], tuple[str, int]], start: Start,
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # fmt: skip
    tid, run = live()
    p = start(run)
    wait_for(lambda: events(conn, tid, "live_started"))
    mine = tmux_socket()
    monkeypatch.setenv("KANBAN_HOME", str(env / "other-home"))
    assert tmux_socket() != mine
    runner.end_live(run)  # the other home's run with the same id
    assert runner.pane(run) is None
    monkeypatch.setenv("KANBAN_HOME", str(env / "kb-home"))
    assert panes(env) == [f"kanban-live-{run}"]
    assert not runner.pane(run).dead  # type: ignore[union-attr]
    store.stop(conn, tid)
    finished(p)


@pytest.mark.parametrize(
    ("answer", "found"),
    [
        (
            (0, "kanban-live-12:7:0::\nkanban-live-1 8 0  \nkanban-live-x:9:0::\nmine:3:0::\n", ""),
            {12},
        ),
        ((1, "", "no server running on /t/kanban-1"), set()),
        ((1, "", "error connecting to /t/kanban-1 (No such file or directory)"), set()),
        ((1, "", "error connecting to /t/kanban-1 (Connection refused)"), set()),
        ((1, "", "error connecting to /t/kanban-1 (Permission denied)"), None),
        ((1, "", "lost server"), None),
        (OSError("no tmux"), None),
        (subprocess.TimeoutExpired("tmux", 30), None),
    ],
)
def test_panes_skips_what_it_cannot_read_and_never_reads_a_failure_as_gone(
    env: Path, monkeypatch: pytest.MonkeyPatch, answer: Any, found: set[int] | None
) -> None:
    def fake(argv: list[str], **_: Any) -> "subprocess.CompletedProcess[str]":
        assert argv[:4] == ["tmux", "-f", "/dev/null", "-L"] and argv[4] == tmux_socket()
        if isinstance(answer, Exception):
            raise answer
        return subprocess.CompletedProcess(argv, answer[0], answer[1], answer[2])

    monkeypatch.setattr(runner.subprocess, "run", fake)
    if found is None:
        with pytest.raises(runner.TmuxUnknown):
            runner.panes()
    else:
        assert set(runner.panes()) == found
