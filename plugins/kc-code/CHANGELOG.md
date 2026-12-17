# Changelog

## 0.1.0.dev1

First release, part of kanban-claude 0.4.0.dev9. Install at user scope in every Claude account your boards run on: `claude plugin install kc-code@claude-kanban-plugin --scope user`.

### Added

- `kc-code:smith`, the code builder, moved from `kanban-claude:smith`. It slices work into `kanban-claude:card-helper` subagents.
- The `simplify-code-card` skill with `slop_gate.py`, moved from kanban-claude.
