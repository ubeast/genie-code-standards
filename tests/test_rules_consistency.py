"""Checks that the rules, skills and templates hang together: every reference points at something real.

Genie Code can't follow a rule that names a missing skill, template or hard rule, so these catch broken links early.
They also guard "one rule, one home": templates and skills point to the rules instead of copying them, so nothing drifts.
"""

import py_compile
import re
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT: Path = Path(__file__).resolve().parent.parent
INSTRUCTIONS: Path = REPO_ROOT / "genie" / "GENIE_RULES.md"
SKILLS_DIR: Path = REPO_ROOT / "skills"
AGENTS_TEMPLATE: Path = REPO_ROOT / "templates" / "AGENTS.template.md"
GITIGNORE_TEMPLATE: Path = REPO_ROOT / "templates" / "gitignore.template"

# The only sections a project's AGENTS.md may have; anything else would be a copy of team rules.
PROJECT_SECTIONS: list[str] = ["About this project", "Settings", "Project-specific rules"]

# The files Genie Code reads or copies, where a broken reference would mislead it.
RULE_FILES: list[Path] = sorted(
    [
        *REPO_ROOT.glob("genie/*.md"),
        *SKILLS_DIR.glob("*/SKILL.md"),
        *REPO_ROOT.glob("templates/*.md"),
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "README.md",
    ]
)

# Made-up addresses used in examples. Any other email address in the repo is treated as personal data.
EXAMPLE_EMAIL_DOMAINS: frozenset[str] = frozenset({"company.com", "corp.org", "x.com"})

# Shapes of real credentials that must never be committed (GitHub, Databricks, AWS, private keys).
SECRET_PATTERNS: list[str] = [r"gh[pousr]_[A-Za-z0-9]{30,}", r"dapi[0-9a-f]{32}", r"AKIA[0-9A-Z]{16}", r"BEGIN [A-Z ]*PRIVATE KEY"]


def tracked_files() -> list[Path]:
    """Every file Git tracks."""
    names: list[str] = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    return [REPO_ROOT / name for name in names]


def tracked_text_files() -> list[Path]:
    """Every file Git tracks, skipping ones that aren't UTF-8 text."""
    names: list[str] = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    files: list[Path] = []
    for name in names:
        path: Path = REPO_ROOT / name
        try:
            path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        files.append(path)
    return files


def hard_rule_count() -> int:
    section: str = INSTRUCTIONS.read_text(encoding="utf-8").split("## HARD RULES", 1)[1].split("\n## ", 1)[0]
    return len(re.findall(r"^\d+\. ", section, flags=re.M))


