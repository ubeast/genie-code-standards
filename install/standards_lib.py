"""NOT RUN DIRECTLY: imported by the install/install_standards notebook, which is the one to run.

Logic for installing and checking the Genie Code standards.

Kept in a module rather than in the notebook, as the standards require, so it can be tested
(tests/test_standards_lib.py). Nothing here uses Spark or dbutils: the notebook passes in the current user's
email and home folder, and prints the messages these functions return.
"""

import re
import shutil
import subprocess
from pathlib import Path

# File and folder names Genie Code looks for (from the Databricks Genie Code docs). Kept together here so they're
# easy to update if Databricks changes them.
INSTRUCTIONS_FILE_NAME: str = ".assistant_instructions.md"
SKILLS_DIR_PARTS: tuple[str, ...] = (".assistant", "skills")

# Paths inside this repo, relative to its root.
REPO_INSTRUCTIONS: str = "genie/GENIE_RULES.md"
# The block written into each developer's instructions file. START_HERE.md fills in the same file, so there's one copy.
REPO_INSTRUCTIONS_TEMPLATE: str = "templates/assistant_instructions.template.md"
REPO_GENIE_DIR: str = "genie"
REPO_SKILLS_DIR: str = "skills"
REPO_VERSION_FILE: str = "genie/VERSION"

# Branches tried, in order, when Git can't tell us the remote's default branch.
DEFAULT_BRANCH_CANDIDATES: tuple[str, ...] = ("main", "master")

# Marker lines around the team block, so re-running replaces the old block instead of adding a second copy, and
# anything the developer wrote themselves is left alone. They must match the first and last lines of
# templates/assistant_instructions.template.md (a test checks), and must never change: older installs are found by them.
BLOCK_START: str = "<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->"
BLOCK_END: str = "<!-- genie-code-standards:end -->"

# The line in the instructions file that records the installed version; check mode reads it back.
VERSION_LINE_PREFIX: str = "- Installed team rules version:"

# The heading of the section copied into the instructions block, so the hard rules apply even if the full file isn't read.
HARD_RULES_HEADING: str = "## HARD RULES"

# Seconds to wait for a Git command before treating Git as unavailable.
GIT_TIMEOUT_SECONDS: int = 60


def find_repo_root(start: Path) -> Path:
    """Return the repo root: the nearest folder at or above `start` containing both `skills/` and `genie/`.

    Notebooks in Git folders run with the notebook's own folder as the working directory, so we search upward
    from there instead of hardcoding where the repo was cloned.
    """
    for folder in (start, *start.parents):
        if (folder / REPO_SKILLS_DIR).is_dir() and (folder / REPO_GENIE_DIR).is_dir():
            return folder
    raise FileNotFoundError(
        f"Couldn't find the repo root above {start}. Open the notebook from inside the cloned "
        "genie-code-standards repo."
    )


def names_from_email(email: str) -> tuple[str, str]:
    """Guess (first name, full name) from an email such as `jane.doe@company.com` → ("Jane", "Jane Doe").

    Splits the part before `@` on dots, underscores and hyphens, drops number-only pieces and trailing digits
    (as in `jane.doe2`). It's only a guess, which is why the notebook has widgets to correct it.
    """
    local_part: str = email.split("@")[0]
    words: list[str] = [w.capitalize() for w in re.split(r"[._\-]+", local_part) if w and not w.isdigit()]
    if not words:
        return local_part, local_part
    words = [re.sub(r"\d+$", "", w) or w for w in words]
    return words[0], " ".join(words)


def account_display_name() -> str:
    """The full name on the developer's Databricks account, or "" if it can't be read."""
    try:
        # Imported here because the SDK exists on Databricks but not where the tests run.
        from databricks.sdk import WorkspaceClient

        return WorkspaceClient().current_user.me().display_name or ""
    except Exception:  # Any failure just means falling back to the email; it must not stop the install.
        return ""


