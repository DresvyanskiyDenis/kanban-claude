"""The runner: one process per run. It provisions the workspace, supervises Claude, ends the run (RUN)."""

import collections
import contextlib
import hashlib
import json
import os
import queue
import shlex
import shutil
import signal
import sqlite3
import subprocess
import sys
import threading
import time
import traceback
import uuid
from importlib import resources
from pathlib import Path
from string import Template
from typing import IO, Any, NamedTuple

from . import __version__, classify, ghops, gitops, housekeeping, measure, store, validate
from .errors import Error
from .gitops import ProvisionError
from .paths import (
    card_tmp,
    dirs,
    ensure_dir,
    live_dir,
    nudge,
    run_files,
    tmux_socket,
    write_private,
)
from .procs import signal_group, start_time

KILL_GRACE_S = 30
WALL_WAIT_S = 120
QUIET_POLL_S = 5
READER_JOIN_S = 3
INFRA_COOLDOWN_S = 300
INFRA_RETRIES = 3
BILLING_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")
STRIPPED_ENV = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_ENABLE_TODO_TOOLS")
OWN_PLUGIN = "kanban-claude"
PACKAGE_ROOT = Path(__file__).resolve().parents[3]  # the plugin's root in a checkout
BUILTIN_AGENTS = ("Explore", "Plan", "general-purpose", "statusline-setup", "claude")
# a record's `writes`, the floor under `tools.<role>`: a config list cannot give a role a file writer
WRITE_DENIES = {
    "all": (),
    "no-edit": ("Edit", "NotebookEdit"),
    "none": ("Edit", "Write", "NotebookEdit"),
}
# The protocol's own `gh` writes. `--permission-mode auto` classifies a `gh` write as an external
# system write, and `--permission-prompts none` turns that question into a refusal, so a builder
# asked to put the gate evidence or a `Closes` line in its own PR body could not do it and ended
# `blocked/capability` with the work finished. `Bash(gh pr merge:*)` stays in the deny list, which
# outranks an allow: a worker still cannot merge its own PR.
PROTOCOL_RULES = ("Bash(gh pr create:*)", "Bash(gh pr edit:*)", "Bash(gh pr comment:*)")
# mcp-atlassian enforces ENABLED_TOOLS when it lists and when it calls a tool
ATLASSIAN_TOOLS = (
    "jira_get_issue", "jira_search", "jira_get_transitions", "jira_get_project_issues",
    "jira_get_all_projects", "jira_get_link_types", "confluence_search", "confluence_get_page",
    "confluence_get_comments", "jira_create_issue", "jira_update_issue", "jira_add_comment",
    "jira_transition_issue", "jira_create_issue_link", "confluence_create_page",
    "confluence_update_page", "confluence_add_comment",
)  # fmt: skip
# D1, P10: an allowlist, so an agent type the deny list does not name (a user agent) stays out. The
# argument is a JSON list of names: `agent` (user-level), `plugin:agent` or `plugin:*`. agent_id is
# set only inside a subagent, and a helper inherits the role's Agent tool. A PreToolUse hook that
# exits 1 lets the tool run, so any failure to read the list or the event blocks (exit 2).
SPAWN_GUARD = """import json, sys
shown = ""
try:
    names = json.loads(sys.argv[1])
    if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
        raise ValueError(names)
    shown = ", ".join(names)
    e = json.load(sys.stdin)
    a = e["tool_input"]["subagent_type"]
    ok = isinstance(a, str) and "agent_id" not in e and any(
        a == n or (n.endswith(":*") and a.startswith(n[:-1]) and len(a) > len(n) - 1) for n in names
    )
except Exception:
    ok = False
if not ok:
    print("kanban: only the role spawns, and only " + (shown or "no subagent"), file=sys.stderr)
    sys.exit(2)
"""
EOF = object()
Row = sqlite3.Row
# ":" splits: tmux forbids it in a session name, and prints a tab in a format as "_"
LIVE_PANES = "#{session_name}:#{pane_pid}:#{pane_dead}:#{pane_dead_status}:#{pane_dead_signal}"
# tmux's words for a server that is not there; "error connecting to" alone also covers a socket
# it may not open (Permission denied), which is unknown, not gone
NO_SERVER = ("no server running", "(No such file or directory)", "(Connection refused)")
TMUX_SILENT_S = 3600  # a live phase whose tmux has not answered this long fails


class Pane(NamedTuple):
    pid: int
    dead: bool
    status: str  # the exit status, empty when a signal killed it
    signal: str


def session_id(board: str, task: str, role: str) -> str:
    """RUN-04. The seed prefix is fixed so cards imported earlier still resume their sessions."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"hermes-kanban:{board}/{task}/{role}"))


def session_for(conn: sqlite3.Connection, t: Row, role: str) -> str:
    """The card's session for the role: a reset one (R6) if the model ended the derived one."""
    reset = store.state_get(conn, f"session:{t['id']}:{role}")
    return str(reset) if reset else session_id(t["board"], t["id"], role)


def was_resumed(config_dir: str, sid: str) -> bool:
    return any(Path(config_dir).glob(f"projects/*/{sid}.jsonl"))


def is_review(conn: sqlite3.Connection, run: Row) -> bool:
    return bool(run["kind"] == "review" or run["role"] == store.cfg(conn, "dispatch.reviewer"))


def model_effort(conn: sqlite3.Connection, t: Row, run: Row) -> tuple[str, str]:
    """RUN-06: review runs always use the review model; both flags are always passed. The effort
    is the card's own, else `effort.<role>`, else the kind default (`effort.review` for a review,
    which ignores the card's own), else `effort.default`."""
    key = f"effort.{run['role']}"
    role_effort = store.cfg(conn, key) if key in store.DEFAULTS else None
    if is_review(conn, run):
        return store.cfg(conn, "models.review"), role_effort or store.cfg(conn, "effort.review")
    effort = t["reasoning_effort"]
    if effort not in validate.EFFORTS:
        effort = role_effort or store.cfg(conn, "effort.default")
    return t["model_override"] or store.cfg(conn, "models.default"), effort


def advisor_arm(conn: sqlite3.Connection, run: Row) -> str:
    """D1: the advisor arm of this run, `inherit`, `on` or `off`, from `advisor.<role>`. An `ab`
    role is split by a stable hash of role and card (salted, so smith's and warden's arms on one
    card are independent, and a card keeps its arm across reruns)."""
    key = f"advisor.{run['role']}"
    policy = store.cfg(conn, key) if key in store.DEFAULTS else "inherit"
    if policy != "ab":
        return str(policy)
    digest = hashlib.sha256(f"{run['role']}:{run['task_id']}".encode()).digest()
    return "off" if digest[0] & 1 else "on"


def json_section(path: Path, key: str) -> dict[str, Any]:
    try:
        section = json.loads(path.read_text()).get(key)
    except (OSError, ValueError, AttributeError):
        return {}
    return section if isinstance(section, dict) else {}


def plugin_mismatch(config_dir: str) -> str | None:
    """A version of kanban-claude the account has installed, when none of its installs is this
    runtime's: a worker there loads roles and skills written for another daemon and CLI. None when
    one matches, or when the listing is missing or names no install (a `--plugin-dir` checkout)."""
    path = Path(config_dir).expanduser() / "plugins" / "installed_plugins.json"
    found = {
        str(e["version"])
        for key, entries in json_section(path, "plugins").items()
        if key.partition("@")[0] == OWN_PLUGIN and isinstance(entries, list)
        for e in entries
        if isinstance(e, dict) and e.get("version")
    }
    # shortcut: one matching install counts as a match, since which of a user and a project install
    # a worker loads is not known here; narrow it to the card's project if a stale one slips through
    return None if not found or __version__ in found else max(found)


