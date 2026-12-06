# Databricks notebook source
# MAGIC %md
# MAGIC # Install the team's Genie Code rules
# MAGIC
# MAGIC **Purpose:** installs the team's Genie Code rules for the person running it, or checks whether you have the
# MAGIC latest version.
# MAGIC
# MAGIC **Modes** (the `mode` widget):
# MAGIC - **check:** shows the version you have installed and the latest version in GitLab. Changes nothing, and doesn't
# MAGIC   pull. Use this any time you want to know whether you're up to date.
# MAGIC - **install:** installs or updates the rules:
# MAGIC   1. Copies every skill in this repo's `skills/` folder to your `/Workspace/Users/<you>/.assistant/skills/`.
# MAGIC   2. Puts the team instructions (`instructions/genie-instructions.md`) into your personal Genie Code instructions
# MAGIC      file, `/Workspace/Users/<you>/.assistant_instructions.md`, between two marker lines. Anything you wrote
# MAGIC      yourself outside the markers is kept.
# MAGIC   3. Adds a "Developer" section with your name, worked out from your Databricks email (for example
# MAGIC      `jane.doe@company.com` → Jane Doe). Genie Code uses it to address you by first name and to credit you in
# MAGIC      projects. If the name comes out wrong, type the right one in the name widgets and run again.
# MAGIC   4. Records the installed version (from the `VERSION` file), so Genie Code can tell you when a newer one is
# MAGIC      published.
# MAGIC
# MAGIC **Inputs:** this repo, cloned as a Git folder. **Outputs:** the files above. Nothing else is changed.
# MAGIC
# MAGIC **How to run:** open this notebook from inside the cloned repo, choose a mode and click **Run all**. After the
# MAGIC maintainer publishes a new version: pull this Git folder, then run in **install** mode again. Set `dry_run` to
# MAGIC `true` to see what install would change without writing anything.

# COMMAND ----------

# Parameters. Widgets rather than hardcoded values, so each person can choose without editing the code.
dbutils.widgets.dropdown("mode", "install", ["install", "check"], "Mode")
dbutils.widgets.dropdown("dry_run", "false", ["true", "false"], "Dry run (install mode: show changes only)")
dbutils.widgets.dropdown("install_instructions", "true", ["true", "false"], "Install team instructions")
dbutils.widgets.dropdown("install_skills", "true", ["true", "false"], "Install skills")
dbutils.widgets.text("first_name", "", "First name (blank = from your email)")
dbutils.widgets.text("full_name", "", "Full name (blank = from your email)")

MODE: str = dbutils.widgets.get("mode")
DRY_RUN: bool = dbutils.widgets.get("dry_run") == "true"
INSTALL_INSTRUCTIONS: bool = dbutils.widgets.get("install_instructions") == "true"
INSTALL_SKILLS: bool = dbutils.widgets.get("install_skills") == "true"
FIRST_NAME_OVERRIDE: str = dbutils.widgets.get("first_name").strip()
FULL_NAME_OVERRIDE: str = dbutils.widgets.get("full_name").strip()

# File and folder names Genie Code looks for (from the Databricks Genie Code docs). Kept together here so they're easy
# to update if Databricks changes them.
INSTRUCTIONS_FILE_NAME: str = ".assistant_instructions.md"
SKILLS_DIR_PARTS: tuple[str, ...] = (".assistant", "skills")

# Paths inside this repo, relative to its root.
REPO_INSTRUCTIONS: str = "instructions/genie-instructions.md"
REPO_SKILLS_DIR: str = "skills"
REPO_VERSION_FILE: str = "VERSION"

# Branches tried, in order, when Git can't tell us the remote's default branch.
DEFAULT_BRANCH_CANDIDATES: tuple[str, ...] = ("main", "master")

# Marker lines around the team block, so re-running replaces the old team rules instead of adding a second copy,
# and anything the person wrote themselves is left alone.
BLOCK_START: str = "<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->"
BLOCK_END: str = "<!-- genie-code-standards:end -->"

