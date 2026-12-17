# Changelog

## 0.1.0.dev2

Part of kanban-claude 0.4.0.dev12. Bumped from 0.1.0.dev1 so `claude plugin update` picks the change up; an unchanged version is reported as already latest.

### Removed

- The `deck` skill moved to `kc-deck` as `presentation`, the skill of the new `presenter` role. The designer's Deck row now blocks a deck card with `--kind capability` so the owner reassigns it to `presenter`; the quality gates, the guidelines table, `taste`'s description and the routing eval's deck case (now `none`) no longer name `deck`.
- The `SessionStart` hook no longer installs the `deck` package; `stageshow` and the media pipeline stay.

## 0.1.0.dev1

First release, part of kanban-claude 0.4.0.dev9. Install at user scope in every Claude account your boards run on: `claude plugin install kc-ui@claude-kanban-plugin --scope user`; it brings `frontend-design@claude-plugins-official` as a dependency. The media pipeline reads `FAL_KEY` and `GEMINI_API_KEY` from `~/.config/kc/kc-ui/.env`.

### Added

- `kc-ui:designer`, the interface builder, moved from `kanban-claude:designer`, with an earlier private project's design-system rule, guidelines table, skill routing, safety rules and the procedure of its `ui` skill. Owner review gates and outward actions become `needs_input` blocks.
- 22 skills from an earlier private project (all but `ui`), each with its licence and provenance files. Paths point at each skill's base directory and the card's worktree instead of that project's root; `hallmark` runs only when named (`disable-model-invocation`).
- The `guidelines` skill: the `guidelines/`, `PIPELINE.md` and `pipeline/` of an earlier private project (deploy, media, QA, review, templates and five Workflow scripts, which stay references because `Workflow` is not in a run's tools). The scripts take the worktree from `args.root`, the deploy template from `args.template` and the media package from `args.media`.
- The site starter (Astro and Tailwind v4) under `skills/site/assets/starter/`.
- A `SessionStart` hook (`hooks/install-deps.sh`) that keeps `deck`, `stageshow` and the media pipeline in the plugin data directory: `<data>/<package>` links to a tree keyed by the package's files and `node -v`, installed with `npm ci` (`npm run setup` for `deck`) in a temp dir and swapped in only after it succeeded, so a running card keeps its old tree; an unchanged key writes nothing, and a retired tree is deleted a day later. A card run installs in the foreground, an owner session in the background (`<data>/install.log`). It never fails the session; a skipped or failed install prints one line, is logged in `<data>/<package>.install.log` and is retried at the next start.
- `mcp/designer.json` (moved from the core): Playwright, shadcn and Chrome DevTools, each pinned to an exact version.
- Maintainer tools: `tools/check-routing.py` checks `agents/designer.md`'s routing against `skills/`; `tools/routing-eval` runs its prompts as `kc-ui:designer`.
