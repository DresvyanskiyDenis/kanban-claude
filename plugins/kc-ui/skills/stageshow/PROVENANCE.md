# Provenance

- Source: https://github.com/benjitaylor/skills (folder `stageshow`, install line `npx skills add benjitaylor/skills --skill stageshow`)
- Commit: 299140fafd08df55a9c234e610c3f64af3f45531
- Installed: 2026-11-13, by hand (sparse clone, reviewed, copied; `npx skills add` not used)
- Licence: MIT, Copyright (c) 2026 Benji Taylor (`LICENSE`). Third-party artwork is NOT MIT: see `NOTICE.md` (`assets/app-icons.ts` app-bundle icons; `kit/brands/` SVGL MIT, payment-icons Apache-2.0, Cryptocurrency Icons CC0, official Linear/Amex/Circle assets under their brand terms).
- Runtime dependencies: none for the skill text. To preview/film: Node >= 20.19, `npm install` in this folder (react, react-dom, lucide-react 0.468.0; dev: vite, typescript, @vitejs/plugin-react, playwright-core, postcss; optional: portless), and a local Google Chrome (or CHROME_PATH) for `scripts/film.mjs`. Nothing is installed yet.
- Removed: nothing. Folder copied unmodified; only this file was added.
- Review notes: no hooks, no `allowed-tools`, no network calls or credential reads in scripts, no eval or obfuscated code; base64 blobs are six plain PNG icons. Untouched: root-level CLAUDE.md/AGENTS.md of the upstream repo were not copied.
