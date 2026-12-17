# Provenance: taste (tasteskill 2.5.1)

Vendored from <https://github.com/Leonxlnx/taste-skill> (MIT, see `LICENSE`).

| | |
|---|---|
| Version | **v2.5.1** (tag `v2.5.1`, merge commit `f6b76575f949707b4e3c37cd86cb44b0b98643e8`, 2026-11-07) |
| Taken from | `skills/taste-skill/` of that tag (what upstream's `install.sh` links). Not taken: `tests/`, `examples/`, root `README.md`, `CHANGELOG.md` |
| Came from | an earlier private project, copied whole 2026-11-16 |
| Vetted | 2026-11-16, static read, nothing executed except `node --check` (all 20 `.mjs` parse) |

## Local changes (re-apply after every update)

1. **`SKILL.md` frontmatter: the `hooks: Stop` block is removed**, and one HTML comment marks the spot.
   Upstream registers `gate.mjs --hook claude` as a Stop hook the moment the skill is invoked, in any
   project, with a 600 s timeout. Global hooks are the owner's call, so it is off. Its command also falls
   back to `$CLAUDE_PROJECT_DIR/.claude/skills/design-taste-frontend/scripts/gate.mjs` (a path inside
   the repo being worked on) when earlier candidates are missing. (Upstream's folder name; here it is `taste/`.)
   Re-apply: delete the lines from `hooks:` up to the closing `---` of the frontmatter, then add
   `<!-- local change: the upstream frontmatter \`hooks: Stop\` block is removed; see PROVENANCE.md -->`
   on the line after it.
2. `LICENSE` copied from the upstream repo root (the skill folder upstream has none).
3. **Renamed for kc-ui (2026-11-16):** `SKILL.md` frontmatter `name: taste` (was `design-taste-frontend`);
   the description is upstream's, prefixed with "kc-ui's copy of tasteskill 2.5.1." (so it now says
   "tasteskill 2.5.1" twice; harmless).
4. `references/gate.md`, section "As a hook": the install-folder list (`design-taste-frontend` under
   `.claude/`, `.agents/`, `~/.claude/`, `~/.agents/`) is cut to the one project path
   `$CLAUDE_PROJECT_DIR/.claude/skills/taste/`. It is prose about the removed upstream hook command;
   no script reads it. Re-apply the same way after an update.
5. **Local change 2026-11-16 (routing):** `SKILL.md` frontmatter `description` rewritten (939 → 772 chars):
   front-loads the new-site build and art direction, ends with "Not for: an existing vibecoded screen
   (use unslop), critique or polish of a finished build (use impeccable), app screens and dashboards
   (use dashboard-design), decks (use deck)". Dropped: "redesign, restyle, polish or review" triggers,
   the "page looks generic" trigger, and the doubled "tasteskill 2.5.1" from item 3. Routing lives in
   `agents/designer.md`. Re-apply after an update.

SKILL.md prose still says "in Claude Code it also runs when you finish". With the hook off that is false:
run the gate by hand (below); its step 6 already tells the agent to.

## Vetting findings (v2.5.1)

- No telemetry, no analytics, no `npx` / `npm install` / `pip` / `@latest` anywhere; no text telling the
  agent to skip approval or touch settings. No symlinks, dotfiles or native binaries in the folder.
- Subprocesses (array args, no shell): headless Chrome (no `--no-sandbox`, no `--disable-web-security`),
  `ffmpeg` (optional, WebP encode), `node` on sibling scripts. `gate.mjs` adds a watchdog that kills only
  its own check's process group and deletes only the Chrome profile folders it created.
- Network from scripts: `photos.mjs search|fetch` (GET only: Wikimedia Commons API, `upload.wikimedia.org`,
  `picsum.photos/id/<number>`; the search words go to Wikimedia; only CC0, CC BY, CC BY-SA and public
  domain JPEGs; hosts pinned, JPEG magic checked). `icons.mjs fetch` (jsDelivr, versions pinned,
  logos by commit SHA). `assets/components/fx-map/bake.mjs` (manual only: POSTs a bounding box around the
  client's coordinates to overpass-api.de). Everything else is loopback: every local server binds
  `127.0.0.1` with a path-traversal guard, and Chrome DevTools is `127.0.0.1` on a random port.
- Generated pages: `assets/starter.html` links Google Fonts (a page-visitor privacy point for EU
  clients; self-host the faces if that matters). `system.js` POSTs a form only to the page's own endpoint.
  No beacons, no cookies, no remote scripts in the kit.
- Writes: `.taste-skill/` in the project folder; Chrome profiles under the OS temp folder; icon cache in
  `$TMPDIR/taste-skill-icons-cache`. Opt-in only: `TASTE_SKILL_RECENT` (a shared history file),
  `TASTE_SKILL_TMP`, `TASTE_SKILL_ICON_CACHE`, `CHROME_PATH`.
- Size: 1632 files, 40 MB (photos 12 MB, objects 6 MB, icons 6 MB, layout 5 MB, scenes 3 MB).
- Not read line by line: `scripts/consistency.mjs` (11.5k lines). Checked by pattern sweep and the
  fetch / spawn / write sites.

## Run the gate by hand

Needs Node 22+ and Chrome (`CHROME_PATH` to override; `/usr/bin/google-chrome` is found). Foreground,
one at a time, from the project folder (`projects/<slug>/...`):

```bash
S=<this skill's folder>/scripts
node $S/gate.mjs --start index.html --kind <software|gaming|tech|product|service|place> \
  --category "<what is sold>" --primary "<main action>"      # arm, before any page exists
node $S/gate.mjs index.html                                   # last line: GATE: PASS | FAIL | OPEN | SETUP | ERROR | OFF
```

`start.mjs deal` also arms it. State lives in `.taste-skill/` (add it to the client project's `.gitignore`).
`gate.mjs --done "<what the user said>"` closes a build the user ended.

## The Stop hook, if the owner wants it (documented, NOT registered)

Put it in the project's `.claude/settings.json`, never the global one: it fires on every Stop of every
session in that scope, exits at once when no build is armed, and while a build is armed it can block a
finish up to `rounds + 4` times (default 3 rounds); a fresh check is a few minutes of headless Chrome.

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command", "command": "node \"$CLAUDE_PROJECT_DIR/.claude/skills/taste/scripts/gate.mjs\" --hook claude", "timeout": 600 } ] }
    ]
  }
}
```

It reads only `cwd`, `session_id` and `stop_hook_active` from the hook's stdin and blocks by printing
`{"decision":"block",...}` with exit 0. Upstream's own text: `references/gate.md`, "As a hook".
