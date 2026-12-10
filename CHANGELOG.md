# Changelog

Newest entry at the top, oldest at the bottom. One entry per date and person, listing the versions published that day (see `VERSION`). Older entries: `changelog-archive/`.

## 2026-12-09 · Michael Schertz · 2.2.2–4.2.3

- **Branches:** refactor/assistant-instructions-template, refactor/genie-folder, refactor/install-folder, feat/auto-update-no-start-command, chore/remove-version-fallback, fix/genie-behaviour, docs/gitlab-tags-and-squash, fix/changelog-dates, fix/dedupe-installer-slide-qa, docs/file-table-audience, docs/sync-after-changes, chore/wrap-up-handoff
- **Done:**
  - 2.2.2: Moved `instructions/pointer-block.md` to `templates/assistant_instructions.template.md` and renamed "pointer block" to "instructions block" in the code, tests and docs.
  - 3.0.0: Moved `START_HERE.md`, `VERSION` and `instructions/genie-instructions.md` into a new `genie/` folder; the rules file is now `genie/GENIE_RULES.md`. The `instructions/` folder is gone.
  - 3.1.0: Renamed `setup/` to `install/` and `standards_setup.py` to `standards_lib.py`; the test file is now `tests/test_standards_lib.py`. `install/install_standards` is the one file to run; `standards_lib.py` is only imported by it, and both say so at the top.
  - 4.0.0: Removed the saved start command. A developer opens the Git folder in a Genie chat; `AGENTS.md` has an install check that runs `genie/START_HERE.md`. Fallback phrase if it doesn't: `read this folder to get your instructions`. At the start of a session Genie Code now pulls the rules repo (`--ff-only`) when GitLab has a newer `genie/VERSION`, re-runs the installer if the personal block is older, and says one line. Fixed the developer template, which still pointed at the old `VERSION` path after 3.0.0, and added a test that every path it names exists.
  - 4.0.1: The GitHub version check reads only `genie/VERSION` from the target branch; the temporary fallback to the old `VERSION` path is removed.
  - 4.1.0: Genie Code behaviour fixes from the Databricks trials. (1) Hard rule 12 no longer blocks work in the genie-code-standards repo; it is a project like any other and GitLab decides who may merge. A folder the developer names is the project folder for the whole conversation: no confirmation, files stay inside it, and Genie looks elsewhere only if something isn't there. (2) New hard rule 14: no empty or placeholder files; ask why instead. (3) Names are shown in normal capitals ("Michael", not "MICHAEL"), in the installer and in the rules. (4) Plain replies: no "Following your preferences", no narrating rules read or checks run. (5) If plain Git can't run, Genie uses the workspace's Git tool (`runGit`) without comment, and the update check says something only when it updated or nothing worked. (6) Skills are read as ordinary files if the skill loader refuses their path.
  - 4.1.1: `docs/gitlab-setup.md` now explains why squash is off (the project setting, the per-merge-request checkbox, what to do with a squashed branch) and has a new step 7: how the maintainer publishes a version and creates and protects tags. It also explains how to keep merged branches from piling up.
  - 4.1.2: Corrected the dates in the changelog and handoff. Entries for 3.0.0 to 4.1.1 said 2026-12-10, the UTC date GitHub showed on the merges, instead of 2026-12-09, the developer's local date. They are now one entry for the day.
  - 4.2.0: (1) Removed repeated rules: the hard rules are stated once, and the coding, Git, ask-first and how-we-work sections point to them by number; the skills `continue`, `new-project` and `wrap-up` point to the rules for folder name, Credits and the Git copy check instead of restating them. The hard rules stay copied into each developer's instructions. (2) Removed dry run, `remove_old_skills` and the old-skill cleanup from the installer, its tests and the docs; they only served installs from before 2.0.0. (3) The deck's "Before and after" slide now opens on "Side by side". (4) New `docs/questions-and-answers.md`.
  - 4.2.1: The README's "What's in this repo" now has a folder table and groups every file by who uses it (Genie Code 8, people 10, programs 13), each with a "who reads it" column. Added "who it's for" lines to the README, `genie/GENIE_RULES.md`, `docs/gitlab-setup.md` and `tests/genie-behaviour-checks.md`. The skills, templates, changelog and handoff need no label.
  - 4.2.2: Brought the files in line with the earlier changes: the deck's "Get started" slide, README wording (named folder not confirmed again, install notebook), the new-project skill heading, and the handoff (only today's work and decisions). Added behaviour checks 16 to 19 for a named folder, no empty files, names in normal capitals and plain replies.
  - 4.2.3: Wrap-up: the handoff now describes the state after the merges (on `main`, nothing open) and lists the maintainer's outside-repo items.
