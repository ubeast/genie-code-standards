# Changelog

Newest entry at the top, oldest at the bottom. Each published change has a version (see `VERSION`); entries before 1.0.0 were drafts.

## 1.3.0 · 2026-12-05 · Michael Schertz

- **Done:** Renamed the repo to `genie-code-standards` (README title "Genie Code Standards") and the setup notebook to `setup/install_standards`, updating every reference. Added testing standards: new hard rule 13 (tests for every function added or changed in a shared module, in the same change; never real data in tests) and a "Testing" section (logic in module functions, thin notebooks, what each test covers, data checks before writing tables, never deleting or weakening a failing test). New `templates/tests/` with `conftest.py` (a `spark` fixture that works on Databricks and in GitLab), the `run_tests` notebook and a README; the new-project skill copies them. Wrap up writes any missing tests and runs `tests/run_tests` before the merge question. The pipeline gained a `tests` job. Clarified that the new-project skill only refuses to create starting files over an existing project; working on existing projects is normal. Added an "Every day" section to the README: developers don't need to ask Genie Code to read the standards.
- **Why:** Testing wasn't defined (what, how, which data, where it runs). The repo holds more than rules, and "Genie" alone is also the name of a different Databricks tool.
- **Decisions:** Name `genie-code-standards`. Tests are required for every function in shared modules except thin wrappers with no logic. Tests run both in Databricks (`run_tests`) and in the GitLab pipeline.
- **Files:** all files that named the repo or setup notebook, `instructions/genie-instructions.md`, `skills/wrap-up/SKILL.md`, `skills/new-project/SKILL.md`, `templates/AGENTS.template.md`, `templates/gitlab-ci.template.yml`, `templates/tests/`, `docs/gitlab-setup.md`, `README.md`, `VERSION`.

## 1.2.0 · 2026-12-05 · Michael Schertz

- **Done:** New rule: a project's name is its folder name. README and `HANDOFF.md` titles must match the folder name, with only capitals and spaces allowed to differ (`customer-churn-report` → `Customer Churn Report`). Genie Code checks this at wrap up and fixes the title, never the folder. The new-project skill names new folders from the project name, and asks when an existing folder's name differs. Renamed this repo's README title to "Genie Rules Team" to match its folder, and changed every reference from "genie-rules" to "genie-rules-team" (including the setup notebook's marker lines).
- **Why:** A project must have one name everywhere, so nobody has to wonder whether two names mean the same project.
- **Decisions:** The folder name wins; titles are fixed to match it. Renaming a folder needs the developer's yes. The GitLab project must be named `genie-rules-team` so clones get the right folder name.
- **Files:** `README.md`, `instructions/genie-instructions.md`, `skills/wrap-up/SKILL.md`, `skills/new-project/SKILL.md`, `templates/README.template.md`, `setup/install_genie_rules.py`, `VERSION`.

## 1.1.0 · 2026-12-05 · Michael Schertz

- **Done:** New `new-project` skill: Genie Code confirms the folder, then creates every standard project file from the templates (README with Credits, `AGENTS.md`, `HANDOFF.md`, `CHANGELOG.md`, `.gitignore`, pipeline, `tests/`). New hard rule 12 and a "Project folder" section: Genie Code confirms the folder before the first file change, and never writes project files in a home folder, the Workspace root or the rules repo. Decisions made before a folder is chosen are recorded at wrap up. At the start of each session, Genie Code reports whether the project copy is up to date or behind, and offers to bring a work branch up to date with `main`. The first commit of a brand-new empty repo may go to `main`. The README explains that templates aren't edited directly, that publishing means the maintainer merging into `main`, and how to tell whether a project copy is current.
- **Why:** New projects must start identically without manual copying. Files must never land in the wrong folder. Developers need to know their project copy is current.
- **Decisions:** Projects don't get version numbers; "current" means matching GitLab. No separate notes file: the handoff and changelog cover it. Only the maintainer sets the rules version.
- **Files:** `skills/new-project/SKILL.md`, `skills/continue/SKILL.md`, `skills/wrap-up/SKILL.md`, `instructions/genie-instructions.md`, `templates/README.template.md`, `templates/AGENTS.template.md`, `docs/gitlab-setup.md`, `README.md`, `VERSION`.

## 1.0.0 · 2026-12-05 · Michael Schertz

- **Done:** Added the `VERSION` file and version checking: setup records the installed version, a new **check** mode in the setup notebook shows installed, local and latest versions without pulling, Genie Code checks at the start of each session, and the `rules version` phrase reports it on request. Added the team `.gitignore` template, which Genie Code creates at wrap up when a project has none. Confirmed the changelog archive.
- **Why:** Developers need to know whether they have the latest rules without pulling. Projects need a standard way to keep data, secrets and caches out of Git.
- **Decisions:** Versions follow MAJOR.MINOR.PATCH. The changelog archive (oldest entries move to `changelog-archive/CHANGELOG-<year>.md` past the limit) is adopted, no longer provisional.
- **Files:** `VERSION`, `setup/install_genie_rules.py`, `templates/gitignore.template`, `skills/wrap-up/SKILL.md`, `instructions/genie-instructions.md`, `templates/AGENTS.template.md`, `AGENTS.md`, `.gitignore`, `README.md`.

