"""Tests for setup/standards_setup.py, the logic behind the setup/install_standards notebook.

No Spark or Databricks needed: run with `pytest tests` from the repo's top folder. Every test uses made-up
values and temporary folders, never real user files.
"""

import sys
from pathlib import Path

import pytest

# This repo isn't a package, so make setup/ importable for the tests.
SETUP_DIR: Path = Path(__file__).resolve().parent.parent / "setup"
if str(SETUP_DIR) not in sys.path:
    sys.path.insert(0, str(SETUP_DIR))

import standards_setup as setup  # noqa: E402  (must come after the path change above)


def make_repo(root: Path, skills: dict[str, dict[str, str]], instructions: str = "RULES") -> Path:
    """Create a fake standards repo with the given skills ({name: {relative path: text}}) and return its root."""
    (root / setup.REPO_INSTRUCTIONS_DIR).mkdir(parents=True)
    (root / setup.REPO_INSTRUCTIONS).write_text(instructions, encoding="utf-8")
    (root / setup.REPO_VERSION_FILE).write_text("1.2.3\n", encoding="utf-8")
    for name, files in skills.items():
        for relative, text in files.items():
            path: Path = root / setup.REPO_SKILLS_DIR / name / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    (root / setup.REPO_SKILLS_DIR).mkdir(exist_ok=True)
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
    assert setup.names_from_email(email) == expected


def test_resolve_names_uses_guess_when_no_override() -> None:
    assert setup.resolve_names("jane.doe@company.com", "", "") == ("Jane", "Jane Doe")


def test_resolve_names_first_override_keeps_surname() -> None:
    assert setup.resolve_names("jdoe@company.com", "Janet", "") == ("Janet", "Janet")
    assert setup.resolve_names("jane.doe@company.com", "Janet", "") == ("Janet", "Janet Doe")


def test_resolve_names_full_override_wins_and_is_trimmed() -> None:
    assert setup.resolve_names("jdoe@company.com", " Jane ", " Jane Doe ") == ("Jane", "Jane Doe")


# --- versions -----------------------------------------------------------------------------------------------------


def test_is_newer_compares_numbers_not_text() -> None:
    assert setup.is_newer("1.10.0", "1.9.0")
    assert not setup.is_newer("1.9.0", "1.10.0")
    assert not setup.is_newer("1.0.0", "1.0.0")


def test_installed_version_reads_back_what_install_writes(tmp_path: Path) -> None:
    section: str = setup.version_section(Path("/Workspace/Users/x/genie-code-standards"), "1.2.3", "main")
    (tmp_path / setup.INSTRUCTIONS_FILE_NAME).write_text(setup.merge_team_block("my note", section), encoding="utf-8")
    assert setup.installed_version(tmp_path) == "1.2.3"


def test_installed_version_none_when_never_installed(tmp_path: Path) -> None:
    assert setup.installed_version(tmp_path) is None
    (tmp_path / setup.INSTRUCTIONS_FILE_NAME).write_text("only my own notes", encoding="utf-8")
    assert setup.installed_version(tmp_path) is None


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
    assert setup.version_status(installed, here, latest).splitlines()[-1].startswith(expected_start)


