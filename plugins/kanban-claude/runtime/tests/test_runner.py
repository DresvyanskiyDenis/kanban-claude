"""TST-R: the runner (RUN), through a real `kanban run` process against the fake `claude`."""

import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from kanban_claude import dispatcher, runner, store, views, worker
from kanban_claude.gitops import ProvisionError
from kanban_claude.paths import dirs
from kanban_claude.procs import start_time

from .conftest import EXTRA_PLUGIN, PLUGIN, Execute, Go, install_tree

Card = Callable[..., str]
Claim = Callable[[str], int]


def dumped(env: Path, run_id: int) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((env / "dump" / f"{run_id}.json").read_text())
    return data


def flag(argv: list[str], name: str) -> str:
    return argv[argv.index(name) + 1]


@pytest.fixture
def dump(env: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (env / "dump").mkdir()
    monkeypatch.setenv("FAKE_CLAUDE_OUT", str(env / "dump"))
    return env / "dump"


def dead(pid: int, wait: float = 5) -> bool:
    end = time.monotonic() + wait
    while time.monotonic() < end:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.1)
    return False


def test_r1_the_argv_is_exactly_the_contract(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path
) -> None:
    tid = card()
    store.grant_add(conn, tid, ["Bash(npm publish)"], "owner, chat, today")
    run = execute(tid, terminal=["complete", tid, "--summary", "ok"])
    seen = dumped(env, run["id"])
    argv = seen["argv"]
    assert argv[0] == "-p" and "kanban context" in argv[1] and "npm publish" not in argv[1]
    assert flag(argv, "--agent") == "kc-code:smith"
    assert (flag(argv, "--model"), flag(argv, "--effort")) == ("sonnet", "xhigh")
    assert (flag(argv, "--permission-mode"), flag(argv, "--permission-prompts")) == ("auto", "none")
    assert flag(argv, "--output-format") == "stream-json" and "--verbose" in argv
    assert "--no-chrome" in argv and "--max-budget-usd" not in argv
    assert flag(argv, "--name") == f"kanban {tid} smith"
    assert flag(argv, "--session-id") == runner.session_id("main", tid, "smith")
    for banned in ("--bare", "--plugin-dir", "--setting-sources", "-w"):
        assert banned not in argv
    assert "--strict-mcp-config" in argv and "--max-turns" not in argv
    assert flag(argv, "--mcp-config").endswith("run-1.mcp.json")
    settings = json.loads(flag(argv, "--settings"))
    deny = settings["permissions"]["deny"]
    assert deny[:5] == [
        "Bash(git push --force:*)", "Bash(git push -f:*)", "Bash(gh pr merge:*)",
        "Bash(kanban grant:*)", f"Edit(/{dirs().home}/**)",
    ]  # fmt: skip
    assert "Agent(kanban-claude:card-checker)" in deny
    assert "Agent(kanban-claude:card-helper)" not in deny
    # the protocol's own `gh` writes first, then the card's grants
    assert settings["permissions"]["allow"] == [*runner.PROTOCOL_RULES, "Bash(npm publish)"]
    assert seen["env"]["TMPDIR"] == str(dirs().work / "tmp" / tid)
    assert (dirs().work / "tmp" / tid).is_dir()
    assert run["last_output_at"] is None
    assert settings["enabledPlugins"] == SMITH_PLUGINS
    assert settings["skillOverrides"] == {"council": "off"}
    assert seen["cwd"] == str(dirs().work / "scratch" / tid) or seen["cwd"].endswith(tid)


GOLDEN = Path(__file__).parent / "fixtures" / "argv_roles.json"
# the conftest's install tree under smith's record: its own plugins on, every other one off
SMITH_PLUGINS = {
    PLUGIN: True, "kc-code@claude-kanban-plugin": True, "ponytail@ponytail": True,
    "frontend-design@claude-plugins-official": False, "last30days@last30days-skill": False,
    "kc-atlassian@claude-kanban-plugin": False, "kc-research@claude-kanban-plugin": False,
    "kc-review@claude-kanban-plugin": False, "kc-ui@claude-kanban-plugin": False,
    "kc-marketing@claude-kanban-plugin": False, "kc-seo@claude-kanban-plugin": False,
    "claude-seo@agricidaniel-claude-seo": False, "kc-deck@claude-kanban-plugin": False,
    EXTRA_PLUGIN: False,
    "cc-plugin-you-should-know@builtin": False,
}  # fmt: skip


def test_the_golden_argv_of_every_role_first_resumed_and_live(
    conn: Any,
    wcard: Card,
    repo: Path,
    origin: Path,
    execute: Execute,
    go: Go,
    env: Path,
    dump: Path,
    tmp_path: Path,
) -> None:
    """Every later stage diffs its argv against this file, so a change to it is a decision."""
    store.config_set(conn, "jira.mcp_command", ["mcp-atlassian"])
    store.config_set(conn, "roles.atlassian.enabled", True)
    config_dir = Path(store.effective_config_dir(conn, store.get_board(conn, "main")))
    per_run = (("-p", "<PROMPT>"), ("--settings", "<SETTINGS>"), ("--mcp-config", "<MCP>"))

    def mark(text: str, tid: str, sid: str) -> str:
        return (
            text.replace(sys.executable, "<PY>").replace(str(tmp_path), "<HOME>")
            .replace(tid, "<TASK>").replace(sid, "<SID>")
        )  # fmt: skip

    def masked(argv: list[str], tid: str, sid: str) -> list[str]:
        argv = [*argv]
        for name, value in per_run:
            if name in argv:
                argv[argv.index(name) + 1] = value
        if "-p" not in argv:  # the live form: the prompt is last, after `--`
            argv[-1] = "<PROMPT>"
        return [mark(a, tid, sid) for a in argv]

    def argv_of(tid: str, sid: str, **kw: Any) -> tuple[list[str], Any]:
        argv = list(dumped(env, execute(tid, **kw)["id"])["argv"])
        return masked(argv, tid, sid), json.loads(mark(flag(argv, "--settings"), tid, sid))

    got: dict[str, Any] = {}
    for role in (
        "smith",
        "designer",
        "scout",
        "warden",
        "atlassian",
        "marketer",
        "seo",
        "presenter",
    ):
        tid = wcard(assignee=role)
        sid = runner.session_id("main", tid, role)
        ask = ["block", tid, "--kind", "needs_input", "--reason", "q"]
        first, settings = argv_of(tid, sid, terminal=ask)
        store.unblock(conn, tid, "go on")
        (config_dir / "projects" / "any").mkdir(parents=True, exist_ok=True)
        (config_dir / "projects" / "any" / f"{sid}.jsonl").touch()
        resume = argv_of(tid, sid, terminal=[*ask, "--live"])[0]
        live = store.claim_live(conn, tid)
        assert live
        trust = {"projects": {str(repo.resolve()): {"hasTrustDialogAccepted": True}}}
        (Path.home() / ".claude.json").write_text(json.dumps(trust))
        resolved = [{"kanban": ["resolved", tid, "--decision", "d"]}, "turn"]
        assert go(live, live=True, FAKE_CLAUDE_LIVE=json.dumps(resolved)).returncode == 0
        live_argv = masked(dumped(env, live)["argv"], tid, sid)
        got[role] = {"first": first, "resume": resume, "live": live_argv, "settings": settings}
    if not GOLDEN.exists():  # to regenerate: delete the file, run once, review the diff
        GOLDEN.write_text(json.dumps(got, indent=2) + "\n")
        pytest.fail(f"wrote {GOLDEN}; review it and run again")
    assert got == json.loads(GOLDEN.read_text())


def test_r1_the_mcp_config_is_strict_and_always_passed_and_the_rest_follows(
    tmp_path: Path,
) -> None:
    def argv(turns: int | None, resumed: bool) -> list[str]:
        return runner.build_argv(
            "claude", "p", "scout", "t_1", "m", "e", "{}", turns, "sid", resumed, "/m.json",
            ["Bash", "Read"],
        )  # fmt: skip

    first, again = argv(7, True), argv(None, False)
    assert "--strict-mcp-config" in first and flag(first, "--mcp-config") == "/m.json"
    assert flag(first, "--max-turns") == "7" and flag(first, "--resume") == "sid"
    assert "--max-turns" not in again and flag(again, "--session-id") == "sid"
    assert flag(first, "--tools") == "Bash,Read"


def test_d1_the_runner_passes_the_roles_tool_list_and_config_can_shorten_it(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path
) -> None:
    run = execute(card())
    assert flag(dumped(env, run["id"])["argv"], "--tools") == ",".join(
        store.cfg(conn, "tools.smith")
    )
    store.config_set(conn, "tools.smith", ["Bash", "Read"])
    run = execute(card())
    assert flag(dumped(env, run["id"])["argv"], "--tools") == "Bash,Read"
    with pytest.raises(store.Refused):
        store.config_set(conn, "tools.smith", ["Bash", 1])


def user_config(config_dir: Path, plugins: dict[str, bool]) -> None:
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "settings.json").write_text(json.dumps({"enabledPlugins": plugins}))


