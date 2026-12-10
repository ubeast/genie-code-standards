"""Tests for install/standards_lib.py, the logic behind the install/install_standards notebook.

No Spark or Databricks needed: run with `pytest tests` from the repo's top folder. Every test uses made-up
values and temporary folders, never real user files.
"""

import re
import sys
from pathlib import Path

import pytest

# This repo isn't a package, so make install/ importable for the tests.
INSTALL_DIR: Path = Path(__file__).resolve().parent.parent / "install"
if str(INSTALL_DIR) not in sys.path:
    sys.path.insert(0, str(INSTALL_DIR))

import standards_lib as lib  # noqa: E402  (must come after the path change above)

REAL_REPO: Path = INSTALL_DIR.parent
INSTRUCTIONS: str = "# Rules\n\n## HARD RULES: always\n\n1. NEVER do X.\n\n## Testing\n\n- Test it.\n"


def make_repo(root: Path, skills: dict[str, dict[str, str]], instructions: str = INSTRUCTIONS) -> Path:
    """Create a fake standards repo (real instructions template, given skills as {name: {path: text}})."""
    (root / lib.REPO_GENIE_DIR).mkdir(parents=True)
    (root / lib.REPO_INSTRUCTIONS).write_text(instructions, encoding="utf-8")
    (root / lib.REPO_INSTRUCTIONS_TEMPLATE).parent.mkdir(parents=True, exist_ok=True)
    (root / lib.REPO_INSTRUCTIONS_TEMPLATE).write_text(
        (REAL_REPO / lib.REPO_INSTRUCTIONS_TEMPLATE).read_text(encoding="utf-8"), encoding="utf-8"
    )
    (root / lib.REPO_VERSION_FILE).write_text("1.2.3\n", encoding="utf-8")
    for name, files in skills.items():
        for relative, text in files.items():
            path: Path = root / lib.REPO_SKILLS_DIR / name / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    (root / lib.REPO_SKILLS_DIR).mkdir(exist_ok=True)
    return root


# --- names --------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("jane.doe@company.com", ("Jane", "Jane Doe")),
        ("john_smith2@corp.org", ("John", "John Smith")),
        ("mary-ann.o.neil@x.com", ("Mary", "Mary Ann O Neil")),
        ("bob@x.com", ("Bob", "Bob")),
        ("42@x.com", ("42", "42")),
    ],
)
def test_names_from_email(email: str, expected: tuple[str, str]) -> None:
    assert lib.names_from_email(email) == expected


def test_resolve_names_uses_guess_when_no_override() -> None:
    assert lib.resolve_names("jane.doe@company.com", "", "") == ("Jane", "Jane Doe")


def test_resolve_names_first_override_keeps_surname() -> None:
    assert lib.resolve_names("jdoe@company.com", "Janet", "") == ("Janet", "Janet")
    assert lib.resolve_names("jane.doe@company.com", "Janet", "") == ("Janet", "Janet Doe")


def test_resolve_names_never_returns_all_caps_names() -> None:
    assert lib.resolve_names("x@company.com", "", "", "MICHAEL SCHERTZ") == ("Michael", "Michael Schertz")
    assert lib.resolve_names("x@company.com", "MICHAEL", "MICHAEL SCHERTZ") == ("Michael", "Michael Schertz")
    assert lib.resolve_names("x@company.com", "", "", "SCHERTZ, MICHAEL") == ("Michael", "Michael Schertz")


def test_proper_case_leaves_mixed_case_and_handles_hyphens_and_apostrophes() -> None:
    assert lib.proper_case("Jane McDonald") == "Jane McDonald"
    assert lib.proper_case("ANNE-MARIE O'BRIEN") == "Anne-Marie O'Brien"


def test_resolve_names_full_override_wins_and_is_trimmed() -> None:
    assert lib.resolve_names("jdoe@company.com", " Jane ", " Jane Doe ") == ("Jane", "Jane Doe")


# --- versions -----------------------------------------------------------------------------------------------------


def test_is_newer_compares_numbers_not_text() -> None:
    assert lib.is_newer("1.10.0", "1.9.0")
    assert not lib.is_newer("1.9.0", "1.10.0")
    assert not lib.is_newer("1.0.0", "1.0.0")