- **Why:**
  - 2.2.2: Only the setup script reads this file, and it fills it in and copies it to each developer's `.assistant_instructions.md`. So it belongs with the other copied templates and is named after the file it makes. `instructions/` now holds only what Genie Code reads.
  - 3.0.0: The root mixed files for Genie Code with files for people. `genie/` now holds what Genie Code reads first. `AGENTS.md` stays at the root because Databricks looks for it there.
  - 3.1.0: "setup" in the folder and in the helper's name made both files look like something to run.
  - 4.0.0: The command was long and developers had to save it. Updating was manual: Genie only said to pull and to re-run the installer.
  - 4.0.1: The fallback was needed for one pull request, while `VERSION` moved into `genie/`. It is dead code now.
  - 4.1.0: Genie put a notebook in the home folder, asked which docs folder to use, searched outside the project folder, created blank files, shouted the name, and reported a Git error before succeeding anyway.
  - 4.1.1: Publishing and the squash setting were open questions with no written steps.
  - 4.1.2: One entry per date and developer, in the developer's local time.
  - 4.2.0: Repeated rules can drift apart, and the installer carried code for installs that no longer exist.
  - 4.2.1: It was hard to tell which files Genie Code needs and which are for readers.
  - 4.2.2: Some files still described the old behaviour.
  - 4.2.3: The handoff header still said the last pull request was waiting for a merge.
- **Decisions:**
  - 2.2.2: Old changelog entries keep the old name, as history.
  - 3.0.0: MAJOR version: the start command's path changed (`genie/START_HERE.md`), so developers run the new command or clone a fresh copy. Old changelog entries keep the old paths, as history. The CI version check falls back to the old `VERSION` path for this one pull request.
  - 3.1.0: MINOR version: the notebook's path changed but the start command did not. Old changelog entries keep the old names, as history.
  - 4.0.0: MAJOR: the saved command is gone. Updating the rules repo is on the "do without asking" list, limited to fast-forward pulls of that one folder. Not yet tried in Databricks.
  - 4.1.0: Only the maintainer merges through GitLab settings (`docs/gitlab-setup.md`), not through a rule Genie would have to enforce. Rule 14 is a hard rule so it is copied into every developer's instructions.
  - 4.2.0: Keep the deliberate copy of the hard rules in each developer's instructions. `check 5` in the behaviour checks now tests that skills are read as plain files.
  - 4.2.1: The "N files do the work" claim was dropped from the README and its test; the per-group counts and the exact file match stay.
- **Files:**
  - 2.2.2: `templates/assistant_instructions.template.md`, `setup/`, `tests/`, `README.md`, `START_HERE.md`, `AGENTS.md`, `docs/index.html`, `VERSION`
  - 3.0.0: `genie/`, `setup/`, `tests/`, `.github/workflows/checks.yml`, `README.md`, `AGENTS.md`, `docs/index.html`
  - 3.1.0: `install/`, `tests/`, `README.md`, `AGENTS.md`, `HANDOFF.md`, `genie/START_HERE.md`, `skills/new-project/SKILL.md`, `docs/index.html`
  - 4.0.0: `AGENTS.md`, `genie/`, `templates/`, `install/`, `tests/`, `README.md`, `docs/index.html`
  - 4.0.1: `.github/workflows/checks.yml`, `genie/VERSION`
  - 4.1.0: `genie/GENIE_RULES.md`, `templates/assistant_instructions.template.md`, `install/standards_lib.py`, `skills/wrap-up/SKILL.md`, `README.md`, `docs/index.html`, `tests/`
  - 4.1.1: `docs/gitlab-setup.md`, `genie/VERSION`
  - 4.1.2: `CHANGELOG.md`, `HANDOFF.md`, `genie/VERSION`
  - 4.2.0: `genie/GENIE_RULES.md`, `genie/START_HERE.md`, `skills/`, `install/`, `tests/`, `README.md`, `docs/index.html`, `docs/questions-and-answers.md`
  - 4.2.1: `README.md`, `genie/GENIE_RULES.md`, `docs/gitlab-setup.md`, `tests/genie-behaviour-checks.md`, `tests/test_rules_consistency.py`
  - 4.2.2: `docs/index.html`, `README.md`, `skills/new-project/SKILL.md`, `tests/genie-behaviour-checks.md`, `HANDOFF.md`
  - 4.2.3: `HANDOFF.md`, `genie/VERSION`