def installed(config_dir: str) -> dict[str, list[dict[str, Any]]]:
    """The entries of the account's `installed_plugins.json` by plugin id; none without a config dir."""
    if not config_dir:
        return {}
    listing = Path(config_dir).expanduser() / "plugins" / "installed_plugins.json"
    return {
        key: [e for e in entries if isinstance(e, dict) and e.get("installPath")]
        for key, entries in json_section(listing, "plugins").items()
        if isinstance(entries, list)
    }


def synced_plugins(config_dir: str) -> list[str]:
    """The plugins synced from claude.ai: the `plugins/synced/<uuid>/<name>/` folders. They have no
    install entry and load as `<name>@synced`."""
    if not config_dir:
        return []
    folder = Path(config_dir).expanduser() / "plugins" / "synced"
    return sorted({p.name for p in folder.glob("*/*") if p.is_dir()})


def plugin_root(entries: dict[str, list[dict[str, Any]]], plugin: str) -> Path | None:
    """P10: the `installPath` of the plugin's user-scope entry, matched by name; None without one.
    An entry whose `installPath` is gone is skipped. kanban-claude alone falls back to an install
    of this version, then to its package root, so a project-scope install and a `--plugin-dir`
    checkout keep working."""
    name = plugin.partition("@")[0]
    mine = [
        e
        for key, found in entries.items()
        if key.partition("@")[0] == name
        for e in found
        if Path(e["installPath"]).is_dir()
    ]
    if name == OWN_PLUGIN:
        mine.sort(key=lambda e: (str(e.get("version")) != __version__, e.get("scope") != "user"))
        return Path(mine[0]["installPath"]) if mine else PACKAGE_ROOT
    user = [e for e in mine if e.get("scope") == "user"]
    return Path(user[0]["installPath"]) if user else None


def manifest_deps(root: Path) -> list[str]:
    """The `dependencies` a plugin's manifest declares."""
    try:
        deps = json.loads((root / ".claude-plugin" / "plugin.json").read_text()).get("dependencies")
    except (OSError, ValueError, AttributeError):
        return []
    return [d for d in deps if isinstance(d, str)] if isinstance(deps, list) else []


def role_plugins(entries: dict[str, list[dict[str, Any]]], role: str) -> dict[str, Path | None]:
    """P10: the plugins a run of the role keeps: kanban-claude (N10), the record's `plugins` and,
    transitively, the `dependencies` their manifests declare; each with its root, keyed by the id
    first named for it (one per plugin name)."""
    todo = [OWN_PLUGIN, *(store.ROLES[role]["plugins"] if role in store.ROLES else [])]
    found: dict[str, Path | None] = {}
    names: set[str] = set()
    while todo:
        pid = todo.pop(0)
        if pid.partition("@")[0] not in names:
            names.add(pid.partition("@")[0])
            found[pid] = root = plugin_root(entries, pid)
            todo += manifest_deps(root) if root else []
    return found


def keep_set(conn: sqlite3.Connection, config_dir: str, role: str) -> set[str]:
    """P10: the names of the plugins a run of the role loads: its own and `worker.plugin_allowlist`."""
    allow = {p.partition("@")[0] for p in store.cfg(conn, "worker.plugin_allowlist")}
    return {p.partition("@")[0] for p in role_plugins(installed(config_dir), role)} | allow


def plugins_off(conn: sqlite3.Connection, config_dir: str, role: str = "") -> dict[str, bool]:
    """P10: every plugin the account has installed (any scope) or its settings enable is switched
    off for the run, but the keep-set, which is switched on; the built-in tips plugin stays off. A
    plugin synced from claude.ai is switched off unless kept; a kept one keeps its default, on."""
    keep = keep_set(conn, config_dir, role)
    enabled = (
        json_section(Path(config_dir).expanduser() / "settings.json", "enabledPlugins")
        if config_dir
        else {}
    )
    ids = [*installed(config_dir), *(k for k, v in enabled.items() if v)]
    return {
        **{k: k.partition("@")[0] in keep for k in ids},
        **{f"{n}@synced": False for n in synced_plugins(config_dir) if n not in keep},
        "cc-plugin-you-should-know@builtin": False,
    }


def user_skills(config_dir: str) -> list[str]:
    """The account's user-level skills: each folder in `skills/` but dot-folders (`.trash`) and
    `synced`, whose `<id>/<name>/` folders are the claude.ai-synced skills (`anthropic-skills:`)."""
    folder = Path(config_dir).expanduser() / "skills"
    if not config_dir or not folder.is_dir():
        return []
    own = {
        p.name for p in folder.iterdir() if p.is_dir() and p.name[0] != "." and p.name != "synced"
    }
    return sorted(own | {p.parent.name for p in folder.glob("synced/*/*/SKILL.md")})


def skills_off(config_dir: str, role: str, workspace: Path | None = None) -> dict[str, str]:
    """R11: `skillOverrides` turning off every user-level skill the role's record does not keep.
    A bare name hides every non-plugin skill of that name, so one the card's working directory
    ships in `.claude/skills/` stays on: the product owns it."""
    if role not in store.ROLES:
        return {}
    return {
        s: "off"
        for s in user_skills(config_dir)
        if s not in store.ROLES[role]["skills"]
        and not (workspace and (workspace / ".claude" / "skills" / s).is_dir())
    }


def helper_allows(helpers: list[str], agent: str) -> bool:
    """The spawn guard's rule: a helper names the agent, or is `<plugin>:*` for one of its agents."""
    return any(
        agent == h or (h.endswith(":*") and agent.startswith(h[:-1]) and len(agent) > len(h) - 1)
        for h in helpers
    )


def role_denies(role: str, config_dir: str = "") -> list[str]:
    """D1, P10: a role may spawn only its helpers, and its record's `writes` sets the file-write
    denies. No role comments on an issue: under the owner's token that comment would answer the
    card's question. A record with no helpers gets no `Agent(...)` denies: its guard refuses all."""
    deny = ["Bash(gh issue comment:*)"]
    if role not in store.ROLES:
        return deny
    rec = store.ROLES[role]
    deny += WRITE_DENIES[rec["writes"]]
    if rec["helpers"]:
        roots = role_plugins(installed(config_dir), role)
        own = sorted(
            f"{pid.partition('@')[0]}:{f.stem}"
            for pid, root in roots.items()
            if root
            for f in (root / "agents").glob("*.md")
        )
        deny += [
            f"Agent({a})" for a in (*BUILTIN_AGENTS, *own) if not helper_allows(rec["helpers"], a)
        ]
    return deny


def settings_json(
    home: Path,
    rules: list[str],
    role: str = "",
    off: dict[str, bool] | None = None,
    *,
    live_run_id: int | None = None,
    config_dir: str = "",
    workspace: Path | None = None,
) -> str:
    """RUN-06: guard rails, the role's denies, the protocol's own writes, the active grants, the
    plugin switches and the user-level skills turned off (R11). A live run also stamps the end of
    every turn and a `/clear` (`live/<run>.*`), which the runner's poll reads."""
    deny = [
        "Bash(git push --force:*)", "Bash(git push -f:*)", "Bash(gh pr merge:*)",
        "Bash(kanban grant:*)", f"Edit(/{home}/**)", *role_denies(role, config_dir),
    ]  # fmt: skip
    plugins = off or {"cc-plugin-you-should-know@builtin": False}
    helpers = store.ROLES[role]["helpers"] if role in store.ROLES else []
    # -I: the hook runs in the workspace, and `-c` would put it first on sys.path
    guard = shlex.join([sys.executable, "-I", "-c", SPAWN_GUARD, json.dumps(helpers)])
    hooks: dict[str, Any] = {
        "PreToolUse": [{"matcher": "Agent|Task", "hooks": [{"type": "command", "command": guard}]}]
    }
    if live_run_id is not None:
        stamp = home / "live" / str(live_run_id)

        def touch(suffix: str) -> list[dict[str, str]]:
            return [{"type": "command", "command": shlex.join(["touch", f"{stamp}.{suffix}"])}]

        hooks["Stop"] = [{"hooks": touch("stop")}]
        hooks["SessionStart"] = [{"matcher": "clear", "hooks": touch("clear")}]
    out: dict[str, Any] = {
        "permissions": {"deny": deny, "allow": [*PROTOCOL_RULES, *rules]},
        "enabledPlugins": plugins,
        "hooks": hooks,
        # no role run fetches the owner's claude.ai connectors, whatever --strict-mcp-config covers
        "disableClaudeAiConnectors": True,
    }
    if role in store.ROLES:
        out["skillOverrides"] = skills_off(config_dir, role, workspace)
    return json.dumps(out)


