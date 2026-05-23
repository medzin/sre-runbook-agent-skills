#!/usr/bin/env python3
"""Validate portable Agent Skill directories in this repository."""

from __future__ import annotations

import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9-]{1,63}$")


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []

    if not text.startswith("---\n"):
        return {}, [f"{path}: missing YAML frontmatter opening delimiter"]

    try:
        raw_frontmatter, body = text.split("---\n", 2)[1:]
    except ValueError:
        return {}, [f"{path}: missing YAML frontmatter closing delimiter"]

    fields: dict[str, str] = {}
    for line_number, line in enumerate(raw_frontmatter.splitlines(), start=2):
        if not line.strip():
            continue
        if ":" not in line:
            errors.append(f"{path}:{line_number}: invalid frontmatter line")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            errors.append(f"{path}:{line_number}: empty frontmatter key")
        fields[key] = value

    if not body.strip():
        errors.append(f"{path}: missing skill body")

    return fields, errors


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"

    if not skill_md.exists():
        return [f"{skill_dir}: missing SKILL.md"]

    fields, frontmatter_errors = parse_frontmatter(skill_md)
    errors.extend(frontmatter_errors)

    name = fields.get("name", "")
    description = fields.get("description", "")

    if not name:
        errors.append(f"{skill_md}: missing required frontmatter field 'name'")
    elif name != skill_dir.name:
        errors.append(f"{skill_md}: name '{name}' must match directory '{skill_dir.name}'")
    elif not NAME_RE.fullmatch(name):
        errors.append(f"{skill_md}: name must use lowercase letters, digits, and hyphens only")

    if not description:
        errors.append(f"{skill_md}: missing required frontmatter field 'description'")
    elif description.startswith("[") or "TODO" in description:
        errors.append(f"{skill_md}: description must be a completed string, not a placeholder")

    text = skill_md.read_text(encoding="utf-8")
    if len(text.splitlines()) >= 500:
        errors.append(f"{skill_md}: SKILL.md should stay concise and under 500 lines")

    for forbidden in ("README.md", "INSTALLATION_GUIDE.md", "QUICK_REFERENCE.md", "CHANGELOG.md"):
        if (skill_dir / forbidden).exists():
            errors.append(f"{skill_dir}: skill directories should not include {forbidden}")

    references_dir = skill_dir / "references"
    if references_dir.exists():
        nested = [path for path in references_dir.rglob("*") if path.is_file() and len(path.relative_to(references_dir).parts) > 1]
        for path in nested:
            errors.append(f"{path}: references should stay one level deep from SKILL.md")

    return errors


def main() -> int:
    if not SKILLS_DIR.exists():
        print("skills directory not found", file=sys.stderr)
        return 1

    skill_dirs = sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir())
    if not skill_dirs:
        print("no skill directories found", file=sys.stderr)
        return 1

    errors: list[str] = []
    for skill_dir in skill_dirs:
        errors.extend(validate_skill(skill_dir))

    if errors:
        print("Skill validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated {len(skill_dirs)} skill(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
