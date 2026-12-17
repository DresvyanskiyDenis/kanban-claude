"""kc-ui's SessionStart hook keeps each npm package with its node_modules in the plugin data dir."""

import json
import os
import signal
import subprocess
import time
from pathlib import Path

import pytest

from .test_surface import REPO

KC_UI = REPO / "plugins" / "kc-ui"
HOOK = KC_UI / "hooks" / "install-deps.sh"
PACKAGES = {
    "stageshow": KC_UI / "skills" / "stageshow",
    "media": KC_UI / "skills" / "guidelines" / "references" / "pipeline" / "media",
}
FAKE_NPM = """#!/bin/sh
echo "$(basename "$PWD" | cut -d- -f1) $*" >> "$NPM_LOG"
[ -n "$NPM_SLEEP" ] && sleep "$NPM_SLEEP"
[ -n "$NPM_FAIL" ] && [ "$(basename "$PWD" | cut -d- -f1)" = "$NPM_FAIL" ] && exit 1
[ "$1" = ci ] && mkdir -p node_modules
exit 0
"""
FAKE_NODE = '#!/bin/sh\necho "${NODE_V:-v22.0.0}"\n'


@pytest.fixture
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    bin_dir = tmp_path / "npm-bin"
    bin_dir.mkdir()
    for name, script in (("npm", FAKE_NPM), ("node", FAKE_NODE)):
        (bin_dir / name).write_text(script)
        (bin_dir / name).chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("NPM_LOG", str(tmp_path / "npm.log"))
    monkeypatch.setenv("CLAUDE_PLUGIN_ROOT", str(KC_UI))
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("KANBAN_TASK", "t_0001")  # a card run installs in the foreground
    return tmp_path / "data"


def run() -> subprocess.CompletedProcess[str]:
    return subprocess.run(["sh", str(HOOK)], capture_output=True, text=True, check=False)


def npm_calls(data: Path) -> list[str]:
    log = data.parent / "npm.log"
    calls = log.read_text().splitlines() if log.exists() else []
    log.unlink(missing_ok=True)
    return calls


def tree(data: Path) -> dict[str, int]:
    """Every path under the data dir with its mtime, symlinks not followed."""
    return {str(p): p.lstat().st_mtime_ns for p in data.rglob("*")}


def target(data: Path, name: str) -> str:
    return os.readlink(data / name)


def leftovers(data: Path) -> list[str]:
    return [p.name for p in data.iterdir() if ".tmp." in p.name or p.name.endswith(".lock")]


def test_the_first_start_installs_each_package_and_links_it(data: Path) -> None:
    p = run()
    assert (p.returncode, p.stdout) == (0, "")
    for name, src in PACKAGES.items():
        assert (data / name).is_symlink() and target(data, name).startswith(f"{name}-")
        assert (data / name / "package-lock.json").read_bytes() == (
            src / "package-lock.json"
        ).read_bytes()
        assert (data / name / "node_modules").is_dir()
    assert (data / "stageshow" / "scripts" / "film.mjs").is_file()
    assert (data / "media" / "src" / "batch.ts").is_file()
    assert leftovers(data) == []
    assert sorted(npm_calls(data)) == sorted(
        [
            "stageshow ci --no-audit --no-fund",
            "media ci --no-audit --no-fund",
        ]
    )


def test_a_second_start_runs_no_npm_and_writes_nothing(data: Path) -> None:
    run()
    npm_calls(data)
    before = tree(data)
    p = run()
    assert (p.returncode, p.stdout, npm_calls(data)) == (0, "", [])
    assert tree(data) == before


