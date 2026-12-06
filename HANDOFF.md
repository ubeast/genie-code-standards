# Handoff: Genie Code Standards

**Last updated:** 2026-12-05 by Michael Schertz · **Branch:** main · **Merge:** not applicable (published directly to GitHub as the first version)

## Done this session

- Built the full standards (version 1.6.1): instructions with 13 hard rules, four skills, project templates, the setup notebook with its logic in a tested module, the GitLab setup guide and the pipeline template. Details are in `CHANGELOG.md`.
- All 35 tests pass (setup logic and the deck's copied files), and its code passes the pipeline's lint rules (checked on a Mac with Python 3.12).
- Added `docs/why-genie-code-standards.html`, the interactive slide deck that pitches it to the team (version 1.6.1).
- Published to GitHub: https://github.com/ubeast/genie-code-standards (public), for transfer to the work GitLab.

## Decisions made this session

- The pitch deck shows this repo's real README, HANDOFF and CHANGELOG, copied in by `docs/embed_files.py`; run it after changing them.
- Changelog: one entry per date and developer; a later session the same day extends that entry.
- This repo follows its own standards: it has a handoff, a changelog, and tests for its code.
- The full list of the day's decisions is in the `CHANGELOG.md` entry for 2026-12-05.

## Still to do (in order)

1. Transfer the repo to the work GitLab as a project named `genie-code-standards` (keep the folder structure and the hidden `.gitignore`).
2. Work through `docs/gitlab-setup.md`: protect `main`, merge settings, approvals, and ask the workspace admin to enable the Git CLI for Git folders.
3. In Databricks, clone it as a Git folder, run `setup/install_standards` in **check** mode, then **install** mode.
4. Test on a throwaway project: `new project test`, add one small shared function with a test, run `tests/run_tests`, then `wrap up` (check the branch, commit, merge request, handoff, changelog, credits and branch cleanup).
5. Add the pipeline to the test project and confirm every job runs (the `tests` job needs Java and PySpark in the runner).
6. Fix anything that didn't work here, raise `VERSION`, and transfer the update.

## Decisions needed

- **Pipeline for this repo itself:** add `.gitlab-ci.yml` here so `pytest tests` runs on every merge request to the standards? Recommended once the work GitLab has a runner. Maintainer decides.
- **Master copy:** keep editing on GitHub and transfer to GitLab, or make GitLab the master once the team adopts it? Maintainer decides.

## How to run and test

- **Tests (no Spark needed):** from this folder, `pytest tests`.
- **Install for yourself (Databricks):** open `setup/install_standards`, set `mode`, and click Run all.
- **Check the version:** `setup/install_standards` in check mode, or say `rules version` to Genie Code.
