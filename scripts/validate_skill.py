#!/usr/bin/env python3
"""Validate the KAEL ANIME STUDIO Agent Skill repository."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "CONTRIBUTING.md",
    ".gitignore",
    ".github/workflows/validate-skill.yml",
    "references/kael-character.md",
    "references/storytelling-workflow.md",
    "references/accuracy-and-spoilers.md",
    "templates/short-video-60s.md",
    "examples/example-60s.md",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_required(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        fail(f"Missing required file: {relative}")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        fail(f"Required file is empty: {relative}")
    return content


contents = {relative: read_required(relative) for relative in REQUIRED_FILES}
skill_text = contents["SKILL.md"]

# Validate the required Agent Skill frontmatter without third-party dependencies.
frontmatter_match = re.match(r"\A---\n(.*?)\n---\n", skill_text, re.DOTALL)
if not frontmatter_match:
    fail("SKILL.md must begin with a closed YAML frontmatter block.")

frontmatter = frontmatter_match.group(1)
name_match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
description_match = re.search(r"(?m)^description:\s*(.+?)\s*$", frontmatter)

if not name_match:
    fail("Frontmatter must contain a lowercase hyphenated name.")
if name_match.group(1) != "kael-anime-studio":
    fail("Skill name must be 'kael-anime-studio'.")
if not description_match:
    fail("Frontmatter must contain a non-empty description.")
if len(description_match.group(1)) > 1024:
    fail("Skill description exceeds 1024 characters.")

if not re.search(r"(?i)\b(?:60 seconds|60-second|60 segundos)\b", skill_text):
    fail("SKILL.md must document the maximum 60-second runtime.")
if "Kael" not in skill_text:
    fail("SKILL.md must describe the recurring Kael presenter.")

# Ensure every documented README path exists in the repository.
readme = contents["README.md"]
documented_paths = re.findall(r"`((?:references|templates|examples)/[^ `]+)`", readme)
for relative in documented_paths:
    if not (ROOT / relative).is_file():
        fail(f"README references a missing path: {relative}")

# Validate the sample template's timeline: intervals must be contiguous,
# positive, and finish within the 60-second maximum.
template = contents["templates/short-video-60s.md"]
intervals = re.findall(r"(?m)^\|\s*(\d+)\s*[–-]\s*(\d+)s?\s*\|", template)
if not intervals:
    fail("Template must contain numeric timeline intervals.")
parsed = [(int(start), int(end)) for start, end in intervals]
if parsed[0][0] != 0:
    fail("Template timeline must start at 0 seconds.")
for index, (start, end) in enumerate(parsed):
    if end <= start:
        fail("Template contains a zero-length or negative scene.")
    if index and start != parsed[index - 1][1]:
        fail("Template timeline has a gap or overlap.")
if parsed[-1][1] > 60:
    fail("Template timeline exceeds 60 seconds.")

# Confirm the workflow runs the validator that exists in this repository.
workflow = contents[".github/workflows/validate-skill.yml"]
if "python scripts/validate_skill.py" not in workflow:
    fail("GitHub Actions workflow does not invoke the validation script.")

print(
    f"OK: {len(REQUIRED_FILES)} required files, frontmatter, README paths, "
    f"{len(parsed)} contiguous timeline intervals, and workflow command validated."
)
