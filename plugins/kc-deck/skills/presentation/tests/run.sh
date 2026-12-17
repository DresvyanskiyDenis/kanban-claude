#!/usr/bin/env bash
# Self-test. Needs the one-time setup from SKILL.md (npm ci && npm run setup).
#   1. tests/variants.mjs writes tests/out/: the starter filled in ("pass") and one deck per broken rule
#   2. verify, pdf, pptx on pass.html, then check_export.py asserts the files
#   3. check, verify, pdf and pptx refuse every broken variant with its own issue kind and write nothing
#   4. pptx refuses decks whose fonts cannot be embedded (the gate passes them) and writes nothing
#   5. the brand pack in the starter is byte-equal to the pack it came from (brand-lint)
# Prints PASS on success.
set -euo pipefail
cd "$(dirname "$0")/.."

node tests/variants.mjs >/dev/null
out=tests/out/export
for cmd in verify pdf pptx; do node scripts/deck-export.mjs "$cmd" tests/out/pass.html >/dev/null; done
shots=$(ls "$out"/verify/slide-*.png | wc -l)
[ "$shots" -eq 10 ] || { echo "FAIL: $shots screenshots"; exit 1; }
uv run --quiet --with python-pptx==1.0.2 --with pypdf==7.1.0 python -I tests/check_export.py "$out"

declare -A kind=(
  [starter]=placeholder [zero-deck]=deck-0x0 [nested-slide]=slide-not-child [shadowed]=pack-shadowed
  [pack-selector]=pack-property [missing-font]=font-missing [missing-mono]=font-missing [gradient]=pptx-gradient
  [overflow]=outside-slide [broken-asset]=load-error
)
for v in "${!kind[@]}"; do
  for cmd in check verify pdf pptx; do
    if log=$(node scripts/deck-export.mjs "$cmd" "tests/out/$v.html" 2>&1); then
      echo "FAIL: $cmd passed $v.html"; exit 1
    fi
    # a crash also exits non-zero; demand the gate's own verdict and the planted issue
    grep -q "GATE FAIL" <<<"$log" && grep -q " ${kind[$v]}: " <<<"$log" ||
      { echo "FAIL: $cmd on $v.html did not refuse with ${kind[$v]}:"; echo "$log"; exit 1; }
  done
  if compgen -G "$out/$v.p*" >/dev/null; then echo "FAIL: export written for $v.html"; exit 1; fi
done
echo "gate refuses ${#kind[@]} broken decks on check/verify/pdf/pptx, nothing written"

# fonts PowerPoint cannot carry: the gate passes, pptx refuses before writing and names the cause
declare -A font=(
  [woff2-font]="has no .ttf/.otf source" [restricted-font]="forbids embedding" [alias-font]="names its family"
  [no-bold-face]="no @font-face for PowerPoint's bold slot"
)
for v in "${!font[@]}"; do
  node scripts/deck-export.mjs check "tests/out/$v.html" >/dev/null || { echo "FAIL: check refused $v.html"; exit 1; }
  if log=$(node scripts/deck-export.mjs pptx "tests/out/$v.html" 2>&1); then echo "FAIL: pptx passed $v.html"; exit 1; fi
  grep -q "PPTX FAIL" <<<"$log" && grep -q " font-embed: .*${font[$v]}" <<<"$log" ||
    { echo "FAIL: pptx on $v.html did not refuse with \"${font[$v]}\":"; echo "$log"; exit 1; }
  [ ! -e "$out/$v.pptx" ] || { echo "FAIL: pptx written for $v.html"; exit 1; }
done
echo "pptx refuses ${#font[@]} decks whose fonts cannot be embedded, nothing written"

lint=../brand/scripts/brand-lint.mjs
if [ -f "$lint" ]; then node "$lint" ../brand/brands/dresvyanskiy assets/starter.html; fi
echo PASS