@pytest.mark.parametrize("path", RULE_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_named_skills_exist(path: Path) -> None:
    for name in re.findall(r"\bthe ([a-z]+(?:-[a-z]+)*) skill\b", path.read_text(encoding="utf-8")):
        assert (SKILLS_DIR / name / "SKILL.md").is_file(), f"{path.name} names a missing skill: {name}"


@pytest.mark.parametrize("path", RULE_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_hard_rule_numbers_exist(path: Path) -> None:
    count: int = hard_rule_count()
    for number in re.findall(r"\bhard rule (\d+)", path.read_text(encoding="utf-8"), flags=re.I):
        assert 1 <= int(number) <= count, f"{path.name} cites hard rule {number}; there are {count}"


@pytest.mark.parametrize("path", RULE_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_named_repo_paths_exist(path: Path) -> None:
    text: str = path.read_text(encoding="utf-8")
    for relative in re.findall(r"`(?:\{repo\}/|<repo>/)?((?:templates|instructions|skills|setup|docs)/[^`<>{}*\s]+)`", text):
        # Databricks shows notebooks without their .py extension.
        found: bool = (REPO_ROOT / relative).exists() or (REPO_ROOT / f"{relative}.py").exists()
        assert found, f"{path.name} names a missing file: {relative}"


def test_skills_have_matching_name_and_a_description() -> None:
    for skill in SKILLS_DIR.glob("*/SKILL.md"):
        front: dict[str, str] = yaml.safe_load(skill.read_text(encoding="utf-8").split("---")[1])
        assert front["name"] == skill.parent.name, f"{skill}: name doesn't match its folder"
        assert front.get("description", "").strip(), f"{skill}: no description"


def test_top_changelog_entry_lists_the_current_version() -> None:
    version: str = (REPO_ROOT / "genie" / "VERSION").read_text(encoding="utf-8").strip()
    heading: str = next(line for line in (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines() if line.startswith("## "))
    assert re.search(rf"(·|–)\s*{re.escape(version)}\s*$", heading), f"Top changelog entry doesn't list {version}: {heading}"


def test_yaml_files_parse() -> None:
    for path in [*REPO_ROOT.glob("templates/*.yml"), *REPO_ROOT.glob(".github/workflows/*.yml")]:
        yaml.safe_load(path.read_text(encoding="utf-8"))


def test_python_templates_compile(tmp_path: Path) -> None:
    for path in REPO_ROOT.glob("templates/**/*.py"):
        py_compile.compile(str(path), cfile=str(tmp_path / f"{path.stem}.pyc"), doraise=True)


def test_fallback_phrase_is_the_same_everywhere() -> None:
    """The one phrase a developer says when the rules stop loading must read the same wherever it is given."""
    phrase: str = "read this folder to get your instructions"
    for name in ("AGENTS.md", "genie/START_HERE.md", "templates/assistant_instructions.template.md", "README.md"):
        assert phrase in (REPO_ROOT / name).read_text(encoding="utf-8"), f"{name} doesn't give the phrase '{phrase}'"


def test_start_command_is_gone() -> None:
    """The saved start command was replaced by the AGENTS.md install check; nothing should still ask for it."""
    for path in tracked_text_files():
        if path.name in ("CHANGELOG.md", "HANDOFF.md", "test_rules_consistency.py") or path.suffix == ".html":
            continue  # history, this test itself, and the deck (it embeds the changelog)
        assert "start command" not in path.read_text(encoding="utf-8").lower(), f"{path.name} still mentions the start command"


def test_instructions_template_names_only_real_paths() -> None:
    """Genie follows these paths literally, so a moved file must not leave a stale path behind."""
    text: str = (REPO_ROOT / "templates" / "assistant_instructions.template.md").read_text(encoding="utf-8")
    for relative in re.findall(r"\{repo\}/([\w./-]+)", text):
        found: bool = (REPO_ROOT / relative).exists() or (REPO_ROOT / f"{relative}.py").exists()
        assert found, f"The instructions template names a missing path: {relative}"
    assert ":genie/VERSION" in text, "The update check must read genie/VERSION from the remote branch"


def test_no_personal_data_or_secrets() -> None:
    for path in tracked_text_files():
        text: str = path.read_text(encoding="utf-8")
        for domain in re.findall(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[a-z]{2,})", text):
            assert domain in EXAMPLE_EMAIL_DOMAINS, f"{path.relative_to(REPO_ROOT)} has a real-looking email (@{domain})"
        assert not re.search(r"(?<!/Workspace)/Users/[A-Za-z]", text), f"{path.relative_to(REPO_ROOT)} has a local home path"
        for pattern in SECRET_PATTERNS:
            assert not re.search(pattern, text), f"{path.relative_to(REPO_ROOT)} looks like it holds a secret"


def test_readme_lists_every_file_once_with_correct_counts() -> None:
    readme: str = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    section: str = readme.split("## What's in this repo", 1)[1].split("\n## ", 1)[0]
    listed: list[str] = []
    counts: list[int] = [int(n) for n in re.findall(r"^### .*\((\d+) files\)", section, flags=re.M)]
    stated: re.Match[str] | None = re.search(r"\*\*(\d+) files do the work\*\*: the first two groups", section)
    assert stated and int(stated.group(1)) == sum(counts[:2]), "README's 'N files do the work' must equal the first two groups"
    for group in re.split(r"^### ", section, flags=re.M)[1:]:
        heading: str = group.splitlines()[0]
        rows: list[str] = re.findall(r"^\| \[?`([^`]+)`", group, flags=re.M)
        count: re.Match[str] | None = re.search(r"\((\d+) files\)", heading)
        if count:
            assert int(count.group(1)) == len(rows), f"README group '{heading}' says {count.group(1)} files, lists {len(rows)}"
        listed += rows
    tracked: list[str] = sorted(str(p.relative_to(REPO_ROOT)) for p in tracked_files())
    assert sorted(listed) == tracked, (
        f"README 'What's in this repo' doesn't match the repo. Missing: {sorted(set(tracked) - set(listed))}; "
        f"not in repo: {sorted(set(listed) - set(tracked))}; listed twice: {sorted({x for x in listed if listed.count(x) > 1})}"
    )


def test_readme_keeps_its_image_and_image_links_work() -> None:
    # AI must never remove the README image ("Images in a README" rule); a broken link must be caught, not silently left.
    readme: str = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    images: list[str] = re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", readme)
    assert "docs/social-preview.gif" in images, "README lost its image (docs/social-preview.gif): put the link back"
    for target in images:
        if not target.startswith(("http://", "https://")):
            assert (REPO_ROOT / target).is_file(), f"README image link is broken: {target}"


def test_handoff_is_as_current_as_the_changelog() -> None:
    handoff: str = (REPO_ROOT / "HANDOFF.md").read_text(encoding="utf-8")
    changelog: str = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    updated: re.Match[str] | None = re.search(r"\*\*Last updated:\*\* (\d{4}-\d{2}-\d{2})", handoff)
    latest: re.Match[str] | None = re.search(r"^## (\d{4}-\d{2}-\d{2})", changelog, flags=re.M)
    assert updated and latest, "HANDOFF.md needs a 'Last updated' date and CHANGELOG.md a dated entry"
    assert updated.group(1) == latest.group(1), "HANDOFF.md is older than the newest changelog entry: rewrite it"


def test_agents_template_holds_only_project_sections() -> None:
    sections: list[str] = re.findall(r"^## (.+)$", AGENTS_TEMPLATE.read_text(encoding="utf-8"), flags=re.M)
    assert sections == PROJECT_SECTIONS, (
        "templates/AGENTS.template.md must hold only project-specific sections. "
        "Put team rules in genie/GENIE_RULES.md instead."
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