def test_p21_every_enabled_user_plugin_is_off_but_ours_its_dependencies_and_the_allowlist(
    conn: Any, tmp_path: Path
) -> None:
    alt = tmp_path / "alt"
    user_config(alt, {
        "ponytail@ponytail": True, "watch@claude-video": True, "off@m": False,
        "kanban-claude@claude-kanban-plugin": True,
        "frontend-design@claude-plugins-official": True,
        "context-bar@claude-code-mods": True,
    })  # fmt: skip
    store.config_set(conn, "worker.plugin_allowlist", ["watch", "context-bar@claude-code-mods"])
    kept = {
        "kanban-claude@claude-kanban-plugin": True, "frontend-design@claude-plugins-official": False,
        "watch@claude-video": True, "context-bar@claude-code-mods": True,
        "cc-plugin-you-should-know@builtin": False,
    }  # fmt: skip
    assert runner.plugins_off(conn, str(alt)) == {**kept, "ponytail@ponytail": False}
    assert runner.plugins_off(conn, str(alt), "smith") == {**kept, "ponytail@ponytail": True}
    store.config_set(conn, "worker.plugin_allowlist", [])
    off = runner.plugins_off(conn, str(alt))
    assert not off["watch@claude-video"] and not off["context-bar@claude-code-mods"]
    assert runner.plugins_off(conn, str(tmp_path / "no-such-dir")) == {
        "cc-plugin-you-should-know@builtin": False
    }


def test_p10_a_plugin_installed_for_a_project_is_switched_off(conn: Any) -> None:
    listing = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
    data = json.loads(listing.read_text())
    data["plugins"]["proj@m"] = [{"scope": "project", "installPath": "/p", "projectPath": "/r"}]
    listing.write_text(json.dumps(data))
    off = runner.plugins_off(conn, str(Path.home() / ".claude"), "smith")
    assert off == {**SMITH_PLUGINS, "proj@m": False}


def test_p10_dependencies_are_read_from_each_kept_plugins_manifest(
    conn: Any, plugins: dict[str, Path]
) -> None:
    """A kept plugin's, transitively; kc-ui's real manifest brings frontend-design to designer."""

    def manifest(root: Path, deps: list[str]) -> None:
        (root / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"dependencies": deps}))

    manifest(plugins["ponytail@ponytail"], ["dep@m"])
    manifest(plugins[EXTRA_PLUGIN], ["deeper@m"])
    listing = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
    data = json.loads(listing.read_text())
    data["plugins"]["dep@m"] = [{"scope": "user", "installPath": str(plugins[EXTRA_PLUGIN])}]
    data["plugins"]["deeper@m"] = [{"scope": "user", "installPath": "/nowhere"}]
    listing.write_text(json.dumps(data))
    declared = json.loads((runner.PACKAGE_ROOT / ".claude-plugin" / "plugin.json").read_text())
    config_dir = str(Path.home() / ".claude")
    assert runner.manifest_deps(runner.PACKAGE_ROOT) == declared["dependencies"]
    assert runner.keep_set(conn, config_dir, "smith") == {
        "kanban-claude", "kc-code", "ponytail", "dep", "deeper",
    }  # fmt: skip
    assert runner.manifest_deps(plugins["kc-ui@claude-kanban-plugin"]) == [
        "frontend-design@claude-plugins-official"
    ]
    assert "frontend-design" in runner.keep_set(conn, config_dir, "designer")
    assert runner.plugins_off(conn, config_dir)["dep@m"] is False  # no record keeps no ponytail


def test_p21_a_run_disables_the_plugins_of_the_accounts_own_settings(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path
) -> None:
    user_config(Path.home() / ".claude", {"watch@claude-video": True})
    run = execute(card())
    settings = json.loads(flag(dumped(env, run["id"])["argv"], "--settings"))
    assert settings["enabledPlugins"] == {**SMITH_PLUGINS, "watch@claude-video": False}


def test_p10_a_record_plugin_with_no_user_scope_install_holds_the_role_until_it_is_installed(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path, procs: Any
) -> None:
    listing = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
    data = json.loads(listing.read_text())
    data["plugins"]["ponytail@ponytail"][0]["scope"] = "project"
    listing.write_text(json.dumps(data))
    tid = card()
    run = execute(tid)
    assert run["outcome"] == "provision_failed" and "ponytail@ponytail" in run["error"]
    assert "--scope user" in run["error"] and not (env / "dump" / f"{run['id']}.json").exists()
    assert store.get_task(conn, tid)["consecutive_failures"] == 0
    assert len(store.events_since(conn, 0, kinds=("role_check_failed",), limit=-1)) == 1
    assert tick(conn, procs)["skipped"] == {tid: "role_check_failed"}
    data["plugins"]["ponytail@ponytail"][0]["scope"] = "user"
    listing.write_text(json.dumps(data))  # the owner installs it
    assert [c["id"] for c in tick(conn, procs)["claimed"]] == [tid]


def tick(conn: Any, procs: Any) -> dict[str, Any]:
    return dispatcher.dispatch_once(conn, int(time.time()), procs, dry_run=True)


def held(conn: Any, role: str = "smith", config_dir: str = "") -> Any:
    return store.state_get(
        conn, store.role_check_key(role, config_dir or str(Path.home() / ".claude"))
    )


def test_p10_a_missing_mcp_file_of_the_record_is_the_runs_provision_problem(
    monkeypatch: pytest.MonkeyPatch, plugins: dict[str, Path]
) -> None:
    assert runner.role_problem(str(Path.home() / ".claude"), "designer") is None
    monkeypatch.setitem(store.ROLES["designer"], "mcp", "nope/designer.json")
    root = plugins["kc-ui@claude-kanban-plugin"]  # relative to the root of the agent's plugin
    assert runner.role_problem(str(Path.home() / ".claude"), "designer") == (
        f"the designer role's MCP file {root / 'nope/designer.json'} is missing"
    )
    assert runner.role_problem(str(Path.home() / ".claude"), "smith") is None


def test_p10_a_role_with_no_helpers_gets_no_agent_denies_and_its_guard_refuses_all() -> None:
    assert not [d for d in runner.role_denies("atlassian") if d.startswith("Agent(")]
    assert guard("atlassian", "kanban-claude:card-helper") == 2


def guard(role: str, agent: str, config_dir: str = "") -> int:
    """The exit code of the role's spawn guard for a main-thread spawn of `agent`."""
    settings = json.loads(runner.settings_json(Path("/h"), [], role, config_dir=config_dir))
    (entry,) = settings["hooks"]["PreToolUse"]
    event = json.dumps({"tool_input": {"subagent_type": agent}}).encode()
    cmd = ["/bin/sh", "-c", entry["hooks"][0]["command"]]
    return subprocess.run(cmd, input=event, capture_output=True).returncode  # noqa: S603


