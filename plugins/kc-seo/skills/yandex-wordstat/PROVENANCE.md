# Provenance

- Source: https://github.com/artwist-polyakov/polyakov-claude-skills (folder `plugins/yandex-wordstat/skills/yandex-wordstat`)
- Commit: 769a6be8da8207f389454138a56cca18ff838e00
- Installed: 2026-11-14, by hand (shallow clone, reviewed, copied; no plugin or marketplace install)
- Licence: MIT, Copyright (c) 2025 Aleksandr Poliakov (`LICENSE`, copied from the repo root).
- Runtime dependencies: bash, curl, python3 (config parsing in `scripts/common.sh`), openssl 1.1.1+ (IAM mode only). `scripts/missed_demand.py` is a PEP 723 script: run it with `uv run --script scripts/missed_demand.py ...`; it pulls `openpyxl==3.1.5` into uv's cache on first run. Nothing was installed.
- Credentials and env vars: `YANDEX_AI_API_KEY` (API-key mode; set in `config/.env`, listed empty in the repo-root `.env.example`), or IAM mode with a service-account key file named in `config/config.json` (`auth.service_account_key_file`) and a folder ID. Not created. Obsolete `YANDEX_WORDSTAT_TOKEN` and `YANDEX_WORDSTAT_BACKEND` must stay unset.
- Network: `https://searchapi.api.cloud.yandex.net/v2/wordstat` and, in IAM mode, `https://iam.api.cloud.yandex.net/iam/v1/tokens`. No telemetry. Cache in `cache/` inside this folder.
- COST: every API call is billed by Yandex Cloud (about 20 RUB per 1,000 requests, to verify on the price list). Needs the owner's OK before the first real run, and a budget per run.
- Run: `cd .claude/skills/yandex-wordstat && bash scripts/top_requests.sh --phrase "<phrase>"` (see `SKILL.md` for the other scripts). Not run: no credentials, and the brief excluded the Yandex skills from smoke tests. Offline tests exist in `scripts/tests/` (not run).
- Removed: nothing.
- Edited: `scripts/missed_demand.py` line 4, unpinned dependency pinned to the current PyPI release (3.1.5, uploaded 2024-06-28):

````
# dependencies = ["openpyxl"]
````
- Review notes: no hooks, no `allowed-tools`, no download-and-execute, no telemetry. Private key material is written to temporary files by `common.sh` for the JWT signature (read the comments there before use). Read-only API (statistics only).
- Known limits: Wordstat quota is small and per account (`scripts/quota.sh`); limits and prices change, check them in the Yandex Cloud console.
