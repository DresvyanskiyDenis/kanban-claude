"""The dispatcher's tick policy (DSP-02..08): reconcile, promote, order and claim."""

import contextlib
import json
import logging
import sqlite3
from collections.abc import Iterable, Iterator
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

from . import jira, runner, store, validate
from .errors import Error
from .paths import live_dir, run_files
from .procs import Procs

CRASH_GRACE_S = 30
PROBE_BACKOFF_S = (300, 900, 3600)
log = logging.getLogger("kanban.daemon")
Row = sqlite3.Row
Report = dict[str, Any]


@contextlib.contextmanager
def isolated(what: str) -> Iterator[None]:
    """One run's or one card's failure is logged and skipped; it never aborts the tick."""
    try:
        yield
    except Exception:
        log.exception("%s failed; skipped for this tick", what)


def reconcile(conn: sqlite3.Connection, ts: int, procs: Procs) -> list[dict[str, Any]]:
    """DSP-02: end every run whose runner is gone; a live runner is never touched.

    A liveness probe that fails (`ps` times out, unreadable output) raises out of `procs.alive`:
    the run is skipped for this tick. Unknown is never "dead", or a live worker would be killed.
    """
    ended = []
    for run in conn.execute("SELECT * FROM task_runs WHERE status = 'running'").fetchall():
        with isolated(f"run {run['id']}"):
            if procs.alive(run["runner_pid"], run["runner_started"]):
                continue
            if run["runner_pid"] is None:
                if ts - run["started_at"] < CRASH_GRACE_S:
                    continue
                outcome, error = "interrupted", "the runner never started"
            elif run["started_at"] < procs.boot_time():
                outcome, error = "interrupted", "the machine restarted during the run"
            else:
                if procs.alive(run["claude_pid"], run["claude_started"]):
                    procs.killpg(run["claude_pid"])
                outcome, error = "crashed", f"the runner (pid {run['runner_pid']}) died"
            if store.is_live(run):  # R7: never a retry; the card asks its question again
                outcome = "live_failed"
                end_live(run)
                done = store.park(conn, run["id"], outcome, error, "dispatcher", orphan_ok=True)
            else:
                with store.tx(conn):
                    done = store.end_run(
                        conn, run["id"], outcome, "retry", actor="dispatcher",
                        event_kind=outcome, error=error, orphan_ok=True,
                    )  # fmt: skip
            if done:
                ended.append({"run_id": run["id"], "task": run["task_id"], "outcome": outcome})
    reap(conn, procs)
    return ended


def reap(conn: sqlite3.Connection, procs: Procs) -> None:
    """R7: what a live run left once it ended and its runner is gone (a runner that died in its
    terminal grace, a kill tmux did not answer, a run with no row): its claude, its tmux session
    and its files. One look at tmux a tick, only once a live run exists; files need no tmux."""
    live = live_dir()
    files = (
        {int(n) for f in live.iterdir() if (n := f.name.split(".")[0]).isdigit()}
        if live.is_dir()
        else set()
    )
    sessions: dict[int, runner.Pane] = {}
    if conn.execute(
        "SELECT 1 FROM task_runs WHERE json_extract(metadata, '$.live') LIMIT 1"
    ).fetchone():
        # no tmux, or no answer: the next tick looks again
        with contextlib.suppress(runner.TmuxUnknown):
            sessions = runner.panes()
    for run_id in sorted(files | set(sessions)):
        with isolated(f"run {run_id}"):
            run = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run_id,)).fetchone()
            if run and (
                run["status"] == "running" or procs.alive(run["runner_pid"], run["runner_started"])
            ):
                continue
            if run and procs.alive(run["claude_pid"], run["claude_started"]):
                procs.killpg(run["claude_pid"])
            if run_id not in sessions:
                runner.drop_live_files(run_id)
            elif run:
                end_live(run)
            else:
                runner.end_live(run_id)


def end_live(run: Row) -> None:
    """What a live runner would have cleaned up: its tmux session, launch file, stamps, MCP file."""
    runner.end_live(run["id"])
    if run["log_path"]:
        Path(run["log_path"]).with_suffix(".mcp.json").unlink(missing_ok=True)


