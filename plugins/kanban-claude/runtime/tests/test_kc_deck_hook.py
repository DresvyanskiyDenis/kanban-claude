"""kc-deck's SessionStart hook keeps the presentation exporter with its node_modules in the plugin
data dir; the layout and swap rules are kc-ui's (test_kc_ui_hook), so this checks only its package."""

import json
import os
import subprocess
from pathlib import Path

import pytest

from .test_kc_ui_hook import FAKE_NODE, FAKE_NPM, leftovers, npm_calls, target, tree
from .test_surface import REPO

KC_DECK = REPO / "plugins" / "kc-deck"
HOOK = KC_DECK / "hooks" / "install-deps.sh"
SRC = KC_DECK / "skills" / "presentation"


@pytest.fixture
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    bin_dir = tmp_path / "npm-bin"
    bin_dir.mkdir()
    for name, script in (("npm", FAKE_NPM), ("node", FAKE_NODE)):
        (bin_dir / name).write_text(script)
        (bin_dir / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("NPM_LOG", str(tmp_path / "npm.log"))
    monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(KC_DECK))
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("KANBAN_TASK", "t_0001")  # a card run installs in the foreground
    return tmp_path / "data"


def run() -> subprocess.CompletedProcess[str]:
    return subprocess.run(["sh", str(HOOK)], capture_output=True, text=True, check=False)


def test_the_first_start_installs_the_exporter_and_links_it(data: Path) -> None:
    p = run()
    assert (p.returncode, p.stdout) == (0, "")
    assert (data / "presentation").is_symlink()
    assert target(data, "presentation").startswith("presentation-")
    lock = data / "presentation" / "package-lock.json"
    assert lock.read_bytes() == (SRC / "package-lock.json").read_bytes()
    assert (data / "presentation" / "node_modules").is_dir()
    assert (data / "presentation" / "scripts" / "deck-export.mjs").is_file()
    assert leftovers(data) == []
    assert npm_calls(data) == ["presentation ci --no-audit --no-fund", "presentation run setup"]


def test_a_second_start_runs_no_npm_and_writes_nothing(data: Path) -> None:
    run()
    npm_calls(data)
    before = tree(data)
    p = run()
    assert (p.returncode, p.stdout, npm_calls(data)) == (0, "", [])
    assert tree(data) == before


def test_a_failed_install_never_fails_the_session_and_retries_next_start(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("NPM_FAIL", "presentation")
    p = run()
    assert p.returncode == 0
    (line,) = p.stdout.splitlines()
    assert "installing presentation failed" in line
    assert not (data / "presentation").exists()
    assert (data / "presentation.install.log").is_file()
    npm_calls(data)
    monkeypatch.delenv("NPM_FAIL")
    run()
    assert npm_calls(data) == ["presentation ci --no-audit --no-fund", "presentation run setup"]


def test_without_a_data_dir_the_hook_does_nothing(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CLAUDE_PLUGIN_DATA")
    p = run()
    assert (p.returncode, p.stdout, npm_calls(data)) == (0, "", [])


def test_hooks_json_runs_the_script_at_session_start() -> None:
    spec = json.loads((KC_DECK / "hooks" / "hooks.json").read_text())
    (entry,) = spec["hooks"]["SessionStart"]
    (hook,) = entry["hooks"]
    assert hook["args"] == ["${CLAUDE_PLUGIN_ROOT}/hooks/install-deps.sh"]
    assert hook["timeout"] >= 600


def test_the_exporter_has_a_lockfile() -> None:
    assert (SRC / "package-lock.json").is_file()
