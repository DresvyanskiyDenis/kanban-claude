#!/usr/bin/env python3
"""Drift check between agents/designer.md "Skill routing" and kc-ui's skills.

Fails (exit 1, one line per problem) when the routing section names a skill that
does not exist or that the model cannot invoke (`disable-model-invocation: true`
in its frontmatter), or when a skill in skills/ is named nowhere in designer.md.

    python3 -I tools/check-routing.py [--selftest]   (from plugins/kc-ui)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENT = ROOT / "agents" / "designer.md"
# Names the table may use that are not kc-ui skills: the designer record's user skills, MCPs.
ALLOWLIST = {"dataviz", "shadcn"}
# Only backticked tokens shaped like a skill name count; paths, files and commands are skipped.
NAME = re.compile(r"[a-z0-9][a-z0-9-]*")
TICKED = re.compile(r"`([^`\n]+)`")


def routing_section(md):
    m = re.search(r"^## Skill routing\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1) if m else ""


def problems(md, manual, project):
    section = routing_section(md)
    if not section:
        return ["designer.md: no '## Skill routing' section"]
    named = {t for t in TICKED.findall(section) if NAME.fullmatch(t)}
    out = [f"routing names an unknown skill: {n}" for n in sorted(named - project - ALLOWLIST)]
    out += [f"routing names a skill the model cannot invoke: {n}" for n in sorted(named & manual)]
    anywhere = set(TICKED.findall(md))
    out += [f"skill named nowhere in designer.md: {s}" for s in sorted(project - anywhere)]
    return out


def skill_dirs(path):
    return {p.name for p in path.iterdir() if (p / "SKILL.md").is_file()} if path.is_dir() else set()


def manual_only(path, names):
    """Skills whose frontmatter has `disable-model-invocation: true`."""
    def front(name):
        text = (path / name / "SKILL.md").read_text()
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        return m.group(1) if m else ""
    flag = re.compile(r"^disable-model-invocation:\s*true\s*$", re.M)
    return {n for n in names if flag.search(front(n))}


def selftest():
    md = ("# X\n## Skill routing\n| a | `taste` → `ghost` → `off-one` `DESIGN.md` `eli15` |\n"
          "## Scoping\n`lonely` `ok`\n")
    got = problems(md, {"off-one"}, {"taste", "ok", "orphan", "off-one"})
    assert got == ["routing names an unknown skill: eli15",
                   "routing names an unknown skill: ghost",
                   "routing names a skill the model cannot invoke: off-one",
                   "skill named nowhere in designer.md: orphan"], got
    assert problems("## Skill routing\n`taste`\n", set(), {"taste"}) == []
    assert problems("# none\n", set(), set()) == ["designer.md: no '## Skill routing' section"]
    print("selftest OK")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    md = AGENT.read_text()
    project = skill_dirs(ROOT / "skills")
    found = problems(md, manual_only(ROOT / "skills", project), project)
    for line in found:
        print(line)
    if found:
        sys.exit(1)
    print(f"routing OK: {len(project)} kc-ui skills covered")


if __name__ == "__main__":
    main()
