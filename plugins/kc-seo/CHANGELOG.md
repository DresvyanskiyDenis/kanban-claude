# Changelog

## 0.1.0.dev1

First release, part of kanban-claude 0.4.0.dev10. Install at user scope in every Claude account your boards run on: `claude plugin install kc-seo@claude-kanban-plugin --scope user`. The `seo` role also keeps the third-party `claude-seo` plugin, which this manifest does not pull in: `claude plugin marketplace add AgriciDaniel/claude-seo` and `claude plugin install claude-seo@agricidaniel-claude-seo --scope user`. Keys: `YANDEX_METRIKA_TOKEN` in `~/.config/kc/yandex-metrika/.env` (mode 0600); for Wordstat, copy this plugin's own `skills/yandex-wordstat/config/config.example.json` to `~/.config/kc/yandex-wordstat/config.json` and put the service account key at `~/.config/kc/yandex-wordstat/service_account_key.json` (or `YANDEX_AI_API_KEY` in `~/.config/kc/yandex-wordstat/.env`), as each skill's `config/README.md` says.

### Added

- `kc-seo:seo`, the SEO builder: site audits, on-page and technical fixes, keyword demand and search analytics, ending in a report or a pull request. It routes to `claude-seo` and may start its subagents; it never appends `claude-seo`'s promotional footer and never runs its `install.sh`, extension installers or `seo-cockpit`. It runs `claude-seo` audits in its own session, never in a card-helper. Outward actions and paid calls, Wordstat included (billed per request), wait for the owner's `DECISION:`; a skill step that asks the user becomes a `needs_input` block.
- The `yandex-wordstat` and `yandex-metrika` skills from an earlier private project, with their licence and provenance files. The `marketer` role keeps this plugin too.
- Both skills read their keys from `~/.config/kc/<skill>/` and cache in the plugin's data directory (`WORDSTAT_*` and `METRIKA_*` `CONFIG_DIR` and `CACHE_DIR` override both). A relative `service_account_key_file` in wordstat's `config.json` resolves from its config directory. The SKILL.md commands run the scripts and templates from `${CLAUDE_SKILL_DIR}`, so they work from the card's worktree.
