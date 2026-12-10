# Handoff: Genie Code Standards

**Last updated:** 2026-12-09 by Michael Schertz · **Branch:** `main` (everything merged; no open pull requests)

## Done this session

- Moved the developer instructions template, `START_HERE.md`, `VERSION` and the rules into `templates/` and `genie/`; renamed `setup/` to `install/` (2.2.2 to 3.1.0).
- Removed the saved start command. `AGENTS.md` runs the install on first use, with the fallback phrase `read this folder to get your instructions`. Genie Code pulls the rules repo and re-runs the installer when a newer version is out (4.0.0).
- Genie Code behaviour fixes: rule 12 allows the rules repo, a named folder is the project folder, no empty files (rule 14), names in normal capitals, plain replies, silent `runGit`, skills read as plain files (4.1.0).
- Removed repeated rules, dry run and the old-skill cleanup; the deck opens on side by side; added `docs/questions-and-answers.md` (4.2.0).
- Grouped the README file list by who uses each file and added "who it's for" lines (4.2.1).
- Brought the deck, README, new-project skill and behaviour checks in line with all of the above (4.2.2).
- GitLab steps for squash, branch cleanup and publishing a version are in `docs/gitlab-setup.md` (4.1.1).

## Decisions made this session

- The rules repo is a project like any other. Only the maintainer merges, set in GitLab, not by a rule.
- The deliberate copy of the hard rules stays in each developer's instructions; every other rule has one home.
- No dry run or old-skill cleanup: they only served installs from before 2.0.0.
- No saved start command: a named folder starts the install, and a fresh pull plus one phrase repairs it.
- Dates in the changelog and handoff use the developer's local date, not GitHub's UTC date.

## Still to do (in order)

0. **Maintainer, outside this repo:** bring the local branch `fix/gitlab-copy` (2.3.0 work, never pushed) up to date with the new layout before using it. The local branch `docs/handoff-next-iteration` is obsolete; delete it.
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