def role_mcp(config_dir: str, role: str) -> Path | None:
    """The record's own MCP file, relative to the root of the plugin that ships its agent."""
    rec = store.ROLES.get(role)
    if not rec or not rec["mcp"]:
        return None
    root = plugin_root(installed(config_dir), rec["agent"].partition(":")[0])
    return root / rec["mcp"] if root else None


def role_problem(config_dir: str, role: str) -> str | None:
    """What keeps a run of the role from starting as its record says: a plugin the record names
    with no user-scope install, or a missing MCP file. None when nothing does."""
    rec = store.ROLES.get(role)
    if not rec:
        return None
    entries = installed(config_dir)
    for pid in rec["plugins"]:
        root = plugin_root(entries, pid)
        if not root or not root.is_dir():
            return (
                f"{pid}, a plugin of the {role} role, has no user-scope install in {config_dir}; "
                f"run: claude plugin install {pid} --scope user"
            )
    path = role_mcp(config_dir, role)
    if rec["mcp"] and (not path or not path.is_file()):
        return f"the {role} role's MCP file {path or rec['mcp']} is missing"
    return None


def claude_bin(conn: sqlite3.Connection) -> str:
    """The `claude` the runner launches."""
    return store.cfg(conn, "claude.bin") or shutil.which("claude") or "claude"


def role_fingerprint(conn: sqlite3.Connection, config_dir: str) -> str:
    """G5: what a failed init check depends on: the install listing, the user-level skills, this
    version, `worker.plugin_allowlist`, the resolved `claude` binary, which an update moves, and
    the plugins synced from claude.ai.
    A change lets one run of the role try again."""
    listing = Path(config_dir).expanduser() / "plugins" / "installed_plugins.json"
    try:
        data = listing.read_bytes()
    except OSError:
        data = b""
    binary = os.path.realpath(shutil.which(claude_bin(conn)) or claude_bin(conn))
    allow = store.cfg(conn, "worker.plugin_allowlist")
    tail = json.dumps(
        [user_skills(config_dir), __version__, sorted(allow), binary, synced_plugins(config_dir)]
    ).encode()
    return hashlib.sha256(data + b"\0" + tail).hexdigest()[:16]


def init_problem(
    conn: sqlite3.Connection,
    config_dir: str,
    role: str,
    ev: dict[str, Any],
    workspace: Path | None = None,
) -> str | None:
    """G5: how the plugins and user-level skills of the init event differ from the role's record,
    or None. A plugin with no install entry and not synced from claude.ai is a built-in of the
    harness (`@builtin`) and is ignored; kanban-claude counts wherever it loaded from. A kept plugin that is not installed is not expected. A skill
    turned off leaks as its bare name or as `<prefix>:<name>` where the prefix is no plugin's name
    (`anthropic-skills:` for the claude.ai-synced ones)."""
    names = {k.partition("@")[0] for k in installed(config_dir)} | {OWN_PLUGIN}
    names |= set(synced_plugins(config_dir))
    listed = ev["plugins"] if isinstance(ev.get("plugins"), list) else []
    given = [p.get("name") if isinstance(p, dict) else p for p in listed]
    parts = []
    if isinstance(ev.get("plugins"), list):
        loaded = {n for n in given if isinstance(n, str)} & names
        want = keep_set(conn, config_dir, role) & names
        if extra := sorted(loaded - want):
            parts.append(f"plugins loaded outside the role: {', '.join(extra)}")
        if missing := sorted(want - loaded):
            parts.append(f"plugins of the role not loaded: {', '.join(missing)}")
    if isinstance(ev.get("skills"), list):
        off, plugins = skills_off(config_dir, role, workspace), names | set(given)
        leaked = sorted(
            s
            for s in {s for s in ev["skills"] if isinstance(s, str)}
            if s in off or (s.partition(":")[0] not in plugins and s.partition(":")[2] in off)
        )
        if leaked:
            parts.append(f"user-level skills turned off but loaded: {', '.join(leaked)}")
    return "; ".join(parts) or None


def account_json(config_dir: str) -> Path:
    """The account's global config, where Claude keeps it: the directory's `.config.json` when it
    exists (Claude prefers that older name), else `.claude.json` beside Claude's own default
    directory, else inside the directory."""
    base, home = Path(config_dir).expanduser(), Path.home()
    if (base / ".config.json").is_file():
        return base / ".config.json"
    return (
        home / ".claude.json"
        if base.resolve() == (home / ".claude").resolve()
        else base / ".claude.json"
    )


def mcp_config(
    conn: sqlite3.Connection, role: str, workspace: Path, config_dir: str
) -> dict[str, Any]:
    """P2-1 step 2, for `--strict-mcp-config`: the role's own servers plus the allowlisted ones,
    copied from the account's `.claude.json` (user scope), else from the repo's `.mcp.json`."""
    user = json_section(account_json(config_dir), "mcpServers")
    # a repo's .mcp.json is untrusted: it supplies only a name the account does not define
    known = {**json_section(workspace / ".mcp.json", "mcpServers"), **user}
    # a role's own server is its alone, and such a role gets nothing else
    own = store.ROLES[role]["servers"] if role in store.ROLES else []
    owned = {s for rec in store.ROLES.values() for s in rec["servers"]}
    shared = [n for n in store.cfg(conn, "worker.mcp_allowlist") if n not in owned]
    servers = {n: known[n] for n in (*([] if own else shared), *own) if n in known}
    if "atlassian" in servers:
        entry = servers["atlassian"]
        env = {**entry.get("env", {}), "ENABLED_TOOLS": ",".join(ATLASSIAN_TOOLS)}
        servers["atlassian"] = {**entry, "env": env}
    path = role_mcp(config_dir, role)
    return {"mcpServers": {**servers, **(json_section(path, "mcpServers") if path else {})}}


def base_env(conn: sqlite3.Connection) -> dict[str, str]:
    """RUN-07: the daemon's environment minus Claude's own markers and, unless the owner lists
    them, the variables that would move the worker onto metered API billing. Nothing else."""
    drop = {*STRIPPED_ENV, *BILLING_ENV} - set(store.cfg(conn, "worker.env_passthrough"))
    drop.add("KANBAN_BUILDER")  # only `worker_env` sets it, from the record
    return {k: v for k, v in os.environ.items() if k not in drop}


def with_config_dir(env: dict[str, str], config_dir: str) -> dict[str, str]:
    """RUN-07: Claude's own default directory is left unset. On macOS the login keychain entry
    of an explicitly set `CLAUDE_CONFIG_DIR` is keyed by that path, so naming `~/.claude` loses the login."""
    env = {k: v for k, v in env.items() if k != "CLAUDE_CONFIG_DIR"}
    if Path(config_dir).expanduser().resolve() != (Path.home() / ".claude").resolve():
        env["CLAUDE_CONFIG_DIR"] = config_dir
    return env


