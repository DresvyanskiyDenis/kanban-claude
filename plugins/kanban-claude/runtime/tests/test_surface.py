"""TST-A: the shipped surface (manifests, agents, skills, hooks, MCP config) keeps its contracts.

Frontmatter is parsed by hand: every value sits on one line, so no YAML library is needed.
A3 covers the files the surface owns; the runtime keeps its legacy `hermes-kanban:` seed on purpose.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import kanban_claude
from kanban_claude import cli, install, runner, store

PLUGIN = Path(__file__).resolve().parents[2]
REPO = PLUGIN.parents[1]
NS = "kanban-claude"
ROLE_PLUGINS = (
    "kc-code",
    "kc-research",
    "kc-review",
    "kc-atlassian",
    "kc-ui",
    "kc-marketing",
    "kc-seo",
    "kc-deck",
)
# every agent file of the core and the role plugins, by full id; a plugin's folder is its name
AGENTS = {f"{p.parents[1].name}:{p.stem}": p for p in sorted(REPO.glob("plugins/*/agents/*.md"))}
SKILLS = ("kanban",)
MOVED_SKILLS = ("kc-code/skills/simplify-code-card", "kc-review/skills/kanban-code-review")

BUILTIN = {
    "Agent", "Bash", "Read", "Edit", "Write", "Skill", "ToolSearch", "LSP", "WebFetch", "WebSearch",
    "Grep", "Glob", "ListMcpResourcesTool", "ReadMcpResourceTool",
    "TaskCreate", "TaskGet", "TaskList", "TaskUpdate",
}  # fmt: skip
MCP_SERVERS = {"atlassian", "code-review-graph", "context7", "lightpanda", "playwright"}
MCP_NAME = re.compile(r"mcp__([a-z0-9-]+)(?:__[a-z0-9_]+)?")
IGNORED_FOR_PLUGIN_AGENTS = {"permissionMode", "hooks", "mcpServers"}
# Dispatched roles carry no effort: the runner's --effort from `effort.<role>` config decides.
MODEL_EFFORT = {
    "kc-code:smith": ("sonnet", None),
    "kc-ui:designer": ("sonnet", None),
    "kc-research:scout": ("sonnet", None),
    "kc-review:warden": ("opus", None),
    "kanban-claude:card-helper": ("sonnet", "high"),
    "kc-review:review-helper": ("sonnet", "high"),
    "kanban-claude:card-checker": ("sonnet", "medium"),
    "kc-atlassian:atlassian": ("sonnet", None),
    "kc-marketing:marketer": ("sonnet", None),
    "kc-seo:seo": ("sonnet", None),
    "kc-deck:presenter": ("sonnet", None),
}
SPAWNS = {
    "kc-code:smith": {"kanban-claude:card-helper"},
    "kc-ui:designer": {"kanban-claude:card-helper"},
    "kc-research:scout": {"kanban-claude:card-helper", "researcher"},
    "kc-review:warden": {"kc-review:review-helper"},
    "kc-marketing:marketer": {"kanban-claude:card-helper"},
    # P10: a claude-seo audit starts its own subagents
    "kc-seo:seo": {"kanban-claude:card-helper", "claude-seo:*"},
    "kc-deck:presenter": {"kanban-claude:card-helper"},
}
WRITERS = {"Edit", "Write"}
ROLES = tuple(store.ROLES)
ROLE_OF = {rec["agent"]: key for key, rec in store.ROLES.items()}  # agent id -> role key
ATLASSIAN_WRITES = {
    "jira_create_issue", "jira_update_issue", "jira_add_comment", "jira_transition_issue",
    "jira_create_issue_link", "confluence_create_page", "confluence_update_page",
    "confluence_add_comment",
}  # fmt: skip


def frontmatter(path: Path) -> dict[str, str]:
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(), re.S)
    assert m, f"{path}: no frontmatter"
    out: dict[str, str] = {}
    for line in m[1].splitlines():
        key, sep, value = line.partition(":")
        assert sep and re.fullmatch(r"[A-Za-z]+", key), f"{path}: not a one-line key: {line!r}"
        out[key] = value.strip()
    return out


def tools(agent: str) -> list[str]:
    """A dispatched role gets the runner's `--tools` list; a helper keeps its own allowlist."""
    if agent in ROLE_OF:
        out: list[str] = store.DEFAULTS[f"tools.{ROLE_OF[agent]}"]
        return out
    return [t.strip() for t in frontmatter(AGENTS[agent])["tools"].split(",")]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def test_the_eleven_agents_exist_and_the_core_keeps_only_its_two():
    assert set(AGENTS) == set(MODEL_EFFORT)
    assert {a for a in AGENTS if a.startswith(f"{NS}:")} == {
        f"{NS}:card-checker",
        f"{NS}:card-helper",
    }