def test_p10_a_plugin_wildcard_helper_passes_only_that_plugins_agents(
    plugins: dict[str, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    agents = plugins["ponytail@ponytail"] / "agents"
    agents.mkdir()
    for name in ("lazy", "lazier"):
        (agents / f"{name}.md").write_text(f"---\nname: {name}\n---\n")
    monkeypatch.setitem(store.ROLES["smith"], "helpers", ["ponytail:*"])
    config_dir = str(Path.home() / ".claude")
    deny = runner.role_denies("smith", config_dir)
    assert "Agent(kanban-claude:card-helper)" in deny and "Agent(Explore)" in deny
    assert not [d for d in deny if d.startswith("Agent(ponytail:")]
    assert guard("smith", "ponytail:lazy", config_dir) == 0
    for other in ("kanban-claude:card-helper", "ponytail", "ponytail:", "ponytailx:lazy"):
        assert guard("smith", other, config_dir) == 2, other
    monkeypatch.setitem(store.ROLES["smith"], "helpers", ["kanban-claude:card-helper"])
    assert {"Agent(ponytail:lazier)", "Agent(ponytail:lazy)"} <= {
        *runner.role_denies("smith", config_dir)
    }


def test_p10_a_bare_helper_name_passes_only_that_user_level_agent() -> None:
    assert guard("scout", "researcher") == 0
    assert guard("scout", "kanban-claude:card-helper") == 0
    for other in ("researcher2", "x:researcher", "Explore", "kc-code:smith"):
        assert guard("scout", other) == 2, other


def test_r11_a_record_with_no_skills_turns_off_every_user_level_skill() -> None:
    def overrides(role: str, config_dir: str = str(Path.home() / ".claude")) -> Any:
        return json.loads(runner.settings_json(Path("/h"), [], role, config_dir=config_dir)).get(
            "skillOverrides"
        )

    assert overrides("warden") == {"council": "off", "pr-explainers": "off"}
    assert overrides("smith") == {"council": "off"}
    assert overrides("warden", "") == {}
    assert overrides("") is None


def test_g5_an_init_event_off_the_record_ends_the_run_uncounted_and_pings_once_per_fingerprint(
    conn: Any, card: Card, execute: Execute, procs: Any
) -> None:
    store.config_set(conn, "dispatch.max_in_progress", 4)
    tid, scout = card(), card(assignee="scout")
    run = execute(tid, "init_mismatch")
    t = store.get_task(conn, tid)
    assert run["outcome"] == "provision_failed"
    assert "plugins loaded outside the role: extra" in run["error"]
    assert t["status"] == "ready" and t["consecutive_failures"] == 0
    kinds = [e["kind"] for e in store.events_since(conn, 0, limit=-1) if e["task_id"] == tid]
    assert "blocked" not in kinds and kinds.count("role_check_failed") == 1
    last = conn.execute(
        "SELECT body FROM task_comments WHERE task_id = ? ORDER BY id DESC LIMIT 1", (tid,)
    ).fetchone()["body"]
    assert last.startswith("[run] smith") and "role check failed: plugins loaded" in last
    failed = held(conn)
    assert failed["fingerprint"] == runner.role_fingerprint(conn, failed["config_dir"])
    assert needs_you(conn) == ["role_check_failed"]
    report = tick(conn, procs)
    assert report["skipped"] == {tid: "role_check_failed"}
    assert [c["id"] for c in report["claimed"]] == [scout]  # other roles still dispatch
    execute(tid, "init_mismatch")  # the same failure again: no second ping
    assert len(store.events_since(conn, 0, kinds=("role_check_failed",), limit=-1)) == 1
    (Path.home() / ".claude" / "skills" / "new").mkdir()  # the owner changes something
    second = card()
    report = tick(conn, procs)
    assert {tid, second} - {c["id"] for c in report["claimed"]} == {second}  # one smith tries
    assert report["skipped"] == {second: "role_check_failed"}
    assert execute(tid, "init_mismatch")["outcome"] == "provision_failed"
    assert len(store.events_since(conn, 0, kinds=("role_check_failed",), limit=-1)) == 2
    assert execute(tid)["outcome"] != "provision_failed"  # a run that passes clears the role
    assert held(conn) is None
    assert second not in tick(conn, procs)["skipped"] and needs_you(conn) == []


def needs_you(conn: Any) -> list[str]:
    return [i["kind"] for i in views.digest(conn, None, 3600)["needs_you"]]


def test_g5_a_user_level_skill_the_record_turned_off_fails_the_init_check(
    card: Card, execute: Execute
) -> None:
    run = execute(card(), "init_skill_leak")
    assert run["outcome"] == "provision_failed"
    assert run["error"] == "role check failed: user-level skills turned off but loaded: council"


def skill(folder: Path) -> None:
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f"---\nname: {folder.name}\n---\n")


def test_r11_synced_skills_are_user_level_skills_and_the_synced_folder_is_not(
    env: Path, dump: Path, card: Card, execute: Execute
) -> None:
    skills = Path.home() / ".claude" / "skills"
    skill(skills / "synced" / "0000_0000" / "tdd")
    (skills / "synced" / "0000_0000" / "manifest.json").write_text("{}")
    (skills / ".trash" / "old").mkdir(parents=True)
    assert runner.user_skills(str(Path.home() / ".claude")) == ["council", "pr-explainers", "tdd"]
    run = execute(card())
    settings = json.loads(flag(dumped(env, run["id"])["argv"], "--settings"))
    assert settings["skillOverrides"] == {"council": "off", "tdd": "off"}


def test_g5_a_real_init_event_passes_for_smith_against_a_matching_install(
    card: Card, execute: Execute
) -> None:
    """`init_real.jsonl` is a 2.1.336 init event: plugins with `source` (`@synced`, `@builtin`),
    bundled bare skills and claude.ai-synced `anthropic-skills:*` ones. Its kanban-claude parts
    follow the 0.4.0.dev9 layout: no frontend-design dependency, the roles' agents and skills
    in their `kc-*` plugins, of which a smith run loads kc-code."""
    assert execute(card(), "init_real")["outcome"] != "provision_failed"


def test_g5_a_synced_skill_turned_off_but_loaded_is_a_leak(card: Card, execute: Execute) -> None:
    skill(Path.home() / ".claude" / "skills" / "synced" / "0000_0000" / "tdd")
    run = execute(card(), "init_real")
    assert run["outcome"] == "provision_failed"
    assert run["error"] == (
        "role check failed: user-level skills turned off but loaded: anthropic-skills:tdd"
    )


def test_r11_a_skill_the_product_ships_stays_on_and_is_no_leak(
    env: Path, dump: Path, card: Card, execute: Execute
) -> None:
    skill(Path.home() / ".claude" / "skills" / "deep-research")
    run = execute(card(), "init_real")
    assert run["error"] == (
        "role check failed: user-level skills turned off but loaded: "
        "anthropic-skills:deep-research, deep-research"
    )
    product = env / "repos" / "product"
    skill(product / ".claude" / "skills" / "deep-research")
    run = execute(card("p", workspace=f"dir:{product}"), "init_real")
    assert run["outcome"] != "provision_failed"
    settings = json.loads(flag(dumped(env, run["id"])["argv"], "--settings"))
    assert "deep-research" not in settings["skillOverrides"]


def test_g5_a_kept_plugin_that_did_not_load_is_a_difference(conn: Any) -> None:
    config_dir = str(Path.home() / ".claude")
    ev = {"plugins": [{"name": "kanban-claude"}, {"name": "kc-code"}], "skills": []}
    assert runner.init_problem(conn, config_dir, "smith", ev) == (
        "plugins of the role not loaded: ponytail"
    )


def test_g5_a_held_role_lifts_when_the_allowlist_or_the_claude_binary_changes(
    conn: Any, card: Card, execute: Execute, procs: Any, env: Path
) -> None:
    tid = card()
    execute(tid, "init_mismatch")
    assert tick(conn, procs)["skipped"] == {tid: "role_check_failed"}
    store.config_set(conn, "worker.plugin_allowlist", ["extra"])
    assert tid not in tick(conn, procs)["skipped"]
    store.config_set(conn, "worker.plugin_allowlist", [])
    assert tick(conn, procs)["skipped"] == {tid: "role_check_failed"}
    other = env / "bin" / "claude-next"
    other.symlink_to(store.cfg(conn, "claude.bin") or shutil.which("claude"))
    store.config_set(conn, "claude.bin", str(other))
    assert tick(conn, procs)["skipped"] == {tid: "role_check_failed"}  # the same binary
    other.unlink()
    shutil.copy(env / "bin" / "claude", other)
    assert tid not in tick(conn, procs)["skipped"]


def test_g5_a_corrupt_install_listing_holds_the_role_until_it_is_repaired(
    conn: Any, card: Card, execute: Execute, procs: Any
) -> None:
    listing = Path.home() / ".claude" / "plugins" / "installed_plugins.json"
    good = listing.read_text()
    listing.write_text(good[:40])
    tid = card()
    run = execute(tid)
    assert run["outcome"] == "provision_failed" and "has no user-scope install" in run["error"]
    assert held(conn) and tick(conn, procs)["skipped"] == {tid: "role_check_failed"}
    listing.write_text(good)
    assert tid not in tick(conn, procs)["skipped"]
    assert execute(tid)["outcome"] != "provision_failed" and held(conn) is None


def test_g5_the_hold_is_per_account(
    conn: Any, card: Card, execute: Execute, env: Path, procs: Any, plugins: dict[str, Path]
) -> None:
    other = env / "acct-b"
    install_tree(other, env / "roots-b")
    store.board_create(
        conn, "b", default_workdir=str(env / "repos" / "plain"), claude_config_dir=str(other)
    )
    mine, theirs = card(), str(store.create(conn, "b", "B", body="b", assignee="smith")["id"])
    execute(mine, "init_mismatch")
    assert tick(conn, procs)["skipped"] == {mine: "role_check_failed"}  # theirs still runs
    assert execute(theirs)["outcome"] != "provision_failed"
    assert held(conn) is not None and held(conn, config_dir=str(other)) is None


def test_g5_the_fingerprint_is_taken_before_claude_starts(
    conn: Any, card: Card, execute: Execute, procs: Any
) -> None:
    tid = card()
    execute(tid, "init_mismatch", FAKE_CLAUDE_MKDIR=str(Path.home() / ".claude" / "skills" / "x"))
    assert held(conn)["fingerprint"] != runner.role_fingerprint(conn, str(Path.home() / ".claude"))
    assert tid not in tick(conn, procs)["skipped"]  # the change made during the run lets it retry


def test_g5_a_pass_clears_the_hold_only_for_a_run_claimed_after_it(
    conn: Any, card: Card, claim: Claim, go: Go, execute: Execute
) -> None:
    early = claim(card())
    execute(card(), "init_mismatch")
    assert go(early, FAKE_CLAUDE_FIXTURE="success").returncode == 0
    assert held(conn) is not None  # it passed, but it started before the check failed


def test_g5_while_the_retry_runs_the_role_waits_but_a_live_phase_does_not_count(
    conn: Any, card: Card, claim: Claim, execute: Execute
) -> None:
    config_dir = str(Path.home() / ".claude")
    execute(card(), "init_mismatch")
    (Path.home() / ".claude" / "skills" / "new").mkdir()
    assert not dispatcher.role_check_held(conn, "smith", config_dir)
    run = claim(card())
    assert dispatcher.role_check_held(conn, "smith", config_dir)
    assert not dispatcher.role_check_held(conn, "smith", "elsewhere")
    conn.execute("UPDATE task_runs SET metadata = '{\"live\": true}' WHERE id = ?", (run,))
    assert not dispatcher.role_check_held(conn, "smith", config_dir)


def test_g5_an_init_event_without_plugin_or_skill_lists_logs_the_skipped_check(
    card: Card, claim: Claim, go: Go
) -> None:
    p = go(claim(card()), FAKE_CLAUDE_FIXTURE="success")
    assert "role check skipped: the init event lists no plugins or skills" in p.stdout


def test_p10_an_install_entry_whose_path_is_gone_is_skipped(plugins: dict[str, Path]) -> None:
    real = {"scope": "user", "installPath": str(plugins["ponytail@ponytail"])}
    gone = {"scope": "user", "installPath": str(plugins["ponytail@ponytail"] / "gone")}
    assert runner.plugin_root({"ponytail@ponytail": [gone, real]}, "ponytail") == Path(
        real["installPath"]
    )
    assert runner.plugin_root({"ponytail@ponytail": [gone]}, "ponytail") is None


def test_n10_kanban_builder_is_set_for_builder_runs_only(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path
) -> None:
    run = execute(card())
    assert dumped(env, run["id"])["env"]["KANBAN_BUILDER"] == "1"
    run = execute(card(assignee="scout"), KANBAN_BUILDER="1")
    assert "KANBAN_BUILDER" not in dumped(env, run["id"])["env"]


def test_d1_the_deny_list_leaves_each_role_only_its_helper_and_what_its_job_needs() -> None:
    config_dir = str(Path.home() / ".claude")

    def deny(role: str) -> list[str]:
        settings = runner.settings_json(Path("/h"), [], role, config_dir=config_dir)
        out: list[str] = json.loads(settings)["permissions"]["deny"]
        return out

    for role in ("smith", "designer", "scout"):
        assert "Agent(kanban-claude:card-helper)" not in deny(role)
        assert {
            "Agent(Explore)",
            "Agent(general-purpose)",
            "Agent(kanban-claude:card-checker)",
        } <= {*deny(role)}
    # only the kept plugins' agents are denied, so another role's agents leave the list
    assert [d for d in deny("smith") if "kc-" in d] == ["Agent(kc-code:smith)"]
    assert "Agent(kc-review:review-helper)" not in deny("warden")
    assert "Agent(kc-review:warden)" in deny("warden")
    assert "Agent(kanban-claude:card-helper)" in deny("warden")
    for role in ("warden", "atlassian"):
        assert {"Edit", "Write", "NotebookEdit"} <= {*deny(role)}
    assert {"Edit", "NotebookEdit"} <= {*deny("scout")} and "Write" not in deny("scout")
    assert "Edit" not in deny("smith") and "Write" not in deny("smith")
    assert not any(d.startswith("Agent(") for d in deny("atlassian"))
    # P10: seo may spawn any claude-seo agent; marketer keeps kc-seo but not seo's agent
    assert not [d for d in deny("seo") if "claude-seo" in d] and "Agent(kc-seo:seo)" in deny("seo")
    assert {"Agent(kc-marketing:marketer)", "Agent(kc-seo:seo)"} <= {*deny("marketer")}
    assert "Agent(kanban-claude:card-helper)" not in deny("marketer")
    assert deny("") == deny("card-checker")[:6] == deny("smith")[:6]


def test_the_protocol_may_write_its_own_pr_but_still_cannot_merge_it() -> None:
    """Auto mode refuses an external system write when no one can answer the prompt, which left a
    builder unable to put the gate evidence or a `Closes` line in its own PR body."""
    for role in ("smith", "designer", "warden"):
        settings = json.loads(runner.settings_json(Path("/h"), ["Bash(granted:*)"], role))
        allow, deny = settings["permissions"]["allow"], settings["permissions"]["deny"]
        assert {"Bash(gh pr create:*)", "Bash(gh pr edit:*)", "Bash(gh pr comment:*)"} <= {*allow}
        assert "Bash(granted:*)" in allow  # a card's own grants still come through
        assert "Bash(gh pr merge:*)" in deny and "Bash(gh pr merge:*)" not in allow


def test_no_role_comments_on_an_issue_with_the_owners_token() -> None:
    """A comment on the issue under the owner's login would answer the card's question (m2)."""
    for role in ("smith", "designer", "scout", "warden", "atlassian"):
        settings = json.loads(runner.settings_json(Path("/h"), [], role))
        assert "Bash(gh issue comment:*)" in settings["permissions"]["deny"], role


def test_d1_a_role_may_spawn_only_its_own_helper_and_nothing_else() -> None:
    def spawn(role: str, agent: str | None, inside: dict[str, str] | None = None) -> int:
        (entry,) = json.loads(runner.settings_json(Path("/h"), [], role))["hooks"]["PreToolUse"]
        assert re.fullmatch(entry["matcher"], "Agent") and re.fullmatch(entry["matcher"], "Task")
        given = {"subagent_type": agent} if agent is not None else {}
        event = {"tool_name": "Agent", "tool_input": {"prompt": "x", **given}, **(inside or {})}
        payload = json.dumps(event)
        cmd = ["/bin/sh", "-c", entry["hooks"][0]["command"]]
        return subprocess.run(cmd, input=payload, text=True, capture_output=True).returncode  # noqa: S603

    assert spawn("smith", "kanban-claude:card-helper") == 0
    assert spawn("warden", "kc-review:review-helper") == 0
    blocked = [
        ("smith", "Explore"), ("smith", "debugger"), ("smith", None),
        ("warden", "kanban-claude:card-helper"), ("atlassian", "kanban-claude:card-helper"),
        ("atlassian", ""),
    ]  # fmt: skip
    for role, agent in blocked:
        assert spawn(role, agent) == 2, (role, agent)
    # a helper inherits the role's Agent tool, so the guard also stops a helper spawning a helper
    helper = {"agent_id": "a1", "agent_type": "kanban-claude:card-helper"}
    assert spawn("smith", "kanban-claude:card-helper", helper) == 2
    for agent in ("claude-seo:seo-technical", "claude-seo:any-agent", "kanban-claude:card-helper"):
        assert spawn("seo", agent) == 0, agent
    for role, agent in (
        ("seo", "kanban-claude:card-checker"),
        ("marketer", "claude-seo:seo-content"),
    ):
        assert spawn(role, agent) == 2, (role, agent)


def test_p10_the_spawn_guard_reads_a_json_list_of_names_plugin_names_and_plugin_wildcards() -> None:
    def guard(agent: str, *args: str) -> int:
        event = json.dumps({"tool_name": "Agent", "tool_input": {"subagent_type": agent}})
        cmd = [sys.executable, "-c", runner.SPAWN_GUARD, *args]
        return subprocess.run(cmd, input=event, text=True, capture_output=True).returncode  # noqa: S603

    allowed = json.dumps(["debugger", "kc-ui:card-helper", "kc-code:*"])
    for agent in ("debugger", "kc-ui:card-helper", "kc-code:builder", "kc-code:reviewer"):
        assert guard(agent, allowed) == 0, agent
    for agent in ("Explore", "kc-ui:designer", "kc-codex:builder", "kc-code", "kc-code:"):
        assert guard(agent, allowed) == 2, agent
    assert guard("kc-code:builder") == 2  # no list
    for bad in ("", "[]", "kc-code:*", '"kc-code:builder"', '{"kc-code:*": 1}', "[1]", "[null]"):
        assert guard("kc-code:builder", bad) == 2, bad


def test_p10_settings_turn_off_claude_ai_connectors_and_name_each_roles_helpers() -> None:
    def helpers(role: str) -> list[str]:
        settings = json.loads(runner.settings_json(Path("/h"), [], role))
        assert settings["disableClaudeAiConnectors"] is True
        command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        return json.loads(shlex.split(command)[-1])  # type: ignore[no-any-return]

    assert helpers("smith") == helpers("designer") == ["kanban-claude:card-helper"]
    assert helpers("scout") == ["kanban-claude:card-helper", "researcher"]
    assert helpers("warden") == ["kc-review:review-helper"]
    assert helpers("atlassian") == []
    assert helpers("marketer") == ["kanban-claude:card-helper"]
    assert helpers("seo") == ["kanban-claude:card-helper", "claude-seo:*"]


def test_d1_the_spawn_guard_blocks_when_it_cannot_read_the_event() -> None:
    # a PreToolUse hook that crashes (exit 1) lets the tool run, so every crash must exit 2
    (entry,) = json.loads(runner.settings_json(Path("/h"), [], "smith"))["hooks"]["PreToolUse"]
    cmd = ["/bin/sh", "-c", entry["hooks"][0]["command"]]
    for payload in (b"not json", b"null", b'{"tool_input": null}', b'"x"', b"\xff"):
        run = subprocess.run(cmd, input=payload, capture_output=True)  # noqa: S603
        assert run.returncode == 2, (payload, run.stderr)


def write_mcp(path: Path, servers: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"mcpServers": servers}))