def repair_running(conn: sqlite3.Connection) -> None:
    """STO-06: a `running` card without a running run goes back to its retry status."""
    for t in conn.execute(
        "SELECT * FROM tasks t WHERE status = 'running' AND NOT EXISTS "
        "(SELECT 1 FROM task_runs r WHERE r.task_id = t.id AND r.status = 'running')"
    ).fetchall():
        with isolated(f"card {t['id']}"), store.tx(conn):
            conn.execute(
                "UPDATE tasks SET status = ?, updated_at = ?, version = version + 1 "
                "WHERE id = ? AND status = 'running'",
                (
                    "review" if store.last_run_kind(conn, t["id"]) == "review" else "ready",
                    store.now(),
                    t["id"],
                ),
            )
            store.event(conn, t, "repaired", "dispatcher", {"reason": "running without a run"})


def expire_walls(conn: sqlite3.Connection, ts: int) -> None:
    """DSP-03, first half: a wall in the past is cleared, once, with an event."""
    for row in conn.execute("SELECT key FROM state WHERE key LIKE 'account:%'").fetchall():
        config_dir = row["key"].removeprefix("account:")
        with isolated(f"account {config_dir}"):
            acct = store.account_get(conn, config_dir)
            gone = {k: None for k in ("hard_until", "soft_until") if 0 < (acct.get(k) or 0) <= ts}
            if gone:
                with store.tx(conn):
                    store.account_set(conn, config_dir, **gone)
                    store.event(
                        conn, None, "account_resumed", "dispatcher", {"config_dir": config_dir}
                    )


def reprobe_logins(conn: sqlite3.Connection, ts: int) -> None:
    """P0-9: a paused login is probed again after 5, 15, then every 60 minutes; the pause lifts when
    the probe passes. The probe and its due time live in the `auth_paused` state, so `kanban resume`
    resets them. A probe runs claude for up to 120 s, so housekeeping calls it, never the tick."""
    for row in conn.execute("SELECT key FROM state WHERE key LIKE 'account:%'").fetchall():
        config_dir = row["key"].removeprefix("account:")
        with isolated(f"account {config_dir}"):
            paused = store.account_get(conn, config_dir).get("auth_paused")
            if not paused:
                continue
            probes = paused.get("probes", 0)
            if ts < paused.get("next_probe_at", paused["since"] + PROBE_BACKOFF_S[0]):
                continue
            reason = runner.auth_probe(conn, config_dir)
            with store.tx(conn):
                if store.account_get(conn, config_dir).get("auth_paused") != paused:
                    continue
                if reason is None:
                    store.account_set(conn, config_dir, auth_paused=None)
                    store.event(
                        conn, None, "account_resumed", "dispatcher",
                        {"config_dir": config_dir, "reason": "the login probe passed"},
                    )  # fmt: skip
                else:
                    wait = PROBE_BACKOFF_S[min(probes + 1, len(PROBE_BACKOFF_S) - 1)]
                    store.account_set(
                        conn, config_dir,
                        auth_paused={**paused, "probes": probes + 1, "next_probe_at": ts + wait},
                    )  # fmt: skip


def reprobe_dispatch(conn: sqlite3.Connection, ts: int) -> None:
    """A `systemic` pause (three crashes in 10 minutes) lifts itself once a model call goes through
    again, probed after 5, 15, then every 60 minutes like a paused login. A pause the owner set,
    or one whose reason is anything else, stays until `kanban resume`. The probe runs claude for
    up to 120 s, so housekeeping calls it, never the tick."""
    paused = store.state_get(conn, "dispatch_paused")
    if not paused or paused.get("reason") != "systemic":
        return
    probes = paused.get("probes", 0)
    if ts < paused.get("next_probe_at", paused["since"] + PROBE_BACKOFF_S[0]):
        return
    logins = {
        store.effective_config_dir(conn, b)
        for b in conn.execute("SELECT * FROM boards WHERE archived_at IS NULL").fetchall()
    } or {store.effective_config_dir(conn, {"claude_config_dir": None})}  # type: ignore[arg-type]
    reason = next((r for d in sorted(logins) if (r := runner.api_probe(conn, d))), None)
    with store.tx(conn):
        if store.state_get(conn, "dispatch_paused") != paused:  # lifted or changed during the probe
            return
        if reason is None:
            conn.execute("DELETE FROM state WHERE key = 'dispatch_paused'")
            store.event(conn, None, "dispatch_resumed", "dispatcher")
            return
        wait = PROBE_BACKOFF_S[min(probes + 1, len(PROBE_BACKOFF_S) - 1)]
        store.state_put(
            conn, "dispatch_paused", {**paused, "probes": probes + 1, "next_probe_at": ts + wait}
        )


