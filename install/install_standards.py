# Databricks notebook source
# MAGIC %md
# MAGIC # Install the Genie Code standards
# MAGIC
# MAGIC **This is the notebook to run.** `standards_lib.py` next to it is only imported by it.
# MAGIC
# MAGIC **Purpose:** installs the team's Genie Code standards for the person running it, or checks whether you have
# MAGIC the latest version.
# MAGIC
# MAGIC **Modes** (the `mode` widget):
# MAGIC - **check:** shows the version you have installed and the latest version in GitLab. Changes nothing, and doesn't
# MAGIC   pull. Use this any time you want to know whether you're up to date.
# MAGIC - **install:** writes a short instructions block into your personal Genie Code instructions file,
# MAGIC   `/Workspace/Users/<you>/.assistant_instructions.md`, between two marker lines. Anything you wrote yourself
# MAGIC   outside the markers is kept. The block (template: `templates/assistant_instructions.template.md`):
# MAGIC   1. Tells Genie Code to read the full rules and skills from this Git folder in every conversation, so after a
# MAGIC      new version you only pull this folder.
# MAGIC   2. Holds a copy of the hard rules, so they apply even if Genie Code skips reading the file.
# MAGIC   3. Has a "Developer" section with your name, taken from your Databricks account (or worked out
# MAGIC      from your email if the account has none). If it comes out wrong, type the right one in the name widgets and run again.
# MAGIC   4. Records the installed version, so Genie Code can tell you when the block is out of date.
# MAGIC
# MAGIC   It also removes skill copies left in `/Workspace/Users/<you>/.assistant/skills/` by older versions (only ones
# MAGIC   named like this repo's skills), and prints your **start command**. Say it to Genie Code whenever the rules stop
# MAGIC   loading, for example if your `.assistant` folder was changed; it reloads the rules and repairs the block.
# MAGIC
# MAGIC **Inputs:** this repo, cloned as a Git folder. **Outputs:** the files above. Nothing else is changed.
# MAGIC
# MAGIC **How to run:** open this notebook from inside the cloned repo, choose a mode and click **Run all**. After the
# MAGIC maintainer publishes a new version: pull this Git folder. Genie Code tells you if the block also needs
# MAGIC refreshing; then say the start command or run **install** again. Set `dry_run` to `true` to see what install would
# MAGIC change without writing anything.
# MAGIC
# MAGIC The logic lives in `standards_lib.py` next to this notebook (tested in `tests/test_standards_lib.py`).

# COMMAND ----------

# Parameters. Widgets rather than hardcoded values, so each person can choose without editing the code.
dbutils.widgets.dropdown("mode", "install", ["install", "check"], "Mode")
dbutils.widgets.dropdown("dry_run", "false", ["true", "false"], "Dry run (install mode: show changes only)")
dbutils.widgets.dropdown("remove_old_skills", "true", ["true", "false"], "Remove old skill copies")
dbutils.widgets.text("first_name", "", "First name (blank = from your account)")
dbutils.widgets.text("full_name", "", "Full name (blank = from your account)")

MODE: str = dbutils.widgets.get("mode")
DRY_RUN: bool = dbutils.widgets.get("dry_run") == "true"
REMOVE_OLD_SKILLS: bool = dbutils.widgets.get("remove_old_skills") == "true"
FIRST_NAME_OVERRIDE: str = dbutils.widgets.get("first_name")
FULL_NAME_OVERRIDE: str = dbutils.widgets.get("full_name")

# Where Databricks keeps each user's personal files, including Genie Code's instructions and skills.
WORKSPACE_USERS_DIR: str = "/Workspace/Users"

# COMMAND ----------

import sys
from pathlib import Path

# The notebook runs with its own folder (install/) as the working directory; make standards_lib importable from it.
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

import importlib

import standards_lib as lib

# Python keeps an imported module in memory for the life of the notebook session. Reload it so that after pulling a
# new version, re-running this notebook uses the new logic rather than the copy loaded last time.
lib = importlib.reload(lib)

# COMMAND ----------

repo_root: Path = lib.find_repo_root(Path.cwd())
email: str = spark.sql("SELECT current_user()").first()[0]
home: Path = Path(WORKSPACE_USERS_DIR) / email
branch: str = lib.default_branch(repo_root)
here: str = lib.local_version(repo_root)

print(f"Repo: {repo_root}\nUser: {home}\nMode: {MODE}\n")

if MODE == "check":
    print(lib.version_status(lib.installed_version(home), here, lib.latest_version(repo_root, branch)))
else:
    first_name, full_name = lib.resolve_names(
        email, FIRST_NAME_OVERRIDE, FULL_NAME_OVERRIDE, lib.account_display_name()
    )
    print(f'Name: "{full_name}" (first name "{first_name}"). If wrong, fix it in the name widgets and run again.')
    print(f"Installing version {here}. Dry run: {DRY_RUN}\n")

    latest: str | None = lib.latest_version(repo_root, branch)
    if latest is not None and lib.is_newer(latest, here):
        print(f"Note: GitLab has a newer version ({latest}). Pull this Git folder first, then run again.\n")

    block: str = lib.render_instructions_block(repo_root, here, branch, first_name, full_name)
    print(lib.install_instructions(home, block, DRY_RUN))
    if REMOVE_OLD_SKILLS:
        print("\n".join(lib.remove_copied_skills(repo_root, home, DRY_RUN)))

    print("\nDone. Start a new Genie Code conversation to pick up the changes (Agent mode).")
    print("\nYour start command (save it). Say it whenever the rules stop loading:")
    print(f"    {lib.start_command(repo_root)}")