## 2026-12-07 · Michael Schertz · 2.2.1

- **Branches:** fix/genie-runs-setup
- **Done:** The start command now has Genie Code run `setup/install_standards`, and the README makes it the install step. Clicking **Run all** is the fallback. The install command needs no email, nothing asks to confirm a name, and the name now comes from the Databricks account (email as fallback).
- **Why:** Developers could make mistakes running setup, and `START_HERE.md` described in words what the setup code already does, so the two could drift.
- **Decisions:** Setup logic lives only in code. Not yet tried in Databricks.
- **Files:** `START_HERE.md`, `README.md`, `setup/`, `instructions/genie-instructions.md`, `tests/`, `VERSION`

## 2026-12-06 · Michael Schertz · 1.7.0–2.2.0

- **Branches:** chore/single-source-and-repo-setup, feat/social-preview, docs/handoff-after-merge, chore/remove-create-package
- **Done:**
  - New coding rule: concise docstrings (one or two lines, no parameter or return lists, since type hints cover them).
  - One rule, one home: team rules now live only in `instructions/genie-instructions.md`. `templates/AGENTS.template.md` keeps only project sections (About, Settings, Project-specific rules); the create-package skill points to the coding rules; the wrap-up skill copies `templates/gitignore.template` instead of keeping its own list.
  - `tests/test_single_source.py` fails if the template gains team-rule sections or a skill copies the `.gitignore` list.
  - 1.7.1: MIT `LICENSE`; `requirements-dev.txt` pins pytest and ruff; `.github/workflows/checks.yml` runs lint and tests on every push and pull request. This repo now works on branches with pull requests, like every project.
  - 2.0.0: **Pointer instead of copies.** Setup no longer copies the rules and skills. It writes a short block (`instructions/pointer-block.md`) telling Genie Code to read them from the developer's Git folder in every conversation, with the hard rules copied in so they always apply. Updating is now a pull. Old skill copies are removed.
  - 2.0.0: **Start command** `genie read the development instructions: <path>/START_HERE.md` loads the rules and repairs the block, for when the `.assistant` folder changes; it also works instead of running setup. Setup prints it with the developer's path.
  - 2.0.0: the README said the standards could live in a regular folder; 2.0.3 corrects this: the genie-code-standards folder is always a Git folder. Developers' project folders can be either.
  - 2.0.0: `tests/test_rules_consistency.py` checks every named skill, template, file and hard rule exists, skill front matter, the changelog lists the current version, YAML and template code parse, and no personal data or secrets. `tests/genie-behaviour-checks.md` lists by-hand checks of Genie Code itself.
  - 2.0.1: GitHub shows HTML files as source code, so the README's links to them now open the rendered pages on GitHub Pages, and the deck starts with a note giving its page address. The deck is now `docs/index.html`, so it opens at the site's main address and the separate forwarding page is gone (the old long link no longer works).
  - 2.0.1: README "What's in this repo" answers "why so many files?": every file in six groups (process, templates, setup, testing, for people, repo upkeep) with counts; a test fails if the list and the repo don't match.
  - 2.0.2: the deck's copies of README, HANDOFF and CHANGELOG are now a fixed snapshot, shown as examples and never refreshed. Removed `docs/embed_files.py` and `tests/test_embed_files.py`, and the step to re-run it after every change (33 files → 31).
  - 2.0.3: the version check runs every session from the standards Git folder, whatever folder the developer works in, and says so if Git can't run instead of skipping. The checks fail if a pull request doesn't raise `VERSION`, and a test fails if `HANDOFF.md` is older than the newest changelog entry (the handoff had been left at yesterday's state). README: removed the outdated admin option; "Changing the rules" points to `AGENTS.md`, its one home, which now opens with the keep-it-simple principle. The deck mentions the start command. README "Best results": short sessions (`wrap up`, `clear`, `exit`), then a fresh conversation reviews the work for bugs, security and missing tests.
  - 2.0.4: social preview: `docs/social-preview.gif` (1280×640, animated; its first frame is the complete design) at the top of the README and in link-preview tags in `docs/index.html`. The same image is uploaded as the repo's social preview in GitHub Settings (31 files → 32).
  - 2.1.0: new rule **Images in a README**: Genie Code never creates an image and adds one only when the developer explicitly asks; it never removes, moves or changes an image link, and reports a broken one instead of fixing it. Wrap up checks README image links. By-hand check 15. In this repo, a test fails if the README loses its image or an image link breaks; `AGENTS.md` says only the maintainer replaces it.
  - 2.1.1: `HANDOFF.md` on `main` still said the 2.1.0 pull request was waiting for approval. Fixed, and `AGENTS.md` now says to write the handoff as the state after the merge.
  - 2.1.1: merged `tests/test_single_source.py` into `tests/test_rules_consistency.py` (same checks, 32 files → 31). No more tags: removed the tagging step from `AGENTS.md` and deleted the 24 old tags; `VERSION` and this changelog are the record. Decided: GitHub is always the master; no rules version in project changelog entries.
  - 2.2.0: features the maintainer hasn't used yet are no longer offered: the create-package skill and the phrases `brief:`, `interview me`, `plan first`, `go` and `fixes:`. They're listed in a new README section, "Planned, not yet included". README: 11 files do the work (31 files → 30). The deck shows four phrases.
  - GitHub: `main` protected (pull request and passing checks required, no force-push or deletion), merge commits only, merged branches deleted automatically, Wiki off, topics and homepage set.
- **Why:** The same rules were written in three places, so a change to one left the others out of date with nothing to catch it. Copying into each developer's `.assistant` folder had the same problem, and the folder can change between sessions.
- **Decisions:**
  - The deck shows how the process works, not the files' current contents, so its copies never need updating.
  - MIT licence: free for anyone to use in their own Databricks, keeping the notice.
  - MAJOR (2.0.0) because developers update differently: pull only, plus the start command when the block needs refreshing.
  - The hard rules stay copied into the block (generated from the one file, never edited by hand), so they apply even if Genie Code skips reading the rules file.
  - A project's `AGENTS.md` no longer carries team rules, so developers get them only by running setup (or a workspace-wide install). No projects exist yet, so nothing needs migrating.
- **Files:** `instructions/genie-instructions.md`, `templates/AGENTS.template.md`, `skills/create-package/SKILL.md` (removed), `skills/new-project/SKILL.md`, `skills/wrap-up/SKILL.md`, `tests/test_single_source.py`, `AGENTS.md`, `README.md`, `VERSION`, `CHANGELOG.md`, `docs/index.html`, `LICENSE`, `requirements-dev.txt`, `.github/workflows/checks.yml`, `START_HERE.md`, `instructions/pointer-block.md`, `setup/standards_setup.py`, `setup/install_standards.py`, `tests/test_standards_setup.py`, `tests/test_rules_consistency.py`, `tests/genie-behaviour-checks.md`

## 2026-12-05 · Michael Schertz · 1.0.0–1.6.5

- **Branches:** main
- **Done:** Built the Genie Code standards from scratch:
  - **Instructions:** 13 hard rules that override everything else; coding rules for Databricks (type hints, no hardcoded values, secret scopes, Unity Catalog names, notebook layout); testing; Git; project folder; credits; phrases (`brief:`, `interview me`, `go`, `plan first`, `fixes:`, `new project`, `continue`, `wrap up`, `short answer`, `rules version`). To start fresh, developers use Genie Code's own `clear` then `exit`, always after `wrap up`; Genie Code reminds them if work isn't recorded yet.
  - **Skills:** `wrap-up` (handoff, changelog, credits, tests, commit, merge, branch cleanup), `continue`, `new-project`, `create-package`.
  - **Project standard:** every project keeps `README.md` (Credits at the top, title matching the folder name), `AGENTS.md`, `HANDOFF.md` (latest session plus open items), `CHANGELOG.md` (one entry per date and developer, newest first, archived to `changelog-archive/` past a limit), `.gitignore` and `tests/`.
  - **Git (Git folders only):** work on `<type>/<short-description>` branches; commit and push everything at wrap up; merge only after asking and only when checks pass, otherwise open a merge request and tell the developer to merge it in GitLab; delete merged branches; never commit notebook outputs.
  - **Testing:** logic in module functions, tests for every shared-module function, made-up test data only, data checks before writing tables; `templates/tests/` (a `spark` fixture and the `run_tests` notebook); a GitLab pipeline that also runs tests, secret detection, type-hint checks, a notebook-output check and a changelog check.
  - **Setup:** `setup/install_standards` installs the instructions and skills for each developer, records their name (from their email) and the installed version, and has a check mode that compares versions without pulling. Its logic lives in `setup/standards_setup.py`, with tests in `tests/` (35 passing).
  - **Docs:** `docs/gitlab-setup.md` (protect `main`, merge commits, approvals, pipeline, protecting this repo, Databricks Git CLI, linking GitLab).
  - **Pitch:** `docs/why-genie-code-standards.html`, a self-contained interactive slide deck (Back/Next, dots, arrow keys, one slide per screen) for convincing the team, opening with what it is (a playbook, not an agent): a clickable route map of the process, the five phrases, the benefits, an example handoff, the hard rules, a before-and-after switch, cost, rollout plan, how to back out, and common questions.
  - **"The AI writes the documentation" as the deck's core message:** a new slide 2 where `wrap up` is typed and the real files write themselves, with a live tally (2 words typed by you, every line written by AI); "Written by AI" stamps on the file buttons; a new first before/after row and FAQ on who writes the docs.
  - **"How it came about" slide:** why the process exists (manual entries forgotten or wrong), its daily benefits, and that it's being brought to Databricks as a pilot.
  - **Real files in the deck:** the pitch deck opens this repo's real `README.md`, `HANDOFF.md` and `CHANGELOG.md` (formatted or raw), copied in by `docs/embed_files.py`; `tests/test_embed_files.py` fails if the copies fall behind.
  - **Final review:** no secrets or personal data; tests, lint and pipeline YAML pass. Fixed: the setup notebook reloads its module on re-run (otherwise an update could run old logic), and the deck keeps a minimum height inside Databricks `displayHTML`.
  - Published to GitHub (`ubeast/genie-code-standards`, public) for transfer to the work GitLab. The slides are served with GitHub Pages from `docs/` and linked at the top of the README.
- **Why:** Every developer's Genie Code should follow the same strict, documented process, with known places to look for what changed, what's next and what's been decided.
- **Decisions:**
  - Name: `genie-code-standards` (the folder name and README title must match).
  - Merge commits, not squash, so merged branches can be found and cleaned up.
  - No notebook outputs in Git, because they can contain real data.
  - Changelog: one entry per date and developer; archive by year past the limit (300 lines by default); never delete entries.
  - Describe it as "our team playbook for Genie Code": Genie Code is the agent, Databricks the harness, this is the playbook.
  - The deck shows real files, not samples, and copies them in rather than loading them, so it still works offline as one file.
  - The slides stay in `docs/` (the top folder is kept for the files every project has); GitHub Pages serves `docs/`.
  - The pitch is one self-contained HTML file (works offline at work), replacing the Markdown version so there's only one copy.
  - Handoff holds only the latest session plus open items; the changelog holds everything.
  - Credits at the top of every README; the first developer is the creator, everyone after is a contributor.
  - Versions follow MAJOR.MINOR.PATCH and are set only by the maintainer; publishing means merging into `main`.
  - Projects don't get version numbers; "current" means matching GitLab.
  - Tests are required for every shared-module function except thin wrappers, and run both in Databricks and in the GitLab pipeline.
  - No separate notes file; the handoff and changelog cover it.
  - Genie Code sets up new projects; developers never edit the templates directly.
  - Dev and prod are separate Databricks accounts, so no extra dev/prod rules are needed.
- **Files:** all.