def test_the_probe_agent_is_an_agent_file_of_the_core():
    assert install.PROBE_AGENT.startswith(f"{NS}:") and install.PROBE_AGENT in AGENTS
    assert not WRITERS & set(tools(install.PROBE_AGENT))


@pytest.mark.parametrize("role", MODEL_EFFORT)
def test_agent_frontmatter(role: str):
    fm = frontmatter(AGENTS[role])
    assert fm["name"] == role.partition(":")[2]
    assert re.fullmatch(r'"(?:[^"\\]|\\.)+"', fm["description"]), "description must be quoted"
    assert (fm["model"], fm.get("effort")) == MODEL_EFFORT[role]
    assert not IGNORED_FOR_PLUGIN_AGENTS & fm.keys()
    if role in ROLE_OF:
        assert fm["tools"] == '"*"', "the runner forms a dispatched role's tool list"
    else:
        assert fm.get("tools") and fm["tools"] != '"*"', "a helper keeps an explicit allowlist"


@pytest.mark.parametrize("role", MODEL_EFFORT)
def test_tools_are_known_builtins_namespaced_agents_or_pinned_mcp_names(role: str):
    for tool in tools(role):
        if m := re.fullmatch(r"Agent\((.+)\)", tool):
            assert m[1] in AGENTS, tool
        elif tool.startswith("mcp__"):
            m = MCP_NAME.fullmatch(tool)
            assert m and m[1] in MCP_SERVERS, tool
        else:
            assert tool in BUILTIN, tool  # --tools drops a name it does not know


@pytest.mark.parametrize("role", MODEL_EFFORT)
def test_no_agent_is_denied_through_disallowed_tools(role: str):
    assert "Agent(" not in frontmatter(AGENTS[role]).get("disallowedTools", "")


def test_only_a_role_with_a_helper_gets_the_agent_tool_and_only_for_that_helper():
    assert {r for r in AGENTS if [t for t in tools(r) if t.startswith("Agent")]} == set(SPAWNS)
    own = {rec["agent"]: set(rec["helpers"]) for rec in store.ROLES.values() if rec["helpers"]}
    assert own == SPAWNS


@pytest.mark.parametrize("role", ROLES)
def test_a_records_agent_and_helpers_are_real_agent_files_or_user_level_names(role: str):
    rec = store.ROLES[role]
    plugin, _, agent = rec["agent"].partition(":")
    assert plugin in ROLE_PLUGINS and agent == role and rec["agent"] in AGENTS
    assert f"{plugin}@{store.MARKET}" in rec["plugins"], "the record keeps its agent's plugin"
    for helper in rec["helpers"]:
        plugin_, sep, name = helper.rpartition(":")
        kept = {p.partition("@")[0] for p in rec["plugins"]}
        assert not sep or helper in AGENTS or (name == "*" and plugin_ in kept), helper
    if rec["mcp"]:
        assert (REPO / "plugins" / plugin / rec["mcp"]).is_file(), rec["mcp"]


def test_card_checker_has_exactly_the_three_read_tools():
    assert tools(f"{NS}:card-checker") == ["Read", "Grep", "Glob"]


def test_read_only_roles_cannot_write_files_whatever_the_config_says():
    readers = ("kc-review:warden", "kc-atlassian:atlassian", "kc-review:review-helper")
    for agent in (*readers, f"{NS}:card-checker"):
        assert not WRITERS & set(tools(agent)), agent
    for role in ("warden", "atlassian"):
        assert set(runner.role_denies(role)) >= WRITERS, role


def test_scout_writes_reports_but_cannot_edit():
    assert "Write" in tools("kc-research:scout") and "Edit" not in tools("kc-research:scout")
    assert "Edit" in runner.role_denies("scout")


def test_only_the_designer_gets_the_browser():
    def mcp(rec: dict) -> Path:
        return REPO / "plugins" / rec["agent"].partition(":")[0] / rec["mcp"]

    pinned = {
        r
        for r, rec in store.ROLES.items()
        if rec["mcp"] and "playwright" in load_json(mcp(rec))["mcpServers"]
    }
    assert pinned == {"designer"}
    assert "playwright" not in store.DEFAULTS["worker.mcp_allowlist"]
    assert not [r for r in AGENTS if "mcp__playwright" in tools(r)]


def test_only_the_atlassian_role_has_atlassian():
    assert {r: rec["servers"] for r, rec in store.ROLES.items() if rec["servers"]} == {
        "atlassian": ["atlassian"]
    }
    assert not [r for r in AGENTS if [t for t in tools(r) if "atlassian" in t]]


def test_the_atlassian_role_is_limited_to_named_tools_and_none_destructive():
    names = set(runner.ATLASSIAN_TOOLS)
    assert {n for n in names if "_get_" not in n and "_search" not in n} == ATLASSIAN_WRITES
    assert not [n for n in names if re.search(r"delete|move|remove|sprint|batch|assign", n)]