# The line in the instructions file that records the installed version; check mode reads it back.
VERSION_LINE_PREFIX: str = "- Installed team rules version:"

# COMMAND ----------

import re
import shutil
import subprocess
from pathlib import Path

# COMMAND ----------


def find_repo_root(start: Path) -> Path:
    """Return the repo root: the nearest folder at or above `start` that contains both `skills/` and `instructions/`.

    Notebooks in Git folders run with the notebook's own folder as the working directory, so we search upward
    from there instead of hardcoding where the repo was cloned.
    """
    for folder in (start, *start.parents):
        if (folder / REPO_SKILLS_DIR).is_dir() and (folder / "instructions").is_dir():
            return folder
    raise FileNotFoundError(
        f"Couldn't find the repo root above {start}. Open this notebook from inside the cloned genie-code-standards repo."
    )


def current_user_email() -> str:
    """Return the Databricks user name of whoever runs the notebook (normally their work email)."""
    return spark.sql("SELECT current_user()").first()[0]


def names_from_email(email: str) -> tuple[str, str]:
    """Guess (first name, full name) from an email such as `jane.doe@company.com` → ("Jane", "Jane Doe").

    Splits the part before `@` on dots, underscores and hyphens and drops number-only pieces (as in `jane.doe2`).
    It's only a guess, which is why the notebook has widgets to correct it.
    """
    local_part: str = email.split("@")[0]
    words: list[str] = [w.capitalize() for w in re.split(r"[._\-]+", local_part) if w and not w.isdigit()]
    if not words:
        return local_part, local_part
    words = [re.sub(r"\d+$", "", w) or w for w in words]
    return words[0], " ".join(words)


def run_git(repo_root: Path, *args: str) -> str | None:
    """Run a Git command in the repo and return its output, or None if Git isn't available or the command fails.

    Git commands need the "Git CLI for Git folders" preview; everything here works without it, just with less detail.
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), *args], capture_output=True, text=True, timeout=60, check=True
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

    Uses `git fetch`, which downloads the latest history but does NOT change your files (unlike `git pull`),
    then reads the VERSION file from the remote branch.
    """
    if run_git(repo_root, "fetch", "--quiet", "origin") is None:
        return None
    return run_git(repo_root, "show", f"origin/{branch}:{REPO_VERSION_FILE}")