def test_local_version_strips_whitespace(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    assert setup.local_version(repo) == "1.2.3"


# --- merging the team block into a developer's instructions -------------------------------------------------------


def test_merge_appends_and_keeps_own_text() -> None:
    merged: str = setup.merge_team_block("my own note", "TEAM v1")
    assert merged.startswith("my own note\n\n")
    assert "TEAM v1" in merged


def test_merge_replaces_old_block_without_duplicating() -> None:
    first: str = setup.merge_team_block("my own note", "TEAM v1")
    second: str = setup.merge_team_block(first, "TEAM v2")
    assert "TEAM v1" not in second
    assert second.count(setup.BLOCK_START) == 1
    assert second.startswith("my own note")
    assert setup.merge_team_block(second, "TEAM v2") == second  # running again changes nothing


def test_merge_keeps_text_after_the_block() -> None:
    first: str = setup.merge_team_block("before", "TEAM v1") + "\nafter\n"
    assert setup.merge_team_block(first, "TEAM v2").endswith("\nafter\n")


def test_merge_into_empty_file_has_no_leading_blank_lines() -> None:
    assert setup.merge_team_block("", "TEAM").startswith(setup.BLOCK_START)


# --- installing ---------------------------------------------------------------------------------------------------


def test_install_instructions_create_update_and_up_to_date(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    home: Path = tmp_path / "home"
    target: Path = home / setup.INSTRUCTIONS_FILE_NAME

    assert setup.install_instructions(repo, home, "HEADER", dry_run=False).startswith("Instructions: created")
    assert "RULES" in target.read_text(encoding="utf-8")
    assert setup.install_instructions(repo, home, "HEADER", dry_run=False).startswith(
        "Instructions: already up to date"
    )
    assert setup.install_instructions(repo, home, "NEW HEADER", dry_run=False).startswith("Instructions: updated")


def test_install_instructions_dry_run_writes_nothing(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    home: Path = tmp_path / "home"
    assert setup.install_instructions(repo, home, "HEADER", dry_run=True).startswith("Instructions: would create")
    assert not (home / setup.INSTRUCTIONS_FILE_NAME).exists()


def test_install_skills_copies_replaces_and_leaves_others_alone(tmp_path: Path) -> None:
    repo: Path = make_repo(
        tmp_path / "repo",
        {"wrap-up": {"SKILL.md": "new wrap-up", "extra/notes.md": "x", ".DS_Store": "junk"}, "not-a-skill": {"a.md": "x"}},
    )
    home: Path = tmp_path / "home"
    skills_dir: Path = home.joinpath(*setup.SKILLS_DIR_PARTS)
    (skills_dir / "wrap-up").mkdir(parents=True)
    (skills_dir / "wrap-up" / "SKILL.md").write_text("old wrap-up", encoding="utf-8")
    (skills_dir / "my-own-skill").mkdir()
    (skills_dir / "my-own-skill" / "SKILL.md").write_text("mine", encoding="utf-8")

    messages: list[str] = setup.install_skills(repo, home, dry_run=False)

    assert messages == [f"Skills: replaced {skills_dir / 'wrap-up'}"]
    assert (skills_dir / "wrap-up" / "SKILL.md").read_text(encoding="utf-8") == "new wrap-up"
    assert (skills_dir / "wrap-up" / "extra" / "notes.md").exists()
    assert not (skills_dir / "wrap-up" / ".DS_Store").exists()
    assert (skills_dir / "my-own-skill" / "SKILL.md").read_text(encoding="utf-8") == "mine"
    assert not (skills_dir / "not-a-skill").exists()


def test_install_skills_dry_run_writes_nothing(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {"continue": {"SKILL.md": "x"}})
    home: Path = tmp_path / "home"
    assert setup.install_skills(repo, home, dry_run=True) == [
        f"Skills: would add {home.joinpath(*setup.SKILLS_DIR_PARTS) / 'continue'}"
    ]
    assert not home.exists()


def test_install_skills_reports_when_none_found(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    assert setup.install_skills(repo, tmp_path / "home", dry_run=False)[0].startswith("Skills: none found")


# --- finding the repo ---------------------------------------------------------------------------------------------


def test_find_repo_root_searches_upward(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    (repo / "setup").mkdir()
    assert setup.find_repo_root(repo / "setup") == repo


def test_find_repo_root_fails_clearly_outside_the_repo(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="genie-code-standards"):
        setup.find_repo_root(tmp_path)


def test_run_git_returns_none_outside_a_git_repo(tmp_path: Path) -> None:
    assert setup.run_git(tmp_path, "rev-parse", "--is-inside-work-tree") is None