def test_the_atlassian_role_writes_only_where_a_grant_says_so():
    text = AGENTS["kc-atlassian:atlassian"].read_text()
    assert not WRITERS & set(tools("kc-atlassian:atlassian"))
    assert "grant line" in text and "mcp__atlassian__<tool>" in text
    assert "kanban complete" in text and "kanban block" in text


def test_the_lint_hook_keys_on_the_variable_the_runner_sets_for_builders():
    hook = (PLUGIN / "hooks/scripts/lint_on_edit.py").read_text()
    assert 'os.environ.get("KANBAN_BUILDER") != "1"' in hook
    assert 'env["KANBAN_BUILDER"] = "1"' in Path(runner.__file__).read_text()


def test_plugin_manifest_matches_the_package():
    manifest = load_json(PLUGIN / ".claude-plugin/plugin.json")
    assert manifest["name"] == NS
    assert manifest["version"] == kanban_claude.__version__
    assert manifest["dependencies"] == [], "frontend-design loads only through kc-ui"


@pytest.mark.parametrize("name", ROLE_PLUGINS)
def test_role_plugin_manifest(name: str):
    manifest = load_json(REPO / "plugins" / name / ".claude-plugin/plugin.json")
    assert manifest["name"] == name
    # a role plugin bumps its own dev number when its content changes, or `claude plugin update` skips it
    assert re.fullmatch(r"0\.1\.0\.dev\d+", manifest["version"])
    want = ["frontend-design@claude-plugins-official"] if name == "kc-ui" else []
    assert manifest.get("dependencies", []) == want


def test_marketplace_lists_the_nine_plugins_and_allows_the_official_dependency():
    market = load_json(REPO / ".claude-plugin/marketplace.json")
    assert market["name"] == store.MARKET
    assert market["allowCrossMarketplaceDependenciesOn"] == ["claude-plugins-official"]
    assert [e["name"] for e in market["plugins"]] == [NS, *ROLE_PLUGINS]
    for entry in market["plugins"]:
        assert entry["source"] == f"./plugins/{entry['name']}" and entry["description"]
        assert (REPO / entry["source"] / ".claude-plugin/plugin.json").is_file()
        assert "version" not in entry, "the version lives in plugin.json only"


def test_hooks_json_wires_the_lint_hook_and_the_session_start_script():
    wiring = load_json(PLUGIN / "hooks/hooks.json")
    assert wiring["modules"] == ["./board.tsx"]
    hooks = wiring["hooks"]
    (post,) = hooks["PostToolUse"]
    assert post["matcher"] == "Edit|Write"
    lint = post["hooks"][0]
    assert lint["args"] == ["${CLAUDE_PLUGIN_ROOT}/hooks/scripts/lint_on_edit.py"]
    (start,) = hooks["SessionStart"]
    assert start["hooks"][0]["args"] == ["${CLAUDE_PLUGIN_ROOT}/hooks/scripts/session_start.sh"]


def test_every_mcp_config_pins_exact_versions():
    assert not (PLUGIN / "runtime/src/kanban_claude/mcp").exists()
    configs = sorted(REPO.glob("plugins/*/mcp/*.json"))
    assert [str(c.relative_to(REPO)) for c in configs] == ["plugins/kc-ui/mcp/designer.json"]
    for config in configs:
        for name, server in load_json(config)["mcpServers"].items():
            pins = [a for a in server["args"] if re.fullmatch(r"@?[\w./-]+@\d+\.\d+\.\d+", a)]
            assert pins, f"{name} has no exact version pin"
            assert "latest" not in json.dumps(server)