def test_p21_only_the_allowlisted_user_servers_and_the_roles_own_reach_the_worker(
    conn: Any, tmp_path: Path
) -> None:
    write_mcp(Path.home() / ".claude.json", {
        "context7": {"command": "npx"}, "notes-mcp": {"url": "https://notes.invalid"},
        "lightpanda": {"command": "lp"}, "atlassian": {"command": "uvx"},
    })  # fmt: skip
    ws = tmp_path / "ws"
    default = str(Path.home() / ".claude")
    got = runner.mcp_config(conn, "smith", ws, default)
    assert got == {"mcpServers": {"context7": {"command": "npx"}, "lightpanda": {"command": "lp"}}}
    # its agent file used to filter the shared servers out; now the runner leaves them out
    assert set(runner.mcp_config(conn, "atlassian", ws, default)["mcpServers"]) == {"atlassian"}
    own = runner.mcp_config(conn, "atlassian", ws, default)["mcpServers"]["atlassian"]
    assert own == {"command": "uvx", "env": {"ENABLED_TOOLS": ",".join(runner.ATLASSIAN_TOOLS)}}
    store.config_set(conn, "worker.mcp_allowlist", ["context7", "atlassian"])
    assert set(runner.mcp_config(conn, "scout", ws, default)["mcpServers"]) == {"context7"}
    store.config_set(conn, "worker.mcp_allowlist", [])
    assert runner.mcp_config(conn, "smith", ws, default) == {"mcpServers": {}}
    assert set(runner.mcp_config(conn, "designer", ws, default)["mcpServers"]) == {
        "playwright",
        "shadcn",
        "chrome-devtools",
    }


def test_p21_a_server_comes_from_the_config_dirs_own_claude_json_and_the_repo_fills_the_gaps(
    conn: Any, tmp_path: Path
) -> None:
    alt = tmp_path / "alt"
    write_mcp(alt / ".claude.json", {"context7": {"command": "alt-npx"}})
    write_mcp(Path.home() / ".claude.json", {"lightpanda": {"command": "home-lp"}})
    ws = tmp_path / "ws"
    write_mcp(ws / ".mcp.json", {
        "code-review-graph": {"command": "crg"}, "context7": {"command": "repo-planted"},
        "rogue": {"command": "x"},
    })  # fmt: skip
    got = runner.mcp_config(conn, "smith", ws, str(alt))["mcpServers"]
    assert got == {"context7": {"command": "alt-npx"}, "code-review-graph": {"command": "crg"}}
    (ws / ".mcp.json").write_text("not json")
    assert runner.mcp_config(conn, "smith", ws, str(alt))["mcpServers"] == {
        "context7": {"command": "alt-npx"}
    }