def names_from_display_name(display_name: str) -> tuple[str, str] | None:
    """(first name, full name) from an account name, also in "Doe, Jane" form; None if it isn't a usable name."""
    if "@" in display_name:
        return None
    last, comma, rest = display_name.partition(",")
    words: list[str] = f"{rest} {last}".split() if comma else display_name.split()
    return (words[0], " ".join(words)) if words else None


def proper_case(name: str) -> str:
    """Return `name` with any ALL-CAPS word in normal capitals ("MICHAEL SCHERTZ" → "Michael Schertz").

    Some accounts store names in capitals. Words already in mixed case ("McDonald") are left as they are.
    """
    return " ".join(
        re.sub(r"[A-Za-z]+", lambda match: match.group(0).capitalize(), word) if word.isupper() else word
        for word in name.split()
    )


def resolve_names(email: str, first_override: str, full_override: str, display_name: str = "") -> tuple[str, str]:
    """(first name, full name): what the developer typed, else the account name, else a guess from the email.

    If only the first name is overridden, the surname is kept.
    """
    guessed_first, guessed_full = names_from_display_name(display_name) or names_from_email(email)
    first_name: str = first_override.strip() or guessed_first
    surname: str = " ".join(guessed_full.split()[1:])
    full_name: str = full_override.strip() or f"{first_name} {surname}".strip()
    return proper_case(first_name), proper_case(full_name)