@pytest.mark.parametrize("args", [[], ["--selftest"]])
def test_designer_routing_names_only_kc_ui_skills_and_every_skill_is_named(args: list[str]):
    tool = REPO / "plugins/kc-ui/tools/check-routing.py"
    p = subprocess.run([sys.executable, "-I", str(tool), *args], capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr


def test_hallmark_runs_only_when_named():
    text = (REPO / "plugins/kc-ui/skills/hallmark/SKILL.md").read_text()
    assert re.search(r"\A---\n(?:.*\n)*?disable-model-invocation: true\n(?:.*\n)*?---\n", text)


# the marketer and seo roles and the presenter: the plugins whose skills each agent routes to (P12, P13)
ROUTED = {
    "kc-marketing:marketer": ("kc-marketing", "kc-seo"),
    "kc-seo:seo": ("kc-seo",),
    "kc-deck:presenter": ("kc-deck",),
}


@pytest.mark.parametrize("agent", ROUTED)
def test_a_routed_role_names_every_skill_of_its_plugins_and_no_other(agent: str):
    text = AGENTS[agent].read_text()
    named = set(re.findall(r"`((?:kc-marketing|kc-seo|kc-deck):[a-z-]+)`", text))
    plugins = [REPO / "plugins" / p for p in ROUTED[agent]]
    assert named == {f"{p.name}:{s.name}" for p in plugins for s in (p / "skills").iterdir()}


def test_the_marketing_guidelines_are_named_once_in_the_skill_and_the_marketer():
    skill = REPO / "plugins/kc-marketing/skills/guidelines"
    files = sorted(p.name for p in (skill / "references").iterdir())
    assert len(files) == 10
    for text in ((skill / "SKILL.md").read_text(), AGENTS["kc-marketing:marketer"].read_text()):
        assert sorted(re.findall(r"^\| `([\w.-]+\.md)` \|", text, re.M)) == files


def kc_ui_md() -> list[Path]:
    return [p for p in (REPO / "plugins/kc-ui").rglob("*.md") if "node_modules" not in p.parts]


def test_every_kanban_block_in_kc_ui_names_a_reason():
    """`--reason` is required by the CLI; an example without it teaches a call that fails."""
    missing = [
        f"{p.relative_to(REPO)}: {m}"
        for p in kc_ui_md()
        for m in re.findall(r"`kanban block [^`]*`", p.read_text())
        if "--reason" not in m
    ]
    assert missing == []


def test_every_kanban_block_in_an_agent_file_is_a_full_command():
    """A role copies the block line it reads; one without `--kind` or `--reason` fails at the CLI,
    and a bare `--kind …` span leaves the role to guess the rest."""
    partial = [
        f"{p.relative_to(REPO)}: {m}"
        for p in REPO.glob("plugins/*/agents/*.md")
        for m in re.findall(r"`(?:kanban block|--kind) [^`]*`", p.read_text())
        if not m.startswith("`kanban block") or "--kind" not in m or "--reason" not in m
    ]
    assert partial == []


def test_no_kc_ui_skill_runs_human_review_before_its_kc_ui_override():
    """A card run has no browser the owner can reach: the step-0 override turns the review into a
    `kanban block`, so it must come before the skill's first `npx … human-review`."""
    for path in (REPO / "plugins/kc-ui/skills").glob("*/SKILL.md"):
        text = path.read_text()
        npx = re.search(r"npx [^`\n]*human-review", text)
        if npx:
            override = text.find("kc-ui (local change)")
            assert 0 <= override < npx.start(), path.parent.name


@pytest.mark.parametrize("skill", [f"{NS}/skills/{s}" for s in SKILLS] + list(MOVED_SKILLS))
def test_skill_frontmatter_and_linked_files(skill: str):
    path = REPO / "plugins" / skill / "SKILL.md"
    fm = frontmatter(path)
    assert fm["name"] == path.parent.name
    assert re.fullmatch(r'"(?:[^"\\]|\\.)+"', fm["description"])
    for rel in re.findall(r"\b((?:references|scripts)/[\w./-]*\w)", path.read_text()):
        assert (path.parent / rel).is_file(), f"{skill} links {rel}, which does not exist"


def test_the_core_no_longer_ships_the_moved_skills():
    assert sorted(p.name for p in (PLUGIN / "skills").iterdir()) == ["kanban", "setup"]


def kanban_verbs() -> set[str]:
    sub = next(a for a in cli.build()._actions if isinstance(a, argparse._SubParsersAction))
    return set(sub.choices)


def test_cli_reference_documents_exactly_the_real_verbs():
    text = (PLUGIN / "skills/kanban/references/cli.md").read_text()
    mentioned = set(re.findall(r"`kanban (?:--board \S+ )?([a-z][a-z-]*)", text))
    assert mentioned <= kanban_verbs(), mentioned - kanban_verbs()
    assert kanban_verbs() - {"run"} <= mentioned, kanban_verbs() - {"run"} - mentioned


# React Native's Hermes engine in a vendored UI dataset, not the legacy name
HERMES_ELSEWHERE = {"plugins/kc-ui/skills/ui-ux-pro-max/data/stacks/react-native.csv"}


def test_no_hermes_in_the_shipped_surface():
    roots = [
        PLUGIN / "agents",
        PLUGIN / "hooks",
        PLUGIN / ".claude-plugin",
        REPO / ".claude-plugin",
    ]
    roots += [PLUGIN / "skills" / s for s in SKILLS]
    roots += [REPO / "plugins" / p for p in ROLE_PLUGINS]
    files = [f for r in roots for f in r.rglob("*") if f.is_file() and f.suffix != ".pyc"]
    assert files
    offenders = {str(f.relative_to(REPO)) for f in files if b"hermes" in f.read_bytes().lower()}
    assert offenders <= HERMES_ELSEWHERE
