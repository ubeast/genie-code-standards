# Databricks notebook source
# MAGIC %md
# MAGIC # Install the Genie Code standards
# MAGIC
# MAGIC **Purpose:** installs the team's Genie Code standards for the person running it, or checks whether you have
# MAGIC the latest version.
# MAGIC
# MAGIC **Modes** (the `mode` widget):
# MAGIC - **check:** shows the version you have installed and the latest version in GitLab. Changes nothing, and doesn't
# MAGIC   pull. Use this any time you want to know whether you're up to date.
# MAGIC - **install:** installs or updates the standards:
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
# MAGIC
# MAGIC The logic lives in `standards_setup.py` next to this notebook (tested in `tests/test_standards_setup.py`).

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
FIRST_NAME_OVERRIDE: str = dbutils.widgets.get("first_name")
FULL_NAME_OVERRIDE: str = dbutils.widgets.get("full_name")

# Where Databricks keeps each user's personal files, including Genie Code's instructions and skills.
WORKSPACE_USERS_DIR: str = "/Workspace/Users"

# COMMAND ----------

import sys
from pathlib import Path

# The notebook runs with its own folder (setup/) as the working directory; make standards_setup importable from it.
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

import importlib

import standards_setup as setup

# Python keeps an imported module in memory for the life of the notebook session. Reload it so that after pulling a
# new version, re-running this notebook uses the new logic rather than the copy loaded last time.
setup = importlib.reload(setup)

# COMMAND ----------

repo_root: Path = setup.find_repo_root(Path.cwd())
email: str = spark.sql("SELECT current_user()").first()[0]
home: Path = Path(WORKSPACE_USERS_DIR) / email
branch: str = setup.default_branch(repo_root)
here: str = setup.local_version(repo_root)

print(f"Repo: {repo_root}\nUser: {home}\nMode: {MODE}\n")

if MODE == "check":
    print(setup.version_status(setup.installed_version(home), here, setup.latest_version(repo_root, branch)))
else:
    first_name, full_name = setup.resolve_names(email, FIRST_NAME_OVERRIDE, FULL_NAME_OVERRIDE)
    print(f'Name: "{full_name}" (first name "{first_name}"). If wrong, fix it in the name widgets and run again.')
    print(f"Installing version {here}. Dry run: {DRY_RUN}\n")

    latest: str | None = setup.latest_version(repo_root, branch)
    if latest is not None and setup.is_newer(latest, here):
        print(f"Note: GitLab has a newer version ({latest}). Pull this Git folder first, then run again.\n")

    if INSTALL_INSTRUCTIONS:
        header: str = setup.developer_section(first_name, full_name) + "\n" + setup.version_section(
            repo_root, here, branch
        )
        print(setup.install_instructions(repo_root, home, header, DRY_RUN))
    if INSTALL_SKILLS:
        print("\n".join(setup.install_skills(repo_root, home, DRY_RUN)))

    print("\nDone. Start a new Genie Code conversation to pick up the changes. Skills work in Agent mode.")