def test_a_new_node_installs_a_new_tree_and_swaps_only_after_success(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run()
    npm_calls(data)
    old = {name: target(data, name) for name in PACKAGES}
    monkeypatch.setenv("NODE_V", "v24.0.0")
    monkeypatch.setenv("NPM_FAIL", "stageshow")
    p = run()
    assert p.returncode == 0
    (line,) = p.stdout.splitlines()
    assert "stageshow" in line and "failed" in line
    assert target(data, "stageshow") == old["stageshow"]
    assert (data / "stageshow" / "node_modules").is_dir()
    assert target(data, "media") != old["media"]
    assert leftovers(data) == []
    monkeypatch.delenv("NPM_FAIL")
    npm_calls(data)
    run()
    assert npm_calls(data) == ["stageshow ci --no-audit --no-fund"]
    assert target(data, "stageshow") != old["stageshow"]


def test_the_old_tree_stays_for_a_day_after_the_swap(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run()
    old = data / target(data, "media")
    monkeypatch.setenv("NODE_V", "v24.0.0")
    run()
    assert (old / "node_modules").is_dir()  # a run started before the swap keeps its tree
    current = data / target(data, "media")
    day_ago = time.time() - 25 * 3600
    for d in (old, current):
        os.utime(d, (day_ago, day_ago))
    run()
    assert not old.exists() and current.is_dir()


def test_a_failed_install_never_fails_the_session_and_retries_next_start(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("NPM_FAIL", "stageshow")
    p = run()
    assert p.returncode == 0
    (line,) = p.stdout.splitlines()
    assert line.startswith("kc-ui: installing stageshow failed")
    assert not (data / "stageshow").exists()
    assert (data / "stageshow.install.log").is_file()
    npm_calls(data)
    monkeypatch.delenv("NPM_FAIL")
    run()
    assert npm_calls(data) == ["stageshow ci --no-audit --no-fund"]


def test_without_a_data_dir_the_hook_does_nothing(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CLAUDE_PLUGIN_DATA")
    p = run()
    assert (p.returncode, p.stdout, npm_calls(data)) == (0, "", [])


def test_an_owner_session_installs_in_the_background(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("KANBAN_TASK")
    monkeypatch.setenv("NPM_SLEEP", "1")
    t = time.monotonic()
    p = run()
    assert (p.returncode, p.stdout) == (0, "")
    assert time.monotonic() - t < 1
    assert not (data / "media").exists()
    deadline = time.monotonic() + 20
    while not all((data / n).is_symlink() for n in PACKAGES) and time.monotonic() < deadline:
        time.sleep(0.2)
    assert all((data / n / "node_modules").is_dir() for n in PACKAGES)
    assert (data / "install.log").is_file()


def test_hooks_json_runs_the_script_at_session_start() -> None:
    spec = json.loads((KC_UI / "hooks" / "hooks.json").read_text())
    (entry,) = spec["hooks"]["SessionStart"]
    (hook,) = entry["hooks"]
    assert hook["args"] == ["${CLAUDE_PLUGIN_ROOT}/hooks/install-deps.sh"]
    assert hook["timeout"] >= 600


def test_every_package_the_hook_copies_has_a_lockfile() -> None:
    for src in PACKAGES.values():
        assert (src / "package-lock.json").is_file(), src


def test_a_lock_of_a_running_install_skips_the_package_until_it_goes_stale(data: Path) -> None:
    lock = data / "media.lock"
    lock.mkdir(parents=True)
    p = run()
    (line,) = p.stdout.splitlines()
    assert "media is being installed by another session" in line
    assert "media ci --no-audit --no-fund" not in npm_calls(data)
    old = lock.stat().st_mtime - 31 * 60
    os.utime(lock, (old, old))
    run()
    assert npm_calls(data) == ["media ci --no-audit --no-fund"]
    assert not lock.exists()


def test_killing_the_hook_mid_install_leaves_no_lock_and_no_temp_tree(
    data: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("NPM_SLEEP", "30")
    p = subprocess.Popen(["sh", str(HOOK)], start_new_session=True)
    deadline = time.monotonic() + 10
    while not (data / "stageshow.lock").exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert (data / "stageshow.lock").exists()
    time.sleep(0.3)  # npm is running inside the temp tree
    os.killpg(p.pid, signal.SIGTERM)
    p.wait(timeout=10)
    assert leftovers(data) == []
