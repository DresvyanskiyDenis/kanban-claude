# PROVENANCE: better-interface (trial)

- Source: https://github.com/jakubkrehel/skills, folder `skills/better-interface/`
- Commit: 6c2120103600407a1a9986afd834e73144ef8998 (2026-11-16)
- Licence: MIT (LICENSE copied from the repo root)
- Status: **trial**, vendored 2026-11-16. Keep it only if a review run proves useful (see gap below).
- Vetted 2026-11-16: every file read. Markdown only, no scripts, no URLs, no installs, no network calls, nothing that skips approval or touches settings (grep checked). It says a review is read-only unless the user also asks for fixes. Removed: `agents/openai.yaml` (Codex metadata).
- **Gap:** it is an orchestrator for six domain skills and only three exist here. Vendored: better-layout, better-typography, better-colors. NOT vendored: better-accessibility, better-writing, better-ui, and `interface-review` (change-scoped review, user-invoked upstream). Upstream's rule for a missing owning skill is "mark that domain `Not reviewed`, name it and continue ... do not substitute a neighbour". So here a run always reports Accessibility, Writing and UI as `Not reviewed`, and its accessibility escalation triggers (no accessible name, no focus ring, reduced motion, contrast) are never confirmed by an owner. For a branch, PR or uncommitted-diff review it tells the user to run `interface-review`, which does not exist here. Not edited: ux-best-practices, modern-web and impeccable cover those jobs here, but mapping them is a local change to make deliberately.
