# Handoff: Genie Code Standards

**Last updated:** 2026-12-10 by Michael Schertz · **Branch:** `refactor/install-folder` · **Merge:** not requested yet

## Done this session

- Renamed `setup/` to `install/` and `standards_setup.py` to `standards_lib.py` so only `install/install_standards` looks like the one to run (3.1.0).
- Moved `START_HERE.md`, `VERSION` and the rules file into `genie/` (rules file is now `genie/GENIE_RULES.md`) and removed `instructions/` (3.0.0). Developers run the new start command or clone fresh. After this merges, remove the `VERSION` fallback in `.github/workflows/checks.yml`.
- Moved `instructions/pointer-block.md` to `templates/assistant_instructions.template.md` and renamed "pointer block" to "instructions block" everywhere except old changelog entries (2.2.2). Tests and lint pass.
- The start command now has Genie Code run `install/install_standards`; the README makes it the install step (2.2.1).
- The developer's name comes from their Databricks account, with the email as fallback; no confirmation step (2.2.1). Not yet tried in Databricks.
- Checks: `pytest tests` passes locally.

## Decisions made this session

- Anything Genie Code reads or runs should exist once; setup logic lives only in code.
- The README and slides are for people; the slides are samples.

## Still to do (in order)

1. In Databricks, clone the repo as a Git folder and say the start command. Confirm Genie Code can run `install/install_standards`.
2. Run `tests/genie-behaviour-checks.md` in Agent mode. Most important: check 2 (rules load even on a one-line question), checks 3–7 (start command and version messages) and check 15 (README images left alone).
3. Demo on a throwaway project: `new project test`, add one shared function with a test, `wrap up`, then `clear`, `exit`, `continue test`.
4. Check the pipeline template in a GitLab project: follow `docs/gitlab-setup.md`, add the pipeline to the test project, and confirm every job runs (the `tests` job needs Java and PySpark in the runner).
5. Open the deck in Databricks with `displayHTML` and check it displays and navigates.
6. Fix anything that didn't work, raise `VERSION`, and merge through a pull request.

## Decisions needed

- None.

## How to run and test

- **Tests (no Spark needed):** `pip install -r requirements-dev.txt`, then `pytest tests` from this folder.
- **Install for yourself (Databricks):** say the start command, or open `install/install_standards` and click Run all.
- **Check the version:** say `rules version` to Genie Code, or run `install/install_standards` in check mode.
