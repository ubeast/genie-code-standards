# Handoff: Genie Code Standards

**Last updated:** 2026-12-06 by Michael Schertz · **Branch:** `main` (everything merged; no open branches or pull requests)

## Done this session

- One home for team rules: they live only in `instructions/genie-instructions.md`; templates and skills point to it. New concise-docstring rule (1.7.0).
- MIT licence, pinned test tools and a GitHub checks workflow (1.7.1).
- Pointer instead of copies: setup writes a short block that reads the rules and skills from the developer's genie-code-standards Git folder; updating is a pull. New start command (`START_HERE.md`) loads the rules and repairs the block (2.0.0).
- Consistency tests (every named skill, template, file and hard rule exists; README file list matches the repo; no personal data) and the by-hand `tests/genie-behaviour-checks.md`.
- GitHub: `main` protected (pull request plus passing checks), merge commits only, merged branches deleted automatically, Wiki off, topics and homepage set. Secret scanning and push protection were already on.
- One HTML file: the deck is `docs/index.html` at https://ubeast.github.io/genie-code-standards/. README groups every file and states that 12 files do the work (2.0.1).
- Deck copies are a fixed snapshot; removed the refresh script and its test (2.0.2).
- Version check runs every session from the standards Git folder, whatever folder the developer works in, and says so if it can't run. Every pull request must raise `VERSION`. A test fails if this handoff falls behind the changelog. README "Changing the rules" now points to `AGENTS.md`. README "Best results": short sessions, then a fresh conversation reviews the work (2.0.3).
- Social preview: an animated 1280×640 GIF whose first frame is the complete design. Uploaded in GitHub Settings → Social preview (checked: GitHub serves the exact file); in the repo as `docs/social-preview.gif`, shown at the top of the README and named in link-preview tags in `docs/index.html` (2.0.4).
- New rule "Images in a README": Genie Code adds an image only when asked, never removes or changes one, and reports broken links; wrap up checks them; a test guards this repo's README image (2.1.0).
- Merged `tests/test_single_source.py` into `tests/test_rules_consistency.py` (32 files → 31); no more tags.
- This handoff now describes the state after its pull request is merged, so `main` never says "waiting" (2.1.1).
- Untested features moved to README "Planned, not yet included": the create-package skill and the phrases `brief:`, `interview me`, `plan first`, `go`, `fixes:`; 11 files do the work (2.2.0).
- Checks: `pytest tests` passes locally and on GitHub.

## Decisions made this session

- MIT licence; public for anyone with Databricks: it's the maintainer's own process, offered to all.
- Keep it simple: fewer files, no copies. Developers depend on 11 files; the rest install, test, explain or maintain.
- The genie-code-standards folder is always a Git folder; developers' project folders can be either.
- Hard rules are copied into each developer's pointer block (generated from the one file), so they apply even if Genie Code skips reading the rules file.
- The deck shows how the process works, not the files' current contents, so its copies are never refreshed.
- Name stays `genie-code-standards`.
- GitHub is the master, always. A GitLab copy is a visitor's own choice and has no bearing on this project.
- No tags: `VERSION` and `CHANGELOG.md` are the record; the old tags were deleted.
- No rules version in project changelog entries: this repo's `CHANGELOG.md` is the rules log, and an entry's date maps to a version.
- Offer only what the maintainer already uses in Claude Code; list the rest as planned, not as features.
- Social preview: the light-through-the-cards design, rebuilt at full size; the GIF is used everywhere, since sites that can't animate show its first frame. If a site ever rejects GIFs, upload a PNG of the GIF's first frame instead.

## Still to do (in order)

1. In Databricks, clone the repo as a Git folder, run `setup/install_standards`, and save the start command it prints.
2. Run `tests/genie-behaviour-checks.md` in Agent mode. Most important: check 2 (rules load even on a one-line question), checks 3–7 (start command and version messages) and check 15 (README images left alone).
3. Demo on a throwaway project: `new project test`, add one shared function with a test, `wrap up`, then `clear`, `exit`, `continue test`.
4. Check the pipeline template in a GitLab project: follow `docs/gitlab-setup.md`, add the pipeline to the test project, and confirm every job runs (the `tests` job needs Java and PySpark in the runner).
5. Open the deck in Databricks with `displayHTML` and check it displays and navigates.
6. Fix anything that didn't work, raise `VERSION`, and merge through a pull request.

## Decisions needed

- None.

## How to run and test

- **Tests (no Spark needed):** `pip install -r requirements-dev.txt`, then `pytest tests` from this folder.
- **Install for yourself (Databricks):** open `setup/install_standards` and click Run all, or say the start command.
- **Check the version:** say `rules version` to Genie Code, or run `setup/install_standards` in check mode.
