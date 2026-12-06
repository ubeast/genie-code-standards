# Handoff: Genie Code Standards

**Last updated:** 2026-12-05 by Michael Schertz · **Branch:** main · **Merge:** not applicable (published directly to GitHub; there is no review process on the GitHub copy)

## Done this session

- Built the full standards (version 1.6.5): instructions with 13 hard rules, four skills, project templates, the setup notebook with its logic in a tested module, the GitLab setup guide and the pipeline template. Details are in `CHANGELOG.md`.
- Built the slide deck `docs/why-genie-code-standards.html` that pitches it to the team. It's live on GitHub Pages: https://ubeast.github.io/genie-code-standards/why-genie-code-standards.html
- Final review: no secrets, emails or credentials in the repo; all 35 tests pass; lint (pipeline rules) and pipeline YAML pass. Fixed two things that would have broken at work: the setup notebook now reloads its module on re-run, and the deck keeps a minimum height inside Databricks `displayHTML`.
- Published to GitHub: https://github.com/ubeast/genie-code-standards (public), for transfer to the work GitLab.

## Decisions made this session

- The deck shows this repo's real README, HANDOFF and CHANGELOG, copied in by `docs/embed_files.py`; run it after changing them (the tests fail until you do).
- The deck stays in `docs/`, served by GitHub Pages; the README links to it at the top.
- Describe it as "our team playbook for Genie Code"; labels say "written by AI" until Genie Code itself has produced real files.
- The full list of the day's decisions is in the `CHANGELOG.md` entry for 2026-12-05.

## Still to do (in order)

1. Transfer the repo to the work GitLab as a project named `genie-code-standards`. Keep the folder structure and the hidden files (`.gitignore`, `docs/.nojekyll`).
2. Work through `docs/gitlab-setup.md`: protect `main`, merge settings, approvals, and ask the workspace admin to enable the Git CLI for Git folders.
3. In Databricks, clone it as a Git folder, run `setup/install_standards` in **check** mode, then **install** mode.
4. Demo on a throwaway project: `new project test`, add one small shared function with a test, run `tests/run_tests`, `wrap up`, then `clear` and `exit`, then `continue test`. Check the branch, commit, merge request, handoff, changelog, credits and branch cleanup.
5. Add the pipeline to the test project and confirm every job runs (the `tests` job needs Java and PySpark in the runner).
6. Open the deck in Databricks with `displayHTML` and check it displays and navigates properly.
7. Fix anything that didn't work, raise `VERSION`, run `docs/embed_files.py`, and transfer the update.
8. Optional: replace the deck's copied files with real ones Genie Code produced in the pilot, then change the labels from "written by AI" to "written by Genie Code".

## Decisions needed

- **Pipeline for this repo itself:** add `.gitlab-ci.yml` here so `pytest tests` runs on every merge request to the standards? Recommended once the work GitLab has a runner. Maintainer decides.
- **Master copy:** keep editing on GitHub and transfer to GitLab, or make GitLab the master once the team adopts it? Maintainer decides.
- **Ownership and licence:** the repo has no licence file. Before it becomes a team tool, check with your manager whether bringing a personally built tool into work needs anything (licence, ownership). Maintainer decides.
- **Tags v1.4.4 and v1.5.0** point at commits whose `VERSION` file was one step behind (fixed in the next commit). Leave them, or move them (needs a force-push)? Recommend leave. Maintainer decides.

## How to run and test

- **Tests (no Spark needed):** from this folder, `pytest tests`.
- **Refresh the deck's copied files:** `python docs/embed_files.py`.
- **Install for yourself (Databricks):** open `setup/install_standards`, set `mode`, and click Run all.
- **Check the version:** `setup/install_standards` in check mode, or say `rules version` to Genie Code.
