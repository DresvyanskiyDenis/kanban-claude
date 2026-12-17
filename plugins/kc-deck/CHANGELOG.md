# Changelog

## 0.1.0.dev1

First release, part of kanban-claude 0.4.0.dev12. Install at user scope in every Claude account your boards run on: `claude plugin install kc-deck@claude-kanban-plugin --scope user`. The first session start installs the exporter (Playwright 1.65.1 with its Chromium, dom-to-pptx 2.1.2) into the plugin's data directory.

### Added

- The `presenter` role, the deck builder: settles the output format first, builds from the starter on one brand pack, runs the contract gate, exports PDF or editable PPTX, inspects every rendered slide, then opens a pull request and requests review. Publishing or sending a deck waits for the owner's OK through a `needs_input` block.
- The `presentation` skill: `assets/starter.html` (the engine from the author's earlier presentation plugin with ten archetypes laid out on the owner's brand: stations, spine, witness notes, two-tone claims), `references/deck-contract.md` (§1-§8, with the lost §7 table marked as a gap), and `scripts/deck-export.mjs` with `check`, `verify`, `pdf` and `pptx`. Every command runs the same gate and refuses, never warns: a 0x0 deck, a slide outside `#deck`, a brand pack that sets geometry or is shadowed, a placeholder left in, a face that does not resolve, a failed load, overflow, and the constructions the PPTX cannot carry. `pptx` embeds every brand face in the file and refuses a face PowerPoint cannot carry (WOFF2-only, variable, `fsType` restricted, CSS family not the file's name), then reads the package back to prove each face is in it. Moved from kc-ui's deck skill; its style presets and template pack are dropped.
- The `brand` skill: one pack per deck (`brands/<name>/DESIGN.md` as the source, `tokens.css` pasted into the starter), the owner's pack (ultramarine accent, Onest and JetBrains Mono with Cyrillic, embedded in the PPTX), and `brand-lint.mjs` (hex drift between the two files, WCAG AA contrast in light and dark, the deck's block byte-equal to the pack).
- The `storyline` skill, loaded only on request: briefing, the one question, the arc in prose, a slide outline with one message per slide, vocabulary and a finding-or-inference provenance table.
- Hooks: SessionStart installs the exporter (pinned, install scripts off, idempotent, kc-ui's layout); PostToolUse on Write and Edit runs the gate on any deck HTML and hands refusals back to the model.
