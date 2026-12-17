# Changelog

## 0.1.0.dev1

First release, part of kanban-claude 0.4.0.dev10. Install at user scope in every Claude account your boards run on: `claude plugin install kc-marketing@claude-kanban-plugin --scope user`. The `marketer` role also keeps `kc-seo`, so install that too. `telegram-channel-parser` can read a channel list from `~/.config/kc/telegram-channel-parser/.env`; it needs no key.

### Added

- `kc-marketing:marketer`, the marketing builder: copy, ads, channels, launch checklists and Telegram channel analysis as drafts in a pull request. The routing table of an earlier private project (filtered to this plugin's and `kc-seo`'s skills) and safety rules; anything published, sent or paid waits for the owner's `DECISION:` through a `needs_input` block, Wordstat calls included, since Yandex bills them per request. A skill step that asks the user becomes a `needs_input` block too. A landing page is a `designer` card, SEO a `seo` card: the marketer asks for one with a `needs_input` block.
- 10 marketing skills from an earlier private project (`ab-testing`, `ad-creative`, `copy-editing`, `copywriting`, `onboarding`, `referrals`, `ru-check`, `ru-score`, `ru-text`, `telegram-channel-parser`), each with its licence and provenance files.
- The `guidelines` skill: 10 marketing references from an earlier private project, with `projects/<name>/` paths pointing at the card's worktree.
- `telegram-channel-parser` reads its config from `~/.config/kc/telegram-channel-parser/` and caches in the plugin's data directory (`TGPARSER_CONFIG_DIR` and `TGPARSER_CACHE_DIR` override both). The SKILL.md commands run the scripts and templates from `${CLAUDE_SKILL_DIR}`, so they work from the card's worktree.