## 2026-12-05 · Michael Schertz · no Git (documentation process)

- **Done:** Set an exact structure for every project's `HANDOFF.md` (header with date, developer, branch and merge status; done this session; decisions made this session; still to do; decisions needed; how to run). Set a changelog entry format (date, developer, branch, done, why, decisions, files). Genie Code reads only the newest changelog entry, and moves the oldest entries to `changelog-archive/CHANGELOG-<year>.md` once a project's changelog passes its limit (300 lines by default, set in `AGENTS.md`). Merge conflicts in `CHANGELOG.md` or `HANDOFF.md` are resolved automatically. Wrap up now asks the merge question before writing the handoff, so the handoff records it. Credits moved to the top of every README, so people see who to contact first. Added a "Where to look" section to the README template and this README.
- **Why:** Every project must follow a strict, documented process, with known places to look: the handoff for the latest session and what's open, the changelog for the full history. The changelog must not grow large enough to slow Genie Code down.
- **Decisions:** Handoff holds only the latest session plus open items; the changelog holds everything. Archive by year once over the limit, never delete. Credits at the top of READMEs. The archive approach may be revisited later.
- **Files:** `skills/wrap-up/SKILL.md`, `skills/continue/SKILL.md`, `instructions/genie-instructions.md`, `templates/AGENTS.template.md`, `templates/README.template.md`, `README.md`.

## 2026-12-05 (no notebook outputs, merge commits confirmed)

- **What:** New hard rule 11: never commit notebook outputs. Genie Code clears outputs from `.ipynb` files at wrap up before committing, the pipeline fails if any slip through, and the setup guide covers the workspace setting. Confirmed merge commits (not squash) as the merge method, so merged-branch cleanup keeps working.
- **Why:** Outputs can contain real data, and Git history keeps it permanently. Squash merges hide which branches are merged.
- **Files:** `instructions/genie-instructions.md`, `skills/wrap-up/SKILL.md`, `templates/AGENTS.template.md`, `templates/gitlab-ci.template.yml`, `docs/gitlab-setup.md`, `README.md`.

## 2026-12-05 (branch cleanup, merge checks, GitLab setup)

- **What:** Genie Code now deletes local and remote branches already fully merged into the default branch (never unmerged, protected, current or default branches). It merges only when checks pass, and says so when checks fail or can't run. Setup records the installed rules version, so Genie Code reminds developers to pull and re-run setup after an update. Added `docs/gitlab-setup.md` (protect `main`, merge request settings, pipeline, protecting this repo, Databricks Git CLI, linking GitLab) and a project pipeline template. Each developer works in their own clone.
- **Why:** To keep repos free of stale branches, stop broken code being merged, keep every developer on the current rules, and enforce the rules in GitLab rather than relying on Genie Code alone.
- **Files:** `instructions/genie-instructions.md`, `skills/wrap-up/SKILL.md`, `skills/continue/SKILL.md`, `templates/AGENTS.template.md`, `templates/gitlab-ci.template.yml`, `docs/gitlab-setup.md`, `setup/install_genie_rules.py`, `README.md`.

## 2026-12-05 (hard rules and Git workflow)

- **What:** Added a HARD RULES section that overrides everything else. Added Git rules for Git folders: work on a `<type>/<short-description>` branch, commit and push everything at wrap up, always ask before merging, merge if allowed, otherwise open a merge request and tell the developer to merge it manually. Git rules are skipped outside Git folders. Made the changelog order explicit (newest at the top, oldest at the bottom). The README explains the GitLab settings that enforce the rules.
- **Why:** So no work is lost, nothing reaches `main` without a merge request, and the most important rules are followed rather than treated as suggestions.
- **Files:** `instructions/genie-instructions.md`, `skills/wrap-up/SKILL.md`, `skills/continue/SKILL.md`, `templates/AGENTS.template.md`, `README.md`.

## 2026-12-05 (developer names and credits)

- **What:** Genie Code now addresses each developer by first name, and keeps a Credits section in every project README (first developer as **Created by**, later developers added to **Contributors**). The setup notebook works out each developer's name from their Databricks email, with widgets to correct it. Added a project README template.
- **Why:** So every developer who works on a project is credited, and Genie Code knows who it's working with.
- **Files:** `instructions/genie-instructions.md`, `setup/install_genie_rules.py`, `skills/wrap-up/SKILL.md`, `skills/continue/SKILL.md`, `templates/AGENTS.template.md`, `templates/README.template.md`, `README.md`.

## 2026-12-05

- **What:** First version: team instructions, a project `AGENTS.md` template, three skills (`wrap-up`, `continue`, `create-package`) and a setup notebook that installs them for each developer.
- **Why:** So everyone's Genie Code follows the same coding rules and the same way of working (briefs, handoffs, changelogs, wrap up, continue), without needing workspace admin access.
- **Files:** all.
