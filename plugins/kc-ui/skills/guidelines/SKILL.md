---
name: guidelines
description: "Reference docs of the designer role, read on demand: how to choose and adapt a project's DESIGN.md, the quality gates for any page, the animation and 3D library picks, the client-site base (DE/EU market, GDPR, Impressum, BFSG), and the site pipeline with its deploy, media, QA, review and template files and five Workflow scripts. Load it when a card needs one of these files; it holds no procedure of its own."
---

# Guidelines

Reference files of the kc-ui designer: its guidelines, `PIPELINE.md` and
`pipeline/`. Read the one the step needs, not all of them. Their paths are relative to
`${CLAUDE_SKILL_DIR}/references/`. In these files, `<worktree>` is the root of the card's worktree,
where the product lives.

| File | Read when |
|---|---|
| `design-md.md` | choosing, fetching or adapting a project's `DESIGN.md` |
| `quality-gates.md` | verifying any page: screenshots, a11y, performance, visual regression |
| `libraries.md` | picking an animation, particle, physics, 3D or sound library |
| `site-base-ru.md` | client-site work (DE/EU market, GDPR, Impressum, BFSG, stack decisions, redeploy); Russian |
| `PIPELINE.md` | running the site pipeline with the `kc-ui:site` skill (interview, Claude Design, legal, media, animation, critique, deploy); Russian |
| `pipeline/review/human-gate.md` | where the pipeline's four human review gates sit and how `human-review` runs there |
| `pipeline/templates/goal.template.md` | writing a site's `goal.md`, the contract every pipeline step reads |
| `pipeline/media/` | generating, verifying and optimising images (`README.md` first); the keys are in `~/.config/kc/kc-ui/.env` and the runnable copy with `node_modules` is `${CLAUDE_PLUGIN_DATA}/media` |
| `pipeline/qa/IMPECCABLE.md` | the deterministic anti-slop check on a built site |
| `pipeline/deploy/` | the home-server deploy template (Dockerfile, nginx, compose, Cloudflare tunnel); copied into the worktree only when `goal.md` says `target=home-server` |
| `pipeline/workflows/*.js` | the five pipeline steps: `legal`, `media`, `animation`, `critique`, `deploy`. Each takes `args.root` (the worktree root); `deploy` also `args.template` (`pipeline/deploy/` here), `media` also `args.media` (`${CLAUDE_PLUGIN_DATA}/media`) |

`Workflow` is not among a card run's tools, so the five scripts are references: follow their
steps by hand, in order. Run nothing from `pipeline/media/` in this folder; use the data copy.

**kc-ui (local change):** where these files or scripts name an agent type (`agentType`: `frontend-developer`, `general-purpose`, `ai-engineer`, `app-builder`), spawn `kanban-claude:card-helper`. Where they ask, wait or stop for a human (the four GATEs, `human-review`, `poll`, a go/no-go), use `kanban attach $KANBAN_TASK <file>` and `kanban block $KANBAN_TASK --kind needs_input --live --reason "<what to look at>"`; never run `npx … human-review`.
