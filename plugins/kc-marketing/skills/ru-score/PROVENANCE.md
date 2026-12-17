# Provenance

- Source: https://github.com/talkstream/ru-text (folder `skills/ru-score`)
- Commit: e398aec9e6f02d1bf28ae5a79a118e2404d52e90
- Installed: 2026-11-14, by hand (shallow clone, reviewed, three skill folders copied; plugin, `npx skills` and the README's install-it-yourself prompt not used)
- Licence: MIT, Copyright (c) 2026 Arseniy Kamyshev (`LICENSE`, copied from the repo root).
- Runtime dependencies: none. Static Markdown, no scripts, no network, no env vars, no credentials. `ru-check` and `ru-score` read `../ru-text/references/` (sibling folder), so install all three together.
- Removed: nothing. Folder copied unmodified; only `LICENSE` (upstream repo root) and this file were added. The upstream `tools/`, `docs/`, `assets/` and plugin manifests were not copied.
- Review notes: frontmatter `allowed-tools: Read, Grep, Glob`, `disallowed-tools: Write, Edit, NotebookEdit, Bash, PowerShell, Monitor`, `context: fork`. Read-only by design: returns a 0-10 score with remarks, never edits files.
- Known limits: depends on the sibling `ru-text/references/` folder. The score is a rubric judgement by the model, not a measurement.
