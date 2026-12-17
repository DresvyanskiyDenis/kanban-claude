#!/usr/bin/env bash
# json_escape turns a quote, a tab and a CR into their JSON escapes.
set -euo pipefail
. "$(dirname "$0")/../common.sh"
got=$(json_escape "$(printf 'a"b\tc\rd\\e')")
want='a\"b\tc\rd\\e'
[ "$got" = "$want" ] || { printf 'json_escape: got %s, want %s\n' "$got" "$want" >&2; exit 1; }
echo "json_escape ok"