def installed_version(home: Path) -> str | None:
    """Return the version recorded in the person's instructions file by the last install, or None if never installed."""
    target: Path = home / INSTRUCTIONS_FILE_NAME
    if not target.exists():
        return None
    for line in target.read_text(encoding="utf-8").splitlines():
        if line.startswith(VERSION_LINE_PREFIX):
            return line.removeprefix(VERSION_LINE_PREFIX).strip().split()[0]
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
    """Return the section recording the installed rules version and how Genie Code checks for a newer one."""
    return (
        "## Team rules version\n\n"
        f"{VERSION_LINE_PREFIX} {version}\n"
        f"- Rules repo: `{repo_root}` (default branch `{branch}`).\n"
        "- At the start of each session, if Git commands work, check for a newer version without pulling: run "
        f"`git -C {repo_root} fetch --quiet origin`, then `git -C {repo_root} show origin/{branch}:VERSION`. "
        f"If that version is newer than {version}, tell me before anything else: "
        '"Team rules version <new> is available (you have ' + version + '). Pull your genie-code-standards Git folder, '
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


def install_instructions(repo_root: Path, home: Path, header: str, dry_run: bool) -> None:
    """Write the header sections and team instructions into the person's instructions file, inside the marker block."""
    target: Path = home / INSTRUCTIONS_FILE_NAME
    team_text: str = header + "\n" + (repo_root / REPO_INSTRUCTIONS).read_text(encoding="utf-8")
    existing: str = target.read_text(encoding="utf-8") if target.exists() else ""
    merged: str = merge_team_block(existing, team_text)
    if merged == existing:
        print(f"Instructions: already up to date ({target})")
        return
    action: str = "update" if target.exists() else "create"
    if dry_run:
        print(f"Instructions: would {action} {target}")
        return
    target.write_text(merged, encoding="utf-8")
    print(f"Instructions: {action}d {target}")


def install_skills(repo_root: Path, home: Path, dry_run: bool) -> None:
    """Copy each skill folder from the repo to the person's skills folder, replacing same-named skills only.

    Skills the person added themselves, with other names, are not touched.
    """
    source_dir: Path = repo_root / REPO_SKILLS_DIR
    target_dir: Path = home.joinpath(*SKILLS_DIR_PARTS)
    skills: list[Path] = sorted(p for p in source_dir.iterdir() if (p / "SKILL.md").is_file())
    if not skills:
        print(f"Skills: none found in {source_dir}")
        return
    for skill in skills:
        destination: Path = target_dir / skill.name
        action: str = "replace" if destination.exists() else "add"
        if dry_run:
            print(f"Skills: would {action} {destination}")
            continue
        destination.mkdir(parents=True, exist_ok=True)
        for file in skill.rglob("*"):
            if file.is_file() and file.name != ".DS_Store":
                out: Path = destination / file.relative_to(skill)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(file, out)
        print(f"Skills: {action}d {destination}")


def report_versions(installed: str | None, here: str, latest: str | None) -> None:
    """Print the installed, local and latest versions, and exactly what (if anything) the developer needs to do."""
    print(f"Installed (what Genie Code is using): {installed or 'not installed'}")
    print(f"This Git folder:                      {here}")
    print(f"Latest in GitLab:                     {latest or 'unknown (Git CLI not available; see note below)'}\n")
    if latest is not None and is_newer(latest, here):
        print(f"UPDATE AVAILABLE: version {latest}. Pull this Git folder, then run this notebook in install mode.")
    elif installed is None or is_newer(here, installed):
        print(f"INSTALL NEEDED: this folder has {here}. Run this notebook in install mode.")
    elif latest is None:
        print(
            "Couldn't check GitLab from here. Compare your installed version with the VERSION file on the "
            "rules project's page in GitLab."
        )
    else:
        print("UP TO DATE.")


# COMMAND ----------

repo_root: Path = find_repo_root(Path.cwd())
email: str = current_user_email()
home: Path = Path("/Workspace/Users") / email
branch: str = default_branch(repo_root)
here: str = local_version(repo_root)

print(f"Repo: {repo_root}\nUser: {home}\nMode: {MODE}\n")

if MODE == "check":
    report_versions(installed_version(home), here, latest_version(repo_root, branch))
else:
    guessed_first, guessed_full = names_from_email(email)
    first_name: str = FIRST_NAME_OVERRIDE or guessed_first
    full_name: str = FULL_NAME_OVERRIDE or (f"{first_name} {' '.join(guessed_full.split()[1:])}".strip())
    print(f'Name: "{full_name}" (first name "{first_name}"). If wrong, fix it in the name widgets and run again.')
    print(f"Installing version {here}. Dry run: {DRY_RUN}\n")

    latest: str | None = latest_version(repo_root, branch)
    if latest is not None and is_newer(latest, here):
        print(f"Note: GitLab has a newer version ({latest}). Pull this Git folder first, then run again.\n")

    if INSTALL_INSTRUCTIONS:
        header: str = developer_section(first_name, full_name) + "\n" + version_section(repo_root, here, branch)
        install_instructions(repo_root, home, header, DRY_RUN)
    if INSTALL_SKILLS:
        install_skills(repo_root, home, DRY_RUN)

    print("\nDone. Start a new Genie Code conversation to pick up the changes. Skills work in Agent mode.")