def worker_env(
    conn: sqlite3.Connection,
    t: Row,
    run_id: int,
    workspace: Path,
    config_dir: str,
    advisor: str = "inherit",
    *,
    builder: bool = False,
) -> dict[str, str]:
    env = with_config_dir(base_env(conn), config_dir)
    exe = shutil.which("kanban")
    env["PATH"] = os.pathsep.join(
        [str(Path(exe).parent if exe else Path(sys.executable).parent), env.get("PATH", "")]
    )
    d = dirs()
    env.update(
        CLAUDE_CODE_WEB_FETCH_AGENT="0", CLAUDE_SKIP_SOUL="1", KANBAN_TASK=t["id"],
        KANBAN_BOARD=t["board"], KANBAN_RUN_ID=str(run_id), KANBAN_WORKSPACE=str(workspace),
        KANBAN_HOME=str(d.home), KANBAN_WORK=str(d.work), TMPDIR=str(card_tmp(t["id"])),
        # claude's Bash default of 120 s would cut `kanban wait-ci` (up to 540 s) off, and the
        # default alone stays capped at claude's own 600 s: the max has to rise with it
        BASH_DEFAULT_TIMEOUT_MS=str(store.BASH_CAP_MS), BASH_MAX_TIMEOUT_MS=str(store.BASH_CAP_MS),
        # `-p` otherwise stops background tasks 10 min after the last turn and exits 0 (a
        # protocol_violation); 0 waits for them, and worker.stall_s ends one that hangs
        CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS="0",
    )  # fmt: skip
    if t["workspace_kind"] != "scratch" and (host := origin_host(workspace)):
        env.setdefault("GH_HOST", host)
    if builder:  # N10: the lint hook lints a builder's edits, its helpers' too
        env["KANBAN_BUILDER"] = "1"
    if advisor == "off":
        env["CLAUDE_CODE_DISABLE_ADVISOR_TOOL"] = "1"
    elif advisor == "on":  # an explicit arm, also against a daemon started with the switch set
        env.pop("CLAUDE_CODE_DISABLE_ADVISOR_TOOL", None)
    return env


def origin_host(workspace: Path) -> str | None:
    """The host of the workspace's origin when it is not github.com: `gh` in a worker would
    otherwise go to github.com (the daemon always passes `-R HOST/OWNER/REPO`)."""
    url = gitops.origin_url(workspace)
    try:
        host = gitops.repo_slug(url).split("/")[0] if url else None
    except Error:
        return None
    return None if host == "github.com" else host


def login_command(env: dict[str, str]) -> str:
    """What the owner types to log in the account that `env` selects."""
    if "CLAUDE_CONFIG_DIR" in env:
        return f"CLAUDE_CONFIG_DIR={env['CLAUDE_CONFIG_DIR']} claude /login"
    return "claude /login"


def probe_claude(conn: sqlite3.Connection, config_dir: str) -> dict[str, Any]:
    """One cheap `claude -p` under the account's own login; its parsed JSON result."""
    env = with_config_dir(base_env(conn), config_dir)
    claude = claude_bin(conn)
    p = subprocess.run(
        [claude, "-p", "ok", "--model", "haiku", "--effort", "low", "--tools", "",
         "--max-turns", "1", "--output-format", "json"],
        capture_output=True, text=True, env=env, timeout=120, stdin=subprocess.DEVNULL,
    )  # fmt: skip
    out: dict[str, Any] = json.loads(p.stdout)
    return out


def auth_probe(conn: sqlite3.Connection, config_dir: str) -> str | None:
    """OBS-03: None when the login passes, else why not: only a login failure counts as one;
    a probe that could not run says so."""
    try:
        out = probe_claude(conn, config_dir)
        line = classify.first_line(out)
        if out.get("api_error_status") not in (401, 403) and not classify.AUTH_RE.match(line):
            return None
    except (OSError, subprocess.TimeoutExpired, ValueError, AttributeError) as e:
        return f"probe failed: {e}"
    env = with_config_dir(base_env(conn), config_dir)
    return f"login failed ({line or out.get('api_error_status')}); run: {login_command(env)}"


def api_probe(conn: sqlite3.Connection, config_dir: str) -> str | None:
    """None when a model call goes through (API reachable, login good), else why not."""
    try:
        out = probe_claude(conn, config_dir)
        if not out.get("is_error"):
            return None
        return classify.first_line(out) or f"api error {out.get('api_error_status')}"
    except (OSError, subprocess.TimeoutExpired, ValueError, AttributeError) as e:
        return f"probe failed: {e}"


def skill_exists(config_dir: str, name: str) -> bool:
    plugin, _, skill = name.rpartition(":")
    base = Path(config_dir)
    if not plugin:
        return (base / "skills" / skill / "SKILL.md").is_file()
    return any(base.glob(f"plugins/cache/*/{plugin}/*/skills/{skill}/SKILL.md"))


def build_prompt(
    conn: sqlite3.Connection,
    t: Row,
    workspace: Path,
    config_dir: str,
    resumed: bool,
    review: bool,
    *,
    live: bool = False,
) -> str:
    """RUN-05: the protocol with the terminal calls of the run kind, and the card's skills that
    exist here. Grants are not repeated: `kanban context` lists them, also those added later.
    In a live run the owner is watching, so `live.md` replaces the rule that says nobody is."""

    def prompt(name: str) -> str:
        return resources.files("kanban_claude").joinpath("prompts", name).read_text()

    rules = prompt("rules.md")
    if live:
        rules = "".join(
            prompt("live.md") if line.startswith("Nobody is watching this run.") else line
            for line in rules.splitlines(keepends=True)
        )
    text = (
        prompt("resume.md" if resumed else "protocol.md")
        .replace(
            "$TERMINALS", prompt("terminals-review.md" if review else "terminals-work.md").rstrip()
        )
        .replace("$RULES", rules)
    )
    out = Template(text).safe_substitute(
        KANBAN_TASK=t["id"], KANBAN_BOARD=t["board"], KANBAN_WORKSPACE=str(workspace)
    )
    skills = [s for s in json.loads(t["skills"]) if skill_exists(config_dir, s)]
    if skills:
        out += f"Load and follow these skills for this card: {', '.join(skills)}.\n"
    return out


def build_argv(
    claude: str, prompt: str, role: str, task: str, model: str, effort: str, settings: str,
    turns: int | None, sid: str, resumed: bool, mcp: str, tools: list[str], *, live: bool = False,
) -> list[str]:  # fmt: skip
    """Both forms of a run's argv, so they cannot drift. The live form is interactive under Remote
    Control: no `-p` or stream flags, permission prompts reach the app (D4), and the prompt goes last
    after `--`, since `--tools` and `--mcp-config` would read it as one of their values."""
    head = [] if live else ["-p", prompt]
    prompts = [] if live else ["--permission-prompts", "none"]
    stream = [] if live else ["--output-format", "stream-json", "--verbose"]
    name = (
        ["--remote-control", live_name(task, role)] if live else ["--name", f"kanban {task} {role}"]
    )
    argv = [
        claude, *head, "--agent", store.ROLES[role]["agent"], "--model", model,
        "--effort", effort, "--permission-mode", "auto", *prompts,
        "--settings", settings, "--strict-mcp-config", "--mcp-config", mcp,
        *stream, "--no-chrome", *name,
        "--tools", ",".join([*tools, "SendUserFile"] if live else tools),
    ]  # fmt: skip
    if turns and not live:
        argv += ["--max-turns", str(turns)]
    # a resume keeps the recorded system prompt unless told not to (probe 10)
    argv += (
        ["--resume", sid, "--system-prompt-snapshot", "off"] if resumed else ["--session-id", sid]
    )
    return [*argv, "--", prompt] if live else argv


def live_name(task: str, role: str) -> str:
    """The Remote Control session the owner opens in the Claude app."""
    return f"kanban live {task} {role}"


class TmuxUnknown(Exception):
    """tmux did not answer, so a pane's state is unknown for now: never read as "gone"."""