def promote(conn: sqlite3.Connection) -> list[str]:
    """DSP-03, second half."""
    promoted = []
    for t in conn.execute("SELECT id FROM tasks WHERE status = 'todo'").fetchall():
        with isolated(f"card {t['id']}"):
            if store.parents_satisfied(conn, t["id"]) and store.promote_auto(conn, t["id"]):
                promoted.append(t["id"])
    return promoted


def touches_overlap(a: Iterable[str], b: Iterable[str]) -> bool:
    """Can a glob of `a` and a glob of `b` match a common path?

    shortcut: one glob matching the other as a string, equality, or a directory prefix; two globs
    that both wildcard (`src/a*`, `src/*b`) are missed, upgrade to a real intersection check if
    that bites. `fnmatch`'s `*` crosses `/`, so the error leans toward "overlaps".
    """
    b = list(b)

    def within(x: str, y: str) -> bool:
        return x == y or fnmatchcase(x, y) or x.startswith(y.rstrip("/") + "/")

    return any(within(x, y) or within(y, x) for x in a for y in b)


def overlapping(t: Row, others: Iterable[Row]) -> str | None:
    """P1-2: the id of the first card in `others` that edits the same repo's files as `t`.
    A card without `touches` is unknown: it neither waits nor makes others wait. A review run
    edits nothing, so it is exempt on both sides."""
    if t["touches"] is None or t["status"] == "review":
        return None
    mine = json.loads(t["touches"])
    for o in others:
        if (
            o["id"] != t["id"] and o["touches"] is not None and o["status"] != "review"
            and o["workspace_path"] == t["workspace_path"]
            and touches_overlap(mine, json.loads(o["touches"]))
        ):  # fmt: skip
            return str(o["id"])
    return None


def skip_reason(
    conn: sqlite3.Connection, t: Row, ts: int, procs: Procs, roles: list[str], reviewer: str
) -> str | None:
    """DSP-04 gates for one card; the first that fails names the reason. No git, no gh."""
    if not t["assignee"]:
        return "no_assignee"
    allowed = [reviewer] if t["status"] == "review" else roles
    if t["assignee"] not in allowed:
        return "role_not_dispatchable"
    if t["assignee"] not in store.ROLES:  # a role stored before its record went away
        return "no_role_record"
    board = store.get_board(conn, t["board"])
    config_dir = store.effective_config_dir(conn, board)
    if role_check_held(conn, t["assignee"], config_dir):
        return "role_check_failed"
    if board["archived_at"] is not None:
        return "board_archived"
    if held := jira.claim_gate(conn, t):
        return held
    acct = store.account_get(conn, config_dir)
    if acct.get("auth_paused"):
        return "account_paused"
    if max(acct.get("hard_until") or 0, acct.get("soft_until") or 0) > ts:
        return "quota_wall"
    if other := runner.plugin_mismatch(config_dir):
        return f"plugin_mismatch:{other}"
    if (t["retry_after"] or 0) > ts:
        return "retry_after"
    last = conn.execute(
        "SELECT * FROM task_runs WHERE task_id = ? AND status = 'ended' ORDER BY id DESC LIMIT 1",
        (t["id"],),
    ).fetchone()
    if last and (
        procs.alive(last["runner_pid"], last["runner_started"])
        or procs.alive(last["claude_pid"], last["claude_started"])
    ):
        return "previous_run_alive"
    if t["consecutive_failures"] >= (t["max_retries"] or store.cfg(conn, "dispatch.failure_limit")):
        return "failure_limit"
    if t["workspace_kind"] != "scratch":
        try:
            validate.workspace(
                t["workspace_kind"], t["workspace_path"] or "",
                claude_dirs=store.claude_dirs(conn, board), strict=False,
            )  # fmt: skip
        except Error:
            return "workspace_invalid"
        if not Path(t["workspace_path"]).is_dir():
            return "workspace_invalid"
    if t["touches"] is not None:
        building = conn.execute(
            "SELECT k.* FROM tasks k JOIN task_runs r ON r.task_id = k.id "
            "WHERE r.status = 'running' AND r.kind = 'work'"
        ).fetchall()
        if other := overlapping(t, building):
            return f"overlaps:{other}"
    return None


