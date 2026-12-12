#!/usr/bin/env python3
"""Check every skills/*/SKILL.md against the Agent Skills specification.

Standard library only. Run from the repository root:
    python3 tests/validate_skill.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def frontmatter(text):
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = text.index("\n---\n", 4)
    fields, current = {}, None
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            if current is None:
                raise ValueError(f"indented line outside a field: {line!r}")
            fields[current] = (fields[current] + " " + line.strip()).strip()
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"not a key: value line: {line!r}")
        current = key.strip()
        fields[current] = value.strip().strip('"')
    return fields, text[end + 5:]


def check(skill_dir):
    errors = []
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    fields, body = frontmatter(text)
    unknown = set(fields) - ALLOWED
    if unknown:
        errors.append(f"unknown frontmatter fields: {sorted(unknown)}")
    name = fields.get("name", "")
    if not (1 <= len(name) <= 64 and NAME.match(name)):
        errors.append(f"invalid name {name!r}")
    if name != skill_dir.name:
        errors.append(f"name {name!r} does not match directory {skill_dir.name!r}")
    description = fields.get("description", "")
    if not 1 <= len(description) <= 1024:
        errors.append(f"description length {len(description)} not in 1..1024")
    if "compatibility" in fields and not 1 <= len(fields["compatibility"]) <= 500:
        errors.append("compatibility must be 1..500 characters")
    lines = body.count("\n")
    if lines >= 500:
        errors.append(f"body has {lines} lines; the spec recommends under 500")
    # Every relative link must resolve, and stay one level deep.
    for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
        if target.startswith(("http://", "https://")):
            continue
        if not (skill_dir / target).exists():
            errors.append(f"broken link: {target}")
        if target.count("/") > 1:
            errors.append(f"reference nested more than one level: {target}")
    # Referenced reference files must link back only within the skill.
    for ref in (skill_dir / "references").glob("*.md"):
        for target in re.findall(r"\]\(([^)#]+)\)", ref.read_text(encoding="utf-8")):
            if not target.startswith(("http://", "https://")) and not (ref.parent / target).exists():
                errors.append(f"broken link in {ref.name}: {target}")
    words = len(body.split())
    return errors, name, len(description), lines, words


def main():
    skills = sorted(p.parent for p in ROOT.glob("skills/*/SKILL.md"))
    if not skills:
        print("No skills found.")
        return 1
    failed = False
    for skill_dir in skills:
        errors, name, dlen, lines, words = check(skill_dir)
        status = "FAIL" if errors else "ok"
        print(f"{status}  {name}: description {dlen} chars, body {lines} lines, {words} words")
        for e in errors:
            print("   -", e)
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
