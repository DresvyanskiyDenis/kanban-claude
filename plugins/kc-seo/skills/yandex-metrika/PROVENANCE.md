# Provenance

- Source: https://github.com/artwist-polyakov/polyakov-claude-skills (folder `plugins/yandex-metrika/skills/yandex-metrika`)
- Commit: 769a6be8da8207f389454138a56cca18ff838e00
- Installed: 2026-11-14, by hand (shallow clone, reviewed, copied; no plugin or marketplace install)
- Licence: MIT, Copyright (c) 2025 Aleksandr Poliakov (`LICENSE`, copied from the repo root).
- Runtime dependencies: bash, curl, awk. Report scripts need no Python. Offline test: `uv run --no-project --script scripts/tests/test_conversions.py` (stdlib only, fake `curl`).
- Credentials and env vars: `YANDEX_METRIKA_TOKEN` in `config/.env` (listed empty in the repo-root `.env.example`). Issue the OAuth token with scope `metrika:read` ONLY. Not created.
- Network: `https://api-metrika.yandex.net`. No telemetry. Cache in `cache/` inside this folder.
- Run: `cd .claude/skills/yandex-metrika && bash scripts/counters.sh`, then e.g. `bash scripts/traffic_summary.sh --counter <ID> --date1 2026-10-01 --date2 2026-10-31`. Not run against the live API (no token; brief excluded the Yandex skills from smoke tests).
- Test 2026-11-14: `scripts/tests/test_conversions.py` run from a scratchpad copy after the edits below: 9 tests, OK.
- Removed, to make the skill read-only (upstream could create or delete segments and grant counter access, both gated only by `--apply`):
  - `scripts/segments.sh`, `scripts/grants.sh`, `scripts/management_json.py` (used only by those two), `scripts/tests/test_management.py`, `references/SEGMENTS.md`, `references/ACCESS.md`.
  - In `SKILL.md`: the whole section `## Сегменты и доступы`, the `segments.sh` and `grants.sh` table rows, the paragraph about Python for those scripts, the two reference links, the cache sentence about segments and grants, the trigger words `создать сегмент, доступ к счётчику, выдать доступ рекламному кабинету`, and the description words `API-сегменты и доступы к счётчикам`. The scope sentence now reads: `metrika:read`. Права `metrika:write` не нужны и не запрашиваются.
  - In `config/README.md`: the `metrika:write` scope line and the two check commands for the removed scripts.
  - Original `SKILL.md` scope text, quoted:

````
Требуется `YANDEX_METRIKA_TOKEN` в `config/.env`. Для чтения нужен доступ
`metrika:read`, для создания сегментов и управления доступами — `metrika:write`.
````
  - Original `config/README.md` scope lines, quoted:

````
   - `metrika:read` — отчёты, счётчики, сегменты и разрешения на чтение;
   - `metrika:write` — создание и удаление сегментов, выдача и изменение доступов.
````
- Left in place: dead helpers in `scripts/common.sh` (`management_json`, `require_max_characters`, `load_counter_access`) and `metrika_mgmt_request`, which accepts POST, PUT and DELETE. No remaining script calls it with anything but GET (the goals refresh and `load_counter_access`). `API_REFERENCE.md` documents the whole API, including writes it does not use.
- Review notes: no hooks, no `allowed-tools`, no download-and-execute, no telemetry. The token is passed to curl through a private header file, not argv.
- Known limits: the Metrika API has soft rate limits (see `SKILL.md`, "Лимиты API"). `direct_costs.sh` and `direct_clients.sh` only return data for counters linked to Yandex Direct (not verified).