def role_check_held(conn: sqlite3.Connection, role: str, config_dir: str) -> bool:
    """G5: a role whose init check failed on the account waits until what the check depends on
    changes; then one run of it there tries again (`dispatch_once` starts one card of the role and
    account per tick). A live phase is not that run: it reads no init event."""
    failed = store.state_get(conn, store.role_check_key(role, config_dir))
    if not failed:
        return False
    if runner.role_fingerprint(conn, config_dir) == failed.get("fingerprint"):
        return True
    running = (
        "SELECT 1 FROM task_runs WHERE status = 'running' AND role = ? AND config_dir = ? "
        "AND NOT COALESCE(json_extract(metadata, '$.live'), 0)"
    )
    return conn.execute(running, (role, config_dir)).fetchone() is not None


def order(cards: list[Row], slots: int) -> list[Row]:
    """DSP-04: priority, then review before ready, then age; one slot is held for a review."""
    ranked = sorted(cards, key=lambda t: (-t["priority"], t["status"] != "review", t["created_at"]))
    chosen = ranked[: max(slots, 0)]
    review = next((t for t in ranked if t["status"] == "review"), None)
    if chosen and review and review not in chosen and all(t["status"] != "review" for t in chosen):
        chosen[-1] = review
    return chosen


def record_skips(conn: sqlite3.Connection, skipped: dict[str, str], memory: dict[str, str]) -> None:
    """A `skipped` event only when a card's reason changes, not on every tick."""
    for task_id in set(memory) - set(skipped):
        del memory[task_id]
    for task_id, reason in skipped.items():
        if memory.get(task_id) != reason:
            memory[task_id] = reason
            with store.tx(conn):
                store.event(
                    conn, store.get_task(conn, task_id), "skipped", "dispatcher", {"reason": reason}
                )


def announce_walls(conn: sqlite3.Connection, skipped: dict[str, str]) -> None:
    """One `quota_wall` event per account and `until`, not per tick or card. The account state
    remembers the last `until` announced, so a restart does not repeat it. Like
    `account_resumed` it belongs to no card and no board: the wall holds every board on it."""
    waiting: dict[str, int] = {}
    for task_id, reason in skipped.items():
        if reason == "quota_wall":
            board = store.get_board(conn, store.get_task(conn, task_id)["board"])
            config_dir = store.effective_config_dir(conn, board)
            waiting[config_dir] = waiting.get(config_dir, 0) + 1
    for config_dir, cards in waiting.items():
        with isolated(f"account {config_dir}"):
            acct = store.account_get(conn, config_dir)
            hard, soft = acct.get("hard_until") or 0, acct.get("soft_until") or 0
            until = max(hard, soft)
            if acct.get("wall_announced") == until:
                continue
            with store.tx(conn):
                store.account_set(conn, config_dir, wall_announced=until)
                wall = {"until": until, "kind": "hard" if hard >= soft else "soft", "cards": cards}
                store.event(conn, None, "quota_wall", "dispatcher", wall)


def claim_and_spawn(
    conn: sqlite3.Connection, t: Row, procs: Procs, report: Report, *, live: bool = False
) -> None:
    board = store.get_board(conn, t["board"])
    claim = store.claim_live if live else store.claim
    run_id = claim(conn, t["id"], config_dir=store.effective_config_dir(conn, board))
    if run_id is None:
        return
    n = conn.execute("SELECT n FROM task_runs WHERE id = ?", (run_id,)).fetchone()["n"]
    try:
        procs.spawn(run_id, run_files(t["board"], t["id"], n)[0])
    except OSError as e:
        error = f"cannot start the runner: {e}"
        if live:
            store.park(conn, run_id, "live_failed", error, "dispatcher")
        else:
            with store.tx(conn):
                store.end_run(
                    conn, run_id, "crashed", "retry", actor="dispatcher", event_kind="crashed",
                    error=error,
                )  # fmt: skip
    report["claimed"].append({"id": t["id"], "run_id": run_id, **({"live": True} if live else {})})