def test_installed_version_reads_back_what_install_writes(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    block: str = lib.render_instructions_block(repo, "1.2.3", "main", "Jane", "Jane Doe")
    lib.install_instructions(tmp_path / "home", block, dry_run=False)
    assert lib.installed_version(tmp_path / "home") == "1.2.3"


def test_installed_version_none_when_never_installed(tmp_path: Path) -> None:
    assert lib.installed_version(tmp_path) is None
    (tmp_path / lib.INSTRUCTIONS_FILE_NAME).write_text("only my own notes", encoding="utf-8")
    assert lib.installed_version(tmp_path) is None


@pytest.mark.parametrize(
    ("installed", "here", "latest", "expected_start"),
    [
        ("1.0.0", "1.0.0", "1.1.0", "UPDATE AVAILABLE"),
        ("1.0.0", "1.0.0", "1.0.0", "UP TO DATE"),
        (None, "1.0.0", "1.0.0", "INSTALL NEEDED"),
        ("1.0.0", "1.1.0", "1.1.0", "INSTALL NEEDED"),
        ("1.0.0", "1.0.0", None, "Couldn't check GitLab"),
    ],
)
def test_version_status_says_what_to_do(
    installed: str | None, here: str, latest: str | None, expected_start: str
) -> None:
    assert lib.version_status(installed, here, latest).splitlines()[-1].startswith(expected_start)


def test_local_version_strips_whitespace(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    assert lib.local_version(repo) == "1.2.3"


# --- merging the team block into a developer's instructions -------------------------------------------------------


def test_merge_appends_and_keeps_own_text() -> None:
    merged: str = lib.merge_team_block("my own note", "TEAM v1")
    assert merged.startswith("my own note\n\n")
    assert "TEAM v1" in merged


def test_merge_replaces_old_block_without_duplicating() -> None:
    first: str = lib.merge_team_block("my own note", "TEAM v1")
    second: str = lib.merge_team_block(first, "TEAM v2")
    assert "TEAM v1" not in second
    assert second.count(lib.BLOCK_START) == 1
    assert second.startswith("my own note")
    assert lib.merge_team_block(second, "TEAM v2") == second  # running again changes nothing


def test_merge_keeps_text_after_the_block() -> None:
    first: str = lib.merge_team_block("before", "TEAM v1") + "\nafter\n"
    assert lib.merge_team_block(first, "TEAM v2").endswith("\nafter\n")


def test_merge_into_empty_file_has_no_leading_blank_lines() -> None:
    assert lib.merge_team_block("", "TEAM").startswith(lib.BLOCK_START)


# --- the instructions block ---------------------------------------------------------------------------------------------


def test_instructions_template_starts_and_ends_with_the_markers() -> None:
    template: str = (REAL_REPO / lib.REPO_INSTRUCTIONS_TEMPLATE).read_text(encoding="utf-8").strip()
    assert template.startswith(lib.BLOCK_START)
    assert template.endswith(lib.BLOCK_END)


def test_hard_rules_section_stops_at_the_next_heading() -> None:
    assert lib.hard_rules_section(INSTRUCTIONS) == "## HARD RULES: always\n\n1. NEVER do X."


def test_hard_rules_section_fails_clearly_when_missing() -> None:
    with pytest.raises(ValueError, match="HARD RULES"):
        lib.hard_rules_section("# Rules\n\n## Testing\n")


def test_real_instructions_number_their_hard_rules_without_gaps() -> None:
    rules: str = lib.hard_rules_section((REAL_REPO / lib.REPO_INSTRUCTIONS).read_text(encoding="utf-8"))
    numbers: list[str] = re.findall(r"^(\d+)\. ", rules, flags=re.M)
    assert numbers == [str(n) for n in range(1, len(numbers) + 1)]


def test_render_fills_every_placeholder(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    block: str = lib.render_instructions_block(repo, "1.2.3", "main", "Jane", "Jane Doe")
    assert "{" not in block and "}" not in block
    assert f"`{repo}/genie/GENIE_RULES.md`" in block
    assert "1. NEVER do X." in block
    assert "## Testing" not in block  # only the hard rules are copied
    assert lib.BLOCK_START not in block  # merge_team_block adds the markers


# --- installing ---------------------------------------------------------------------------------------------------


def test_install_instructions_create_update_and_up_to_date(tmp_path: Path) -> None:
    home: Path = tmp_path / "home"
    target: Path = home / lib.INSTRUCTIONS_FILE_NAME

    assert lib.install_instructions(home, "BLOCK", dry_run=False).startswith("Instructions: created")
    assert "BLOCK" in target.read_text(encoding="utf-8")
    assert lib.install_instructions(home, "BLOCK", dry_run=False).startswith("Instructions: already up to date")
    assert lib.install_instructions(home, "NEW BLOCK", dry_run=False).startswith("Instructions: updated")


def test_install_instructions_dry_run_writes_nothing(tmp_path: Path) -> None:
    home: Path = tmp_path / "home"
    assert lib.install_instructions(home, "BLOCK", dry_run=True).startswith("Instructions: would create")
    assert not (home / lib.INSTRUCTIONS_FILE_NAME).exists()


def test_install_replaces_a_block_from_an_older_version(tmp_path: Path) -> None:
    home: Path = tmp_path / "home"
    home.mkdir()
    old: str = lib.merge_team_block("my own note", "OLD FULL RULES")
    (home / lib.INSTRUCTIONS_FILE_NAME).write_text(old, encoding="utf-8")
    lib.install_instructions(home, "NEW BLOCK", dry_run=False)
    text: str = (home / lib.INSTRUCTIONS_FILE_NAME).read_text(encoding="utf-8")
    assert "OLD FULL RULES" not in text and "NEW BLOCK" in text and text.startswith("my own note")


def make_skill(folder: Path, text: str) -> None:
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(text, encoding="utf-8")


def test_remove_copied_skills_removes_only_team_copies(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {"wrap-up": {"SKILL.md": "x"}, "continue": {"SKILL.md": "x"}})
    skills_dir: Path = (tmp_path / "home").joinpath(*lib.SKILLS_DIR_PARTS)
    make_skill(skills_dir / "wrap-up", "old copy")
    make_skill(skills_dir / "my-own-skill", "mine")

    assert lib.remove_copied_skills(repo, tmp_path / "home", dry_run=False) == [
        f"Skills: removed old copy {skills_dir / 'wrap-up'}"
    ]
    assert not (skills_dir / "wrap-up").exists()
    assert (skills_dir / "my-own-skill" / "SKILL.md").exists()


def test_remove_copied_skills_dry_run_deletes_nothing(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {"continue": {"SKILL.md": "x"}})
    skills_dir: Path = (tmp_path / "home").joinpath(*lib.SKILLS_DIR_PARTS)
    make_skill(skills_dir / "continue", "old copy")
    assert lib.remove_copied_skills(repo, tmp_path / "home", dry_run=True)[0].startswith("Skills: would remove")
    assert (skills_dir / "continue" / "SKILL.md").exists()


def test_remove_copied_skills_when_there_are_none(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {"continue": {"SKILL.md": "x"}})
    assert lib.remove_copied_skills(repo, tmp_path / "home", dry_run=False) == ["Skills: no old copies to remove"]


# --- finding the repo ---------------------------------------------------------------------------------------------


def test_find_repo_root_searches_upward(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    (repo / "install").mkdir()
    assert lib.find_repo_root(repo / "install") == repo


def test_find_repo_root_fails_clearly_outside_the_repo(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="genie-code-standards"):
        lib.find_repo_root(tmp_path)


def test_run_git_returns_none_outside_a_git_repo(tmp_path: Path) -> None:
    assert lib.run_git(tmp_path, "rev-parse", "--is-inside-work-tree") is None


@pytest.mark.parametrize("display_name", ["Jane Doe", "Doe, Jane"])
def test_account_name_beats_the_email_guess(display_name: str) -> None:
    assert lib.resolve_names("jdoe@company.com", "", "", display_name) == ("Jane", "Jane Doe")


@pytest.mark.parametrize("display_name", ["", "  ", "jdoe@company.com"])
def test_unusable_account_name_falls_back_to_the_email(display_name: str) -> None:
    assert lib.resolve_names("jane.doe@company.com", "", "", display_name) == ("Jane", "Jane Doe")
