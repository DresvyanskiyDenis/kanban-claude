#!/bin/sh
# SessionStart (P14): keep each npm package of kc-ui, with its node_modules, in the plugin data
# dir. The scripts run from there: ESM import ignores NODE_PATH and any node_modules outside the
# importing file's parent folders, and an update replaces the plugin folder.
#
# Layout: <data>/<name> is a symlink to <data>/<name>-<key>, where <key> hashes the package's
# files (lockfile and setup script included) and `node -v`. A new key installs into a temp dir
# and is swapped in only after npm succeeded, so a run already in flight keeps its old tree; an
# old tree goes a day after it was retired. An existing key writes nothing.
#
# A card run ($KANBAN_TASK set) installs in the foreground; an owner session starts the install
# in the background and returns at once. Skips and failures print one line on stdout (the
# model reads it); the hook always exits 0.
data="${CLAUDE_PLUGIN_DATA:-}"
root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
[ -n "$data" ] || exit 0
mkdir -p "$data" || exit 0

if [ -z "${KANBAN_TASK:-}" ] && [ -z "${KC_UI_FOREGROUND:-}" ]; then
  export KC_UI_FOREGROUND=1
  if command -v setsid >/dev/null 2>&1; then
    setsid sh "$0" >>"$data/install.log" 2>&1 </dev/null &
  else
    nohup sh "$0" >>"$data/install.log" 2>&1 </dev/null &
  fi
  exit 0
fi

lock="" tmp=""
release() {
  [ -n "$tmp" ] && rm -rf "$tmp"
  [ -n "$lock" ] && rmdir "$lock" 2>/dev/null
  lock="" tmp=""
}
trap release EXIT
trap 'release; exit 1' INT TERM
node_v=$(node -v 2>/dev/null)

sync_pkg() {  # <name> <source dir> [setup]
  name=$1 src=$2 setup=${3:-}
  key=$({ (cd "$src" && find . -path ./node_modules -prune -o -type f -exec cksum {} + \
    | LC_ALL=C sort); echo "$setup $node_v"; } | cksum | cut -d' ' -f1)
  dir="$name-$key" link="$data/$name"
  cur=$(readlink "$link" 2>/dev/null)
  if [ ! -d "$data/$dir" ]; then
    # A lock left by a killed start frees itself after 30 minutes.
    find "$data" -maxdepth 1 -name "$name.lock" -mmin +30 -exec rmdir {} \; 2>/dev/null
    if ! mkdir "$data/$name.lock" 2>/dev/null; then
      echo "kc-ui: $name is being installed by another session; $link may be missing or older until it finishes"
      return 0
    fi
    lock="$data/$name.lock" tmp="$data/$dir.tmp.$$" log="$data/$name.install.log"
    mkdir "$tmp" && (cd "$src" && tar -cf - --exclude=./node_modules .) | (cd "$tmp" && tar -xf -)
    if (cd "$tmp" && npm ci --no-audit --no-fund >"$log" 2>&1 \
      && { [ -z "$setup" ] || npm run "$setup" >>"$log" 2>&1; }) && mv "$tmp" "$data/$dir"; then
      tmp=""
    else
      release
      echo "kc-ui: installing $name failed, see $log; $link is ${cur:-missing}${cur:+ (the previous install)}; retried at the next start"
      return 0
    fi
    release
  fi
  if [ "$cur" != "$dir" ]; then
    ln -s "$dir" "$data/.$name.new.$$"
    # shortcut: GNU mv -T, else BSD/macOS mv -h; a mv with neither would move into the old tree.
    mv -T "$data/.$name.new.$$" "$link" 2>/dev/null || mv -h "$data/.$name.new.$$" "$link"
    [ -n "$cur" ] && [ -d "$data/$cur" ] && touch "$data/$cur"  # its retirement starts now
  fi
  find "$data" -maxdepth 1 -name "$name-*" ! -name "$dir" -mmin +1440 -exec rm -rf {} + 2>/dev/null
}

sync_pkg stageshow "$root/skills/stageshow"
sync_pkg media "$root/skills/guidelines/references/pipeline/media"
exit 0
