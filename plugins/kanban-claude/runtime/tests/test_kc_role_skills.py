"""P14: the skills copied from an earlier private project keep their keys in ~/.config/kc/<skill>/ and their cache in
the plugin's data folder, which each script builds itself: Bash-tool commands don't get
CLAUDE_PLUGIN_DATA."""

import os
import re
import subprocess
from pathlib import Path

import pytest

from kanban_claude import store

PLUGINS = Path(__file__).resolve().parents[3]
# skill -> (plugin, shell, the variables common.sh reads, what it prints for the config)
SKILLS = {
    "yandex-metrika": ("kc-seo", "sh", "METRIKA", "$CONFIG_FILE"),
    "yandex-wordstat": ("kc-seo", "sh", "WORDSTAT", "$WORDSTAT_CONFIG_DIR/.env"),
    "telegram-channel-parser": ("kc-marketing", "bash", "TGPARSER", "$CONFIG_FILE"),
}
CACHE = {"METRIKA": "$CACHE_DIR", "WORDSTAT": "$WORDSTAT_CACHE_DIR", "TGPARSER": "$CACHE_DIR"}


def paths(skill: str, tmp: Path, **env: str) -> tuple[str, str]:
    plugin, shell, var, config = SKILLS[skill]
    common = PLUGINS / plugin / "skills" / skill / "scripts" / "common.sh"
    base = {k: v for k, v in os.environ.items() if not k.startswith((var, "CLAUDE_"))}
    script = f'. "{common}"; printf "%s\\n%s\\n" "{config}" "{CACHE[var]}"'
    out = subprocess.run(
        [shell, "-c", script],
        env={**base, "HOME": str(tmp), "TMPDIR": str(tmp), **env},
        capture_output=True, text=True, check=True, cwd=tmp,
    ).stdout.splitlines()  # fmt: skip
    return out[0], out[1]


@pytest.mark.parametrize("skill", SKILLS)
def test_keys_default_to_config_kc_and_the_cache_to_the_plugin_data_folder(
    skill: str, tmp_path: Path
) -> None:
    plugin, _, var, _ = SKILLS[skill]
    data = f"plugins/data/{plugin}-{store.MARKET}/{skill}"
    assert paths(skill, tmp_path) == (
        f"{tmp_path}/.config/kc/{skill}/.env",
        f"{tmp_path}/.claude/{data}",
    )
    # a board on another Claude account: the data folder follows CLAUDE_CONFIG_DIR
    alt = tmp_path / "alt"
    assert paths(skill, tmp_path, CLAUDE_CONFIG_DIR=str(alt))[1] == f"{alt}/{data}"
    # the tests and the owner can still point both elsewhere
    got = paths(skill, tmp_path, **{f"{var}_CONFIG_DIR": "/c", f"{var}_CACHE_DIR": "/k"})
    assert got == ("/c/.env", "/k")
    assert not (tmp_path / ".config").exists(), "resolving the paths creates nothing"


def test_a_reference_that_runs_a_script_has_the_skill_dir_mapping_in_its_skill_md() -> None:
    """References and config READMEs keep the original `bash scripts/…`; a card run's cwd is the
    worktree, so their SKILL.md must say those paths mean ${CLAUDE_SKILL_DIR}/…."""
    unmapped = []
    for skill in [*PLUGINS.glob("kc-marketing/skills/*"), *PLUGINS.glob("kc-seo/skills/*")]:
        docs = [*skill.glob("references/**/*.md"), *skill.glob("config/README.md")]
        runs = [d for d in docs if re.search(r"^\s*(bash|\.) scripts/", d.read_text(), re.M)]
        if runs and "`${CLAUDE_SKILL_DIR}/scripts/…`" not in (skill / "SKILL.md").read_text():
            unmapped += [str(d.relative_to(PLUGINS)) for d in runs]
    assert unmapped == []


def test_metrika_json_escape_keeps_quote_tab_and_cr(tmp_path: Path) -> None:
    """A literal CR in its sed once became a newline and broke the function; it uses \\r now."""
    test = PLUGINS / "kc-seo/skills/yandex-metrika/scripts/tests/test_json_escape.sh"
    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path), "TMPDIR": str(tmp_path)}
    subprocess.run(["bash", str(test)], env=env, check=True, capture_output=True, cwd=tmp_path)
