"""Logic for installing and checking the Genie Code standards (used by the setup/install_standards notebook).

Kept in a module rather than in the notebook, as the standards require, so it can be tested
(tests/test_standards_setup.py). Nothing here uses Spark or dbutils: the notebook passes in the current user's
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
REPO_INSTRUCTIONS: str = "instructions/genie-instructions.md"
REPO_INSTRUCTIONS_DIR: str = "instructions"
REPO_SKILLS_DIR: str = "skills"
REPO_VERSION_FILE: str = "VERSION"

# Branches tried, in order, when Git can't tell us the remote's default branch.
DEFAULT_BRANCH_CANDIDATES: tuple[str, ...] = ("main", "master")

# Marker lines around the team block, so re-running replaces the old team rules instead of adding a second copy,
# and anything the developer wrote themselves is left alone.
BLOCK_START: str = "<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->"
BLOCK_END: str = "<!-- genie-code-standards:end -->"

# The line in the instructions file that records the installed version; check mode reads it back.
VERSION_LINE_PREFIX: str = "- Installed team rules version:"

# Files never copied into a developer's skills folder (operating-system clutter).
IGNORED_FILE_NAMES: frozenset[str] = frozenset({".DS_Store"})

# Seconds to wait for a Git command before treating Git as unavailable.
GIT_TIMEOUT_SECONDS: int = 60


def find_repo_root(start: Path) -> Path:
    """Return the repo root: the nearest folder at or above `start` containing both `skills/` and `instructions/`.

    Notebooks in Git folders run with the notebook's own folder as the working directory, so we search upward
    from there instead of hardcoding where the repo was cloned.
    """
    for folder in (start, *start.parents):
        if (folder / REPO_SKILLS_DIR).is_dir() and (folder / REPO_INSTRUCTIONS_DIR).is_dir():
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


def resolve_names(email: str, first_override: str, full_override: str) -> tuple[str, str]:
    """Return (first name, full name), preferring what the developer typed over the guess from their email.

    If only the first name is overridden, the surname from the email guess is kept.
    """
    guessed_first, guessed_full = names_from_email(email)
    first_name: str = first_override.strip() or guessed_first
    surname: str = " ".join(guessed_full.split()[1:])
    full_name: str = full_override.strip() or f"{first_name} {surname}".strip()
    return first_name, full_name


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


def developer_section(first_name: str, full_name: str) -> str:
    """Return the "Developer" section that tells Genie Code who it's working with."""
    return (
        "## Developer\n\n"
        f"- I am {full_name}. My first name is {first_name}.\n"
        f'- Address me as "{first_name}" in your replies.\n'
        f'- Record me as "{full_name}" in project README credits.\n'
    )


def version_section(repo_root: Path, version: str, branch: str) -> str:
    """Return the section recording the installed version and how Genie Code checks for a newer one."""
    return (
        "## Team rules version\n\n"
        f"{VERSION_LINE_PREFIX} {version}\n"
        f"- Rules repo: `{repo_root}` (default branch `{branch}`).\n"
        "- At the start of each session, if Git commands work, check for a newer version without pulling: run "
        f"`git -C {repo_root} fetch --quiet origin`, then `git -C {repo_root} show origin/{branch}:VERSION`. "
        f"If that version is newer than {version}, tell me before anything else: "
        f'"Team rules version <new> is available (you have {version}). Pull your genie-code-standards Git folder, '
        'then re-run setup/install_standards." Then carry on with my request.\n'
        "- When I say `rules version`, report the installed version and the latest version the same way.\n"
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


def install_instructions(repo_root: Path, home: Path, header: str, dry_run: bool) -> str:
    """Write the header sections and team instructions into the developer's instructions file.

    Only the text between the marker lines is replaced. Returns a one-line message saying what happened.
    """
    target: Path = home / INSTRUCTIONS_FILE_NAME
    team_text: str = header + "\n" + (repo_root / REPO_INSTRUCTIONS).read_text(encoding="utf-8")
    existing: str = target.read_text(encoding="utf-8") if target.exists() else ""
    merged: str = merge_team_block(existing, team_text)
    if merged == existing:
        return f"Instructions: already up to date ({target})"
    action: str = "update" if target.exists() else "create"
    if dry_run:
        return f"Instructions: would {action} {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(merged, encoding="utf-8")
    return f"Instructions: {action}d {target}"


def install_skills(repo_root: Path, home: Path, dry_run: bool) -> list[str]:
    """Copy each skill folder from the repo to the developer's skills folder, replacing same-named skills only.

    Skills the developer added themselves, with other names, are not touched. Returns one message per skill.
    """
    source_dir: Path = repo_root / REPO_SKILLS_DIR
    target_dir: Path = home.joinpath(*SKILLS_DIR_PARTS)
    skills: list[Path] = sorted(p for p in source_dir.iterdir() if (p / "SKILL.md").is_file())
    if not skills:
        return [f"Skills: none found in {source_dir}"]
    messages: list[str] = []
    for skill in skills:
        destination: Path = target_dir / skill.name
        action: str = "replace" if destination.exists() else "add"
        if dry_run:
            messages.append(f"Skills: would {action} {destination}")
            continue
        destination.mkdir(parents=True, exist_ok=True)
        for file in skill.rglob("*"):
            if file.is_file() and file.name not in IGNORED_FILE_NAMES:
                out: Path = destination / file.relative_to(skill)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(file, out)
        messages.append(f"Skills: {action}d {destination}")
    return messages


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
