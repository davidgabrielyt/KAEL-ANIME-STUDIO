#!/usr/bin/env python3
"""Lightweight repository checks for the KAEL ANIME STUDIO Agent Skill."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "references/kael-character.md",
    "references/storytelling-workflow.md",
    "references/accuracy-and-spoilers.md",
    "templates/short-video-60s.md",
    "examples/example-60s.md",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    sys.exit(1)


for relative in REQUIRED_FILES:
    path = ROOT / relative
    if not path.is_file():
        fail(f"Missing required file: {relative}")
    if not path.read_text(encoding="utf-8").strip():
        fail(f"Required file is empty: {relative}")

skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
if not skill_text.startswith("---\n"):
    fail("SKILL.md must start with YAML frontmatter.")

frontmatter_match = re.match(r"^---\n(.*?)\n---\n", skill_text, re.DOTALL)
if not frontmatter_match:
    fail("SKILL.md frontmatter is not closed correctly.")

frontmatter = frontmatter_match.group(1)
for field in ("name:", "description:"):
    if not re.search(rf"(?m)^{re.escape(field)}\s*\S", frontmatter):
        fail(f"SKILL.md frontmatter is missing {field[:-1]}.")

name_match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
if not name_match or name_match.group(1) != "kael-anime-studio":
    fail("Skill name must be 'kael-anime-studio'.")

if "60 seconds" not in skill_text and "60 segundos" not in skill_text:
    fail("SKILL.md must document the 60-second runtime limit.")

if "Kael" not in skill_text:
    fail("SKILL.md must describe the recurring Kael presenter.")

print(f"OK: validated {len(REQUIRED_FILES)} required files and SKILL.md metadata.")
