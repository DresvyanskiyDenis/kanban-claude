#!/usr/bin/env bash
# Local addition (not upstream, see PROVENANCE.md): paging must go back by the oldest id of each page.

set -e

TEST_DIR="$(cd "$(dirname "$0")" && pwd)"
SCRIPT_DIR="$(cd "$TEST_DIR/.." && pwd)"
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/tg_paging_test.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT
# the settings and the cache stay in TMP_DIR, never in ~/.config/kc or the plugin data folder
export TGPARSER_CONFIG_DIR="$TMP_DIR/config" TGPARSER_CACHE_DIR="$TMP_DIR/cache"

mkdir -p "$TMP_DIR/scripts"
cp "$SCRIPT_DIR/common.sh" "$SCRIPT_DIR/parse_tg_posts.awk" "$SCRIPT_DIR/fetch_posts.sh" "$TMP_DIR/scripts/"
export TG_TEST_FIXTURES="$TEST_DIR/fixtures"
export TG_TEST_REQUESTS="$TMP_DIR/requests"
# fixtures/: t.me/s/durov and t.me/s/durov?before=540 as served on 2026-11-14 (ids 540-561 and
# 519-539, oldest first), cut down to the lines the parser reads. Any other page is answered
# the way t.me answers past the first post: HTML without posts.
cat >> "$TMP_DIR/scripts/common.sh" <<'EOF'

tg_fetch() {
    local page="${1#"$TG_BASE_URL/"}"
    printf '%s\n' "$page" >> "$TG_TEST_REQUESTS"
    cat "$TG_TEST_FIXTURES/${page/\?before=/_before_}.html" 2>/dev/null || echo '<html></html>'
}
EOF

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

# $1 = --limit, $2 = expected post count, rest = expected requests in order
check() {
    local limit="$1" want="$2" posts="$TMP_DIR/cache/channels/durov/posts.tsv"
    shift 2
    : > "$TG_TEST_REQUESTS"
    bash "$TMP_DIR/scripts/fetch_posts.sh" --channel durov --limit "$limit" > /dev/null \
        || fail "--limit $limit: fetch_posts.sh exited with an error"
    printf '%s\n' "$@" | diff -u - "$TG_TEST_REQUESTS" || fail "--limit $limit: wrong pages requested"
    [ "$(wc -l < "$posts")" -eq "$want" ] || fail "--limit $limit: $(wc -l < "$posts") rows, expected $want"
    [ "$(cut -f1 "$posts" | sort -u | wc -l)" -eq "$want" ] || fail "--limit $limit: duplicate post ids"
    cat "$TG_TEST_FIXTURES"/*.html | grep -o 'data-post="durov/[0-9]*' | grep -o '[0-9]*$' | sort -n | tail -n "$want" \
        | diff - <(cut -f1 "$posts" | sort -n) > /dev/null || fail "--limit $limit: not the $want newest posts"
}

# Two full pages: the second request starts before the oldest id of the first page.
check 40 40 durov 'durov?before=540'

# Fewer posts than the limit: one request past the oldest post, then a clean stop.
check 100 40 durov 'durov?before=540' 'durov?before=519'

# A limit that ends inside a page keeps the newest posts of that page.
check 5 5 durov
check 30 30 durov 'durov?before=540'