def tmux(*args: str) -> "subprocess.CompletedProcess[str]":
    """This home's own tmux server, apart from the owner's and other homes'. `-f /dev/null`: the
    user's tmux.conf (a resurrect or continuum plugin restoring saved sessions) never loads here."""
    return subprocess.run(
        ["tmux", "-f", os.devnull, "-L", tmux_socket(), *args],
        capture_output=True, text=True, timeout=30, check=False,
    )  # fmt: skip


def live_session(run_id: int) -> str:
    return f"kanban-live-{run_id}"


def panes() -> dict[int, Pane]:
    """The live panes on this home's server, by run id. Every pane is listed and matched by name:
    tmux's own target lookup falls back to a prefix (`kanban-live-1` finds `kanban-live-12`).
    A server that is not running has none; any other failure raises TmuxUnknown."""
    try:
        p = tmux("list-panes", "-a", "-F", LIVE_PANES)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise TmuxUnknown(str(e)) from e
    if p.returncode:
        if any(words in p.stderr for words in NO_SERVER):
            return {}
        raise TmuxUnknown(p.stderr.strip() or f"tmux exited {p.returncode}")
    found = {}
    for line in p.stdout.splitlines():
        fields = line.split(":")
        if len(fields) != 5:
            continue
        name, pid, dead, status, sig = fields
        run_id = name.removeprefix("kanban-live-")
        if name.startswith("kanban-live-") and run_id.isdigit() and pid.isdigit():
            found[int(run_id)] = Pane(int(pid), dead == "1", status, sig)
    return found


def pane(run_id: int) -> Pane | None:
    """A live run's pane, or None when its session is gone; TmuxUnknown when tmux did not say."""
    return panes().get(run_id)


def end_live(run_id: int) -> None:
    """Kill a live run's tmux session and delete its launch file and stamps."""
    with contextlib.suppress(OSError, subprocess.TimeoutExpired):
        tmux("kill-session", "-t", f"={live_session(run_id)}")
    drop_live_files(run_id)


def reused(pid: int | None, started: int | None) -> bool:
    """claude's recorded pid now names another process: its start time differs. No process at
    the pid is not reuse: what claude started may still run in its group."""
    try:
        found = start_time(pid) if pid else None
    except OSError:  # `ps` failed: not known to be reused
        return False
    return found is not None and started is not None and abs(found - started) > 1


def drop_live_files(run_id: int) -> None:
    for suffix in ("launch", "stop", "clear"):
        (live_dir() / f"{run_id}.{suffix}").unlink(missing_ok=True)


def trust_root(t: Row) -> Path:
    path = Path(t["workspace_path"])
    return gitops.toplevel(path) or path.resolve()


def trusted(config_dir: str, root: Path) -> bool:
    """Owner step 10: claude was opened once in the repo root and its trust dialog accepted (that
    covers the card worktrees inside it, probe 2); an interactive claude elsewhere waits on the dialog."""
    project = json_section(account_json(config_dir), "projects").get(str(root))
    return isinstance(project, dict) and project.get("hasTrustDialogAccepted") is True


def mtime_ns(path: Path) -> int | None:
    try:
        return path.stat().st_mtime_ns
    except FileNotFoundError:
        return None


def launch_params(argv: list[str], env: dict[str, str], prompt_path: Path) -> dict[str, Any]:
    """How a run was launched, for `task_runs.params`: the argv without the prompt text (it is in
    the file), and only the env keys the runner sets itself."""
    shown = [*argv]
    shown[shown.index("-p") + 1 if "-p" in shown else -1] = "<prompt>"
    return {
        "argv": shown,
        "env": {k: env[k] for k in measure.PARAM_ENV if k in env},
        "prompt_path": str(prompt_path),
    }


def run_line(run: Row) -> str:
    """RUN-14."""
    secs = (run["ended_at"] or int(time.time())) - run["started_at"]
    model, effort = run["model"] or "-", run["effort"] or "-"
    exit_code = "-" if run["claude_exit_code"] is None else run["claude_exit_code"]
    return (
        f"[run] {run['role']} · {model}/{effort} · {run['outcome']} · "
        f"exit {exit_code} · {run['num_turns'] or 0} turns · {secs}s · "
        f"${run['cost_usd'] or 0:.2f} · {(run['session_id'] or '-')[:8]}"
    )