def run_git(repo_root: Path, *args: str) -> str | None:
    """Run a Git command in the repo and return its output, or None if Git isn't available or the command fails.

    Git commands need the "Git CLI for Git folders" preview; everything works without it, just with less detail.
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), *args],
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT_SECONDS,
            check=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def default_branch(repo_root: Path) -> str:
    """Return the remote's default branch name (for example "main"), falling back to the usual candidates."""
    head: str | None = run_git(repo_root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head.removeprefix("origin/")
    for candidate in DEFAULT_BRANCH_CANDIDATES:
        if run_git(repo_root, "rev-parse", "--verify", "--quiet", f"origin/{candidate}") is not None:
            return candidate
    return DEFAULT_BRANCH_CANDIDATES[0]


def local_version(repo_root: Path) -> str:
    """Return the version in this Git folder's VERSION file (what install would install)."""
    return (repo_root / REPO_VERSION_FILE).read_text(encoding="utf-8").strip()


def latest_version(repo_root: Path, branch: str) -> str | None:
    """Return the version on GitLab's default branch, or None if it can't be checked.

    Uses `git fetch`, which downloads the latest history but does NOT change any files (unlike `git pull`),
    then reads the VERSION file from the remote branch.
    """
    if run_git(repo_root, "fetch", "--quiet", "origin") is None:
        return None
    return run_git(repo_root, "show", f"origin/{branch}:{REPO_VERSION_FILE}")


def installed_version(home: Path) -> str | None:
    """Return the version recorded in the developer's instructions file by the last install, or None."""
    target: Path = home / INSTRUCTIONS_FILE_NAME
    if not target.exists():
        return None
    for line in target.read_text(encoding="utf-8").splitlines():
        if line.startswith(VERSION_LINE_PREFIX):
            parts: list[str] = line.removeprefix(VERSION_LINE_PREFIX).split()
            return parts[0] if parts else None
    return None


def version_key(version: str) -> tuple[int, ...]:
    """Turn "1.4.2" into (1, 4, 2) so versions compare correctly (1.10.0 is newer than 1.9.0)."""
    return tuple(int(part) for part in re.findall(r"\d+", version))


def is_newer(candidate: str, current: str) -> bool:
    """Return True if `candidate` is a newer version than `current`."""
    return version_key(candidate) > version_key(current)


def hard_rules_section(instructions: str) -> str:
    """The `## HARD RULES` section of the instructions, from its heading up to the next `## ` heading."""
    start: int = instructions.find(HARD_RULES_HEADING)
    if start == -1:
        raise ValueError(f"The instructions have no '{HARD_RULES_HEADING}' section.")
    end: int = instructions.find("\n## ", start + len(HARD_RULES_HEADING))
    return instructions[start : end if end != -1 else None].strip()


def render_instructions_block(repo_root: Path, version: str, branch: str, first_name: str, full_name: str) -> str:
    """The filled-in instructions block, without its marker lines (merge_team_block adds them)."""
    template: str = (repo_root / REPO_INSTRUCTIONS_TEMPLATE).read_text(encoding="utf-8").strip()
    inner: str = template.removeprefix(BLOCK_START).removesuffix(BLOCK_END).strip()
    rules: str = hard_rules_section((repo_root / REPO_INSTRUCTIONS).read_text(encoding="utf-8"))
    return inner.format(
        repo=repo_root, version=version, branch=branch, first_name=first_name, full_name=full_name, hard_rules=rules
    )


def merge_team_block(existing: str, team_text: str) -> str:
    """Return `existing` with the team block replaced (or appended if absent), keeping all other text unchanged."""
    block: str = f"{BLOCK_START}\n{team_text.strip()}\n{BLOCK_END}"
    start: int = existing.find(BLOCK_START)
    end: int = existing.find(BLOCK_END)
    if start != -1 and end != -1 and end > start:
        return existing[:start] + block + existing[end + len(BLOCK_END) :]
    separator: str = "\n\n" if existing.strip() else ""
    return existing.rstrip() + separator + block + "\n"


def install_instructions(home: Path, block: str, dry_run: bool) -> str:
    """Write the instructions block into the developer's instructions file, keeping their own text. Returns a message."""
    target: Path = home / INSTRUCTIONS_FILE_NAME
    existing: str = target.read_text(encoding="utf-8") if target.exists() else ""
    merged: str = merge_team_block(existing, block)
    if merged == existing:
        return f"Instructions: already up to date ({target})"
    action: str = "update" if target.exists() else "create"
    if dry_run:
        return f"Instructions: would {action} {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(merged, encoding="utf-8")
    return f"Instructions: {action}d {target}"


def remove_copied_skills(repo_root: Path, home: Path, dry_run: bool) -> list[str]:
    """Delete skill copies left by older installs (same name as a repo skill); other skills are untouched.

    Skills are now read from the Git folder, so an old copy would be out of date and could be followed instead.
    """
    target_dir: Path = home.joinpath(*SKILLS_DIR_PARTS)
    names: list[str] = sorted(p.name for p in (repo_root / REPO_SKILLS_DIR).iterdir() if (p / "SKILL.md").is_file())
    copies: list[Path] = [target_dir / name for name in names if (target_dir / name / "SKILL.md").is_file()]
    if not copies:
        return ["Skills: no old copies to remove"]
    verb: str = "would remove" if dry_run else "removed"
    for copy in copies:
        if not dry_run:
            shutil.rmtree(copy)
    return [f"Skills: {verb} old copy {copy}" for copy in copies]


def version_status(installed: str | None, here: str, latest: str | None) -> str:
    """Return the check-mode report: the three versions, then exactly what the developer needs to do."""
    lines: list[str] = [
        f"Installed (what Genie Code is using): {installed or 'not installed'}",
        f"This Git folder:                      {here}",
        f"Latest in GitLab:                     {latest or 'unknown (Git CLI not available)'}",
        "",
    ]
    if latest is not None and is_newer(latest, here):
        lines.append(f"UPDATE AVAILABLE: version {latest}. Pull this Git folder, then run the notebook in install mode.")
    elif installed is None or is_newer(here, installed):
        lines.append(f"INSTALL NEEDED: this folder has {here}. Run the notebook in install mode.")
    elif latest is None:
        lines.append(
            "Couldn't check GitLab from here. Compare your installed version with the VERSION file on the "
            "rules project's page in GitLab."
        )
    else:
        lines.append("UP TO DATE.")
    return "\n".join(lines)
