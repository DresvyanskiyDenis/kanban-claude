# Provenance

- **Source:** https://github.com/CodeAlive-AI/ai-driven-development/tree/main/skills/ux-best-practices
- **Commit:** `ac9f3506f058ff993449f1deeab428162331457f` (2026-11-13T22:48:44+08:00, "Sync FPF skill with upstream library"); shallow, sparse clone of `main`
- **Installed:** 2026-11-13, project scope only (an earlier private project)
- **Licence:** MIT, Copyright (c) 2026 CodeAlive-AI. Upstream repo-root `LICENSE` copied here as `LICENSE`.
- **Licence caveat:** MIT covers CodeAlive's own text. `SKILL.md` ("Attribution") says the `references/audit/` framework comes from "Making UX Decisions" by Tommy Geoco, and the principles from Laws of UX by Jon Yablonski (CC BY-NC-ND 4.0). Terms for those upstream works were not checked. Review before redistributing this folder.
- **Vetting:** every file read in full (30 files); text-only, no scripts, no hooks, no `allowed-tools`, no binaries, no hidden or tag-block characters. `agents/openai.yaml` is inert Codex display metadata, kept as shipped.

## Removed from upstream (the only edit, in `SKILL.md`)

Removed because it makes the agent fetch instructions from an unpinned remote branch at runtime and "apply every fetched rule". The remote file was benign when read on 2026-11-13 (8,055 bytes, a plain rule list), but its content can change at any time.

Line 12:

```
- **Quick code-level check of specific files:** use [Vercel Web Interface Guidelines](#vercel-web-interface-guidelines).
```

Lines 86-91 (whole section):

```
## Vercel Web Interface Guidelines

1. Fetch `https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md` with WebFetch or the `fetch-url-as-markdown` skill; it holds every rule and the output format.
2. Read the files from the argument; if none were given, ask which files to review.
3. Apply every fetched rule and report findings in its terse `file:line` format.
```

Left as shipped, now dead: the `description` clause "or for Vercel Web Interface Guidelines compliance", the `argument-hint` field, and the "Code-level rules from vercel-labs/web-interface-guidelines" attribution bullet.

To restore, paste the removed text back. Safer: pin the URL to a commit SHA of `vercel-labs/web-interface-guidelines` instead of `main`.

## Precedence note

`SKILL.md` says the topical `references/*.md` files win over `references/audit/`. Several `audit/` visual rules (gradients, glass, shadows, borders, card grids) conflict with the `taste` skill's visual rules.
