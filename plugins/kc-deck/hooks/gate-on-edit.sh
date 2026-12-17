#!/bin/sh
# PostToolUse on Write|Edit: when the written file is a deck (an .html holding #deck and a
# section.slide), run the contract gate on it and hand every refusal back to the model (exit 2).
# Any other file passes untouched.
input=$(cat)
f=$(printf '%s' "$input" | node -e '
  let s = ""; process.stdin.on("data", (c) => (s += c)).on("end", () => {
    try { process.stdout.write(JSON.parse(s).tool_input?.file_path ?? ""); } catch { /* not ours */ }
  });' 2>/dev/null)
case "$f" in *.html) ;; *) exit 0 ;; esac
case "$f" in */export/*|*/node_modules/*) exit 0 ;; esac
[ -f "$f" ] || exit 0
grep -q 'id="deck"' "$f" && grep -q 'class="slide' "$f" || exit 0

exporter="${CLAUDE_PLUGIN_DATA:-}/presentation/scripts/deck-export.mjs"
if [ ! -f "$exporter" ]; then
  echo "kc-deck: $f is a deck, but the exporter is not installed yet ($exporter); the SessionStart hook installs it. The deck is ungated until then." >&2
  exit 2
fi
if out=$(node "$exporter" check "$f" 2>&1); then exit 0; fi
{ echo "kc-deck gate refused $f:"; printf '%s\n' "$out" | head -n 40; } >&2
exit 2