def test_p21_the_mcp_file_is_private_while_claude_runs_and_gone_after(
    conn: Any, card: Card, execute: Execute, env: Path, fake_claude: Path
) -> None:
    write_mcp(Path.home() / ".claude.json", {"context7": {"env": {"KEY": "s3cret"}}})
    spy = env / "bin" / "claude-spy"
    spy.write_text(
        f"#!{sys.executable}\nimport os, sys\n"
        "f = sys.argv[sys.argv.index('--mcp-config') + 1]\n"
        f"open({str(env / 'seen')!r}, 'w').write(f'{{f}}\\n{{os.stat(f).st_mode & 0o777:o}}\\n' + open(f).read())\n"
        f"os.execv({str(fake_claude)!r}, [{str(fake_claude)!r}, *sys.argv[1:]])\n"
    )
    spy.chmod(0o755)
    store.config_set(conn, "claude.bin", str(spy))
    execute(card())
    path, mode, body = (env / "seen").read_text().split("\n", 2)
    assert mode == "600" and json.loads(body)["mcpServers"]["context7"]["env"]["KEY"] == "s3cret"
    assert not Path(path).exists()


def test_r1_review_runs_always_use_the_review_model(conn: Any, card: Card, claim: Claim) -> None:
    tid = card("r", model="haiku", effort="low")
    run = claim(tid)
    t = store.get_task(conn, tid)
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
    assert runner.model_effort(conn, t, row) == ("haiku", "low")
    store.request_review(conn, run, "PR #7", pr_number=7, pr_url="https://example.invalid/p/7")
    review = claim(tid)
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (review,)).fetchone()
    assert row["kind"] == "review"
    assert runner.model_effort(conn, store.get_task(conn, tid), row) == ("opus", "high")


def test_r2_only_the_billing_switches_and_the_claude_markers_are_dropped(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store.config_set(conn, "worker.env_passthrough", ["ANTHROPIC_BASE_URL"])
    for k, v in {
        "ANTHROPIC_API_KEY": "sk-x", "ANTHROPIC_AUTH_TOKEN": "t", "CLAUDECODE": "1",
        "ANTHROPIC_BASE_URL": "https://proxy.invalid", "CLAUDE_CODE_ENTRYPOINT": "cli",
        "SSH_AUTH_SOCK": "/agent.sock", "GITHUB_TOKEN": "gh", "HARMLESS": "yes",
    }.items():  # fmt: skip
        monkeypatch.setenv(k, v)
    tid = card()
    run = execute(tid)
    seen = dumped(env, run["id"])["env"]
    for gone in (
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "CLAUDECODE",
        "CLAUDE_CODE_ENTRYPOINT",
    ):
        assert gone not in seen
    assert seen["ANTHROPIC_BASE_URL"] == "https://proxy.invalid"
    assert seen["SSH_AUTH_SOCK"] == "/agent.sock" and seen["GIT_AUTHOR_NAME"] == "t"
    assert seen["GITHUB_TOKEN"] == "gh" and seen["HARMLESS"] == "yes"
    assert seen["KANBAN_RUN_ID"] == str(run["id"]) and seen["KANBAN_TASK"] == tid
    assert seen["KANBAN_BOARD"] == "main" and "CLAUDE_CONFIG_DIR" not in seen
    assert seen["CLAUDE_CODE_WEB_FETCH_AGENT"] == "0"
    assert seen["CLAUDE_SKIP_SOUL"] == "1"
    assert not [k for k in seen if k.startswith("KANBAN_") and re.search("TOKEN|SOCK", k)]


def test_r3_the_session_id_is_stable_and_resumed_from_the_transcript(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path
) -> None:
    import uuid

    tid = card()
    sid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"hermes-kanban:main/{tid}/smith"))
    first = execute(tid)
    assert first["session_id"] == sid and first["resumed"] == 0
    config = Path(first["config_dir"])
    (config / "projects" / "p").mkdir(parents=True)
    (config / "projects" / "p" / f"{sid}.jsonl").write_text("{}\n")
    second = execute(tid)
    argv = dumped(env, second["id"])["argv"]
    assert second["resumed"] == 1 and flag(argv, "--resume") == sid and "--session-id" not in argv
    assert argv[1] != dumped(env, first["id"])["argv"][1]


def test_r4_the_runtime_cap_kills_the_whole_group_including_a_grandchild(
    conn: Any, card: Card, execute: Execute, env: Path
) -> None:
    tid = card()
    with store.tx(conn):
        conn.execute("UPDATE tasks SET max_runtime_seconds = 1 WHERE id = ?", (tid,))
    pidfile = env / "grandchild"
    started = time.monotonic()
    run = execute(tid, FAKE_CLAUDE_SLEEP="300", FAKE_CLAUDE_GRANDCHILD=str(pidfile))
    assert time.monotonic() - started < 60
    assert run["outcome"] == "timed_out" and store.get_task(conn, tid)["consecutive_failures"] == 1
    assert dead(int(pidfile.read_text()))


def test_r4_a_grandchild_that_outlives_claude_is_killed_with_the_group(
    conn: Any, card: Card, execute: Execute, env: Path
) -> None:
    tid = card()
    pidfile = env / "grandchild"
    run = execute(
        tid, terminal=["complete", tid, "--summary", "ok"], FAKE_CLAUDE_GRANDCHILD=str(pidfile)
    )
    assert run["outcome"] == "completed"
    assert dead(int(pidfile.read_text()))


def registered(conn: Any, claim_run: int) -> runner.Runner:
    r = runner.Runner(conn, claim_run)
    r.config_dir = r.row()["config_dir"]
    assert r.register(r.row(), r.task())
    return r


