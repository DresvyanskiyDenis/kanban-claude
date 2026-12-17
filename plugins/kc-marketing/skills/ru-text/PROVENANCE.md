# Provenance

- Source: https://github.com/talkstream/ru-text (folder `skills/ru-text`)
- Commit: e398aec9e6f02d1bf28ae5a79a118e2404d52e90
- Installed: 2026-11-14, by hand (shallow clone, reviewed, three skill folders copied; plugin, `npx skills` and the README's install-it-yourself prompt not used)
- Licence: MIT, Copyright (c) 2026 Arseniy Kamyshev (`LICENSE`, copied from the repo root).
- Runtime dependencies: none. Static Markdown, no scripts, no network, no env vars, no credentials. `ru-check` and `ru-score` read `../ru-text/references/` (sibling folder), so install all three together.
- Removed: nothing. Folder copied unmodified; only `LICENSE` (upstream repo root) and this file were added. The upstream `tools/`, `docs/`, `assets/` and plugin manifests were not copied.
- Review notes: `SKILL.md` frontmatter carries `metadata.openclaw.always: true` and a homepage URL (`ru-text.org`), ignored by Claude Code; `agents/*.yaml` are for Codex and Gemini and unused. Grep over all references: no URLs except the book and tool links in `references/sources.md`, no shell commands, no hidden or zero-width characters, no promotional text. The nine reference files (about 270 KB, `addenda.md` alone 109 KB) were grepped and skimmed, not read line by line.
- Known limits: the description says typography is applied "silently on any Russian output", so it can fire on every Russian reply. Russian text only. The reference corpus is large; the skill loads files by task.
