# Provenance

- Source: https://github.com/coreyhaines31/marketingskills (folder `skills/copywriting`)
- Commit: 1f837447b20bb6f0e72d87b80ece1c221c362c7d
- Installed: 2026-11-14, by hand (shallow clone, reviewed, six skill folders copied; marketplace plugin not used)
- Licence: MIT, Copyright (c) 2025 Corey Haines (`LICENSE`, copied from the repo root).
- Runtime dependencies: none. Markdown (plus `evals/evals.json`, inert test data). English-language skills.
- Credentials and env vars: none. Reads `.agents/product-marketing.md` (or `.claude/product-marketing.md`) if it exists; it does not exist in this repo and the `product-marketing` skill is not installed, so the skill falls back to asking questions.
- Sponsorship: the upstream repo is funded by disclosed partners (`partners.json`, `tools/PARTNERS.md`), not copied. A grep over all six folders for partner, sponsor and referral-link text found only the ad-creative footer quoted under `ad-creative`.
- Removed: nothing. Folder copied unmodified; only `LICENSE` and this file were added.
- Review notes: `SKILL.md` read in full; `references/ai-tells.md`, `copy-frameworks.md`, `natural-transitions.md` and `evals/evals.json` grepped and skimmed. Links are citations only.
- Known limits: English conventions (the anti-AI-tell rules, CTA examples, em-dash ban). For Russian copy use it for structure and the claim-support discipline, and run `ru-text` / `ru-check` on the result.