# the gates no tick clears by itself: the owner has to act on the card or the board. Not
# `claimed_elsewhere` or `jira_unclaimed`: a Jira reassignment clears them on a later sync.
LASTING_GATES = (
    "no_assignee", "role_not_dispatchable", "workspace_invalid", "plugin_mismatch",
    "board_archived", "failure_limit", "no_role_record",
)  # fmt: skip


def dispatch_live(
    conn: sqlite3.Connection, ts: int, procs: Procs, roles: list[str], reviewer: str,
    report: Report,
) -> None:  # fmt: skip
    """Live requests in the order they were made, through the headless gates on the blocked card.
    A request a passing gate holds stays for the next tick (`previous_run_alive` waits out the
    asking run); one a lasting gate holds is dropped, the question left for the owner to answer."""
    for row in conn.execute(
        "SELECT key FROM state WHERE key LIKE 'live_request:%' ORDER BY rowid"
    ).fetchall():
        task_id = row["key"].removeprefix("live_request:")
        with isolated(f"live request {task_id}"):
            t = store.get_task(conn, task_id)
            if reason := skip_reason(conn, t, ts, procs, roles, reviewer):
                report["skipped"][task_id] = reason
                if reason.split(":")[0] in LASTING_GATES:
                    store.drop_live_request(conn, task_id, reason)
            else:
                claim_and_spawn(conn, t, procs, report, live=True)


def dispatch_once(
    conn: sqlite3.Connection,
    ts: int,
    procs: Procs,
    *,
    dry_run: bool = False,
    memory: dict[str, str] | None = None,
) -> Report:
    """DSP-02..08. `dry_run` reads only: nothing is reconciled, promoted, claimed or recorded."""
    report: Report = {
        "paused": False,
        "reconciled": [],
        "promoted": [],
        "claimed": [],
        "skipped": {},
    }
    if not dry_run:
        report["reconciled"] = reconcile(conn, ts, procs)
        repair_running(conn)
        expire_walls(conn, ts)
        report["promoted"] = promote(conn)
    if store.state_get(conn, "dispatch_paused"):
        report["paused"] = True
        return report
    roles, reviewer = store.active_roles(conn), store.cfg(conn, "dispatch.reviewer")
    if not dry_run:
        dispatch_live(conn, ts, procs, roles, reviewer, report)
    ready = []
    for t in conn.execute("SELECT * FROM tasks WHERE status IN ('ready', 'review')").fetchall():
        reason: str | None = "error"
        with isolated(f"card {t['id']}"):
            reason = skip_reason(conn, t, ts, procs, roles, reviewer)
        if reason:
            report["skipped"][t["id"]] = reason
        else:
            ready.append(t)
    running = conn.execute(  # a live phase holds no slot; live.max caps those
        "SELECT COUNT(*) FROM task_runs WHERE status = 'running' "
        "AND NOT COALESCE(json_extract(metadata, '$.live'), 0)"
    ).fetchone()[0]
    report["slots"] = store.cfg(conn, "dispatch.max_in_progress") - running
    chosen: list[Row] = []
    retrying: set[str] = set()  # role check keys whose role gets one run this tick
    for t in order(ready, report["slots"]):
        key = store.role_check_key(
            t["assignee"], store.effective_config_dir(conn, store.get_board(conn, t["board"]))
        )
        if other := overlapping(t, chosen):  # two ready cards that overlap start one at a time
            report["skipped"][t["id"]] = f"overlaps:{other}"
        elif key in retrying:
            report["skipped"][t["id"]] = "role_check_failed"
        else:
            chosen.append(t)
            if store.state_get(conn, key):
                retrying.add(key)
    if dry_run:
        report["claimed"] = [{"id": t["id"]} for t in chosen]
        return report
    if memory is not None:
        record_skips(conn, report["skipped"], memory)
    announce_walls(conn, report["skipped"])
    for t in chosen:
        with isolated(f"card {t['id']}"):
            claim_and_spawn(conn, t, procs, report)
    return report
