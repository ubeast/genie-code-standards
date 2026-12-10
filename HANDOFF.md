# Handoff: Genie Code Standards

**Last updated:** 2026-12-09 by Michael Schertz · **Branch:** `docs/file-table-audience` · **Merge:** not requested yet

## Done this session

- The README's file list is now a folder table plus files grouped by who uses them, with "who reads it" per file, and the people and Genie files carry a "who it's for" line (4.2.1).
- Removed repeated rules, removed dry run and the old-skill cleanup from the installer, made the deck's before and after slide open on side by side, and added `docs/questions-and-answers.md` (4.2.0).
- Corrected the dates in the changelog and handoff to the local date, 2026-12-09 (4.1.2). They had used GitHub's UTC date.
- Documented in `docs/gitlab-setup.md`: why squash is off, how to delete merged branches, and how to publish and tag a version (4.1.1).
- Genie Code behaviour fixes (4.1.0): rule 12 allows the rules repo, a named folder is the project folder, no empty files (new rule 14), names in normal capitals, plain replies, `runGit` used silently, skills read as plain files.
- Removed the temporary `VERSION` fallback from the GitHub version check (4.0.1).
- Removed the start command (4.0.0): `AGENTS.md` runs the install on first use, fallback phrase `read this folder to get your instructions`. Genie Code now pulls the rules repo and re-runs the installer by itself when a newer version is out. Fixed the stale `VERSION` path in the developer template. Not yet tried in Databricks.
- Renamed `setup/` to `install/` and `standards_setup.py` to `standards_lib.py` so only `install/install_standards` looks like the one to run (3.1.0).
- Moved `START_HERE.md`, `VERSION` and the rules file into `genie/` (rules file is now `genie/GENIE_RULES.md`) and removed `instructions/` (3.0.0).
- Moved `instructions/pointer-block.md` to `templates/assistant_instructions.template.md` and renamed "pointer block" to "instructions block" everywhere except old changelog entries (2.2.2). Tests and lint pass.
- The start command now has Genie Code run `install/install_standards`; the README makes it the install step (2.2.1).
- The developer's name comes from their Databricks account, with the email as fallback; no confirmation step (2.2.1). Not yet tried in Databricks.
- Checks: `pytest tests` passes locally.

## Decisions made this session

- Anything Genie Code reads or runs should exist once; setup logic lives only in code.
- The README and slides are for people; the slides are samples.

## Still to do (in order)

1. In Databricks, clone the repo as a Git folder and say `we are working in the genie-code-standards folder`. Confirm Genie Code runs the install check from `AGENTS.md` and can run `install/install_standards`.
2. Run `tests/genie-behaviour-checks.md` in Agent mode. Most important: check 2 (rules load even on a one-line question), checks 3–7 (install check, fallback phrase and automatic update) and check 15 (README images left alone).
3. Demo on a throwaway project: `new project test`, add one shared function with a test, `wrap up`, then `clear`, `exit`, `continue test`.
4. Check the pipeline template in a GitLab project: follow `docs/gitlab-setup.md`, add the pipeline to the test project, and confirm every job runs (the `tests` job needs Java and PySpark in the runner).
5. Open the deck in Databricks with `displayHTML` and check it displays and navigates.
6. Fix anything that didn't work, raise `VERSION`, and merge through a pull request.

## Decisions needed

- None.

## How to run and test

- **Tests (no Spark needed):** `pip install -r requirements-dev.txt`, then `pytest tests` from this folder.
- **Install for yourself (Databricks):** say `read this folder to get your instructions`, or open `install/install_standards` and click Run all.
- **Check the version:** say `rules version` to Genie Code, or run `install/install_standards` in check mode.
