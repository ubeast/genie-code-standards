# Project instructions for Genie Code

<!-- Team template: don't edit here. Genie Code copies it into new projects as AGENTS.md
     ("new project <name>"), fills in "About this project" and removes this comment.
     For an existing project without one, copy it in by hand or ask Genie Code to. -->

## About this project

- Purpose: <one sentence on what this project does>
- Main tables: <catalog.schema names this project reads and writes>
- Owner: <team or role>

## Settings

- Data checks before writing tables: <project-specific checks beyond the standard ones (columns, no nulls in keys, rows > 0), or "standard only">
- Changelog limit: 300 lines. When `CHANGELOG.md` grows past this, the oldest entries move to `changelog-archive/` at wrap up. Raise or lower it here.

## HARD RULES: always follow, never skip

- **NEVER** write secrets in code or output. **NEVER** delete anything or run DROP, DELETE, TRUNCATE or overwrite without asking first.
- **Git folder only:** do all new work on a branch named `<type>/<short-description>` (feature, fix, docs, refactor, chore). **NEVER** commit or push to `main`/`master`, force-push, or rewrite history.
- **Git folder only:** at wrap up, **ALWAYS** commit and push all changes, run the checks, then ask whether to merge. **ONLY** merge when checks pass; if they fail or can't run, say so. If yes, open a merge request and merge it if allowed; if not allowed, tell the developer to merge it manually in GitLab.
- **Git folder only:** **ALWAYS** delete local and remote branches that are fully merged into `main` (`git branch -d`, never `-D`). **NEVER** delete `main`, the current branch, a protected branch, or unmerged work.
- **ALWAYS** add or update pytest tests for every function added or changed in a shared module, in the same change. **NEVER** use real data in tests. **ONLY** merge when `tests/run_tests` passes. Never delete or weaken a failing test.
- **NEVER** commit notebook outputs. Clear outputs from `.ipynb` files before every commit; they can contain real data.
- If a request conflicts with these rules, name the rule and ask instead of breaking it.

## Every session

1. **Start:** read `HANDOFF.md` and only the top entry of `CHANGELOG.md` before changing anything.
2. **End:** when the work is done or before switching tasks, wrap up (follow the wrap-up skill exactly): rewrite `HANDOFF.md`, add or extend today's entry for this developer at the top of `CHANGELOG.md`, and update `README.md` if needed.
3. Check before you write: anything recorded as done or working must be checked, not remembered.

## Files this project keeps

- `README.md`: starts with a `## Credits` section, directly under the title, so people see who to contact first: **Created by** (the first developer) and **Contributors** (everyone else who has worked on it), full names only. Add the current developer if they aren't listed yet; never remove anyone. Then what it does and how to run it.
- `HANDOFF.md`: the latest session only (done, decisions made) plus what's open (still to do, decisions needed). Rewritten every wrap up.
- `CHANGELOG.md`: one entry per date and developer (branches, done, why, decisions, files); a later session that day extends the same entry. Newest entry at the top, oldest at the bottom. Never edit or reorder entries from other dates or developers. Oldest entries move to `changelog-archive/CHANGELOG-<year>.md` when it passes the changelog limit.
- `tests/`: `test_<module>.py` for each shared module, `conftest.py` (the `spark` fixture) and the `run_tests` notebook.
- `.gitignore` (Git folders): the team standard, created at wrap up if missing. Never commit data files, secrets or caches.

## Team coding rules

- Use type hints on every Python function, including return types.
- Never hardcode values that might change. Use a parameters cell, widgets or job parameters, and explain any unavoidable hardcoded value in a comment.
- Read credentials only with `dbutils.secrets.get`. Never write secrets in code or print them.
- Use three-part Unity Catalog table names built from parameters.
- Start every notebook with a markdown cell: purpose, inputs, outputs, how to run.
- Order notebooks as: header, parameters, imports, functions, main logic.
- Write docstrings and "why" comments for a reader with no context.
- Move logic used by more than one notebook into a shared `.py` module in this project.
- Install libraries with `%pip install` (pinned versions) or cluster/job libraries.
- Ask before deleting anything, any destructive operation (DROP, DELETE, TRUNCATE, overwrite), running costly jobs, or merging.

## Project-specific rules

- <add rules that apply only to this project, or delete this section>