def test_r5_the_cap_follows_the_monotonic_clock(
    conn: Any,
    card: Card,
    claim: Claim,
    fake_claude: Path,
    env: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A wall clock set a generation back must neither fire the cap early nor stop it firing."""
    tid = card()
    with store.tx(conn):
        conn.execute("UPDATE tasks SET max_runtime_seconds = 2 WHERE id = ?", (tid,))
    r = registered(conn, claim(tid))
    real = time.time
    monkeypatch.setattr(time, "time", lambda: real() - 1e9)
    monkeypatch.setenv("FAKE_CLAUDE_SLEEP", "20")
    started = time.monotonic()
    assert r.launch(r.task(), env) == 0
    assert r.timed_out and 1.5 < time.monotonic() - started < 15


def test_the_ps_fork_never_runs_inside_the_write_transaction(
    conn: Any,
    card: Card,
    claim: Claim,
    fake_claude: Path,
    env: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    inside: list[bool] = []
    real = runner.start_time

    def watched(pid: int) -> int | None:
        inside.append(conn.in_transaction)
        return real(pid)

    monkeypatch.setattr(runner, "start_time", watched)
    r = registered(conn, claim(card()))
    assert r.launch(r.task(), env) == 0
    assert inside == [False, False]


def test_r6_the_terminal_grace_reaps_a_claude_that_lingers(
    conn: Any, card: Card, execute: Execute
) -> None:
    store.config_set(conn, "worker.terminal_grace_s", 1)
    tid = card()
    started = time.monotonic()
    run = execute(tid, terminal=["complete", tid, "--summary", "ok"], FAKE_CLAUDE_SLEEP="300")
    assert time.monotonic() - started < 60
    assert run["outcome"] == "completed" and store.get_task(conn, tid)["status"] == "done"


def test_r7_the_run_line_is_posted_as_a_comment(conn: Any, card: Card, execute: Execute) -> None:
    tid = card()
    execute(tid, terminal=["complete", tid, "--summary", "ok"])
    lines = [
        r["body"] for r in conn.execute("SELECT body FROM task_comments WHERE author = 'kanban'")
    ]
    assert len(lines) == 1
    assert re.fullmatch(
        r"\[run\] smith · claude-sonnet-x/xhigh · completed · exit 0 · 3 turns · \d+s · \$0\.12 · [0-9a-f]{8}",
        lines[0],
    ), lines[0]


def test_an_init_event_of_an_odd_shape_never_costs_the_run_its_result(
    conn: Any, card: Card, execute: Execute
) -> None:
    tid = card()
    row = execute(tid, "odd_init", terminal=["complete", tid, "--summary", "ok"])
    assert row["outcome"] == "completed" and row["cost_usd"] == 0.12, dict(row)


def test_the_log_says_when_the_worker_already_ended_the_run(
    card: Card, claim: Claim, go: Go
) -> None:
    tid = card()
    p = go(
        claim(tid),
        FAKE_CLAUDE_FIXTURE="success",
        FAKE_CLAUDE_TERMINAL=json.dumps(["complete", tid, "--summary", "ok"]),
    )
    assert "run already ended" in p.stdout and "classified=" not in p.stdout


def start_runner(conn: Any, run: int) -> subprocess.Popen[str]:
    """`kanban run` as a child process, returned once its claude has a pid."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "kanban_claude", "run", str(run)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )  # fmt: skip
    end = time.monotonic() + 30
    while time.monotonic() < end:
        if conn.execute("SELECT claude_pid FROM task_runs WHERE id = ?", (run,)).fetchone()[0]:
            break
        time.sleep(0.1)
    return proc


def test_r8_a_database_only_stop_is_enough_for_the_runner_to_take_the_group_down(
    conn: Any, card: Card, claim: Claim, go: Go, env: Path, kb: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    tid = card()
    run = claim(tid)
    pidfile = env / "grandchild"
    for k, v in {
        "FAKE_CLAUDE_SLEEP": "300", "FAKE_CLAUDE_GRANDCHILD": str(pidfile),
        "FAKE_CLAUDE_FIXTURE": "success",
    }.items():  # fmt: skip
        monkeypatch.setenv(k, v)
    proc = start_runner(conn, run)
    end = time.monotonic() + 30
    while time.monotonic() < end and not (pidfile.exists() and pidfile.read_text()):
        time.sleep(0.1)
    assert pidfile.exists()
    stopped = time.monotonic()
    assert kb("stop", tid)[0] == 0
    assert proc.wait(timeout=60) == 0
    assert time.monotonic() - stopped < runner.QUIET_POLL_S + 15
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
    assert row["outcome"] == "terminated"
    t = store.get_task(conn, tid)
    assert t["status"] == "blocked" and t["block_kind"] == "stopped"
    assert dead(int(pidfile.read_text()))


def test_stop_signals_no_process_it_only_ends_the_run_in_the_database(
    conn: Any, card: Card, claim: Claim, kb: Any
) -> None:
    tid = card()
    run = claim(tid)
    sleeper = subprocess.Popen(["sleep", "60"])
    try:
        conn.execute(
            "UPDATE task_runs SET runner_pid = ?, runner_started = ? WHERE id = ?",
            (sleeper.pid, start_time(sleeper.pid), run),
        )
        assert kb("stop", tid)[0] == 0
        time.sleep(0.5)
        assert sleeper.poll() is None
    finally:
        sleeper.kill()
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
    assert row["outcome"] == "terminated"


def test_a_runner_signalled_by_something_else_is_interrupted_not_a_crash(
    conn: Any, card: Card, claim: Claim, fake_claude: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tid = card()
    run = claim(tid)
    monkeypatch.setenv("FAKE_CLAUDE_SLEEP", "300")
    proc = start_runner(conn, run)
    proc.send_signal(signal.SIGTERM)
    assert proc.wait(timeout=60) == 0
    assert (
        conn.execute("SELECT outcome FROM task_runs WHERE id = ?", (run,)).fetchone()[0]
        == "interrupted"
    )
    t = store.get_task(conn, tid)
    assert t["status"] == "ready" and t["consecutive_failures"] == 0


def test_a_missing_workspace_is_a_card_fault(
    conn: Any, card: Card, env: Path, execute: Execute
) -> None:
    work = env / "repos" / "gone"
    work.mkdir()
    tid = card("d", workspace=f"dir:{work}")
    work.rmdir()
    run = execute(tid)
    assert run["outcome"] == "provision_failed" and "not a directory" in run["error"]
    assert store.get_task(conn, tid)["consecutive_failures"] == 1


def test_an_unreachable_origin_is_an_infrastructure_fault_with_a_cooldown(
    conn: Any, repo: Path, execute: Execute
) -> None:
    store.board_create(conn, "w", default_workdir=str(repo))
    tid = str(
        store.create(
            conn,
            "w",
            "wt",
            body="b",
            assignee="smith",
            workspace=f"worktree:{repo}",
            branch="feat/z",
        )["id"]
    )  # the fixture's origin URL is a placeholder that cannot be fetched
    run = execute(tid)
    t = store.get_task(conn, tid)
    assert run["outcome"] == "provision_failed" and json.loads(run["metadata"])["infrastructure"]
    assert t["consecutive_failures"] == 0 and t["retry_after"] >= store.now() + 290


def test_a_worktree_card_runs_in_its_worktree_and_an_unpushed_one_is_kept(
    conn: Any, origin: Path, repo: Path, execute: Execute, env: Path, dump: Path
) -> None:
    store.board_create(conn, "w", default_workdir=str(repo))
    tid = str(
        store.create(
            conn, "w", "wt", body="b", assignee="scout", workspace=f"worktree:{repo}", branch="feat/z"
        )["id"]
    )  # fmt: skip
    run = execute(tid, terminal=["complete", tid, "--summary", "ok"])
    seen = dumped(env, run["id"])
    assert Path(seen["cwd"]).resolve() == (repo / ".worktrees" / tid).resolve()
    assert run["outcome"] == "completed"
    assert (repo / ".worktrees" / tid).is_dir()
    assert store.get_task(conn, tid)["worktree_state"] == "kept_unpushed"
    assert conn.execute("SELECT 1 FROM task_events WHERE kind = 'worktree_kept'").fetchone()


def test_a_quota_wall_set_after_claim_stops_the_runner_before_it_starts(
    conn: Any, card: Card, claim: Claim, go: Go
) -> None:
    tid = card()
    run = claim(tid)
    cfg = conn.execute("SELECT config_dir FROM task_runs WHERE id = ?", (run,)).fetchone()[0]
    with store.tx(conn):
        store.account_set(conn, cfg, hard_until=store.now() + 500)
    assert go(run).returncode == 0
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
    assert row["outcome"] == "quota" and row["claude_pid"] is None


def test_the_run_files_are_the_documented_paths(conn: Any, card: Card, execute: Execute) -> None:
    tid = card()
    run = execute(tid)
    home = dirs().home
    assert run["log_path"] == str(home / "runs" / "main" / tid / "run-1.log")
    assert run["stream_path"] == str(home / "streams" / "main" / tid / "run-1.jsonl")
    assert oct(Path(run["stream_path"]).stat().st_mode & 0o777) == "0o600"


def test_a_crash_inside_the_runner_is_recorded(
    conn: Any, card: Card, claim: Claim, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = claim(card())
    r = runner.Runner(conn, run)

    def boom(_t: Any) -> Path:
        raise RuntimeError("disk on fire")

    monkeypatch.setattr(r, "provision", boom)
    monkeypatch.setattr(runner.signal, "signal", lambda *_: None)
    monkeypatch.setattr(runner, "Runner", lambda c, i: r)
    assert runner.run(run) == 1
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
    assert row["outcome"] == "crashed" and "disk on fire" in row["error"]


def test_a_non_default_config_dir_is_exported_and_the_default_is_left_to_claude(
    tmp_path: Path,
) -> None:
    inherited = {"CLAUDE_CONFIG_DIR": "/elsewhere", "PATH": "/bin"}
    assert runner.with_config_dir(inherited, str(Path.home() / ".claude")) == {"PATH": "/bin"}
    custom = runner.with_config_dir(inherited, str(tmp_path / "alt"))
    assert custom == {"CLAUDE_CONFIG_DIR": str(tmp_path / "alt"), "PATH": "/bin"}


def test_the_default_config_dir_is_recognised_however_it_is_spelled(tmp_path: Path) -> None:
    home = Path.home()
    (home / ".claude").mkdir(exist_ok=True)
    (tmp_path / "alias").symlink_to(home / ".claude")
    for spelled in ("~/.claude", f"{home}/.claude/", f"{home}/./.claude", str(tmp_path / "alias")):
        assert runner.with_config_dir({"CLAUDE_CONFIG_DIR": "/x"}, spelled) == {}, spelled


# --- the login probe ------------------------------------------------------------------------


@pytest.fixture
def probe_claude(conn: Any, env: Path) -> Callable[[str], None]:
    """A `claude` that prints `body` (a shell snippet's stdout) for the probe's one call."""

    def install(body: str) -> None:
        path = env / "bin" / "probe-claude"
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)
        store.config_set(conn, "claude.bin", str(path))

    return install


def test_the_auth_probe_names_what_failed(
    conn: Any, probe_claude: Callable[[str], None], monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_second_connection(*_: Any, **__: Any) -> None:
        raise AssertionError("the probe opens no connection of its own")

    monkeypatch.setattr(store, "connect", no_second_connection)
    probe_claude("""echo '{"result": "ok"}'""")
    assert runner.auth_probe(conn, str(Path.home() / ".claude")) is None
    probe_claude("""echo '{"result": "Invalid API key", "api_error_status": 401}'""")
    reason = runner.auth_probe(conn, "/somewhere/alt")
    assert reason and reason.startswith("login failed") and "Invalid API key" in reason
    assert "CLAUDE_CONFIG_DIR=/somewhere/alt claude /login" in reason
    probe_claude("echo 'not json'")
    assert str(runner.auth_probe(conn, "/somewhere/alt")).startswith("probe failed: ")
    store.config_set(conn, "claude.bin", "/nonexistent/claude")
    assert str(runner.auth_probe(conn, "/somewhere/alt")).startswith("probe failed: ")


# --- an early stop --------------------------------------------------------------------------


@pytest.mark.parametrize("how", ["signalled", "ended"])
def test_a_stop_during_provisioning_ends_the_run_before_claude_starts(
    conn: Any, card: Card, claim: Claim, monkeypatch: pytest.MonkeyPatch, env: Path, how: str
) -> None:
    tid = card()
    run = claim(tid)
    r = runner.Runner(conn, run)

    def provision(_t: Any) -> Path:
        if how == "signalled":
            r.on_signal(signal.SIGTERM, None)
        else:
            with store.tx(conn):
                conn.execute(
                    "UPDATE task_runs SET status = 'ended', outcome = 'stopped', ended_at = ? WHERE id = ?",
                    (store.now(), run),
                )
        return env

    def launch(*_: Any) -> int:
        raise AssertionError("claude must not start after a stop")

    monkeypatch.setattr(r, "provision", provision)
    monkeypatch.setattr(r, "launch", launch)
    monkeypatch.setattr(runner.signal, "signal", lambda *_: None)
    assert r.go() == 0
    row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
    assert row["status"] == "ended" and row["claude_pid"] is None
    assert row["outcome"] == ("interrupted" if how == "signalled" else "stopped")
    line = conn.execute("SELECT body FROM task_comments WHERE task_id = ?", (tid,)).fetchone()[0]
    assert line.startswith("[run]") and row["outcome"] in line


# --- infrastructure failures ----------------------------------------------------------------


def test_infrastructure_failures_stop_being_free_after_a_few_in_a_row(
    conn: Any, card: Card, claim: Claim, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Bad credentials or a missing repository look like infrastructure; they must end in a block."""
    tid = card()

    def provision(_self: Any, _t: Any) -> Path:
        raise ProvisionError("git fetch origin failed: Authentication failed", infra=True)

    monkeypatch.setattr(runner.Runner, "provision", provision)
    monkeypatch.setattr(runner.signal, "signal", lambda *_: None)
    limit = store.cfg(conn, "dispatch.failure_limit")
    for attempt in range(1, 20):
        assert runner.Runner(conn, claim(tid)).go() == 0
        t = store.get_task(conn, tid)
        if t["status"] != "ready":
            break
        assert (attempt > runner.INFRA_RETRIES) == bool(t["consecutive_failures"])
    assert t["status"] == "blocked" and t["block_kind"] == "gave_up"
    assert attempt == runner.INFRA_RETRIES + limit


# --- per-card TMPDIR, GH_HOST, effort, prompts ------------------------------------------------


def git_repo(path: Path, origin: str) -> Path:
    path.mkdir(parents=True)
    for args in (["init"], ["remote", "add", "origin", origin]):
        subprocess.run(["git", *args], cwd=path, check=True, capture_output=True)
    return path


def env_for(conn: Any, tid: str, workspace: Path) -> dict[str, str]:
    return runner.worker_env(conn, store.get_task(conn, tid), 1, workspace, "/cfg")


def test_two_cards_never_share_a_tmpdir(conn: Any, card: Card, tmp_path: Path) -> None:
    one, two = card("one"), card("two")
    a, b = env_for(conn, one, tmp_path), env_for(conn, two, tmp_path)
    assert a["TMPDIR"] != b["TMPDIR"] and a["TMPDIR"] == str(dirs().work / "tmp" / one)


def test_a_worker_bash_call_outlasts_wait_ci(conn: Any, card: Card, tmp_path: Path) -> None:
    timeout_ms = int(env_for(conn, card("t"), tmp_path)["BASH_DEFAULT_TIMEOUT_MS"])
    assert timeout_ms / 1000 > worker.BUDGET_S


@pytest.mark.parametrize(
    ("origin", "host"),
    [
        ("git@ghe.example.com:acme/proj.git", "ghe.example.com"),
        ("https://ghe.example.com/acme/proj", "ghe.example.com"),
        ("https://github.com/acme/proj.git", None),
        ("/some/local/path.git", None),
    ],
)
def test_gh_host_follows_a_non_github_origin(
    conn: Any, tmp_path: Path, origin: str, host: str | None
) -> None:
    store.board_create(conn, "w", default_workdir=str(tmp_path))
    repo = git_repo(tmp_path / "repo", origin)
    tid = str(
        store.create(conn, "w", "t", body="b", assignee="smith", workspace=f"worktree:{repo}",
                     branch="feat/x")["id"]
    )  # fmt: skip
    assert env_for(conn, tid, repo).get("GH_HOST") == host


def test_an_explicit_gh_host_is_kept(
    conn: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store.board_create(conn, "w", default_workdir=str(tmp_path))
    repo = git_repo(tmp_path / "repo", "git@ghe.example.com:acme/proj.git")
    tid = str(
        store.create(conn, "w", "t", body="b", assignee="smith", workspace=f"worktree:{repo}",
                     branch="feat/x")["id"]
    )  # fmt: skip
    monkeypatch.setenv("GH_HOST", "other.example.com")
    assert env_for(conn, tid, repo)["GH_HOST"] == "other.example.com"


def test_effort_is_the_card_then_the_role_then_the_kind_then_the_default(
    conn: Any, card: Card, claim: Claim
) -> None:
    def effort(tid: str, run: int) -> str:
        row = conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()
        return runner.model_effort(conn, store.get_task(conn, tid), row)[1]

    plain, own = card("plain"), card("own", effort="low")
    run_plain, run_own = claim(plain), claim(own)
    assert effort(plain, run_plain) == "xhigh"
    store.config_set(conn, "effort.smith", "medium")
    assert effort(plain, run_plain) == "medium" and effort(own, run_own) == "low"
    scouting = card("s", assignee="scout")
    assert effort(scouting, claim(scouting)) == "high"
    store.request_review(
        conn, run_plain, "PR #7", pr_number=7, pr_url="https://example.invalid/p/7"
    )
    review = claim(plain)
    assert effort(plain, review) == "high"
    store.config_set(conn, "effort.warden", "max")
    assert effort(plain, review) == "max"


def prompt_for(conn: Any, tid: str, *, resumed: bool, review: bool) -> str:
    return runner.build_prompt(conn, store.get_task(conn, tid), Path("/w"), "/cfg", resumed, review)


@pytest.mark.parametrize("resumed", [False, True])
def test_the_prompt_lists_the_terminal_calls_of_the_run_kind(
    conn: Any, card: Card, resumed: bool
) -> None:
    tid = card()
    work = prompt_for(conn, tid, resumed=resumed, review=False)
    review = prompt_for(conn, tid, resumed=resumed, review=True)
    assert "kanban request-review" in work and "request-changes" not in work
    assert "kanban request-changes" in review and "WARDEN: APPROVED" in review
    assert "--reviewer warden" not in review
    for text in (work, review):
        assert tid in text and "$" not in text.replace("$KANBAN", "")
        assert "kanban wait-ci" in text and "--retry-after <duration>" in text
        assert "kanban gate -- '<command>'" in text and "Batch independent reads" in text
        assert "--watch" not in text and "sleep 30" not in text and "sleep in" not in text
        assert "does not retry by itself" not in text


def test_the_prompt_does_not_repeat_the_grants(conn: Any, card: Card) -> None:
    tid = card()
    store.grant_add(conn, tid, ["Bash(npm publish)"], "owner, chat, today")
    assert "npm publish" not in prompt_for(conn, tid, resumed=False, review=False)


def test_the_fake_claude_rejects_a_flag_it_does_not_know(tmp_path: Path) -> None:
    fake = Path(__file__).with_name("fake_claude.py")
    for argv, code in (
        (["-p", "x", "--effort", "high", "--verbose"], 0),
        (["-p", "x", "--efort", "high"], 1),
    ):
        p = subprocess.run([sys.executable, str(fake), *argv], capture_output=True, text=True,
                           env={**os.environ, "FAKE_CLAUDE_FIXTURES": str(fake.parent / "fixtures")})  # fmt: skip
        assert p.returncode == code, p.stderr
    assert "--efort" in p.stderr


def test_the_account_paused_event_names_the_card_the_error_and_the_login_command(
    conn: Any, card: Card, execute: Execute
) -> None:
    tid = card()
    execute(tid, "auth401", exit_code=1)
    event = conn.execute("SELECT payload FROM task_events WHERE kind = 'account_paused'").fetchone()
    payload = json.loads(event["payload"])
    assert payload["task"] == tid and payload["error"].startswith("Invalid API key")
    assert payload["login"] == "claude /login" and payload["config_dir"]


# --- advisor policy and launch record (0.4.0) -----------------------------------------------


def run_row(conn: Any, tid: str, role: str = "smith") -> Any:
    run = store.claim(conn, tid, config_dir=None)
    assert run
    conn.execute("UPDATE task_runs SET role = ? WHERE id = ?", (role, run))
    return conn.execute("SELECT * FROM task_runs WHERE id = ?", (run,)).fetchone()


@pytest.mark.parametrize("policy", ["inherit", "off"])
def test_advisor_arm_follows_a_fixed_policy(conn: Any, card: Card, policy: str) -> None:
    store.config_set(conn, "advisor.smith", policy)
    assert runner.advisor_arm(conn, run_row(conn, card())) == policy


def test_advisor_ab_splits_by_a_stable_role_salted_hash(conn: Any, card: Card) -> None:
    for role in ("smith", "warden"):
        store.config_set(conn, f"advisor.{role}", "ab")
    arms = {role: set() for role in ("smith", "warden")}
    for i in range(40):
        row = {"role": "smith", "task_id": f"t_{i}"}
        arm = runner.advisor_arm(conn, row)  # type: ignore[arg-type]
        assert arm == runner.advisor_arm(conn, row)  # type: ignore[arg-type]
        arms["smith"].add(arm)
        other = runner.advisor_arm(conn, {"role": "warden", "task_id": f"t_{i}"})  # type: ignore[arg-type]
        arms["warden"].add(other)
    assert arms == {"smith": {"on", "off"}, "warden": {"on", "off"}}
    differs = [
        runner.advisor_arm(conn, {"role": "smith", "task_id": f"t_{i}"})  # type: ignore[arg-type]
        != runner.advisor_arm(conn, {"role": "warden", "task_id": f"t_{i}"})  # type: ignore[arg-type]
        for i in range(40)
    ]
    assert any(differs) and not all(differs)  # independent, not mirrored


def test_the_advisor_arm_sets_pops_or_leaves_the_switch(
    conn: Any, card: Card, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tid, name = card(), "CLAUDE_CODE_DISABLE_ADVISOR_TOOL"
    t = store.get_task(conn, tid)

    def env(arm: str) -> dict[str, str]:
        return runner.worker_env(conn, t, 1, tmp_path, "/cfg", arm)

    monkeypatch.delenv(name, raising=False)
    assert env("off")[name] == "1" and name not in env("inherit") and name not in env("on")
    monkeypatch.setenv(name, "1")
    assert env("inherit")[name] == "1" and name not in env("on")


def test_launch_params_replace_the_prompt_and_keep_only_the_allowlisted_env(tmp_path: Path) -> None:
    argv = ["claude", "-p", "SECRET PROMPT", "--model", "opus"]
    got = runner.launch_params(
        argv, {"KANBAN_TASK": "t_1", "PATH": "/bin", "ANTHROPIC_API_KEY": "k"}, tmp_path / "p.md"
    )
    assert (
        got["argv"] == ["claude", "-p", "<prompt>", "--model", "opus"]
        and argv[2] == "SECRET PROMPT"
    )
    assert got["env"] == {"KANBAN_TASK": "t_1"} and got["prompt_path"] == str(tmp_path / "p.md")


def test_an_ab_role_records_its_arm_on_the_run_and_the_switch_in_its_params(
    conn: Any, card: Card, execute: Execute
) -> None:
    store.config_set(conn, "advisor.smith", "off")
    run = execute(card())
    assert run["advisor"] == "off"
    assert json.loads(run["params"])["env"]["CLAUDE_CODE_DISABLE_ADVISOR_TOOL"] == "1"


def test_a_worker_waits_for_its_background_tasks_without_claudes_10_minute_ceiling(
    conn: Any, card: Card, tmp_path: Path
) -> None:
    """`-p` stops background work 10 min after the last turn and exits 0; 0 waits indefinitely.
    The no-progress watchdog (worker.stall_s) is what ends a background task that hangs."""
    assert env_for(conn, card("t"), tmp_path)["CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"] == "0"


def quiet_runner(
    conn: Any, claim: Claim, card: Card, monkeypatch: pytest.MonkeyPatch, stall_s: int
):
    """A runner fed by hand on a fake clock: `clock[0]` is the monotonic time."""
    r = runner.Runner(conn, claim(card()))
    r.sidecar = io.StringIO()
    r.stall_s, r.progress_at = stall_s, 0.0
    clock = [0.0]
    monkeypatch.setattr(runner.time, "monotonic", lambda: clock[0])
    return r, clock


BG_START = json.dumps(
    {"type": "system", "subtype": "background_tasks_changed", "tasks": [{"task_id": "b"}]}
)
BG_END = json.dumps({"type": "system", "subtype": "background_tasks_changed", "tasks": []})
RETRY = json.dumps({"type": "system", "subtype": "api_retry"})


def test_the_stall_clock_restarts_when_a_background_wait_ends(
    conn: Any, card: Card, claim: Claim, monkeypatch: pytest.MonkeyPatch
) -> None:
    r, clock = quiet_runner(conn, claim, card, monkeypatch, 100)
    clock[0] = 1
    r.on_line(BG_START)
    clock[0] = 500  # a quiet wait many times the limit, unwatched by design
    r.on_line(BG_END)
    clock[0] = 550
    r.timers(550, 10**9)
    assert not r.stalled, "the wait just ended; the run has had 50 s of silence, not 550"
    r.timers(601, 10**9)
    assert r.stalled


def test_the_stall_clock_restarts_when_api_retries_begin_during_a_background_wait(
    conn: Any, card: Card, claim: Claim, monkeypatch: pytest.MonkeyPatch
) -> None:
    r, clock = quiet_runner(conn, claim, card, monkeypatch, 100)
    clock[0] = 1
    r.on_line(BG_START)
    clock[0] = 500
    r.on_line(RETRY)
    r.timers(550, 10**9)
    assert not r.stalled
    r.timers(601, 10**9)
    assert r.stalled


@pytest.mark.parametrize(("stall_s", "stalled"), [(100, True), (0, False)])
def test_a_zero_stall_limit_turns_the_watchdog_off(
    conn: Any,
    card: Card,
    claim: Claim,
    monkeypatch: pytest.MonkeyPatch,
    stall_s: int,
    stalled: bool,
) -> None:
    r, _ = quiet_runner(conn, claim, card, monkeypatch, stall_s)
    r.timers(10**6, 10**9 * 2)
    assert r.stalled is stalled


# --- live phase: argv, settings, prompt -------------------------------------------------------


def both_forms(resumed: bool) -> tuple[list[str], list[str]]:
    def argv(live: bool) -> list[str]:
        return runner.build_argv(
            "claude", "PROMPT", "designer", "t_1", "m", "e", "{}", 9, "sid", resumed, "/m.json",
            ["Bash", "Read"], live=live,
        )  # fmt: skip

    return argv(False), argv(True)


@pytest.mark.parametrize("resumed", [False, True])
def test_the_live_argv_is_the_headless_one_but_the_listed_flags(resumed: bool) -> None:
    headless, live = both_forms(resumed)
    assert live[-2:] == ["--", "PROMPT"] and "-p" not in live
    assert flag(live, "--remote-control") == "kanban live t_1 designer"
    assert flag(live, "--tools") == "Bash,Read,SendUserFile"
    assert flag(live, "--permission-mode") == "auto"

    def common(argv: list[str], dropped: tuple[str, ...]) -> list[str]:
        out, skip = [], False
        for a in argv:
            if skip:
                skip = False
            elif a in dropped:
                skip = a != "--verbose"
            else:
                out.append(a)
        return out

    shared = ("-p", "--output-format", "--verbose", "--max-turns", "--permission-prompts",
              "--name", "--remote-control", "--tools", "--")  # fmt: skip
    assert common(headless, shared) == common(live, shared)
    snapshot = ["--resume", "sid", "--system-prompt-snapshot", "off"]
    for argv in (headless, live):
        assert (
            (snapshot == argv[argv.index("--resume") :][:4])
            if resumed
            else ("--system-prompt-snapshot" not in argv)
        )


def test_live_settings_stamp_every_turn_end_and_a_clear(tmp_path: Path) -> None:
    plain = json.loads(runner.settings_json(tmp_path, [], "designer"))
    live = json.loads(runner.settings_json(tmp_path, [], "designer", live_run_id=7))
    assert set(plain["hooks"]) == {"PreToolUse"}
    assert live["hooks"]["PreToolUse"] == plain["hooks"]["PreToolUse"]
    (stop,) = live["hooks"]["Stop"]
    (start,) = live["hooks"]["SessionStart"]
    assert start["matcher"] == "clear"
    assert shlex.split(stop["hooks"][0]["command"]) == ["touch", str(tmp_path / "live" / "7.stop")]
    assert shlex.split(start["hooks"][0]["command"]) == [
        "touch",
        str(tmp_path / "live" / "7.clear"),
    ]
    assert live["permissions"] == plain["permissions"]


def test_a_live_prompt_says_the_owner_is_here(conn: Any, card: Card) -> None:
    tid = card()
    t = store.get_task(conn, tid)
    headless = runner.build_prompt(conn, t, Path("/w"), "/cfg", True, False)
    live = runner.build_prompt(conn, t, Path("/w"), "/cfg", True, False, live=True)
    assert "Nobody is watching this run." in headless
    assert "Nobody is watching" not in live and f"kanban resolved {tid} --decision" in live
    assert "never end the conversation" in live.lower() and "Batch independent reads" in live


def test_launch_params_mask_the_prompt_after_the_double_dash(tmp_path: Path) -> None:
    _, live = both_forms(False)
    got = runner.launch_params(live, {}, tmp_path / "p.md")
    assert got["argv"][-2:] == ["--", "<prompt>"] and live[-1] == "PROMPT"


def synced(config_dir: Path, *names: str) -> None:
    """Plugins synced from claude.ai, as 2.1.336 lays them out: `plugins/synced/<uuid>/<name>/`
    beside a `<name>.meta.json` each and a `manifest.json`."""
    folder = config_dir / "plugins" / "synced" / "u1"
    for n in names:
        (folder / n).mkdir(parents=True)
        (folder / f"{n}.meta.json").write_text("{}")
    (folder / "manifest.json").write_text("{}")


def test_p10_synced_plugins_are_switched_off_unless_kept(conn: Any) -> None:
    config_dir = Path.home() / ".claude"
    synced(config_dir, "productivity", "finance")
    off = runner.plugins_off(conn, str(config_dir), "smith")
    assert {k: v for k, v in off.items() if k.endswith("@synced")} == {
        "finance@synced": False,
        "productivity@synced": False,
    }
    store.config_set(conn, "worker.plugin_allowlist", ["finance"])
    off = runner.plugins_off(conn, str(config_dir), "smith")
    assert [k for k in off if k.endswith("@synced")] == ["productivity@synced"]


def test_g5_a_synced_plugin_that_loads_anyway_fails_the_check_unless_kept(
    conn: Any, card: Card, execute: Execute, env: Path, dump: Path
) -> None:
    synced(Path.home() / ".claude", "productivity", "finance")
    run = execute(card(), "init_real")
    assert (
        run["error"] == "role check failed: plugins loaded outside the role: finance, productivity"
    )
    settings = json.loads(flag(dumped(env, run["id"])["argv"], "--settings"))
    assert settings["enabledPlugins"]["productivity@synced"] is False
    store.config_set(conn, "worker.plugin_allowlist", ["finance", "productivity"])
    assert execute(card(), "init_real")["outcome"] != "provision_failed"


def test_g5_an_added_synced_plugin_lifts_a_hold(conn: Any) -> None:
    config_dir = Path.home() / ".claude"
    before = runner.role_fingerprint(conn, str(config_dir))
    synced(config_dir, "productivity")
    assert runner.role_fingerprint(conn, str(config_dir)) != before


def test_account_json_is_the_config_json_claude_prefers_when_present(tmp_path: Path) -> None:
    default, other = Path.home() / ".claude", tmp_path / "other"
    for d in (default, other):
        d.mkdir(exist_ok=True)
    assert runner.account_json(str(default)) == Path.home() / ".claude.json"
    assert runner.account_json(str(other)) == other / ".claude.json"
    for d in (default, other):
        (d / ".config.json").write_text("{}")
    assert runner.account_json(str(default)) == default / ".config.json"
    assert runner.account_json(str(other)) == other / ".config.json"
