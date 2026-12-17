"""Generate INDEX.md for the vendored modern-web guides.

Usage: python3 -I gen_index.py <guides.json> <upstream README.md> <skill dir>
One row per guide file present under <skill dir>/guides; description and token
count from guides.json, description falls back to the upstream README list.
"""
import json
import pathlib
import re
import sys

guides_json, readme, skill = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])

meta = {(g["category"], g["id"]): g for g in json.load(open(guides_json, encoding="utf-8"))}
readme_desc = {
    (m[1], m[2]): m[3].strip()
    for m in re.finditer(r"guides/([a-z0-9-]+)/([a-z0-9-]+)\.md\)\*\*: (.+)", open(readme, encoding="utf-8").read())
}

rows, fallbacks = [], 0
for p in sorted((skill / "guides").glob("*/*.md")):
    key = (p.parent.name, p.stem)
    g = meta.get(key)
    desc = g["description"] if g else readme_desc.get(key)
    if not g:
        fallbacks += 1
    assert desc, f"no description for {key}"
    tokens = g["tokenCount"] if g else ""
    desc = " ".join(desc.split()).replace("|", "\\|")
    rows.append(f"| {p.stem} | {p.parent.name} | {desc} | {tokens} | `guides/{p.parent.name}/{p.name}` |")

assert len(rows) == len({r.split(" | ")[0] for r in rows}), "duplicate guide ids"
out = [
    "# Modern Web Guidance index",
    "",
    f"{len(rows)} guides. Generated from upstream `gen/guides.json` (npm `modern-web-guidance@1.0.1`); see `PROVENANCE.md`. "
    "`tokens` is upstream's token count for the guide. Paths are relative to this folder.",
    "",
    "| id | category | description | tokens | path |",
    "|---|---|---|---|---|",
    *rows,
    "",
]
(skill / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
print(f"rows={len(rows)} readme_fallbacks={fallbacks}")
