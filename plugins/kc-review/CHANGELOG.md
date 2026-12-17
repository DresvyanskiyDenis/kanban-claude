# Changelog

## 0.1.0.dev1

First release, part of kanban-claude 0.4.0.dev9. Install at user scope in every Claude account your boards run on: `claude plugin install kc-review@claude-kanban-plugin --scope user`.

### Added

- `kc-review:warden`, the independent pull request reviewer, moved from `kanban-claude:warden`. It loads `kc-review:kanban-code-review` first and delegates to `kc-review:review-helper`.
- `kc-review:review-helper` and the `kanban-code-review` skill with `preflight.py`, moved from kanban-claude.