class Runner:
    def __init__(self, conn: sqlite3.Connection, run_id: int) -> None:
        self.conn = conn
        self.run_id = run_id
        self.stream = classify.Stream()
        self.measure = measure.Measure()
        self.q: queue.SimpleQueue[object] = queue.SimpleQueue()
        self.tail: collections.deque[str] = collections.deque(maxlen=40)
        self.proc: subprocess.Popen[str] | None = None
        self.sidecar: IO[str] | None = None
        self.config_dir = ""
        self.live = False
        self.signalled = False
        self.timed_out = False
        self.stalled = False
        self.stall_s = 0
        self.progress_at = 0.0
        self.bg_tasks = False
        self.api_retrying = False
        self.killed = False
        self.eof = False
        self.term_at: float | None = None
        self.silence_at: float | None = None
        self.reap_at: float | None = None
        self.init_diff: str | None = None
        self.fingerprint = ""
        self.workspace: Path | None = None

    def row(self) -> Row:
        row: Row = self.conn.execute(
            "SELECT * FROM task_runs WHERE id = ?", (self.run_id,)
        ).fetchone()
        return row

    def task(self) -> Row:
        return store.get_task(self.conn, self.row()["task_id"])

    def go(self) -> int:
        run = self.row()
        t = self.task()
        self.live = store.is_live(run)
        self.config_dir = run["config_dir"] or store.effective_config_dir(
            self.conn, store.get_board(self.conn, t["board"])
        )
        if not self.register(run, t):
            return 0
        signal.signal(signal.SIGTERM, self.on_signal)
        signal.signal(signal.SIGINT, self.on_signal)
        signal.signal(signal.SIGHUP, self.on_signal)
        if self.account_blocked():
            return 0
        # G5: taken before claude starts, so a change made while it runs lifts the hold
        self.fingerprint = role_fingerprint(self.conn, self.config_dir)
        problem = role_problem(self.config_dir, run["role"])
        if problem and not self.live:  # a live phase parks instead (`end`)
            self.fail_role_check(problem)
            return 0
        try:
            if problem:
                raise ProvisionError(problem)
            workspace = self.provision(t)
        except ProvisionError as e:
            print(f"[kanban] provision failed: {e}", flush=True)
            fields = {"metadata": store.dumps({"infrastructure": True})} if e.infra else None
            streak = store.infra_streak(self.conn, t["id"], self.run_id, INFRA_RETRIES)
            self.end(
                "provision_failed", error=str(e), counted=not e.infra or streak >= INFRA_RETRIES,
                run_fields=fields, retry_after=int(time.time()) + INFRA_COOLDOWN_S if e.infra else None,
            )  # fmt: skip
            return 0
        if self.signalled or self.row()["status"] != "running":
            self.end("interrupted", error="stopped before claude started")
            return 0
        try:
            return self.launch(t, workspace)
        finally:
            self.mcp_path().unlink(missing_ok=True)

    def mcp_path(self) -> Path:
        """The run's MCP config: it holds the allowlisted servers' credentials, so it is private
        and `go` removes it when the run ends."""
        return Path(self.row()["log_path"]).with_suffix(".mcp.json")

    def on_signal(self, signum: int, frame: object) -> None:
        self.signalled = True
        self.q.put(None)

    def register(self, run: Row, t: Row) -> bool:
        """RUN-01 step 1: the runner is the only writer of its pid."""
        log, stream = run_files(t["board"], t["id"], run["n"])
        pid = os.getpid()
        started = start_time(pid) or int(time.time())
        with store.tx(self.conn):
            cur = self.conn.execute(
                "UPDATE task_runs SET runner_pid = ?, runner_started = ?, log_path = ?, stream_path = ? "
                "WHERE id = ? AND status = 'running' AND runner_pid IS NULL",
                (pid, started, str(log), None if self.live else str(stream), self.run_id),
            )
            if cur.rowcount == 1:
                store.event(self.conn, t, "runner_registered", "runner", {"pid": pid}, self.run_id)
        return cur.rowcount == 1

    def account_blocked(self) -> bool:
        """RUN-03: the dispatcher's gate, closed again between claim and start."""
        acct = store.account_get(self.conn, self.config_dir)
        ts = int(time.time())
        until = max(acct.get("hard_until") or 0, acct.get("soft_until") or 0)
        if until > ts:
            self.end("quota", error=f"the account is held until {until}", retry_after=until)
            return True
        if acct.get("auth_paused"):
            self.end("auth_lost", error="the account's login is paused; run: kanban resume")
            return True
        return False

    def provision(self, t: Row) -> Path:
        kind, path = t["workspace_kind"], t["workspace_path"]
        if kind == "scratch":
            return ensure_dir(Path(path))
        if not path or not Path(path).is_dir():
            raise ProvisionError(f"workspace {path} is not a directory")
        if kind == "dir":
            return Path(path)
        if not t["branch_name"]:
            raise ProvisionError("a worktree card needs a branch")
        base = t["base_branch"] or ghops.default_branch(path)
        if not base:
            raise ProvisionError(f"cannot find the default branch of {path}; pass --base")
        wt = gitops.provision(path, t["id"], t["branch_name"], base)
        with store.tx(self.conn):
            self.conn.execute("UPDATE tasks SET worktree_state = 'active' WHERE id = ?", (t["id"],))
        return wt

    def launch(self, t: Row, workspace: Path) -> int:
        run = self.row()
        self.workspace = workspace
        if self.live and not trusted(self.config_dir, root := trust_root(t)):
            self.end(
                "live_failed",
                error=f"{root} is not trusted: open claude there once and accept the trust dialog",
            )
            return 0
        model, effort = model_effort(self.conn, t, run)
        sid = session_for(self.conn, t, run["role"])
        resumed = was_resumed(self.config_dir, sid)
        rules = [
            r
            for g in store.grants_list(self.conn, t["id"])
            if not g["revoked_at"]
            for r in g["rules"]
        ]
        mcp = self.mcp_path()
        ensure_dir(mcp.parent)
        fd = os.open(mcp, os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(mcp_config(self.conn, run["role"], workspace, self.config_dir), f)
        prompt = build_prompt(
            self.conn, t, workspace, self.config_dir, resumed, is_review(self.conn, run),
            live=self.live,
        )  # fmt: skip
        arm = advisor_arm(self.conn, run)
        argv = build_argv(
            claude_bin(self.conn), prompt,
            run["role"], t["id"],
            model, effort,
            settings_json(
                dirs().home, rules, run["role"], plugins_off(self.conn, self.config_dir, run["role"]),
                live_run_id=self.run_id if self.live else None, config_dir=self.config_dir,
                workspace=workspace,
            ),
            store.cfg(self.conn, "worker.max_turns"), sid, resumed, str(mcp),
            store.cfg(self.conn, f"tools.{run['role']}"), live=self.live,
        )  # fmt: skip
        env = worker_env(
            self.conn, t, self.run_id, workspace, self.config_dir, arm,
            builder=store.is_builder(run["role"]),
        )  # fmt: skip
        prompt_path = Path(run["log_path"]).with_suffix(".prompt.md")
        write_private(prompt_path, prompt.encode())
        with store.tx(self.conn):
            self.conn.execute(
                "UPDATE task_runs SET session_id = ?, resumed = ?, model = ?, effort = ?, "
                "config_dir = ?, advisor = ?, params = ? WHERE id = ?",
                (
                    sid,
                    int(resumed),
                    model,
                    effort,
                    self.config_dir,
                    arm,
                    store.dumps(launch_params(argv, env, prompt_path)),
                    self.run_id,
                ),
            )
        if self.live:
            return self.launch_live(t, workspace, argv, env)
        print(
            f"[kanban] {run['role']} {t['id']} model={model} effort={effort} session={sid} "
            f"resume={resumed} cwd={workspace} stream={run['stream_path']}",
            flush=True,
        )
        if store.cfg(self.conn, "worker.keep_awake") and shutil.which("caffeinate"):
            with contextlib.suppress(OSError):
                subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])  # noqa: S603
        ensure_dir(Path(run["stream_path"]).parent)
        ensure_dir(card_tmp(t["id"]))
        fd = os.open(run["stream_path"], os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
        try:
            self.proc = subprocess.Popen(
                argv, cwd=workspace, env=env,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                process_group=0, text=True, errors="replace", bufsize=1,
            )  # fmt: skip
        except OSError as e:
            os.close(fd)
            self.end("crashed", error=f"cannot start claude: {e}")
            return 1
        self.sidecar = os.fdopen(fd, "a")
        started = start_time(self.proc.pid) or int(time.time())
        with store.tx(self.conn):
            self.conn.execute(
                "UPDATE task_runs SET claude_pid = ?, claude_started = ? WHERE id = ?",
                (self.proc.pid, started, self.run_id),
            )
        self.stall_s = store.cfg(self.conn, "worker.stall_s")
        self.progress_at = time.monotonic()
        self.supervise(time.monotonic() + (run["max_runtime_seconds"] or store.TRIAGE_RUNTIME_S))
        if self.init_diff:
            self.fail_role_check(self.init_diff)
        else:
            self.finish()
        return 0

    # --- the live phase -------------------------------------------------------------------------

    def launch_live(self, t: Row, workspace: Path, argv: list[str], env: dict[str, str]) -> int:
        """Claude interactive under Remote Control, in a tmux session with `remain-on-exit` on, so
        the poll can read its exit status. The argv and env go through a 0600 file (`live_exec`)."""
        role = self.row()["role"]
        launch = ensure_dir(live_dir()) / f"{self.run_id}.launch"
        # the cwd travels in the file: tmux reads `-c` as a format, so `#(...)` in a path would run
        launch_data = {"argv": argv, "env": {**env, "TERM": "tmux-256color"}, "cwd": str(workspace)}
        write_private(launch, json.dumps(launch_data).encode())
        ensure_dir(card_tmp(t["id"]))
        try:
            p = tmux(
                "start-server", ";", "set-option", "-wg", "remain-on-exit", "on", ";",
                "new-session", "-d", "-s", live_session(self.run_id), "--",
                # -I: not the workspace's own modules (a json.py there) while the launch file exists
                sys.executable, "-I", "-m", "kanban_claude.live_exec", str(launch),
            )  # fmt: skip
            error = p.stderr.strip() if p.returncode else ""
            found = None if error else pane(self.run_id)
        except (OSError, subprocess.TimeoutExpired, TmuxUnknown) as e:
            error, found = str(e), None
        if found is None:
            end_live(self.run_id)
            self.end("live_failed", error=f"cannot start claude in tmux: {error or 'no pane'}")
            return 1
        with store.tx(self.conn):
            self.conn.execute(
                "UPDATE task_runs SET claude_pid = ?, claude_started = ? WHERE id = ?",
                (found.pid, start_time(found.pid) or int(time.time()), self.run_id),
            )
            store.event(
                self.conn, t, "live_started", "runner",
                {"run_id": self.run_id, "role": role, "session_name": live_name(t["id"], role)},
                self.run_id,
            )  # fmt: skip
        print(f"[kanban] live {role} {t['id']} pane={found.pid} cwd={workspace}", flush=True)
        ending = self.supervise_live()
        self.stop_live()
        if ending:
            outcome, reason, status = ending
            print(f"[kanban] live phase {outcome}: {reason}", flush=True)
            store.park(self.conn, self.run_id, outcome, reason, "runner", exit_status=status)
        self.afterwards()
        return 0

    def supervise_live(self) -> tuple[str, str, int | None] | None:
        """The poll, in the design's order. Returns how to park the card, or None when the run has
        ended already (a terminal verb, `kanban stop`, archive)."""
        stop, clear = (live_dir() / f"{self.run_id}.{s}" for s in ("stop", "clear"))
        grace = store.cfg(self.conn, "worker.terminal_grace_s")
        reap_at: float | None = None
        silent_since: float | None = None
        reminded = False
        while True:
            r = self.row()
            try:
                found, known, silent_since = pane(self.run_id), True, None
            except TmuxUnknown:
                found, known = None, False
                silent_since = silent_since or time.monotonic()
            if r["terminal_verb"]:
                reap_at = reap_at or time.monotonic() + grace
                # the turn that ran the verb has ended (its Stop stamp is newer than the verb, also
                # when both fell in one poll), or the grace is over
                ended = (mtime_ns(stop) or 0) >= r["ended_at"] * 10**9
                gone = known and (found is None or found.dead)
                if gone or ended or time.monotonic() >= reap_at:
                    return None
            elif r["status"] != "running":
                return None
            elif self.signalled:
                return "live_failed", "the runner was signalled", None
            elif silent_since and time.monotonic() - silent_since >= TMUX_SILENT_S:
                return "live_failed", f"tmux did not answer for {TMUX_SILENT_S} s", None
            elif known and found is None:
                return "live_failed", "its tmux session is gone", None
            elif found and found.dead and found.status == "0":
                return "parked", "exited from the app", None
            elif found and found.dead and found.status:
                return "live_failed", f"claude exited with status {found.status}", int(found.status)
            elif found and found.dead:
                return "live_failed", f"claude was killed by signal {found.signal}", None
            elif clear.exists():  # later turns go to a session the card never resumes (R5)
                return "parked", "cleared from the app", None
            else:  # claude runs, or tmux did not answer and is asked again: the cap holds both
                age = time.time() - r["claude_started"]
                if age >= store.LIVE_PARK_S:
                    return "parked", "24-hour limit", None
                if age >= store.LIVE_REMIND_S and not reminded:
                    reminded = True
                    left = (store.LIVE_PARK_S - store.LIVE_REMIND_S) // 3600
                    with store.tx(self.conn):
                        store.event(
                            self.conn, self.task(), "live_reminder", "runner",
                            {"run_id": self.run_id, "hours_left": left}, self.run_id,
                        )  # fmt: skip
            with contextlib.suppress(queue.Empty):
                self.q.get(timeout=QUIET_POLL_S)

    def stop_live(self) -> None:
        """SIGTERM, SIGKILL after KILL_GRACE_S; then the tmux session and the stamps go. The group
        is SIGKILLed even when claude is dead already (`/exit`, a crash, an outside kill): what
        claude started may still run in it. Never a pid another process has by now."""
        r = self.row()

        def pid() -> int | None:
            return None if reused(r["claude_pid"], r["claude_started"]) else r["claude_pid"]

        def dead() -> bool:
            try:
                found = pane(self.run_id)
            except TmuxUnknown:
                return False
            return found is None or found.dead

        if not dead():
            signal_group(pid(), signal.SIGTERM)
            until = time.monotonic() + KILL_GRACE_S
            while not dead() and time.monotonic() < until:
                time.sleep(0.2)
        signal_group(pid(), signal.SIGKILL)
        end_live(self.run_id)

    # --- supervision (RUN-08 .. RUN-11) -----------------------------------------------------

    def pump(self, pipe: IO[str]) -> None:
        for line in pipe:
            self.q.put(line)
        self.q.put(EOF)

    def stop_claude(self) -> None:
        if self.term_at is None and self.proc is not None:
            signal_group(self.proc.pid, signal.SIGTERM)
            self.term_at = time.monotonic()

    def timers(self, t: float, deadline: float) -> None:
        grace = store.cfg(self.conn, "worker.terminal_grace_s")
        if self.signalled or (self.silence_at and t >= self.silence_at):
            self.stop_claude()
        if t >= deadline and self.term_at is None:
            self.timed_out = True
            self.stop_claude()
        if self.stall_armed() and t >= self.progress_at + self.stall_s:
            self.stalled = True
            self.stop_claude()
        r = self.conn.execute(
            "SELECT status, terminal_verb FROM task_runs WHERE id = ?", (self.run_id,)
        ).fetchone()
        if r["terminal_verb"]:
            self.reap_at = self.reap_at or t + grace
        elif r["status"] != "running":
            self.stop_claude()
        if self.reap_at and t >= self.reap_at:
            self.stop_claude()
        if self.term_at is not None and not self.killed and t >= self.term_at + KILL_GRACE_S:
            self.killed = True
            signal_group(self.proc.pid if self.proc else None, signal.SIGKILL)

    def stall_armed(self) -> bool:
        """The no-progress watchdog runs unless claude waits on background tasks: that wait is quiet
        by design (`-p` ceiling 0). A main thread retrying the API meanwhile is an outage, not a wait.
        shortcut: a background task that hangs for good is left to the runtime cap."""
        return bool(
            self.stall_s and self.term_at is None and (not self.bg_tasks or self.api_retrying)
        )

    def wake_in(self, t: float, deadline: float) -> float:
        due = [t + QUIET_POLL_S]
        if self.term_at is None:
            due.append(deadline)
        elif not self.killed:
            due.append(self.term_at + KILL_GRACE_S)
        due += [x for x in (self.silence_at, self.reap_at) if x]
        if self.stall_armed():
            due.append(self.progress_at + self.stall_s)
        return max(0.05, min(due) - t)

    def supervise(self, deadline: float) -> None:
        assert self.proc is not None and self.proc.stdout is not None
        threading.Thread(target=self.pump, args=(self.proc.stdout,), daemon=True).start()
        join_by: float | None = None
        while True:
            t = time.monotonic()
            self.timers(t, deadline)
            if self.proc.poll() is not None:
                if join_by is None:
                    signal_group(self.proc.pid, signal.SIGKILL)
                    join_by = t + READER_JOIN_S
                if self.eof or t > join_by:
                    break
            wait = self.wake_in(t, deadline)
            try:
                item = self.q.get(timeout=min(wait, join_by - t) if join_by else wait)
            except queue.Empty:
                continue
            if item is EOF:
                self.eof = True
            elif isinstance(item, str):
                self.on_line(item)

    def on_line(self, line: str) -> None:
        assert self.sidecar is not None
        self.sidecar.write(line if line.endswith("\n") else line + "\n")
        self.sidecar.flush()
        t = time.monotonic()
        try:
            ev = json.loads(line)
        except ValueError:
            ev = None
        kind = self.stream.feed(ev) if isinstance(ev, dict) else None
        if isinstance(ev, dict):
            try:
                self.measure.feed(ev)
            except Exception:  # noqa: BLE001 - counting must never end a paid run
                traceback.print_exc()
        if isinstance(ev, dict):
            if ev.get("type") == "system" and ev.get("subtype") == "background_tasks_changed":
                if self.bg_tasks != bool(ev.get("tasks")):
                    self.progress_at = t  # the quiet wait was not stalled; time it afresh
                self.bg_tasks = bool(ev.get("tasks"))
            elif ev.get("type") == "system" and ev.get("subtype") == "api_retry":
                if not self.api_retrying:
                    self.progress_at = t
                self.api_retrying = True
            if classify.is_progress(ev):
                self.progress_at, self.api_retrying = t, False
        if not isinstance(ev, dict):
            self.tail.append(line.rstrip())
        if self.silence_at is not None or (kind == "limit" and self.stream.rejected):
            self.silence_at = t + WALL_WAIT_S
        if kind == "init":
            self.record_init(ev)
            self.check_init(ev)
        elif kind == "limit":
            self.record_limit()

    def record_init(self, ev: dict[str, Any]) -> None:
        with store.tx(self.conn):
            self.conn.execute(
                "UPDATE task_runs SET claude_version = ?, permission_mode = ?, model = COALESCE(?, model) "
                "WHERE id = ?",
                (
                    ev.get("claude_code_version") or ev.get("claudeCodeVersion"),
                    ev.get("permissionMode") or ev.get("permission_mode"),
                    ev.get("model"),
                    self.run_id,
                ),
            )

    def check_init(self, ev: dict[str, Any]) -> None:
        """G5: a run whose init event differs from its record stops before its first tool call; one
        that matches clears the role's failed check, if it was claimed after the check failed."""
        role = self.row()["role"]
        if not all(isinstance(ev.get(k), list) for k in ("plugins", "skills")):
            print(
                "[kanban] role check skipped: the init event lists no plugins or skills", flush=True
            )
        self.init_diff = init_problem(self.conn, self.config_dir, role, ev, self.workspace)
        if self.init_diff:
            self.stop_claude()
            return
        with store.tx(self.conn):
            self.conn.execute(
                "DELETE FROM state WHERE key = ? AND json_extract(value, '$.last_run') < ?",
                (store.role_check_key(role, self.config_dir), self.run_id),
            )

    def fail_role_check(self, diff: str) -> None:
        """G5: the run ends uncounted and the card goes back where it was claimed from. The role's
        state row holds the cards back (`skip_reason`) and its event pings the owner once per
        fingerprint, not once per card. `last_run` is the newest run claimed when it was written:
        only a later one may clear it."""
        run = self.row()
        key = store.role_check_key(run["role"], self.config_dir)
        with store.tx(self.conn):
            store.end_run(
                self.conn, self.run_id, "provision_failed", "retry", actor="runner",
                event_kind="provision_failed", error=f"role check failed: {diff}", counted=False,
            )  # fmt: skip
            before = store.state_get(self.conn, key)
            row = {
                "diff": diff,
                "fingerprint": self.fingerprint,
                "config_dir": self.config_dir,
                "at": store.now(),
                "last_run": self.conn.execute("SELECT MAX(id) FROM task_runs").fetchone()[0],
            }
            store.state_put(self.conn, key, row)
            if not before or before.get("fingerprint") != self.fingerprint:
                store.event(
                    self.conn, self.task(), "role_check_failed", "runner",
                    {"role": run["role"], **row}, self.run_id,
                )  # fmt: skip
        print(f"[kanban] role check failed: {diff}", flush=True)
        self.afterwards(f"role check failed: {diff}")

    def record_limit(self) -> None:
        """RUN-09: the latest utilisation always; the hard and soft walls when they apply."""
        st, ts = self.stream, int(time.time())
        five = st.five_hour
        fields: dict[str, Any] = {
            "last_rate_limit": {
                "at": ts, "status": (st.limit or {}).get("status"),
                "five_hour": five[0] if five else None, "resets_at": five[1] if five else None,
            }
        }  # fmt: skip
        with store.tx(self.conn):
            acct = store.account_get(self.conn, self.config_dir)
            if st.rejected:
                wall = st.reset or ts + store.cfg(self.conn, "quota.requeue_s")
                fields["hard_until"] = max(acct.get("hard_until") or 0, wall)
            if five and five[1] and five[0] >= store.cfg(self.conn, "quota.soft_wall"):
                fields["soft_until"] = max(acct.get("soft_until") or 0, five[1])
            store.account_set(self.conn, self.config_dir, **fields)

    # --- the tail (RUN-12 .. RUN-16) --------------------------------------------------------

    def end(self, outcome: str, *, error: str, **kwargs: Any) -> bool:
        if self.live:  # a live phase that cannot go on asks its question again; it never retries
            ended = store.park(self.conn, self.run_id, "live_failed", error, "runner")
            self.afterwards()
            return ended
        with store.tx(self.conn):
            ended = store.end_run(
                self.conn, self.run_id, outcome, "retry", actor="runner", event_kind=outcome,
                error=error, **kwargs,
            )  # fmt: skip
        self.afterwards()
        return ended

    def finish(self) -> None:
        assert self.proc is not None
        code = self.proc.returncode
        st = self.stream
        res = st.result or {}
        run = self.row()
        verdict = classify.classify(
            st, exit_code=code, timed_out=self.timed_out,
            now=int(time.time()), stalled_s=self.stall_s if self.stalled else 0,
            requeue_s=store.cfg(self.conn, "quota.requeue_s"), stderr="\n".join(self.tail),
        )  # fmt: skip
        if self.signalled and not run["terminal_verb"]:
            verdict = classify.Verdict("interrupted", "the runner was signalled")
        elif verdict.outcome == "auth_lost" and not self.login_confirmed_lost():
            verdict = classify.Verdict("network", f"{verdict.error} (a fresh login probe passed)")
        with store.tx(self.conn):
            store.record_result(self.conn, run, code, res)
            try:
                store.record_measure(self.conn, run, self.measure)
            except Exception:  # noqa: BLE001 - counting must never cost a paid run its result
                traceback.print_exc()
            if verdict.outcome == "session_ended":
                ended = store.reset_session(self.conn, self.row(), verdict.error)
            else:
                ended = store.end_run(
                    self.conn, self.run_id, verdict.outcome, "retry", actor="runner",
                    event_kind=verdict.outcome, retry_after=verdict.retry_after, error=verdict.error,
                )  # fmt: skip
            detail = (
                f"classified={verdict.outcome}: {verdict.error}" if ended else "run already ended"
            )
            print(f"[kanban] exit={code} {detail}", flush=True)
        if ended and verdict.outcome == "auth_lost":
            with store.tx(self.conn):
                store.account_set(
                    self.conn,
                    self.config_dir,
                    auth_paused={"since": int(time.time()), "error": verdict.error},
                )
                store.event(
                    self.conn, None, "account_paused", "runner",
                    {
                        "config_dir": self.config_dir, "task": run["task_id"], "error": verdict.error,
                        "login": login_command(with_config_dir({}, self.config_dir)),
                    },
                )  # fmt: skip
        self.afterwards()

    def login_confirmed_lost(self) -> bool:
        """A 401/403 in a stream can be a proxy or a token race: pause the account only when a
        fresh probe under the same login fails too (a probe that cannot run counts as failed)."""
        if auth_probe(self.conn, self.config_dir) is None:
            print(
                "[kanban] auth_lost not confirmed: the login probe passed, account stays open",
                flush=True,
            )
            return False
        return True

    def afterwards(self, note: str = "") -> None:
        """The `[run]` line, worktree cleanup for a finished card, and a wake-up for the tick."""
        t = self.task()
        line = run_line(self.row()) + (f" · {note}" if note else "")
        print(line, flush=True)
        store.comment(self.conn, t["id"], line, author="kanban", actor="runner")
        if t["status"] in ("done", "archived") and t["workspace_kind"] == "worktree":
            housekeeping.cleanup_card(self.conn, t)
        nudge()

    def crash(self, error: str) -> None:
        if self.proc is not None and self.proc.poll() is None:
            signal_group(self.proc.pid, signal.SIGKILL)
        if self.live:
            with contextlib.suppress(Exception):
                r = self.row()
                if r["claude_pid"] is None:  # the launch did not record it: the pane's own
                    found = pane(self.run_id)
                    pid = found.pid if found and not found.dead else None
                else:
                    pid = None if reused(r["claude_pid"], r["claude_started"]) else r["claude_pid"]
                signal_group(pid, signal.SIGKILL)
            end_live(self.run_id)
        with contextlib.suppress(Exception):
            self.end("crashed", error=f"runner error: {error}")


def run(run_id: int) -> int:
    """`kanban run RUN_ID`, started by the dispatcher (DSP-08)."""
    os.umask(0o077)
    runner = Runner(store.connect(), run_id)
    try:
        return runner.go()
    except Exception as e:
        traceback.print_exc()
        runner.crash(f"{type(e).__name__}: {e}")
        return 1
