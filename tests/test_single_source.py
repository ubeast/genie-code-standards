"""Guards for "one rule, one home": team rules live only in instructions/genie-instructions.md.

Copies of a rule drift apart when only one is edited, so the files below must point to the rules, not repeat them.
"""

import re
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parent.parent
AGENTS_TEMPLATE: Path = REPO_ROOT / "templates" / "AGENTS.template.md"
GITIGNORE_TEMPLATE: Path = REPO_ROOT / "templates" / "gitignore.template"
SKILLS_DIR: Path = REPO_ROOT / "skills"

# The only sections a project's AGENTS.md may have; anything else would be a copy of team rules.
PROJECT_SECTIONS: list[str] = ["About this project", "Settings", "Project-specific rules"]


def test_agents_template_holds_only_project_sections() -> None:
    sections: list[str] = re.findall(r"^## (.+)$", AGENTS_TEMPLATE.read_text(encoding="utf-8"), flags=re.M)
    assert sections == PROJECT_SECTIONS, (
        "templates/AGENTS.template.md must hold only project-specific sections. "
        "Put team rules in instructions/genie-instructions.md instead."
    )


def test_no_skill_copies_the_gitignore_template() -> None:
    patterns: list[str] = [
        line.strip()
        for line in GITIGNORE_TEMPLATE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    for skill in SKILLS_DIR.glob("*/SKILL.md"):
        lines: set[str] = {line.strip() for line in skill.read_text(encoding="utf-8").splitlines()}
        copied: list[str] = [p for p in patterns if p in lines]
        assert len(copied) < 3, f"{skill.relative_to(REPO_ROOT)} copies the .gitignore list; point to the template."
