---
name: setup
description: Install or upgrade the kanban-claude daemon on this machine (macOS or Linux). Use when the user runs /kanban-claude:setup, or a SessionStart line asks to run it. Installs the runtime with uv, probes claude, loads the daemon's service (a LaunchAgent on macOS, a systemd user unit on Linux) and checks that the daemon holds its lock.
disable-model-invocation: true
---

# kanban-claude setup

Run exactly this and nothing else, passing along any flags the user gave (`--no-daemon`, `--yes`, `--claude-bin PATH`, `--claude-config-dir DIR`):

```sh
sh "${CLAUDE_PLUGIN_ROOT}/skills/setup/scripts/bootstrap.sh"
```

The script installs the runtime this plugin ships, then runs `kanban setup`. Setup is safe to rerun and doubles as the upgrade: when the plugin is newer than the installed daemon it migrates the database, restarts the daemon and rewrites `installed.json`.

Setup records the Claude config directory of the session that runs it. If the user wants workers to use another one, they pass `--claude-config-dir`.

## When to upgrade

The plugin updates its role prompts and skills for new runs; a resumed session keeps the ones it started with. The daemon, the `kanban` CLI the workers call and the run protocol (`protocol.md`) are the installed runtime and stay old until setup runs, so a new skill may name a flag the old CLI lacks.

Setup restarts the daemon (`launchctl kickstart -k` on macOS, `systemctl --user restart` on Linux); the daemon and dispatch are down for a moment. Runners are detached processes: the new daemon finds each live one by pid and start time and leaves it alone, so a running card is not stopped. It finishes on the runner code it already loaded, and its `kanban` calls use the new CLI. Setup does not check for running cards, so upgrade between cards, when `kanban --board <slug> list --status running` is empty.

## Reading the result

- Exit 0: relay the last lines, then add the owner permissions below.
- Any other exit: show the message as printed. Each one names its own fix command; do not improvise a different one and do not retry in a loop.
- "not logged in": the user logs in themselves. Tell them to type `! claude /login`, with the `CLAUDE_CONFIG_DIR=<dir>` prefix the message prints when it is not the default directory, then rerun.
- "probe agent does not resolve": the plugin is not enabled at user scope in that config directory. The message prints the `/plugin install` command to run in the Claude Code that uses it.
- A `warning: ... is not lingering` line (Linux): relay it. The daemon stops at logout until the user types `! loginctl enable-linger $USER`; never run it for them.
- "systemctl is not on PATH": the host has no systemd (a container, WSL without it). Rerun with `--no-daemon`; the user starts the daemon with `kanban daemon`.
- Never read, print or pass on any token, key or password; setup captures none.

## Role plugins

Every role run loads kanban-claude plus the plugins its record names, and each of those needs a user-scope install in every Claude config directory a board uses; without one, the role is held (`role_check_failed`) and its cards wait. After exit 0, run `kanban roles --json`, collect the `plugins` of the active roles, and run `kanban doctor`: check 9 names each one missing and the config directory it is missing from.

- Install each missing plugin yourself, one call per plugin and config directory: `claude plugin install <plugin>@<marketplace> --scope user`, with the `<plugin>@<marketplace>` id from `kanban roles --json` and prefixed with `CLAUDE_CONFIG_DIR=<dir>` for a config directory other than the default. That covers the role plugins `kc-code`, `kc-research`, `kc-review`, `kc-ui`, `kc-marketing`, `kc-seo`, `kc-deck` and, only when `roles.atlassian.enabled` is set, `kc-atlassian` from this plugin's own marketplace, `claude-kanban-plugin`, and the third-party plugins the records name (`ponytail`, `frontend-design`, `last30days`, `claude-seo`; `claude-seo`'s marketplace is `AgriciDaniel/claude-seo`). Report each result to the owner: installed, or failed with the error's first line.
- Never add a marketplace: adding one is the owner's trust decision. When a marketplace is missing in a config directory, its installs fail; give the owner the paste-ready `claude plugin marketplace add <source>` (with the same prefix; `DresvyanskiyDenis/kanban-claude` for `claude-kanban-plugin`), skip that marketplace's plugins and go on with the rest.
- Rerun `kanban doctor` and relay check 9.

`kc-ui`'s media pipeline also needs `FAL_KEY` and `GEMINI_API_KEY` in `~/.config/kc/kc-ui/.env`, which the owner writes; never create or read that file. The keys of `yandex-metrika`, `yandex-wordstat` and `telegram-channel-parser` go in `~/.config/kc/<skill>/`, as each skill's `config/README.md` says; the owner writes them too.

## Owner permissions

After exit 0, merge these read-only owner verbs into `permissions.allow` of the project's `.claude/settings.json` (create the file if it is missing, keep every existing entry, skip a rule that is already there) and tell the owner what you added. Each verb has a bare rule and a `*` rule, because the bare command does not match `kanban show *`. Never add a verb that writes.

```json
{"permissions": {"allow": ["Bash(kanban show)", "Bash(kanban show *)", "Bash(kanban list)", "Bash(kanban list *)", "Bash(kanban watch)", "Bash(kanban watch *)", "Bash(kanban digest)", "Bash(kanban digest *)", "Bash(kanban stats)", "Bash(kanban stats *)", "Bash(kanban roles)", "Bash(kanban roles *)"]}}
```
