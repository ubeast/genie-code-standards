# ==============================================================================
#  PUT THIS SCRIPT IN THE FOLDER NAMED:  genie-code-standards
#  (your clone of the GitLab project). Paste it into one cell of a new notebook
#  there and run it. It stops, writing nothing, if the folder has any other name.
# ==============================================================================
# Writes every file of the Genie Code Standards 4.2.3 repo except docs/social-preview.gif (the GitLab repo
# already has it). MIT licence, github.com/ubeast/genie-code-standards. Plain text on purpose: read it before you run it.
#
# After it runs:
#   1. Delete this notebook (it must not be committed).
#   2. In the Git folder, commit and push everything to GitLab.
#   3. In GitLab, apply docs/gitlab-setup.md (protected main, merge settings, protected tags).
#   4. Open a Genie Code chat in Agent mode and say: we are working in the genie-code-standards folder
from pathlib import Path
import base64
import shutil

FOLDER: str = "genie-code-standards"
# True: a file that already exists is overwritten with this version. False: it is kept if it differs.
REPLACE_OLDER: bool = True
# True: files and folders that were once part of this repo and no longer are get deleted. False: they are only listed.
REMOVE_OBSOLETE: bool = True
# Every file and folder that existed in the repo's history and doesn't now (the list is built from its git history).
OBSOLETE_FILES: list[str] = [
    'START_HERE.md',
    'VERSION',
    'docs/embed_files.py',
    'docs/why-genie-code-standards.html',
    'docs/why-genie-code-standards.md',
    'instructions/genie-instructions.md',
    'instructions/pointer-block.md',
    'make_standards_notes.md',
    'setup/install_standards.py',
    'setup/standards_setup.py',
    'skills/create-package/SKILL.md',
    'templates/tests/README.md',
    'tests/test_embed_files.py',
    'tests/test_single_source.py',
    'tests/test_standards_setup.py',
]
OBSOLETE_FOLDERS: list[str] = [
    'instructions',
    'setup',
    'skills/create-package',
]

if Path.cwd().name != FOLDER:
    raise SystemExit(f"Stopped, nothing written: this notebook is in '{Path.cwd().name}'. Move it into '{FOLDER}'.")

TEXT_FILES: dict[str, str] = {}
BINARY_FILES: dict[str, str] = {}  # base64 text, so this script stays plain text

# ===== .github/workflows/checks.yml =====
TEXT_FILES['.github/workflows/checks.yml'] = r'''# Runs this repo's own checks on every push and pull request, so a broken change can't reach main unnoticed.
# The ruff rules match the project pipeline (templates/gitlab-ci.template.yml): real errors and missing type hints.
name: checks

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # full history, to compare VERSION with the target branch
      - uses: actions/setup-python@v5
        with:
          # The Python version of current Databricks runtimes.
          python-version: "3.12"
      - run: pip install -r requirements-dev.txt
      - name: Lint (real errors and type hints)
        run: ruff check --select F,ANN --ignore F821,E402,ANN401 .
      - name: Tests
        run: pytest tests
      # Developers are told to update only when VERSION goes up, so every pull request must raise it.
      - name: VERSION raised
        if: github.event_name == 'pull_request'
        run: |
          old=$(git show "origin/${{ github.base_ref }}:genie/VERSION")
          new=$(cat genie/VERSION)
          python -c "import sys; v = lambda s: tuple(map(int, s.split('.'))); sys.exit(v('$new'.strip()) <= v('$old'.strip()))" \
            || { echo "VERSION is $new but must be above $old. Raise it and add it to the changelog."; exit 1; }
'''

# ===== .gitignore =====
TEXT_FILES['.gitignore'] = r'''# macOS Finder metadata and Python caches
.DS_Store
__pycache__/
# Personal notes for Claude Code on the maintainer's computer; never shared.
# (Not named CLAUDE.md because Genie Code reads CLAUDE.md files.)
CLAUDE.local.md
.claude/
'''

# ===== AGENTS.md =====
TEXT_FILES['AGENTS.md'] = r'''# Instructions for Genie Code in this repo

This repo holds the team's shared Genie Code standards. It is not a data project, but it follows the same standards as one: `README.md`, `HANDOFF.md`, `CHANGELOG.md`, and tests for its code.

- **Core principle: keep it simple.** Simple over complex, minimal over clutter: fewer files, fewer rules, no copies. Before adding a file or rule, check whether an existing one can hold it.
- Edit these files only when asked. Keep rules short and plain-English: fewer, clearer rules are followed more reliably.
- One rule, one home: team rules live only in `genie/GENIE_RULES.md`. Each developer's instructions hold only a pointer to it (`templates/assistant_instructions.template.md`, written by `install/install_standards`, which `genie/START_HERE.md` runs). Never change the instructions block's marker lines: older installs are found by them. Skills and templates point to a rule instead of restating it, so nothing can drift. `templates/AGENTS.template.md` (copied into projects) holds only project-specific sections; `tests/test_rules_consistency.py` checks this.
- **Install check (do this first, before anything else):** if `/Workspace/Users/<developer's email>/.assistant_instructions.md` (email: `SELECT current_user()`) is missing, has no team block, or records a version older than `genie/VERSION`, or the developer says `read this folder to get your instructions`, read `genie/START_HERE.md` and follow it. Say in one line what you did, then carry on.
- Skills live in `skills/<name>/SKILL.md`, one folder per skill.
- The installer's logic lives in `install/standards_lib.py`; the notebook only reads widgets and calls it. Any change to that module needs matching tests in `tests/test_standards_lib.py`, and `pytest tests` must pass.
- Changes go on a branch and through a merge request (pull request on GitHub) and the maintainer's review; never commit to `main`. The checks in `.github/workflows/checks.yml` must pass.
- Every pull request raises `VERSION` (MAJOR.MINOR.PATCH; the checks fail if it doesn't): MAJOR when developers must change how they work, MINOR for new rules or skills, PATCH for fixes and wording. Record it in `CHANGELOG.md`: one entry per date and person, headed `## <date> · <name> · <versions published that day>`; a later change on the same day extends that entry and adds its version. Rewrite `HANDOFF.md` in the same pull request, describing the state after the merge (it lands on `main` with it), so `main` never has a stale handoff (a test checks its date matches the changelog). Never edit entries from other dates or people.
- The image at the top of `README.md` follows the instructions' "Images in a README" rule: never remove, move or change it. Only the maintainer replaces `docs/social-preview.gif` (and the matching upload in GitHub Settings → Social preview). A test fails if the image link goes missing or breaks.
- Never add credentials, real table names, workspace URLs or personal details (beyond names in Credits and changelog entries).
'''

# ===== CHANGELOG.md =====
TEXT_FILES['CHANGELOG.md'] = r'''# Changelog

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
'''

# ===== HANDOFF.md =====
TEXT_FILES['HANDOFF.md'] = r'''# Handoff: Genie Code Standards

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
'''

# ===== LICENSE =====
TEXT_FILES['LICENSE'] = r'''MIT License

Copyright (c) 2026 Michael Schertz

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''

# ===== README.md =====
TEXT_FILES['README.md'] = r'''# Genie Code Standards

> **For people.** Nothing in this file tells Genie Code what to do.

[![Get more done. Use fewer tokens. Spend less. Read the playbook slides.](https://raw.githubusercontent.com/ubeast/genie-code-standards/main/docs/social-preview.gif)](https://ubeast.github.io/genie-code-standards/)

**Our team playbook for Genie Code.** A playbook of rules, skills and templates that makes our AI assistant follow the team's development process: documented, tested and handed over the same way every time.

It isn't an AI agent (Genie Code is the agent, and Databricks runs it). It's the set of instructions that tells the agent how our team works. **New here? [▶ View the slides](https://ubeast.github.io/genie-code-standards/)**: what it is, why we use it, and the real files it writes. (Offline or at work, open `docs/index.html` in a browser, or show it in a Databricks notebook with `displayHTML`.)

## Credits

_Questions about these rules? Contact the people below._

- **Created by:** Michael Schertz (2026-12-05)
- **Contributors:**
  - _none yet_

## Quick start (once per developer, about 5 minutes; no daily setup)

1. **Clone** this repo into your own user folder in Databricks as a Git folder (Workspace → your user folder → Create → Git folder). It must be a Git folder: that's how you update (a pull) and how Genie Code checks for new versions. Your own project folders don't need to be Git folders.
2. **Install:** open the Genie Code chat in Agent mode and say `we are working in the genie-code-standards folder`. Genie Code reads the folder's `AGENTS.md`, sees you aren't installed yet and runs `install/install_standards` for you. If it doesn't, say `read this folder to get your instructions`. If it still can't, open that notebook and click **Run all**.
   - It writes a short instructions block into your personal Genie Code instructions file, between two marker lines. Anything you wrote yourself is kept. The block tells Genie Code to read the full rules and skills from your genie-code-standards folder in every conversation, and holds a copy of the hard rules so they always apply.
   - Nothing is copied, so after a new version you only pull that folder.
   - Your name comes from your Databricks account (or is worked out from your email if the account has none). Genie Code uses it to call you by your first name and to credit you in projects. If it comes out wrong, type your name in the `first_name` and `full_name` widgets and run again.
   - **If the rules ever stop loading** (for example after your `.assistant` folder was changed): pull a fresh copy of the folder and say `read this folder to get your instructions`.
3. **Check it works:** start a new Genie Code conversation and ask "What phrases do you understand?" It should list `new project`, `continue`, `wrap up` and the others.
4. **Start projects with Genie Code:** say `new project <name>`. It uses the folder you name (and asks only if that's unclear), then creates the standard files from the templates: README with Credits, `AGENTS.md`, `HANDOFF.md`, `CHANGELOG.md`, `.gitignore`, the pipeline and `tests/`. For an existing project that lacks them, ask Genie Code to add the standard files.

## Every day

You don't need to tell Genie Code to read the standards. The block in your personal instructions, which Genie Code loads automatically at the start of **every** conversation, tells it to read them from your genie-code-standards folder. Use Agent mode. Just start with what you want to do:

| You want to… | Say |
|---|---|
| Start a new project | `new project <name>` |
| Work on an existing project | `continue <project>` |
| Finish for now, or start fresh | `wrap up`, then Genie Code's own `clear`, then `exit`. Always wrap up first: `clear` erases the conversation, and only what's in the project's files carries over. |
| Check your rules version | `rules version` |
| Rules not loading (Genie Code doesn't know `wrap up`, or your `.assistant` folder changed) | Pull a fresh copy of the genie-code-standards Git folder, then say `read this folder to get your instructions` |

### Best results: short sessions and a fresh pair of eyes

A long conversation gets slower and less accurate, and the agent that wrote the code tends to approve its own work. So work in short sessions, and let a fresh conversation review each one:

1. **Finish one piece of work, then `wrap up`.** Everything is recorded in the project's files.
2. **`clear`, then `exit`.** Nothing is lost; the handoff and changelog carry it over.
3. **Start a new conversation: `continue <project>`.** A fresh agent with no memory of writing the code.
4. **Ask it to review:** "Review the last session's changes for bugs, security problems (secrets, SQL injection, permissions), missing tests and breaks of the team rules. List what you find, most serious first; don't fix anything yet."
5. **Fix what matters, then `wrap up` again.**

## Versions and staying up to date

The rules have a version number in the `VERSION` file, for example `1.4.0`. The **maintainer** sets it. A new version is **published** when the maintainer merges a rules change into `main`, with `VERSION` raised in the same merge request. The top entry of `CHANGELOG.md` says what changed, and which versions were published that day.

**Do I have the latest version?** Any of these works, none of them pulls or changes your files:

| Way | How |
|---|---|
| Ask Genie Code | Say `rules version`. It reports what you have installed and the latest in GitLab. |
| Automatic | At the start of each session, Genie Code checks, updates your copy if a newer version is out, and tells you in one line. |
| Install notebook | Open `install/install_standards`, set `mode` to **check**, and Run all. It shows installed, this folder, and latest. |
| GitLab | Open this project in GitLab and look at the `VERSION` file. Compare with what the install notebook or Genie Code says you have. |

The first three need the Git CLI (see `docs/gitlab-setup.md`, step 5). They use `git fetch`, which looks at GitLab without changing your files, unlike `git pull`.

**When a new version is out, nothing to do.** At the start of a session Genie Code pulls this Git folder (fast-forward only, so it never overwrites your edits) and re-runs the installer if the block changed, then tells you in one line. If it can't (no Git CLI, or you changed files in that folder), it says so: pull the folder yourself, then say `read this folder to get your instructions`.

## Is my project copy current?

Projects don't have version numbers; "current" means your copy matches GitLab. At the start of every session (`continue <project>`), Genie Code runs `git fetch` (which changes no files) and tells you whether you're **up to date** or **behind by N commits**, and who made the latest change. If your work branch has fallen behind `main`, it offers to bring it up to date. The project's `HANDOFF.md` header also shows who last worked on it, and when.

## Project folder

Genie Code works in the folder you name ("we are working in `<folder>`") for the whole conversation, keeps every new file inside it, and never creates project files in your home folder or the Workspace root. It confirms the folder with you only when it had to guess. Reviewing code and making decisions needs no folder. When you then point Genie Code at a project, those decisions are recorded in that project's handoff and changelog at wrap up.

## Where to look in every project

Every project keeps the same files in its top folder, so you always know where to look:

| To find… | Look in |
|---|---|
| Who to contact | `README.md`, **Credits** at the top |
| What was done last session, decisions made, what's next, and decisions waiting to be made | `HANDOFF.md` |
| The full history of every session's changes and decisions, newest first | `CHANGELOG.md`, with older entries in `changelog-archive/` |
| Project details, settings and project-only rules for Genie Code | `AGENTS.md` |

**`HANDOFF.md`** is rewritten at every wrap up and always has the same sections:

- **Header:** last updated, by whom, branch, merge status.
- **Done this session** and **Decisions made this session:** the latest session only.
- **Still to do (in order)** and **Decisions needed:** carried forward until finished or decided.
- **How to run and test.**

**`CHANGELOG.md`** has **one entry per date and developer** (branches, done, why, decisions, files). A second session on the same day extends that day's entry instead of adding another. The newest entry is at the top and the oldest at the bottom, and entries from other days or developers are never edited.

**Keeping the changelog fast:** Genie Code reads only the newest entry, never the whole file. When the file passes the **changelog limit** (300 lines by default, set in each project's `AGENTS.md`), the oldest entries move to `changelog-archive/CHANGELOG-<year>.md`. Nothing is deleted.

**`.gitignore`** keeps data files, secrets and caches out of Git. Genie Code creates the team standard at wrap up if a project doesn't have one; the template is `templates/gitignore.template`.

## What's in this repo

Every file has one job and no file is a copy of another, so a change is made in one place. Files are grouped by **who uses them**: Genie Code, people, or a program. `tests/test_rules_consistency.py` fails if this list and the repo don't match.

**Folders**

| Folder | What it holds | Who it's for |
|---|---|---|
| `genie/` | The rules, the install steps and the version number | Genie Code |
| `skills/` | The three skills: `wrap-up`, `continue`, `new-project` | Genie Code |
| `templates/` | Standard files copied into each new project, and the template for each developer's personal instructions | Programs and Genie Code copy them |
| `install/` | The install notebook and its helper | Developers, once each (Genie Code runs it) |
| `docs/` | The slide deck, GitLab setup steps and the questions and answers | People |
| `tests/` | Automatic checks, and a checklist to run by hand | The maintainer |
| `.github/` | Runs the tests on every GitHub push or pull request | GitHub only |

### For Genie Code (8 files)

| File | Who reads it | What it does |
|---|---|---|
| `genie/GENIE_RULES.md` | Genie Code, in every conversation | The hard rules and every other team rule. The one home for them. |
| `genie/START_HERE.md` | Genie Code, when `AGENTS.md` or a developer sends it | The steps for the first install and for repairs. |
| `genie/VERSION` | Genie Code, the install notebook, the tests and GitHub | The rules version. Genie Code compares it with the installed one and updates itself. |
| `skills/wrap-up/SKILL.md` | Genie Code, on `wrap up` | End a session: handoff, changelog, credits, commit, merge, cleanup. |
| `skills/continue/SKILL.md` | Genie Code, on `continue` | Resume a project from its `HANDOFF.md`. |
| `skills/new-project/SKILL.md` | Genie Code, on `new project` | Set up a new project with the standard files. |
| `AGENTS.md` | Genie Code, when it works in this repo | Rules for editing this repo, and the install check that runs first. |
| `templates/AGENTS.template.md` | Genie Code, then each project's copy | Becomes `AGENTS.md` in a new project: project details and project-only rules. |

### For people (10 files)

| File | Who reads it | What it does |
|---|---|---|
| `README.md` | People | This guide. |
| `LICENSE` | People | MIT licence. Keep it with any copy. |
| [`docs/index.html`](https://ubeast.github.io/genie-code-standards/) | People | The slide deck: what this does and why. Start here if you're new. It holds a fixed snapshot of this repo's README, HANDOFF and CHANGELOG as examples, so it works without them. |
| `docs/social-preview.gif` | People | The picture at the top of this README and in link previews of the slides. |
| `docs/gitlab-setup.md` | The maintainer | Step-by-step GitLab and Databricks settings, and how to publish a version. |
| `docs/questions-and-answers.md` | People | Questions asked while building this playbook, with the answer or decision. |
| `HANDOFF.md` | The maintainer, and Genie Code on `continue` | Where this repo stands, what's next, decisions needed. |
| `CHANGELOG.md` | People | History of rule changes, newest first. |
| `tests/genie-behaviour-checks.md` | The maintainer | By-hand checks that Genie Code follows the rules, run in Databricks before a release. |
| `templates/README.template.md` | People, in each project's copy | Becomes `README.md` in a new project, with Credits at the top. |

### For programs (13 files)

| File | Who runs or reads it | What it does |
|---|---|---|
| `install/install_standards.py` | A developer or Genie Code, in Databricks | **The one you run.** The install notebook (thin: widgets and calls). |
| `install/standards_lib.py` | Python, imported by the notebook | Not run directly: the installer's logic, kept in a module so it can be tested. |
| `templates/assistant_instructions.template.md` | Python (the install notebook) | One standard template. Python fills in each developer's name and email and writes the result to their `.assistant_instructions.md`. |
| `templates/gitlab-ci.template.yml` | GitLab | Becomes `.gitlab-ci.yml`: the pipeline that checks every merge request. |
| `templates/gitignore.template` | Git | Becomes `.gitignore`: keeps data, secrets and caches out of Git. |
| `templates/tests/conftest.py` | `pytest` | Becomes `tests/conftest.py`: the `spark` fixture for tests. |
| `templates/tests/run_tests.py` | Databricks | Becomes `tests/run_tests`: the notebook that runs the tests on the cluster. |
| `tests/test_standards_lib.py` | `pytest` | Tests the install logic. |
| `tests/test_rules_consistency.py` | `pytest` | Checks every skill, template, file and hard rule the rules name exists, that this list matches the repo, and that no template or skill copies a team rule. |
| `requirements-dev.txt` | `pip` | Pinned versions of the test tools (pytest, ruff, pyyaml). |
| `.github/workflows/checks.yml` | GitHub | Runs the lint and tests on every push and pull request. |
| `.gitignore` | Git | Keeps caches and personal files out of this repo. |
| `docs/.nojekyll` | GitHub Pages | Makes GitHub serve `docs/` as plain files, so the slides show at the site's main address. |

Run the tests with `pytest tests`; no Spark needed.

**Don't edit anything in this repo directly**, templates included. Copy a template into your project and edit the copy there. Changes to the rules or templates themselves go through the maintainer as a merge request, and are published as a new version.

## How we work (short version)

- Start a project with `new project <name>`. Start a session with `continue <project>`. End it with `wrap up`, then `clear` and `exit`.
- One project per conversation.
- Genie Code asks before deleting anything, destructive table operations, costly jobs, or merging.
- Genie Code calls you by your first name.
- **Credits:** the first developer to work on a project is recorded as **Created by**; everyone after that is added to **Contributors**. Genie Code keeps it up to date at the top of the README; nobody is ever removed.

## Testing

- **Logic lives in functions** in the project's `.py` modules; notebooks stay thin (parameters, function calls, data checks, writes). Logic left inside a notebook can't be tested.
- **Every function in a shared module has pytest tests**, added or updated in the same change: the normal case, at least one edge case, and the error case. The only exceptions are thin wrappers with no logic (for example, only reading or writing a table); Genie Code says which it skipped.
- **Test data is small and made up**, built inside each test. Never real or production data.
- **Data checks:** notebooks check their result before writing a table (expected columns, no nulls in key columns, rows above zero, plus any project checks in `AGENTS.md`) and stop with a clear error if it's wrong.
- **Where tests run:** the `tests/run_tests` notebook runs them on the cluster; Genie Code runs it at wrap up, and its result decides whether merging is allowed. The GitLab pipeline runs them again on every merge request. Tests that need `dbutils` or Unity Catalog are marked `@pytest.mark.databricks` and run on the cluster only.
- **A failing test is never deleted or weakened** to get a pass.

## Git workflow (Git folders only)

If a project isn't in a Git folder, none of this applies.

1. **Start:** Genie Code pulls the latest code and cleans up merged branches. If you're on `main`, it creates a work branch before changing anything, named `<type>/<short-description>`, such as `feature/customer-churn-report` or `fix/null-dates`. Types: `feature`, `fix`, `docs`, `refactor`, `chore`.
2. **Checks:** at wrap up it runs the tests and the changed notebooks. If a check fails, it says which one and won't merge. If checks can't run, it says so and why, and merges only if you confirm.
3. **Merge?** It always asks.
4. **Commit and push:** it commits and pushes all changes to the branch, without asking, so nothing is lost. Notebook outputs are cleared first (they can contain real data).
5. **Merge (if you said yes):** it opens a GitLab merge request and tries to merge it.
   - **Merge allowed:** it merges, and GitLab marks the merge request merged and deletes the branch.
   - **Conflicts only in `CHANGELOG.md` or `HANDOFF.md`:** it resolves them itself, keeping every changelog entry in date order and combining same-day entries by the same developer.
   - **Merge blocked** (protected `main`, approvals needed, or conflicts in code): it leaves the merge request open, gives you the link, and tells you to **merge it manually in GitLab**.
6. **Cleanup:** it deletes local and remote branches that are fully merged into `main`, so old branches don't pile up. It never deletes `main`, the branch you're on, protected branches, or unmerged work.
7. It never commits to `main` directly and never force-pushes.
8. Each developer clones projects into **their own user folder**. A Git folder can only be on one branch at a time, so a shared folder would change files under everyone using it.

**Requirements:** Genie Code can only run Git commands if a workspace admin has turned on **Git CLI for Git folders** (a preview feature), and on serverless compute environment version 5 or later, or Databricks Runtime 17.0 or later. Without it, Genie Code tells you the steps to do in the Git folder's Git dialog instead.

## Making the rules stick

Genie Code treats the **HARD RULES** at the top of the instructions as overriding everything else, and refuses requests that would break them. But it's an AI following written instructions, so it can still slip. GitLab settings back the rules up and block mistakes whatever Genie Code does. **Follow `docs/gitlab-setup.md`** for each project:

- **Protect `main`:** no direct pushes; merge only through a merge request.
- **Merge request settings:** require approval, delete the source branch on merge, and use merge commits rather than squash, so branch cleanup works.
- **Pipeline** (`templates/gitlab-ci.template.yml`): secret detection, tests, type hints, real errors, no notebook outputs, and a changelog entry on every merge request.
- **Protect this rules repo** so only the maintainer can change the rules.

## Changing the rules

Follow `AGENTS.md`. The steps live only there, because it's also what Genie Code reads when it edits this repo.

## Good to know

- **Use Agent mode.** Genie Code reads the rules and skills from your genie-code-standards folder, which needs Agent mode.
- **Git or no Git.** Your project folders can be Git folders or regular folders. In a regular folder, everything works except the project's Git steps (branches, commits, merges), which Genie Code skips and says so. The genie-code-standards folder is always a Git folder, so the check for rule updates runs either way.
- **Team rules need the instructions block.** A project's `AGENTS.md` holds only project details. Each developer gets the team rules once they open this folder in a Genie Code chat; no admin is needed. The pipeline still checks every merge request either way.
- **Not yet tested:** file locations follow the Databricks Genie Code docs as of December 2026. If Genie Code doesn't pick something up, check those docs first. Whether Genie Code reads the rules file in every conversation (including one-line questions) must be confirmed in the pilot; `tests/genie-behaviour-checks.md` lists the checks.
- **Credits and handoffs rely on Genie Code following instructions.** Check them during merge request review.

## Planned, not yet included

These are ideas the maintainer hasn't used yet, in Claude Code or Databricks, so they aren't offered. Each may be added once it has been tried and tested.

- `brief:`: start new work from a short template (Build / For / Input / Output / Must / Not / Done when).
- `interview me`: Genie Code asks the brief's questions one at a time.
- `plan first` and `go`: a one-page plan to approve before building, then build without stopping.
- `fixes:`: apply a list of fixes at once, then report once.
- A create-package skill: turn notebook code into an installable Python package. A first draft is in Git history (version 2.1.1).

## License

MIT (see `LICENSE`). Anyone may use, change and share this, including inside their own Databricks workspace, as long as the licence and copyright notice stay with every copy.
'''

# ===== docs/.nojekyll =====
TEXT_FILES['docs/.nojekyll'] = r''''''

# ===== docs/gitlab-setup.md =====
TEXT_FILES['docs/gitlab-setup.md'] = r'''# GitLab and Databricks setup

> **For people.** Nothing in this file tells Genie Code what to do.

One-time settings that turn the team rules into real guardrails. Genie Code follows the rules in its instructions, but these settings **block** mistakes whatever Genie Code does.

Do steps 1–3 for **every project repo**, and steps 1–4 for **this rules repo**. Steps 5–6 are done once per workspace and once per developer. Step 7 is the maintainer's routine for each new version of this rules repo.

Menu names below match recent GitLab and Databricks versions; yours may differ slightly. Some GitLab features need a paid tier, as marked.

---

## 1. Protect the default branch

So nothing reaches `main` without a merge request.

1. In the GitLab project: **Settings → Repository → Protected branches**.
2. Branch: `main` (or `master`).
3. **Allowed to merge:** Maintainers (or Developers + Maintainers, if every developer may merge).
4. **Allowed to push and merge:** **No one**.
5. **Allowed to force push:** off.
6. Click **Protect**.

**New projects:** a brand-new, empty repo needs one first commit on `main` (Genie Code's new-project skill makes it; there's nothing to merge into yet). If `main` is protected before that commit exists, the push is refused. Either let a maintainer make the first push, or set **Settings → Repository → Branch defaults → Initial default branch protection** so developers may push the initial commit. After that, protect `main` as above.

With this on, Genie Code's merge attempt is refused, so it opens the merge request and tells the developer to merge it in GitLab. That's the intended behavior.

## 2. Merge request settings

**Settings → Merge requests**:

- **Merge method:** "Merge commit". **Squash commits when merging:** "Do not allow". See "Why squash is off" below.
- **Enable "Delete source branch" option by default:** on. GitLab then deletes the branch as soon as it's merged.
- **Merge checks:** turn on **Pipelines must succeed** (after step 3) and **All threads must be resolved**.
- **Approvals** (paid tiers): **Settings → Merge requests → Merge request approvals**: add a rule requiring at least 1 approval, and turn on "Prevent approval by author". On the free tier, use step 1's "Allowed to merge: Maintainers" so only maintainers can merge.

### Why squash is off

**Squashing** combines all the commits on a branch into one commit on `main`. It appears in two places: the project setting above, and a **Squash commits** checkbox on each merge request. The checkbox only shows if the project setting allows squashing, so with **Do not allow** nobody can tick it by mistake.

Keep it off for these projects:

- Genie Code cleans up finished branches with `git branch --merged`, which can't see a squashed branch as merged. Squashed branches would pile up as dead branches.
- Every commit stays in the history, so `HANDOFF.md` and `CHANGELOG.md` entries can be traced to the exact changes.
- If a branch was squashed anyway, Genie Code leaves it alone. Remove it with the **Delete source branch** option at merge time, or later from **Code → Branches**.

### Keeping branches tidy (no dead branches)

Three things together keep finished branches from piling up:

1. **Every merge request deletes its branch.** Under **Settings → Merge requests**, turn on **Enable "Delete source branch" option by default**. The checkbox on each merge request is then ticked from the start, and GitLab deletes the branch the moment it's merged. Leave it ticked.
2. **Clear out what's already there.** Open **Code → Branches** and use **Delete merged branches** (it only removes branches already merged into `main`). Branches that were never merged are not touched; review them yourself with the **Stale** filter, and delete the ones nobody needs.
3. **Genie Code tidies its own clone.** At the start of a session and after every merge, it deletes local and remote branches that are fully merged (hard rule 10). It never deletes `main`, the branch it is on, a protected branch, or anything unmerged.

`main` is protected, so none of these can delete it.

## 3. Add the pipeline

So every merge request is checked for secrets, type hints, real errors and a changelog entry.

1. Copy `templates/gitlab-ci.template.yml` into the top of the project as `.gitlab-ci.yml`.
2. In that file, set `PYTHON_IMAGE` to your Databricks runtime's Python version.
3. Commit it on a branch and open a merge request; the pipeline should run.
4. If it doesn't start, the project has no runner: ask your GitLab admin (**Settings → CI/CD → Runners** shows what's available).
5. Turn on **Pipelines must succeed** (step 2).

What it checks:

| Job | Fails when |
|---|---|
| `secret_detection` | A password, token or key is committed |
| `python-checks` | A `.py` file has real errors, or a function is missing type hints |
| `tests` | A test in `tests/` fails (only runs if there are `test_*.py` files). Set `PYSPARK_VERSION` to your runtime's Spark version, and list extra libraries the code needs in a `requirements.txt` |
| `package-type-check` | Code under `src/` has type errors (only runs if `src/` exists) |
| `notebook-outputs` | A `.ipynb` notebook was committed with outputs (only runs if there are `.ipynb` files) |
| `changelog-updated` | The merge request doesn't change `CHANGELOG.md` |

## 4. Protect this rules repo (extra)

So only the maintainer can change the team rules.

1. Do steps 1–2 for this repo, with **Allowed to merge: Maintainers**.
2. Give only the rules maintainer the **Maintainer** role (**Manage → Members**). Everyone else gets **Developer** (can propose changes, can't merge them) or **Reporter** (can clone, can't push).
3. **Paid tiers:** add a file `.gitlab/CODEOWNERS` containing `* @<maintainer's GitLab username>`, then in **Protected branches** turn on **Code owner approval** for `main`. Every change then needs the maintainer's approval.

## 5. Databricks: turn on Git commands for Genie Code (workspace admin, once)

Genie Code can only run Git commands (branch, commit, push, merge, cleanup) if the **Git CLI for Git folders** preview is on.

1. A workspace admin opens **Settings → Previews** and turns on the Git CLI for Git folders preview.
2. Genie Code then needs serverless compute environment version 5 or later, or a cluster on Databricks Runtime 17.0 or later.

Without it, Genie Code tells developers the steps to do in the Git folder's Git dialog instead.

### Notebook outputs (workspace admin, once)

The team doesn't commit notebook outputs: they can contain real data, which Git keeps forever. Genie Code clears them before committing, and the pipeline blocks any that slip through. As a third layer, check the workspace's Git folder setting for committing `.ipynb` outputs (in the admin settings, under the Git or notebook section) and make sure it is **off**. Databricks' source-format notebooks never store outputs, so prefer that format.

## 6. Each developer: connect Databricks to GitLab (once)

So Git folders can push.

1. In GitLab: **User settings → Access tokens**: create a personal access token with the `read_repository` and `write_repository` scopes (or `api`), with an expiry date.
2. In Databricks: **Settings → Linked accounts → Git integration**: choose GitLab, and enter your GitLab username and the token.
3. Clone each project as a Git folder **in your own user folder**. Never share one Git folder between developers: switching branches in it would change the files under everyone using it.

## 7. Publish a new version of this rules repo (maintainer, every release)

**Publishing** means merging to `main` with `genie/VERSION` raised: developers' Genie Code pulls `main` at the start of a session and updates itself. A **tag** is a permanent label on that merge, named after the version, so you can always find what each version contained. Tags are not needed for the update to reach developers, but add one for every release.

1. **Merge the merge request.** Before merging, check that `genie/VERSION` is raised and the top entry in `CHANGELOG.md` names the same version (the pipeline and `pytest` check this).
2. **Wait for the pipeline on `main`** to pass (**Build → Pipelines**).
3. **Create the tag:** **Code → Tags → New tag**.
   - **Tag name:** `v` plus the version, for example `v4.1.1`.
   - **Create from:** `main`.
   - **Message:** one line from the changelog entry, for example "Genie behaviour fixes".
   - Click **Create tag**.
4. **Check the tag:** open it from **Code → Tags**, then open `genie/VERSION`. It must show the same version as the tag name. Create the tag only after the merge, from `main`; a tag made earlier points at a commit with the old version, which is a mistake that already happened once in this repo's history.
5. **Protect tags (once):** **Settings → Repository → Protected tags**. Pattern `v*`, **Allowed to create:** Maintainers. Nobody else can then create, move or delete a version tag.

To see what changed between two versions: **Code → Compare revisions**, choose the two tags.
'''

# ===== docs/index.html =====
TEXT_FILES['docs/index.html'] = r'''<!DOCTYPE html>
<!-- On github.com this file shows as source code. To see it as a page, open https://ubeast.github.io/genie-code-standards/ -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Why Genie Code Standards</title>
<!-- Link previews (Slack, LinkedIn, X, Teams): the image is the GIF next to this file; sites that can't animate show its first frame. -->
<meta property="og:title" content="genie-code-standards">
<meta property="og:description" content="Get more done with fewer tokens: a free, MIT-licensed playbook for Databricks Genie Code.">
<meta property="og:url" content="https://ubeast.github.io/genie-code-standards/">
<meta property="og:image" content="https://ubeast.github.io/genie-code-standards/social-preview.gif">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="Get more done. Use fewer tokens. Spend less. Short sessions, auto docs and tests, clean handoffs.">
<meta name="twitter:card" content="summary_large_image">
<!-- Self-contained on purpose: it must work inside a network with no internet access. If Google Fonts can't load, the
     system fonts named after them are used instead. -->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800&family=Inter:wght@400;500;600&display=swap">
<style>
/* VOICE work: a pitch to colleagues, confident and concrete, no hype
   IDEA a transit line: every project rides the same route; the deck is ridden one station (slide) at a time
   PICTURE the route new project → build → wrap up → continue, clickable; later a real handoff note
   COLOUR deep green and white slides alternating, lime-white, coral for what goes wrong today
   TYPE Inter Tight 800 for titles, Inter for text
   LAYOUT one slide per screen, sized to fit; a fixed bar at the bottom with Back, dots, counter and Next */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1513);--ink:light-dark(#14201d,#e8eeec);--soft:light-dark(#4b5b57,#a9b8b4);--line:light-dark(#d9e2df,#2a3632);--panel:light-dark(#f2f7f5,#16201d);--green:#00463c;--lime:#e6f5c8;--coral:#ff6f59;--teal:light-dark(#00695a,#7fd1bf);--bar:64px}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html,body{height:100%;margin:0}
/* Databricks displayHTML can give the page no fixed height; this keeps the deck visible there. */
body{min-height:584px}
body{background:var(--bg);color:var(--ink);font:clamp(15px,2.1vh,17px)/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow:hidden}
h1,h2,h3{font-family:"Inter Tight",Inter,system-ui,sans-serif;letter-spacing:-.02em;line-height:1.08;text-wrap:balance;margin:0}
h1{font-size:clamp(34px,7vh,60px);font-weight:800}
h2{font-size:clamp(26px,5vh,42px);font-weight:800;margin-bottom:clamp(10px,2vh,18px)}
h3{font-size:clamp(16px,2.4vh,19px);font-weight:700;margin-bottom:4px}
p{margin:0 0 10px;max-width:68ch}
code{font:600 .92em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--panel);border:1px solid var(--line);border-radius:5px;padding:1px 6px;white-space:nowrap}
/* Deck: a native sideways scroller, one slide per screen */
.deck{height:calc(100% - var(--bar));min-height:520px;display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scroll-behavior:smooth;scrollbar-width:none}
.deck::-webkit-scrollbar{display:none}
@media(prefers-reduced-motion:reduce){.deck{scroll-behavior:auto}}
.slide{flex:0 0 100%;height:100%;scroll-snap-align:start;overflow-y:auto;padding:clamp(20px,4vh,48px) max(5vw,16px)}
.in{max-width:1180px;min-height:100%;margin:0 auto;display:flex;flex-direction:column;justify-content:center}
.in.two{display:grid}
.g{background:var(--green);color:#fff}
.g p{color:var(--lime)}
.g code{background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.25);color:#fff}
.alt{background:var(--panel)}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(20px,4vw,52px);align-items:center;align-content:center}
@media(max-width:820px){.two{grid-template-columns:1fr}}
.sub{font-size:clamp(17px,2.8vh,22px);color:var(--soft)}
/* Bottom bar */
.bar{position:fixed;left:0;right:0;bottom:0;height:var(--bar);display:flex;align-items:center;gap:12px;padding:0 max(3vw,12px);background:var(--bg);border-top:1px solid var(--line);z-index:2}
.bar button{font:600 15px Inter,system-ui,sans-serif;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer;white-space:nowrap}
.bar button:disabled{opacity:.35;cursor:default}
.bar #next{background:var(--green);border-color:var(--green);color:#fff}
.bar button:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.dots{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;align-items:center;flex:1}
.dots button{min-height:0;width:12px;height:12px;padding:0;border-radius:50%;background:var(--line);border:0}
.dots button[aria-current=true]{background:var(--coral);width:28px;border-radius:6px}
.count{font-size:14px;color:var(--soft);font-variant-numeric:tabular-nums;white-space:nowrap}
@media(max-width:640px){.dots{display:none}.count{flex:1;text-align:center}#nextlabel{display:none}}
/* Slide 1 */
.is{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:clamp(16px,3vh,28px)}
.is div{border:1px solid rgba(230,245,200,.35);border-radius:10px;padding:12px 14px}
.is div.me{background:#fff;color:var(--green);border-color:#fff}
.is b{display:block;font:800 clamp(16px,2.4vh,19px) "Inter Tight",Inter,sans-serif}
.is span{font-size:14px;color:var(--lime)}
.is div.me span{color:var(--green)}
@media(max-width:700px){.is{grid-template-columns:1fr}}
.hint{margin-top:clamp(14px,3vh,26px);font-size:14px;color:var(--lime)}
.hint kbd{font:600 13px ui-monospace,Menlo,monospace;border:1px solid rgba(230,245,200,.5);border-radius:4px;padding:0 6px}
.kit{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.kit li{display:grid;grid-template-columns:6.5em minmax(0,1fr);gap:10px;padding:10px 12px;border:1px solid rgba(230,245,200,.3);border-radius:8px;color:var(--lime)}
.kit b{color:#fff}
/* Route */
.route{position:relative;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:6px}
.route::before{content:"";position:absolute;left:3%;right:3%;top:17px;height:8px;border-radius:4px;background:var(--lime)}
.stop{position:relative;padding:50px 6px 6px 0;background:none;border:0;margin:0;color:inherit;font:inherit;text-align:left;cursor:pointer;border-radius:10px}
.stop::before{content:"";position:absolute;top:7px;left:0;width:28px;height:28px;border-radius:50%;background:var(--green);border:6px solid #fff}
.stop[aria-expanded=true]::before{background:var(--coral)}
.stop .say{display:inline-block;font:700 14px ui-monospace,Menlo,Consolas,monospace;background:#fff;color:var(--green);border-radius:6px;padding:2px 8px;margin-bottom:6px}
.stop h3{color:#fff}
.stop:hover h3,.stop[aria-expanded=true] h3{text-decoration:underline;text-decoration-color:var(--coral);text-decoration-thickness:3px;text-underline-offset:5px}
.stop:focus-visible{outline:3px solid var(--lime);outline-offset:4px}
.detail{margin-top:clamp(12px,2.5vh,22px);background:rgba(0,0,0,.22);border:1px solid rgba(230,245,200,.35);border-radius:12px;padding:clamp(12px,2.2vh,20px) 20px;display:grid}
.pane{grid-area:1/1;display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:6px 32px;align-content:start}
.pane[aria-hidden=true]{visibility:hidden}
.detail h3{color:#fff;grid-column:1/-1}
.detail ul{margin:0;padding-left:20px;color:#fff}
.detail li{margin-bottom:4px}
.detail .why{color:var(--lime);align-self:center;font-size:clamp(16px,2.4vh,19px)}
@media(max-width:760px){.route{grid-template-columns:1fr 1fr}.route::before{display:none}.pane{grid-template-columns:1fr}}
/* Shared pieces */
.qs{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.qs li{font:700 clamp(17px,2.6vh,21px)/1.3 "Inter Tight",Inter,sans-serif;padding:10px 14px;border-left:5px solid var(--coral);background:var(--panel);border-radius:0 8px 8px 0}
table{border-collapse:collapse;width:100%}
th,td{text-align:left;vertical-align:top;padding:clamp(6px,1.3vh,11px) 12px;border-bottom:1px solid var(--line)}
th{font-size:14px;color:var(--soft);font-weight:600}
td:first-child{font-weight:600}
.phr td:first-child{white-space:nowrap}
.bad{color:light-dark(#b23a28,#ff8f7d)}
.good{color:var(--teal);font-weight:600}
.gains{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(14px,3vh,28px) 32px}
.gains p{color:var(--soft);margin:0}
@media(max-width:900px){.gains{grid-template-columns:1fr 1fr}}
@media(max-width:560px){.gains{grid-template-columns:1fr}}
.file{background:var(--bg);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.file .top{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;font:600 13px ui-monospace,Menlo,Consolas,monospace;padding:8px 14px;background:var(--green);color:#fff}
.file .body{padding:12px 16px;font-size:14.5px}
.file h4{font:700 14px "Inter Tight",Inter,sans-serif;margin:8px 0 2px;color:var(--teal)}
.file h4:first-child{margin-top:0}
.file ul{margin:0;padding-left:20px}
.reply{margin-top:12px;background:var(--green);color:#fff;border-radius:14px 14px 14px 4px;padding:12px 16px;font-size:15px}
.reply b{color:var(--lime)}
.note{font-size:13px;color:var(--soft);margin:6px 0 0}
.rules{list-style:none;padding:0;margin:0;display:grid;gap:6px}
.rules li{padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg)}
.rules b{color:var(--teal)}
.seg{display:inline-flex;flex-wrap:wrap;gap:4px;padding:4px;border:1px solid var(--line);border-radius:10px;background:var(--bg);margin-bottom:12px;align-self:flex-start}
.seg button{font:600 15px Inter,system-ui,sans-serif;min-height:40px;padding:0 14px;border:0;border-radius:7px;background:transparent;color:var(--ink);cursor:pointer}
.seg button[aria-pressed=true]{background:var(--green);color:#fff}
.seg button:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
#cmp.only-today th:nth-child(3),#cmp.only-today td:nth-child(3),#cmp.only-after th:nth-child(2),#cmp.only-after td:nth-child(2){display:none}
.steps{counter-reset:s;list-style:none;padding:0;margin:0;display:grid;gap:12px}
.steps li{counter-increment:s;display:grid;grid-template-columns:40px minmax(0,1fr);gap:12px;align-items:start}
.steps li::before{content:counter(s);display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--green);color:#fff;font:800 16px "Inter Tight",sans-serif}
.g .steps li::before{background:#fff;color:var(--green)}
.g .steps li{color:#fff}
.faq{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(14px,3vh,26px) 32px}
.faq p{color:var(--soft);margin:0}
@media(max-width:900px){.faq{grid-template-columns:1fr 1fr}}
@media(max-width:560px){.faq{grid-template-columns:1fr}}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:grid;padding-block:8px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:2px 0;padding-inline-start:7.5em}.stack td::before{content:attr(data-l);float:inline-start;width:7em;margin-inline-start:-7.5em;color:var(--soft);font-weight:600}}
.stop .card{display:block;border:1.5px solid rgba(230,245,200,.55);background:rgba(255,255,255,.06);border-radius:10px;padding:10px 12px;transition:background .15s,border-color .15s}
.stop:hover .card{background:rgba(255,255,255,.14);border-color:#fff}
.stop[aria-expanded=true] .card{background:#fff;border-color:#fff}
.stop[aria-expanded=true] .card h3,.stop[aria-expanded=true] .more{color:var(--green)}
.stop[aria-expanded=true] .say{background:var(--green);color:#fff}
.stop:hover h3,.stop[aria-expanded=true] h3{text-decoration:none}
.more{display:block;margin-top:6px;font-size:14px;font-weight:600;color:var(--lime)}
.stop:not(.seen)::before{animation:pulse 1.8s ease-in-out infinite}
@keyframes pulse{0%,100%{box-shadow:0 0 0 0 rgba(230,245,200,.7)}50%{box-shadow:0 0 0 10px rgba(230,245,200,0)}}
@media(prefers-reduced-motion:reduce){.stop:not(.seen)::before{animation:none}.stop .card{transition:none}}
.edge{position:fixed;top:calc(50% - var(--bar) / 2);transform:translateY(-50%);width:48px;height:48px;border-radius:50%;border:1px solid var(--line);background:color-mix(in srgb,var(--bg) 85%,transparent);color:var(--ink);font:700 26px/1 Inter,system-ui,sans-serif;cursor:pointer;z-index:3;display:grid;place-items:center;box-shadow:0 2px 10px rgba(0,0,0,.18)}
.edge:hover{background:var(--bg)}
.edge:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.edge[hidden]{display:none}
#eprev{left:max(1vw,6px)}#enext{right:max(1vw,6px)}
@media(max-width:640px){.edge{width:40px;height:40px;font-size:22px}}
.ask{margin:12px 0 0 auto;width:fit-content;max-width:90%;background:var(--bg);border:1px solid var(--line);border-radius:14px 14px 4px 14px;padding:8px 14px;font-size:14.5px}
.x{position:absolute;top:8px;right:10px;width:36px;height:36px;border-radius:50%;border:1px solid rgba(230,245,200,.4);background:transparent;color:#fff;font:600 16px/1 Inter,sans-serif;cursor:pointer}
.x:hover{background:rgba(255,255,255,.12)}
.x:focus-visible{outline:3px solid var(--lime);outline-offset:2px}
.detail{position:relative}
.pane.empty{align-content:center}
.pane.empty p{color:var(--lime);margin:0}
.peek{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:14px}
.peek span{grid-column:1/-1;font-size:16px;font-weight:800}
.peek{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.peek button{display:flex;flex-direction:column;align-items:flex-start;gap:2px;text-align:left;padding:12px 14px;border-radius:12px;border:2px solid var(--coral);background:var(--lime);color:#00463c;cursor:pointer;box-shadow:0 4px 0 color-mix(in srgb,var(--coral) 70%,#000);animation:nudge 2.4s ease-in-out infinite}
.peek button b{font:800 15px ui-monospace,Menlo,Consolas,monospace}
.peek button small{font-size:13px;color:#2b4a43}
.peek button i{font-style:normal;font-weight:800;color:#b23a28;margin-top:4px}
.peek.seen button{animation:none}
@keyframes nudge{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@media(prefers-reduced-motion:reduce){.peek button{animation:none}}
@media(max-width:560px){.peek{grid-template-columns:1fr}}
.peek button:hover{background:#fff}
.peek button:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
dialog#viewer{width:min(880px,94vw);height:min(86vh,900px);padding:0;border:1px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);box-shadow:0 20px 60px rgba(0,0,0,.35)}
dialog#viewer[open]{display:flex;flex-direction:column}
dialog#viewer::backdrop{background:rgba(0,0,0,.55)}
.vh{display:flex;align-items:center;gap:6px;padding:10px 12px;border-bottom:1px solid var(--line);background:var(--panel);flex-wrap:wrap}
.vh .tab{font:600 14px ui-monospace,Menlo,Consolas,monospace;min-height:40px;padding:0 12px;border-radius:7px;border:0;background:transparent;color:var(--ink);cursor:pointer}
.vh .tab[aria-selected=true]{background:var(--green);color:#fff}
.tabs{display:flex;gap:6px;flex-wrap:wrap}
.vh .mode{margin-left:auto;font:600 14px Inter,sans-serif;min-height:40px;padding:0 12px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.vh .mode[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.md pre{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow-x:auto;font:13.5px/1.5 ui-monospace,Menlo,Consolas,monospace}
.md pre code{background:none;border:0;padding:0;white-space:pre}
pre.raw{white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0}
.vh .close{font:600 15px Inter,sans-serif;min-height:40px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.vh button:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
.vnote{font-size:13px;color:var(--soft);padding:6px 20px 0}
.vb{overflow:auto;padding:8px 28px 28px;flex:1}
.md h1{font-size:30px;margin:14px 0 10px}
.md h2{font-size:21px;margin:22px 0 8px;padding-bottom:4px;border-bottom:1px solid var(--line)}
.md p,.md li{font-size:15px;max-width:none}
.md ul,.md ol{padding-left:22px;margin:4px 0 10px}
.md table{font-size:14.5px;margin:6px 0}
.md em{color:var(--soft)}
.md .meta{font-size:14.5px}
.fl{font:inherit;color:#fff;background:none;border:0;padding:0;cursor:pointer;text-decoration:underline;text-decoration-color:var(--coral);text-decoration-thickness:2px;text-underline-offset:3px}
.fl::after{content:" ↗";font-size:.85em;color:var(--lime)}
.fl:hover{color:var(--lime)}
.fl:focus-visible{outline:2px solid var(--lime);outline-offset:2px}
.auto{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.6fr);gap:clamp(16px,3vw,36px);align-items:stretch}
@media(max-width:820px){.auto{grid-template-columns:1fr}}
.typed{display:inline-block;font:800 clamp(28px,5vh,44px) ui-monospace,Menlo,Consolas,monospace;background:#fff;color:var(--green);border-radius:16px 16px 4px 16px;padding:10px 20px;box-shadow:0 6px 0 var(--coral)}
.you p{margin-top:14px}
.tally{display:grid;gap:10px;margin:14px 0}
.tally div{border:1px solid rgba(230,245,200,.35);border-radius:10px;padding:8px 12px}
.tally b{display:block;font:800 clamp(30px,6vh,52px)/1 "Inter Tight",Inter,sans-serif;color:#fff;font-variant-numeric:tabular-nums}
.tally div:last-child b{color:var(--coral)}
.tally span{font-size:14px;color:var(--lime)}
.replay{font:600 15px Inter,sans-serif;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid rgba(230,245,200,.5);background:transparent;color:#fff;cursor:pointer}
.replay:focus-visible{outline:3px solid var(--lime);outline-offset:2px}
.docs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
@media(max-width:1000px){.docs{grid-template-columns:1fr}}
.doc{display:flex;flex-direction:column;background:#0b2a24;border:1px solid rgba(230,245,200,.3);border-radius:10px;overflow:hidden;height:clamp(200px,44vh,440px)}
@media(max-width:1000px){.doc{height:clamp(120px,18vh,200px)}}
.doc .dh{display:flex;justify-content:space-between;gap:8px;padding:7px 10px;background:rgba(255,255,255,.08);font:700 13px ui-monospace,Menlo,Consolas,monospace;color:#fff}
.doc .st{font:600 12px Inter,sans-serif;color:var(--coral)}
.doc .st.done{color:var(--lime)}
.doc pre{margin:0;padding:10px 12px;flex:1;overflow:hidden;font:12.5px/1.5 ui-monospace,Menlo,Consolas,monospace;color:#d8eadf;white-space:pre-wrap;overflow-wrap:anywhere}
.doc pre::after{content:"▍";color:var(--coral);animation:blink 1s steps(1) infinite}
.doc.finished pre::after{content:""}
@keyframes blink{50%{opacity:0}}
.proof{margin-top:clamp(10px,2vh,18px);font-size:14.5px;max-width:none}
.stamp{display:inline-block;margin-top:6px;font:800 11px Inter,sans-serif;letter-spacing:.02em;color:#fff;background:var(--coral);border-radius:4px;padding:2px 6px;transform:rotate(-2deg)}
.wins{list-style:none;padding:0;margin:0;display:grid;gap:6px}
.wins li{padding:8px 12px 8px 36px;border:1px solid var(--line);border-radius:8px;background:var(--panel);position:relative}
.wins li::before{content:"✓";position:absolute;left:12px;top:8px;font-weight:800;color:var(--teal)}
.wins b{color:var(--ink)}
.next-step{margin-top:14px;padding:12px 16px;border-left:5px solid var(--coral);background:var(--panel);border-radius:0 8px 8px 0;font-weight:600}
</style>
<script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script>
</head>
<body>

<main class="deck" id="deck" tabindex="-1">

<section class="slide g" id="what-it-is" data-t="What it is">
<div class="in two">
<div>
<h1>Genie Code Standards</h1>
<p class="sub" style="color:#fff;margin-top:10px"><b>Our team playbook for Genie Code.</b></p>
<p style="font-size:clamp(16px,2.6vh,20px)">A playbook of rules, skills and templates that makes our AI assistant follow the team's development process: documented, tested and handed over the same way every time.</p>
<p style="font-size:clamp(18px,3vh,24px);color:#fff;font-weight:800;margin-top:6px">And the AI writes all the documentation. You don't.</p>
<div class="is" aria-label="Where it fits">
<div><b>Genie Code</b><span>The agent: the AI that does the work. Made by Databricks.</span></div>
<div><b>Databricks</b><span>The harness: runs the agent and gives it its tools.</span></div>
<div class="me"><b>This playbook</b><span>What we built: how our agent should work.</span></div>
</div>
<p class="hint">Go through the slides with the <b>›</b> arrow on the right, <b>Next</b> at the bottom, or the <kbd>→</kbd> key.</p>
</div>
<div>
<h3 style="color:#fff;margin-bottom:10px">What's in the playbook</h3>
<ul class="kit">
<li><b>Rules</b><span>14 hard rules plus coding standards, loaded into every developer's Genie Code.</span></li>
<li><b>Skills</b><span>Step-by-step routines Genie Code runs on a phrase: new project, wrap up, continue.</span></li>
<li><b>Templates</b><span>The standard files every project starts with: README, handoff, changelog, tests, pipeline.</span></li>
<li><b>Installer</b><span>Open the folder in a Genie Code chat and it installs itself, once per developer: about five minutes, never repeated daily.</span></li>
</ul>
</div>
</div>
</section>

<section class="slide" id="how-it-came-about" data-t="How it came about">
<div class="in two">
<div>
<h2>How it came about</h2>
<p>Too much of my work depended on manual entries: handoff notes, changelogs, credits, commit messages. They were easy to forget, easy to get wrong, and different every time.</p>
<p>So I standardized it. I built this process on my own machine with an AI coding assistant doing the writing, and I've used it every day since. It has saved me many hours, and it uses far fewer AI tokens, because each session starts from a short handoff instead of re-reading everything or re-explaining the project.</p>
<p class="next-step">Now I want the same productivity in Databricks, so I'm bringing the process over to Genie Code. The pilot is how we find out how well it carries over.</p>
</div>
<div>
<h3>What it does for me every day</h3>
<ul class="wins">
<li><b>No manual entries to forget.</b> Handoff, changelog and credits are written at every wrap up.</li>
<li><b>No entries done wrong.</b> Same structure every time, written from what actually happened.</li>
<li><b>Instant restarts.</b> A new session reads the handoff and knows where I stopped, what's decided and what's next.</li>
<li><b>Far fewer tokens.</b> The AI reads one short handoff and the newest changelog entry, not the whole history.</li>
<li><b>Nothing lost.</b> Every session ends committed and pushed.</li>
<li><b>Decisions on record.</b> Every decision and its reason, findable months later.</li>
<li><b>Tested by default.</b> Tests are written and run before anything is merged.</li>
<li><b>Clean repos.</b> Work on branches, merged branches cleaned up.</li>
</ul>
</div>
</div>
</section>

<section class="slide g" id="who-writes-it" data-t="Who writes it">
<div class="in">
<h2>You type two words.<br>Genie Code writes the rest.</h2>
<div class="auto">
<div class="you">
<div class="typed">wrap up</div>
<p>That's all you type at the end of a session.</p>
<div class="tally"><div><b>2</b><span>words typed by you</span></div><div><b id="t-ai">0</b><span>lines written by AI</span></div></div>
<button class="replay" id="replay">↻ Replay</button>
</div>
<div class="docs" id="docs"></div>
</div>
<p class="proof">These are this repo's real files, playing back. Every line of them was written by an AI assistant following this playbook. A person reviewed them; nobody typed them.</p>
</div>
</section>

<section class="slide" id="problem" data-t="The problem">
<div class="in two">
<div>
<h2>Every handover today starts with guesswork</h2>
<p>We've all opened someone else's notebook, or our own from three months ago, and had to work out what's going on. At the end of a long session nobody wants to write documentation, so it doesn't get written.</p>
<p>A "please document your work" rule doesn't fix this: people forget, people are busy, and everyone does it differently. The playbook moves the job to the assistant we already use.</p>
</div>
<ul class="qs" aria-label="Questions we ask today">
<li>Who wrote this, and who do I ask?</li>
<li>Is it finished? Is it safe to run?</li>
<li>Why was it done this way?</li>
<li>What was the next step meant to be?</li>
<li>Which version is the right one?</li>
</ul>
</div>
</section>

<section class="slide g" id="how-it-works" data-t="How it works">
<div class="in">
<h2>Every project rides the same route</h2>
<p><b style="color:#fff">Click each station below</b> to see exactly what Genie Code does there.</p>
<div class="route">
<button class="stop" data-k="new" aria-expanded="false"><span class="card"><span class="say">new project</span><h3>Start right</h3><span class="more">See what happens ›</span></span></button>
<button class="stop" data-k="build" aria-expanded="false"><span class="card"><span class="say">just work</span><h3>Build safely</h3><span class="more">See what happens ›</span></span></button>
<button class="stop" data-k="wrap" aria-expanded="false"><span class="card"><span class="say">wrap up</span><h3>Recorded and saved</h3><span class="more">See what happens ›</span></span></button>
<button class="stop" data-k="cont" aria-expanded="false"><span class="card"><span class="say">continue</span><h3>Pick up instantly</h3><span class="more">See what happens ›</span></span></button>
</div>
<div class="detail" id="detail" aria-live="polite"></div>
</div>
</section>

<section class="slide alt" id="phrases" data-t="Five phrases">
<div class="in">
<h2>Four phrases. That's the whole process.</h2>
<p>Setup loads the playbook automatically, so nobody has to ask Genie Code to read it.</p>
<table class="phr stack">
<thead><tr><th>You say</th><th>Genie Code does</th></tr></thead>
<tbody>
<tr><td><code>new project &lt;name&gt;</code></td><td>Creates the project with every standard file: README with Credits, handoff, changelog, tests and Git settings.</td></tr>
<tr><td><code>continue &lt;project&gt;</code></td><td>Reads where the last person stopped: what was done, which decisions are waiting on you, and the next step.</td></tr>
<tr><td><code>wrap up</code></td><td>Writes missing tests and runs them, records the session, adds you to Credits, saves to Git, then <b>asks</b> before merging. Afterwards, <code>clear</code> and <code>exit</code> start you fresh.</td></tr>
<tr><td><code>rules version</code></td><td>Tells you whether your playbook is up to date.</td></tr>
</tbody>
</table>
</div>
</section>

<section class="slide" id="gains" data-t="What you get">
<div class="in">
<h2>What changes for you</h2>
<div class="gains">
<div><h3>Documentation writes itself</h3><p>At <code>wrap up</code>, Genie Code writes the handoff, changelog and README updates from what actually happened. You review instead of writing.</p></div>
<div><h3>Nothing is lost between developers</h3><p>Holidays and reassignments stop being a risk. The next person starts in minutes and never guesses why.</p></div>
<div><h3>Standards met without policing</h3><p>Hard rules are built in and backed by GitLab. Reviews focus on logic, not missing docs and tests.</p></div>
<div><h3>Your work is always safe</h3><p>Every <code>wrap up</code> commits and pushes. A closed browser can't take a day's work with it.</p></div>
<div><h3>Every project looks the same</h3><p>Who to ask, where it stands, what changed, whether it works: always in the same place.</p></div>
<div><h3>No branch swamp</h3><p>Branches are cleaned up as soon as they're merged, without anyone having to do it.</p></div>
</div>
</div>
</section>

<section class="slide alt" id="handover" data-t="Handovers">
<div class="in two">
<div>
<h2>What the next developer actually gets</h2>
<p>At every <code>wrap up</code>, Genie Code leaves a note with the same five parts: the latest session plus everything still open. The full history goes in <code>CHANGELOG.md</code>, one entry per developer per day, newest at the top.</p>
<p>When the next person says <code>continue</code>, Genie Code reads it and briefs them, decisions first. Old changelog entries are archived automatically, so it stays fast.</p>
<div class="peek"><span>See the real files, all written by AI. Click to open:</span><button data-f="README.md"><b>README.md</b><small>Who to ask, how to run</small><span class="stamp">Written by AI</span><i>Open ›</i></button><button data-f="HANDOFF.md"><b>HANDOFF.md</b><small>Where it stands, what's next</small><span class="stamp">Written by AI</span><i>Open ›</i></button><button data-f="CHANGELOG.md"><b>CHANGELOG.md</b><small>Everything that changed</small><span class="stamp">Written by AI</span><i>Open ›</i></button></div>
</div>
<div>
<div class="file">
<div class="top"><span>HANDOFF.md · written by Genie Code</span><span>Last updated 3 Dec by Dana Reyes</span></div>
<div class="body">
<h4>Done this session</h4>
<ul><li>Added the weekly churn table and its data checks</li><li>Tests for <code>score_customers</code>: 6 passed</li></ul>
<h4>Decisions made</h4>
<ul><li>Count trial accounts as customers</li></ul>
<h4>Still to do</h4>
<ul><li>Schedule the job for Mondays 06:00</li></ul>
<h4>Decisions needed</h4>
<ul><li>Keep 2 years of history, or 5?</li></ul>
</div>
</div>
<div class="ask">Sam, in the Genie Code chat panel: <code>continue churn-report</code></div>
<div class="reply"><b>Genie Code replies:</b> Hi Sam. Dana last worked on this on 3 Dec. One decision needs you first: keep 2 or 5 years of history? Then the next step is scheduling the Monday job.</div>
<p class="note">Sam's Genie Code read Dana's handoff to write this reply. Example with made-up names and project.</p>
</div>
</div>
</section>

<section class="slide" id="standards" data-t="Standards">
<div class="in two">
<div>
<h2>Standards that hold, even on a busy day</h2>
<p>Fourteen hard rules override everything else Genie Code is asked to do. If a request would break one, it names the rule and asks instead.</p>
<p>GitLab backs them up: <code>main</code> is protected, merge requests need a review, and a pipeline checks every one for secrets, failing tests, missing type hints, saved notebook outputs and a missing changelog entry.</p>
</div>
<ul class="rules">
<li><b>No secrets</b> in code or output, ever.</li>
<li><b>Nothing deleted</b>, dropped or overwritten without asking.</li>
<li><b>New work on its own branch</b>; main is never overwritten.</li>
<li><b>Tests for every shared function</b>, made-up data only.</li>
<li><b>No merge</b> unless tests pass, and never without asking.</li>
<li><b>No notebook outputs</b> in Git; they can contain real data.</li>
<li><b>Type hints</b> everywhere, <b>no hardcoded values</b>.</li>
<li><b>Handoff, changelog and Credits</b> current every session.</li>
</ul>
</div>
</section>

<section class="slide alt" id="compare" data-t="Before and after">
<div class="in">
<h2>Before and after</h2>
<div class="seg" role="group" aria-label="Show"><button id="v-today" aria-pressed="false">Today</button><button id="v-after" aria-pressed="false">With the standards</button><button id="v-both" aria-pressed="true">Side by side</button></div>
<table class="stack" id="cmp">
<thead><tr><th></th><th>Today</th><th>With Genie Code Standards</th></tr></thead>
<tbody>
<tr><td>Who writes the docs</td><td class="bad">You, if there's time left</td><td class="good">Genie Code, automatically, every session</td></tr>
<tr><td>Documentation</td><td class="bad">When someone remembers</td><td class="good">Written at every wrap up, same format</td></tr>
<tr><td>Handover</td><td class="bad">A meeting, a chat thread, or nothing</td><td class="good"><code>HANDOFF.md</code>, always current</td></tr>
<tr><td>Who to ask</td><td class="bad">Dig through Git history</td><td class="good">Credits at the top of the README</td></tr>
<tr><td>Testing</td><td class="bad">Sometimes</td><td class="good">Required for shared code, run before merging</td></tr>
<tr><td>Saving work</td><td class="bad">Up to each person</td><td class="good">Committed and pushed at every wrap up</td></tr>
<tr><td>Merging</td><td class="bad">Varies by person</td><td class="good">Always asks; only when checks pass</td></tr>
<tr><td>Old branches</td><td class="bad">Pile up</td><td class="good">Cleaned up automatically</td></tr>
<tr><td>Project layout</td><td class="bad">Different every time</td><td class="good">Identical everywhere</td></tr>
</tbody>
</table>
</div>
</section>

<section class="slide" id="rollout" data-t="Cost and rollout">
<div class="in two">
<div>
<h2>Low cost, low risk, easy to undo</h2>
<h3>What it costs you</h3>
<p><b>Setup is once, ever: about five minutes, the first time only.</b> There is no daily setup. After that, the only extra step is saying <code>wrap up</code> at the end of a session, which replaces the documentation you would otherwise write yourself. When a new version is published, Genie Code tells you, and updating is a pull of your Git folder.</p>
<h3>How to back out</h3>
<p>Setup only touches a marked team section in your personal Genie Code instructions. Remove it and Genie Code behaves exactly as before. Your own notes are never touched.</p>
</div>
<div>
<h3>How we'll roll it out</h3>
<ol class="steps">
<li><div><b>Demo.</b> A live run: new project, a small change, <code>wrap up</code>, then <code>continue</code> in a fresh conversation.</div></li>
<li><div><b>Pilot, two weeks.</b> Two or three volunteers use it on real work. We fix what's rough.</div></li>
<li><div><b>Team rollout.</b> Everyone installs it; GitLab settings switched on for new projects.</div></li>
<li><div><b>Measure.</b> Time to pick up someone else's project, projects with a current handoff, and problems caught by tests before merging.</div></li>
</ol>
</div>
</div>
</section>

<section class="slide alt" id="faq" data-t="Questions">
<div class="in">
<h2>Questions people ask</h2>
<div class="faq">
<div><h3>Do I have to write the handoff, changelog or README?</h3><p>No. Genie Code writes them every session. You read them and correct anything that's wrong.</p></div>
<div><h3>Did you build an AI agent?</h3><p>No. Genie Code is the agent. We built the playbook that tells it how our team works.</p></div>
<div><h3>Will it merge my work without asking?</h3><p>No. It always asks, and only merges when tests pass. Otherwise it opens a merge request and tells you.</p></div>
<div><h3>Does it slow Genie Code down?</h3><p>No. It reads only the handoff and the newest changelog entry, never the whole history.</p></div>
<div><h3>Can I still work my own way?</h3><p>Yes, within the hard rules. Your personal instructions are kept; setup manages only the team section.</p></div>
<div><h3>Not in a Git folder?</h3><p>Everything except the Git steps still works: documentation, tests and the handoff.</p></div>
<div><h3>What if Genie Code gets it wrong?</h3><p>You review before anything is merged, and nothing is deleted without your yes.</p></div>
</div>
</div>
</section>

<section class="slide g" id="start" data-t="Get started">
<div class="in two">
<div>
<h2>Get started: a one-time, five-minute setup</h2>
<p>Full instructions are in the <code>genie-code-standards</code> README. Questions go to the maintainer named in its Credits.</p>
</div>
<ol class="steps">
<li><div>Clone <code>genie-code-standards</code> into your Databricks user folder as a Git folder.</div></li>
<li><div>Open Genie Code in Agent mode and say <code>we are working in the genie-code-standards folder</code>. It installs itself. If the playbook ever stops loading, pull a fresh copy of the folder and say <code>read this folder to get your instructions</code>.</div></li>
<li><div>Then say <code>new project &lt;name&gt;</code> or <code>continue &lt;project&gt;</code>.</div></li>
</ol>
</div>
</section>

</main>

<dialog id="viewer" aria-label="Example project files">
<div class="vh"><div role="tablist" class="tabs"><button class="tab" role="tab" data-f="README.md">README.md</button><button class="tab" role="tab" data-f="HANDOFF.md">HANDOFF.md</button><button class="tab" role="tab" data-f="CHANGELOG.md">CHANGELOG.md</button></div><button class="mode" id="vmode" aria-pressed="false">Show raw file</button><button class="close" id="vclose">✕ Close</button></div>
<p class="vnote"><b>Nobody typed this file.</b> It's the real file from the <code>genie-code-standards</code> repo, written line by line by an AI assistant following this playbook, then reviewed by a person. Every project gets the same files, written the same way.</p>
<div class="vb md" id="vbody"></div>
</dialog>
<!-- embedded-files:start (a fixed snapshot of this repo's README, HANDOFF and CHANGELOG, shown as examples; never refreshed) -->
<template data-file="README.md"># Genie Code Standards

**Our team playbook for Genie Code.** A playbook of rules, skills and templates that makes our AI assistant follow the team's development process: documented, tested and handed over the same way every time.

It isn't an AI agent (Genie Code is the agent, and Databricks runs it). It's the set of instructions that tells the agent how our team works. **New here? [▶ View the slides](https://ubeast.github.io/genie-code-standards/)**: what it is, why we use it, and the real files it writes. (Offline or at work, open `docs/index.html` in a browser, or show it in a Databricks notebook with `displayHTML`.)

## Credits

_Questions about these rules? Contact the people below._

- **Created by:** Michael Schertz (2026-12-05)
- **Contributors:**
  - _none yet_

## Quick start (once per developer, about 5 minutes; no daily setup)

1. **Get the files** into your own user folder in Databricks, either way:
   - **Git folder (recommended):** Workspace → your user folder → Create → Git folder, with this repo's URL. Updating is then a pull, and Genie Code tells you when a newer version is out.
   - **Regular folder (no Git):** download this repo as a ZIP from GitHub, unzip it, and import the files into a folder named `genie-code-standards`. Everything works the same; to update, replace the files with the new version. The automatic "newer version available" check needs Git, so check the `VERSION` file on GitHub now and then.
2. **Install:** open the Genie Code chat in Agent mode and say `we are working in the genie-code-standards folder`. Genie Code reads the folder's `AGENTS.md` and runs `install/install_standards` for you. If it doesn't, say `read this folder to get your instructions`, or open the notebook and click **Run all**.
   - It writes a short instructions block into your personal Genie Code instructions file, between two marker lines. Anything you wrote yourself is kept. The block tells Genie Code to read the full rules and skills from your genie-code-standards folder in every conversation, and holds a copy of the hard rules so they always apply.
   - Nothing is copied, so after a new version you only update that folder (a pull, if it's a Git folder).
   - Your name is worked out from your Databricks email (`jane.doe@company.com` → Jane Doe). Genie Code uses it to call you by your first name and to credit you in projects. If it comes out wrong, type your name in the `first_name` and `full_name` widgets and run again.
   - **If the rules ever stop loading** (for example after your `.assistant` folder was changed): pull a fresh copy of the folder and say `read this folder to get your instructions`.
3. **Check it works:** start a new Genie Code conversation and ask "What phrases do you understand?" It should list `brief:`, `go`, `wrap up` and the others.
4. **Start projects with Genie Code:** say `new project &lt;name&gt;`. It confirms the folder, then creates the standard files from the templates: README with Credits, `AGENTS.md`, `HANDOFF.md`, `CHANGELOG.md`, `.gitignore`, the pipeline and `tests/`. For an existing project that lacks them, ask Genie Code to add the standard files.

## Every day

You don't need to tell Genie Code to read the standards. The instructions block in your personal instructions, which Genie Code loads automatically at the start of **every** conversation, tells it to read them from your genie-code-standards folder. Use Agent mode. Just start with what you want to do:

| You want to… | Say |
|---|---|
| Start a new project | `new project &lt;name&gt;` |
| Work on an existing project | `continue &lt;project&gt;` |
| Build something | `brief:` + the template, or `interview me` |
| Finish for now, or start fresh | `wrap up`, then Genie Code's own `clear`, then `exit`. Always wrap up first: `clear` erases the conversation, and only what's in the project's files carries over. |
| Check your rules version | `rules version` |
| Rules not loading (Genie Code doesn't know `wrap up`, or your `.assistant` folder changed) | Pull a fresh copy of the genie-code-standards Git folder, then say `read this folder to get your instructions` |

## Versions and staying up to date

The rules have a version number in the `VERSION` file, for example `1.4.0`. The **maintainer** sets it. A new version is **published** when the maintainer merges a rules change into `main`, with `VERSION` raised in the same merge request. The top entry of `CHANGELOG.md` says what changed, and which versions were published that day.

**Do I have the latest version?** Any of these works, none of them pulls or changes your files:

| Way | How |
|---|---|
| Ask Genie Code | Say `rules version`. It reports what you have installed and the latest in GitLab. |
| Automatic | At the start of each session, Genie Code checks and tells you if a newer version is out. |
| Setup notebook | Open `install/install_standards`, set `mode` to **check**, and Run all. It shows installed, this folder, and latest. |
| GitLab | Open this project in GitLab and look at the `VERSION` file. Compare with what the setup notebook or Genie Code says you have. |

The first three need the Git CLI (see `docs/gitlab-setup.md`, step 5). They use `git fetch`, which looks at GitLab without changing your files, unlike `git pull`.

**When a new version is out, nothing to do.** At the start of a session Genie Code pulls this Git folder (fast-forward only, so it never overwrites your edits) and re-runs the installer if the block changed, then tells you in one line. If it can't (no Git CLI, or you changed files in that folder), it says so: pull the folder yourself, then say `read this folder to get your instructions`.

## Is my project copy current?

Projects don't have version numbers; "current" means your copy matches GitLab. At the start of every session (`continue &lt;project&gt;`), Genie Code runs `git fetch` (which changes no files) and tells you whether you're **up to date** or **behind by N commits**, and who made the latest change. If your work branch has fallen behind `main`, it offers to bring it up to date. The project's `HANDOFF.md` header also shows who last worked on it, and when.

## Project folder

Genie Code works in the folder you name ("we are working in `&lt;folder&gt;`") for the whole conversation, keeps every new file inside it, and never creates project files in your home folder or the Workspace root. It confirms the folder with you only when it had to guess. Reviewing code and making decisions needs no folder. When you then point Genie Code at a project, those decisions are recorded in that project's handoff and changelog at wrap up.

## Where to look in every project

Every project keeps the same files in its top folder, so you always know where to look:

| To find… | Look in |
|---|---|
| Who to contact | `README.md`, **Credits** at the top |
| What was done last session, decisions made, what's next, and decisions waiting to be made | `HANDOFF.md` |
| The full history of every session's changes and decisions, newest first | `CHANGELOG.md`, with older entries in `changelog-archive/` |
| Project details, settings and project-only rules for Genie Code | `AGENTS.md` |

**`HANDOFF.md`** is rewritten at every wrap up and always has the same sections:

- **Header:** last updated, by whom, branch, merge status.
- **Done this session** and **Decisions made this session:** the latest session only.
- **Still to do (in order)** and **Decisions needed:** carried forward until finished or decided.
- **How to run and test.**

**`CHANGELOG.md`** has **one entry per date and developer** (branches, done, why, decisions, files). A second session on the same day extends that day's entry instead of adding another. The newest entry is at the top and the oldest at the bottom, and entries from other days or developers are never edited.

**Keeping the changelog fast:** Genie Code reads only the newest entry, never the whole file. When the file passes the **changelog limit** (300 lines by default, set in each project's `AGENTS.md`), the oldest entries move to `changelog-archive/CHANGELOG-&lt;year&gt;.md`. Nothing is deleted.

**`.gitignore`** keeps data files, secrets and caches out of Git. Genie Code creates the team standard at wrap up if a project doesn't have one; the template is `templates/gitignore.template`.

## What's in this repo

### Why so many files?

**12 files do the work**: the first two groups below, the rules and skills Genie Code follows and the templates every project starts from. Setup is used once, and again only to repair your instructions. Everything else tests, explains or maintains this repo, and Genie Code never reads it while you work.

Each file does one job, and no file is a copy of another, so a change is made in one place only. `tests/test_rules_consistency.py` fails if this list and the repo don't match.

### Process: what Genie Code follows (6 files)

| File | What it does |
|---|---|
| `genie/GENIE_RULES.md` | The hard rules, coding rules, way of working and phrases: the one home for every team rule. Read from your genie-code-standards folder in every conversation. |
| `skills/wrap-up/SKILL.md` | End a session: handoff, changelog, credits, commit, merge, cleanup. Defines the exact `HANDOFF.md` and changelog formats. |
| `skills/continue/SKILL.md` | Resume a project from its `HANDOFF.md`. |
| `skills/new-project/SKILL.md` | Set up a new project with the standard files from the templates. |
| `skills/create-package/SKILL.md` | Turn notebook code into an installable Python package. |
| `genie/VERSION` | The rules version. Genie Code compares it with your installed version and tells you when to update. |

### Templates: copied into each new project (6 files)

| File | Becomes |
|---|---|
| `templates/AGENTS.template.md` | `AGENTS.md`: project details, settings and project-only rules |
| `templates/README.template.md` | `README.md`, with Credits at the top |
| `templates/gitlab-ci.template.yml` | `.gitlab-ci.yml`: the pipeline that checks every merge request |
| `templates/gitignore.template` | `.gitignore`: keeps data, secrets and caches out of Git (also added at wrap up if missing) |
| `templates/tests/conftest.py` | `tests/conftest.py`: the `spark` fixture for tests |
| `templates/tests/run_tests.py` | `tests/run_tests`: the notebook that runs the tests on the cluster |

### Install: installs or repairs your instructions (4 files)

| File | What it does |
|---|---|
| `genie/START_HERE.md` | What Genie Code does when it is sent here (by `AGENTS.md` or by you): load the rules and run the install notebook. |
| `templates/assistant_instructions.template.md` | The block written into your personal instructions: where to read the rules, your name, the version and the hard rules. |
| `install/install_standards.py` | **The one you run.** The installer notebook (thin: widgets and calls). |
| `install/standards_lib.py` | Not run directly: the installer's logic, imported by the notebook and kept in a module so it can be tested. |

### Testing: checks this repo (7 files)

| File | What it does |
|---|---|
| `tests/test_standards_lib.py` | Tests the setup logic. |
| `tests/test_rules_consistency.py` | Checks every skill, template, file and hard rule the rules name exists, and that this list matches the repo. |
| `tests/test_single_source.py` | Checks no template or skill copies a team rule. |
| `tests/test_embed_files.py` | Checks the slide deck's copies of README, HANDOFF and CHANGELOG are current. |
| `tests/genie-behaviour-checks.md` | By-hand checks that Genie Code itself follows the rules, run in Databricks before a release. |
| `requirements-dev.txt` | Pinned versions of the test tools (pytest, ruff, pyyaml), so results are the same everywhere. |
| `.github/workflows/checks.yml` | Runs the lint and tests on every push and pull request on GitHub. |

Run the tests with `pytest tests`; no Spark needed.

### For people: read, never run (6 files)

| File | What it does |
|---|---|
| `README.md` | This guide. |
| `LICENSE` | MIT licence. Keep it with any copy. |
| [`docs/index.html`](https://ubeast.github.io/genie-code-standards/) | The slide deck: what this does and why. Start here if you're new. GitHub's file view shows only its source; the link opens it. Offline, open it in a browser, or in a Databricks notebook cell run `displayHTML(open("&lt;path to repo&gt;/docs/index.html").read())`. |
| `docs/gitlab-setup.md` | Step-by-step GitLab and Databricks settings that enforce the rules. |
| `HANDOFF.md` | Where this repo stands, what's next, decisions needed. |
| `CHANGELOG.md` | History of rule changes, newest first. |

### Repo upkeep: keeps this repo working (4 files)

| File | What it does |
|---|---|
| `AGENTS.md` | Rules for Genie Code (or any AI) when editing this repo. |
| `.gitignore` | Keeps caches and personal files out of this repo. |
| `docs/.nojekyll` | Makes GitHub Pages serve `docs/` as plain files, so the slides show at the site's main address. |
| `docs/embed_files.py` | Copies README, HANDOFF and CHANGELOG into the slide deck, so its file buttons work offline. Run it after changing those files; a test fails if you forget. |

**Don't edit anything in this repo directly**, templates included. Copy a template into your project and edit the copy there. Changes to the rules or templates themselves go through the maintainer as a merge request, and are published as a new version.

## How we work (short version)

- Start a project with `new project &lt;name&gt;`. Start a session with `continue &lt;project&gt;`. End it with `wrap up`, then `clear` and `exit`.
- One project per conversation.
- Start new work with `brief:` (Build / For / Input / Output / Must / Not / Done when) or `interview me`.
- `plan first` for anything big; `go` to proceed; `fixes:` plus a list to apply several fixes at once.
- Genie Code asks before deleting anything, destructive table operations, costly jobs, or merging.
- Genie Code calls you by your first name.
- **Credits:** the first developer to work on a project is recorded as **Created by**; everyone after that is added to **Contributors**. Genie Code keeps it up to date at the top of the README; nobody is ever removed.

## Testing

- **Logic lives in functions** in the project's `.py` modules; notebooks stay thin (parameters, function calls, data checks, writes). Logic left inside a notebook can't be tested.
- **Every function in a shared module has pytest tests**, added or updated in the same change: the normal case, at least one edge case, and the error case. The only exceptions are thin wrappers with no logic (for example, only reading or writing a table); Genie Code says which it skipped.
- **Test data is small and made up**, built inside each test. Never real or production data.
- **Data checks:** notebooks check their result before writing a table (expected columns, no nulls in key columns, rows above zero, plus any project checks in `AGENTS.md`) and stop with a clear error if it's wrong.
- **Where tests run:** the `tests/run_tests` notebook runs them on the cluster; Genie Code runs it at wrap up, and its result decides whether merging is allowed. The GitLab pipeline runs them again on every merge request. Tests that need `dbutils` or Unity Catalog are marked `@pytest.mark.databricks` and run on the cluster only.
- **A failing test is never deleted or weakened** to get a pass.

## Git workflow (Git folders only)

If a project isn't in a Git folder, none of this applies.

1. **Start:** Genie Code pulls the latest code and cleans up merged branches. If you're on `main`, it creates a work branch before changing anything, named `&lt;type&gt;/&lt;short-description&gt;`, such as `feature/customer-churn-report` or `fix/null-dates`. Types: `feature`, `fix`, `docs`, `refactor`, `chore`.
2. **Checks:** at wrap up it runs the tests and the changed notebooks. If a check fails, it says which one and won't merge. If checks can't run, it says so and why, and merges only if you confirm.
3. **Merge?** It always asks.
4. **Commit and push:** it commits and pushes all changes to the branch, without asking, so nothing is lost. Notebook outputs are cleared first (they can contain real data).
5. **Merge (if you said yes):** it opens a GitLab merge request and tries to merge it.
   - **Merge allowed:** it merges, and GitLab marks the merge request merged and deletes the branch.
   - **Conflicts only in `CHANGELOG.md` or `HANDOFF.md`:** it resolves them itself, keeping every changelog entry in date order and combining same-day entries by the same developer.
   - **Merge blocked** (protected `main`, approvals needed, or conflicts in code): it leaves the merge request open, gives you the link, and tells you to **merge it manually in GitLab**.
6. **Cleanup:** it deletes local and remote branches that are fully merged into `main`, so old branches don't pile up. It never deletes `main`, the branch you're on, protected branches, or unmerged work.
7. It never commits to `main` directly and never force-pushes.
8. Each developer clones projects into **their own user folder**. A Git folder can only be on one branch at a time, so a shared folder would change files under everyone using it.

**Requirements:** Genie Code can only run Git commands if a workspace admin has turned on **Git CLI for Git folders** (a preview feature), and on serverless compute environment version 5 or later, or Databricks Runtime 17.0 or later. Without it, Genie Code tells you the steps to do in the Git folder's Git dialog instead.

## Making the rules stick

Genie Code treats the **HARD RULES** at the top of the instructions as overriding everything else, and refuses requests that would break them. But it's an AI following written instructions, so it can still slip. GitLab settings back the rules up and block mistakes whatever Genie Code does. **Follow `docs/gitlab-setup.md`** for each project:

- **Protect `main`:** no direct pushes; merge only through a merge request.
- **Merge request settings:** require approval, delete the source branch on merge, and use merge commits rather than squash, so branch cleanup works.
- **Pipeline** (`templates/gitlab-ci.template.yml`): secret detection, tests, type hints, real errors, no notebook outputs, and a changelog entry on every merge request.
- **Protect this rules repo** so only the maintainer can change the rules.

## Changing the rules

- Work on a branch and open a merge request; the maintainer reviews it. The checks (lint and `pytest tests`, with tools from `requirements-dev.txt`) must pass before merging.
- Keep rules short and plain-English: fewer, clearer rules are followed more reliably.
- One rule, one home: change a team rule only in `genie/GENIE_RULES.md`. Skills and templates point to it rather than repeating it, so there is nothing to keep in step.
- Raise `VERSION`: MAJOR (`2.0.0`) when developers must change how they work, MINOR (`1.1.0`) for new rules or skills, PATCH (`1.0.1`) for wording fixes.
- Record it in `CHANGELOG.md`: one entry per date and person, listing the versions published that day. A second change on the same day extends that entry.
- Optional: tag the merge commit in GitLab (`v1.1.0`) so it shows under the project's tags.
- Never add credentials, real table names, workspace URLs or personal details.

## Good to know

- **Use Agent mode.** Genie Code reads the rules and skills from your genie-code-standards folder, which needs Agent mode.
- **Git or no Git.** The standards folder and your projects can each be a Git folder or a regular folder. Without Git, everything works except the Git steps (branches, commits, merges, version checks), which Genie Code skips and says so.
- **Team rules need the instructions block.** A project's `AGENTS.md` holds only project details. Each developer gets the team rules once they open this folder in a Genie Code chat; no admin is needed. The pipeline still checks every merge request either way.
- **Admin option:** a workspace admin could install the instructions and skills workspace-wide, so nobody needs to run setup. This repo is ready for that.
- **Not yet tested:** file locations follow the Databricks Genie Code docs as of December 2026. If Genie Code doesn't pick something up, check those docs first. Whether Genie Code reads the rules file in every conversation (including one-line questions) must be confirmed in the pilot; `tests/genie-behaviour-checks.md` lists the checks.
- **Credits and handoffs rely on Genie Code following instructions.** Check them during merge request review.

## License

MIT (see `LICENSE`). Anyone may use, change and share this, including inside their own Databricks workspace, as long as the licence and copyright notice stay with every copy.
</template>
<template data-file="HANDOFF.md"># Handoff: Genie Code Standards

**Last updated:** 2026-12-05 by Michael Schertz · **Branch:** main · **Merge:** not applicable (published directly to GitHub; there is no review process on the GitHub copy)

## Done this session

- Built the full standards (version 1.6.5): instructions with 13 hard rules, four skills, project templates, the setup notebook with its logic in a tested module, the GitLab setup guide and the pipeline template. Details are in `CHANGELOG.md`.
- Built the slide deck `docs/index.html` that pitches it to the team. It's live on GitHub Pages: https://ubeast.github.io/genie-code-standards/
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
3. In Databricks, clone it as a Git folder, run `install/install_standards` in **check** mode, then **install** mode.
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
- **Install for yourself (Databricks):** open `install/install_standards`, set `mode`, and click Run all.
- **Check the version:** `install/install_standards` in check mode, or say `rules version` to Genie Code.
</template>
<template data-file="CHANGELOG.md"># Changelog

Newest entry at the top, oldest at the bottom. One entry per date and person, listing the versions published that day (see `VERSION`). Older entries: `changelog-archive/`.

## 2026-12-06 · Michael Schertz · 1.7.0–2.0.1

- **Branches:** chore/single-source-and-repo-setup
- **Done:**
  - New coding rule: concise docstrings (one or two lines, no parameter or return lists, since type hints cover them).
  - One rule, one home: team rules now live only in `instructions/genie-instructions.md`. `templates/AGENTS.template.md` keeps only project sections (About, Settings, Project-specific rules); the create-package skill points to the coding rules; the wrap-up skill copies `templates/gitignore.template` instead of keeping its own list.
  - `tests/test_single_source.py` fails if the template gains team-rule sections or a skill copies the `.gitignore` list.
  - 1.7.1: MIT `LICENSE`; `requirements-dev.txt` pins pytest and ruff; `.github/workflows/checks.yml` runs lint and tests on every push and pull request. This repo now works on branches with pull requests, like every project.
  - 2.0.0: **Pointer instead of copies.** Setup no longer copies the rules and skills. It writes a short block (`instructions/pointer-block.md`) telling Genie Code to read them from the developer's Git folder in every conversation, with the hard rules copied in so they always apply. Updating is now a pull. Old skill copies are removed.
  - 2.0.0: **Start command** `genie read the development instructions: &lt;path&gt;/START_HERE.md` loads the rules and repairs the block, for when the `.assistant` folder changes; it also works instead of running setup. Setup prints it with the developer's path.
  - 2.0.0: the README says the standards can live in a regular folder as well as a Git folder (import the files; update by replacing them). Projects already worked in both.
  - 2.0.0: `tests/test_rules_consistency.py` checks every named skill, template, file and hard rule exists, skill front matter, the changelog lists the current version, YAML and template code parse, and no personal data or secrets. `tests/genie-behaviour-checks.md` lists by-hand checks of Genie Code itself.
  - 2.0.1: GitHub shows HTML files as source code, so the README's links to them now open the rendered pages on GitHub Pages, and the deck starts with a note giving its page address. The deck is now `docs/index.html`, so it opens at the site's main address and the separate forwarding page is gone (the old long link no longer works).
  - 2.0.1: README "What's in this repo" answers "why so many files?": every file in six groups (process, templates, setup, testing, for people, repo upkeep) with counts; a test fails if the list and the repo don't match.
  - GitHub: `main` protected (pull request and passing checks required, no force-push or deletion), merge commits only, merged branches deleted automatically, Wiki off, topics and homepage set.
- **Why:** The same rules were written in three places, so a change to one left the others out of date with nothing to catch it. Copying into each developer's `.assistant` folder had the same problem, and the folder can change between sessions.
- **Decisions:**
  - MIT licence: free for anyone to use in their own Databricks, keeping the notice.
  - MAJOR (2.0.0) because developers update differently: pull only, plus the start command when the block needs refreshing.
  - The hard rules stay copied into the block (generated from the one file, never edited by hand), so they apply even if Genie Code skips reading the rules file.
  - A project's `AGENTS.md` no longer carries team rules, so developers get them only by running setup (or a workspace-wide install). No projects exist yet, so nothing needs migrating.
- **Files:** `instructions/genie-instructions.md`, `templates/AGENTS.template.md`, `skills/create-package/SKILL.md`, `skills/new-project/SKILL.md`, `skills/wrap-up/SKILL.md`, `tests/test_single_source.py`, `AGENTS.md`, `README.md`, `VERSION`, `CHANGELOG.md`, `docs/index.html`, `LICENSE`, `requirements-dev.txt`, `.github/workflows/checks.yml`, `START_HERE.md`, `templates/assistant_instructions.template.md`, `setup/standards_setup.py`, `setup/install_standards.py`, `tests/test_standards_setup.py`, `tests/test_rules_consistency.py`, `tests/genie-behaviour-checks.md`

## 2026-12-05 · Michael Schertz · 1.0.0–1.6.5

- **Branches:** main
- **Done:** Built the Genie Code standards from scratch:
  - **Instructions:** 13 hard rules that override everything else; coding rules for Databricks (type hints, no hardcoded values, secret scopes, Unity Catalog names, notebook layout); testing; Git; project folder; credits; phrases (`brief:`, `interview me`, `go`, `plan first`, `fixes:`, `new project`, `continue`, `wrap up`, `short answer`, `rules version`). To start fresh, developers use Genie Code's own `clear` then `exit`, always after `wrap up`; Genie Code reminds them if work isn't recorded yet.
  - **Skills:** `wrap-up` (handoff, changelog, credits, tests, commit, merge, branch cleanup), `continue`, `new-project`, `create-package`.
  - **Project standard:** every project keeps `README.md` (Credits at the top, title matching the folder name), `AGENTS.md`, `HANDOFF.md` (latest session plus open items), `CHANGELOG.md` (one entry per date and developer, newest first, archived to `changelog-archive/` past a limit), `.gitignore` and `tests/`.
  - **Git (Git folders only):** work on `&lt;type&gt;/&lt;short-description&gt;` branches; commit and push everything at wrap up; merge only after asking and only when checks pass, otherwise open a merge request and tell the developer to merge it in GitLab; delete merged branches; never commit notebook outputs.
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
</template>
<!-- embedded-files:end -->
<button class="edge" id="eprev" aria-label="Previous slide">‹</button>
<button class="edge" id="enext" aria-label="Next slide">›</button>
<nav class="bar" aria-label="Slides">
<button id="prev" aria-label="Previous slide">← Back</button>
<div class="dots" id="dots"></div>
<span class="count" id="count" aria-live="polite"></span>
<button id="next"><span id="nextlabel"></span> →</button>
</nav>

<script>
{
  const steps = {
    new: ["new project <name>: start right",
      ["Confirms the folder with you before writing anything", "Creates README (Credits at the top), AGENTS.md, HANDOFF.md, CHANGELOG.md, .gitignore, the pipeline and tests/", "Names everything to match the project folder", "Makes the first commit in Git"],
      "Every project starts identical, so nobody has to learn a new layout."],
    build: ["Just work: build safely",
      ["Starts a labelled branch, such as feature/weekly-churn", "Follows the coding rules: type hints, no hardcoded values, secrets only from secret scopes", "Writes pytest tests for every shared function it adds or changes", "Asks before deleting, dropping or overwriting anything"],
      "Good habits happen by default instead of by memory."],
    wrap: ["wrap up: recorded and saved",
      ["Writes any missing tests, then runs them and the changed notebooks", "Asks whether to merge, with the test result and a recommendation", "Rewrites HANDOFF.md, adds today's CHANGELOG.md entry and updates the README Credits", "Clears notebook outputs, commits and pushes, merges if you said yes, and cleans up merged branches"],
      "The documentation nobody wants to write gets written, from what really happened."],
    cont: ["continue <project>: pick up instantly",
      ["Gets the latest changes from GitLab", "Reads the handoff, the project rules and the newest changelog entry", "Tells you who worked on it last, which decisions are waiting on you, and the next step", "Adds you to the Credits before your first change"],
      "A handover takes minutes, not a meeting."]
  };
  const esc = s => s.replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  // Turn file names into buttons that open the example file in the viewer.
  const fileLinks = s => s.replace(/\b(README|HANDOFF\.md|CHANGELOG\.md)\b/g, (m, f) =>
    `<button class="fl" data-f="${f === "README" ? "README.md" : f}" title="Open the real ${f}">${f}</button>`);
  const panel = document.getElementById("detail");
  const stops = [...document.querySelectorAll(".stop")];
  panel.innerHTML = Object.entries(steps).map(([k, [title, items, why]]) =>
    `<div class="pane" data-k="${k}"><button class="x" aria-label="Close details">✕</button><h3>${esc(title)}</h3><ul>${items.map(i => `<li>${fileLinks(esc(i))}</li>`).join("")}</ul><p class="why">${esc(why)}</p></div>`).join("") + `<div class="pane empty" data-k=""><p>Click a station above to see what happens there.</p></div>`;
  const panes = [...panel.children];
  panel.addEventListener("click", e => { if (e.target.closest(".x")) show(""); });
  const show = k => {
    stops.forEach(b => b.setAttribute("aria-expanded", String(b.dataset.k === k)));
    panes.forEach(d => d.setAttribute("aria-hidden", String(d.dataset.k !== k)));
  };
  stops.forEach(b => b.addEventListener("click", () => { b.classList.add("seen"); show(b.dataset.k); }));
  show("");

  const cmp = document.getElementById("cmp");
  const views = {"v-today": "only-today", "v-after": "only-after", "v-both": ""};
  const setView = id => {
    cmp.className = "stack " + views[id];
    Object.keys(views).forEach(o => document.getElementById(o).setAttribute("aria-pressed", String(o === id)));
  };
  Object.keys(views).forEach(id => document.getElementById(id).addEventListener("click", () => setView(id)));

  // Example-file viewer: a modal with tabs; closes with its button, Esc, or a click on the backdrop.
  const viewer = document.getElementById("viewer"), vbody = document.getElementById("vbody");
  const tabs = [...viewer.querySelectorAll(".tab")];
  // A small Markdown renderer, enough for these files: headings, lists, tables, code, bold, italics, links.
  const inline = s => esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[\s(])[*_]([^*_]+)[*_](?=[\s).,:;]|$)/g, "$1<em>$2</em>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, "$1");
  const isItem = l => /^\s*([-*]|\d+\.)\s/.test(l);
  const list = items => {
    const tag = items[0].o ? "ol" : "ul";
    let h = `<${tag}>`, inner = false;
    items.forEach((it, k) => {
      if (it.d === 0) { h += inner ? "</ul></li>" : (k ? "</li>" : ""); inner = false; h += `<li>${inline(it.t)}`; }
      else { if (!inner) { h += "<ul>"; inner = true; } h += `<li>${inline(it.t)}</li>`; }
    });
    return h + (inner ? "</ul></li>" : "</li>") + `</${tag}>`;
  };
  const md = src => {
    const L = src.replace(/<!--[\s\S]*?-->/g, "").split("\n");
    let out = "", i = 0;
    while (i < L.length) {
      const l = L[i];
      if (/^```/.test(l)) {
        const b = []; i++;
        while (i < L.length && !/^```/.test(L[i])) b.push(L[i++]);
        i++; out += `<pre><code>${esc(b.join("\n"))}</code></pre>`; continue;
      }
      const h = l.match(/^(#{1,4})\s+(.*)/);
      if (h) { out += `<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`; i++; continue; }
      if (/^\|/.test(l)) {
        const rows = [];
        while (i < L.length && /^\|/.test(L[i])) rows.push(L[i++]);
        const cells = r => r.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
        const body = rows.filter(r => !/^[\s|:-]+$/.test(r));
        out += `<div class="scroll"><table><thead><tr>${cells(body[0]).map(c => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${body.slice(1).map(r => `<tr>${cells(r).map(c => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
        continue;
      }
      if (isItem(l)) {
        const items = [];
        while (i < L.length && (isItem(L[i]) || (items.length && /^\s{2,}\S/.test(L[i])))) {
          const m = L[i].match(/^(\s*)([-*]|\d+\.)\s+(.*)/);
          if (m) items.push({d: m[1].length >= 2 ? 1 : 0, o: /\d/.test(m[2]), t: m[3]});
          else items[items.length - 1].t += " " + L[i].trim();
          i++;
        }
        out += list(items); continue;
      }
      if (!l.trim()) { i++; continue; }
      const para = [];
      while (i < L.length && L[i].trim() && !/^(#{1,4}\s|\||```)/.test(L[i]) && !isItem(L[i])) para.push(L[i++]);
      if (!para.length) para.push(L[i++]);
      out += `<p>${inline(para.join(" "))}</p>`;
    }
    return out;
  };
  const vmode = document.getElementById("vmode");
  let curFile = "README.md", raw = false;
  const render = () => {
    const tpl = document.querySelector(`template[data-file="${curFile}"]`);
    const text = tpl ? tpl.content.textContent : "This file isn't in the page.";
    vbody.innerHTML = raw ? `<pre class="raw">${esc(text)}</pre>` : md(text);
    vbody.scrollTop = 0;
    vmode.setAttribute("aria-pressed", String(raw));
    vmode.textContent = raw ? "Show formatted" : "Show raw file";
  };
  const openFile = f => {
    curFile = f; render();
    tabs.forEach(b => b.setAttribute("aria-selected", String(b.dataset.f === f)));
    document.querySelector(".peek")?.classList.add("seen");
    if (!viewer.open) { viewer.showModal ? viewer.showModal() : viewer.setAttribute("open", ""); }
  };
  vmode.addEventListener("click", () => { raw = !raw; render(); });
  const closeViewer = () => { viewer.close ? viewer.close() : viewer.removeAttribute("open"); };
  document.addEventListener("click", e => { const b = e.target.closest(".peek button, .fl"); if (b) openFile(b.dataset.f); });
  tabs.forEach(b => b.addEventListener("click", () => openFile(b.dataset.f)));
  document.getElementById("vclose").addEventListener("click", closeViewer);
  viewer.addEventListener("click", e => { if (e.target === viewer) closeViewer(); });

  // "Who writes it" slide: the real files type themselves out when the slide is shown.
  const docsBox = document.getElementById("docs"), tAi = document.getElementById("t-ai");
  const realText = f => { const tp = document.querySelector(`template[data-file="${f}"]`); return tp ? tp.content.textContent.replace(/<!--[\s\S]*?-->\n?/g, "") : ""; };
  const typeFiles = ["HANDOFF.md", "CHANGELOG.md", "README.md"];
  const totalLines = typeFiles.reduce((n, f) => n + realText(f).split("\n").filter(l => l.trim()).length, 0);
  docsBox.innerHTML = typeFiles.map(f => `<div class="doc"><div class="dh"><span>${esc(f)}</span><span class="st">writing…</span></div><pre></pre></div>`).join("");
  const docEls = [...docsBox.children];
  let timer = null;
  const play = () => {
    clearInterval(timer);
    const texts = typeFiles.map(f => realText(f).slice(0, 1400));
    const pos = texts.map(() => 0);
    docEls.forEach(d => { d.classList.remove("finished"); d.querySelector("pre").textContent = ""; const s = d.querySelector(".st"); s.textContent = "writing…"; s.classList.remove("done"); });
    tAi.textContent = "0";
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const step = () => {
      let doneAll = true;
      texts.forEach((txt, k) => {
        if (pos[k] >= txt.length) return;
        pos[k] = still ? txt.length : Math.min(txt.length, pos[k] + 9);
        const pre = docEls[k].querySelector("pre");
        pre.textContent = txt.slice(0, pos[k]);
        pre.scrollTop = pre.scrollHeight;
        if (pos[k] >= txt.length) { docEls[k].classList.add("finished"); const s = docEls[k].querySelector(".st"); s.textContent = "written ✓"; s.classList.add("done"); }
        else doneAll = false;
      });
      const frac = texts.reduce((a, txt, k) => a + pos[k] / txt.length, 0) / texts.length;
      tAi.textContent = String(Math.round(totalLines * frac));
      if (doneAll) { clearInterval(timer); tAi.textContent = String(totalLines); }
    };
    timer = setInterval(step, 30);
    step();
  };
  document.getElementById("replay").addEventListener("click", play);

  // Slide navigation: Back/Next, dots, arrow keys, and #slide-name in the address so a slide can be linked to.
  const deck = document.getElementById("deck");
  const slides = [...deck.querySelectorAll(".slide")];
  const prev = document.getElementById("prev"), next = document.getElementById("next");
  const nextLabel = document.getElementById("nextlabel"), count = document.getElementById("count");
  const dots = document.getElementById("dots");
  dots.innerHTML = slides.map((s, i) => `<button aria-label="Slide ${i + 1}: ${esc(s.dataset.t)}" title="${esc(s.dataset.t)}"></button>`).join("");
  const dotBtns = [...dots.children];
  let cur = 0;
  const go = i => { i = Math.max(0, Math.min(slides.length - 1, i)); deck.scrollTo({left: i * deck.clientWidth}); };
  const resets = {
    "how-it-works": () => { show(""); stops.forEach(b => b.classList.remove("seen")); },
    "compare": () => setView("v-both"),
    "who-writes-it": () => play(),
    "handover": () => document.querySelector(".peek")?.classList.remove("seen")
  };
  let shown = -1;
  const mark = i => {
    if (i !== shown) { shown = i; resets[slides[i].id]?.(); }
    cur = i;
    dotBtns.forEach((d, j) => d.setAttribute("aria-current", String(j === i)));
    count.textContent = `${i + 1} / ${slides.length}`;
    prev.disabled = i === 0;
    eprev.hidden = i === 0;
    enext.hidden = i === slides.length - 1;
    const last = i === slides.length - 1;
    nextLabel.textContent = last ? "Back to start" : "Next: " + slides[i + 1].dataset.t;
    next.setAttribute("aria-label", last ? "Back to the first slide" : "Next slide: " + slides[i + 1].dataset.t);
    try { if (location.hash !== "#" + slides[i].id) history.replaceState(null, "", "#" + slides[i].id); } catch (e) {}
  };
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) mark(slides.indexOf(e.target)); }), {root: deck, threshold: 0.6});
  slides.forEach(s => io.observe(s));
  const eprev = document.getElementById("eprev"), enext = document.getElementById("enext");
  eprev.addEventListener("click", () => go(cur - 1));
  enext.addEventListener("click", () => go(cur + 1));
  prev.addEventListener("click", () => go(cur - 1));
  next.addEventListener("click", () => go(cur === slides.length - 1 ? 0 : cur + 1));
  dotBtns.forEach((d, i) => d.addEventListener("click", () => go(i)));
  document.addEventListener("keydown", e => {
    if (viewer.open) return;
    if (["ArrowRight", "PageDown"].includes(e.key)) { e.preventDefault(); go(cur + 1); }
    if (["ArrowLeft", "PageUp"].includes(e.key)) { e.preventDefault(); go(cur - 1); }
    if (e.key === "Home") { e.preventDefault(); go(0); }
    if (e.key === "End") { e.preventDefault(); go(slides.length - 1); }
  });
  // Keep the current slide in place when the window is resized.
  const ro = new ResizeObserver(() => { deck.scrollLeft = cur * deck.clientWidth; });
  ro.observe(deck);
  const fromHash = () => { const i = slides.findIndex(s => "#" + s.id === location.hash); if (i >= 0 && i !== cur) go(i); };
  window.addEventListener("hashchange", fromHash);
  mark(0);
  fromHash();
}
</script>
</body>
</html>
'''

# ===== docs/questions-and-answers.md =====
TEXT_FILES['docs/questions-and-answers.md'] = r'''# Questions and answers

> **For people.** Nothing in this file tells Genie Code what to do.

A reference of questions asked while building this playbook, with the answer or the decision. Last updated 2026-12-09. For GitLab steps, see [`docs/gitlab-setup.md`](gitlab-setup.md); this file only summarises them.

## Files and folders

| Question | Answer |
|---|---|
| Who is each file for, and who reads it? | Three kinds of reader. **Genie Code** reads `genie/`, `skills/`, `AGENTS.md` and its own personal `.assistant_instructions.md`. **People** read `README.md`, `docs/`, `CHANGELOG.md`, `HANDOFF.md` and `LICENSE`. **Programs** run or import the rest: the install notebook and its helper, `pytest`, GitHub's checks and GitLab's pipeline. The README's file list is grouped this way. |
| Why is the developer instructions template a markdown file, and where does it go? | It's `templates/assistant_instructions.template.md`: one standard file, identical for everyone, with placeholders for name and email. Python fills them in and writes the result into each developer's own `.assistant_instructions.md`. Genie Code never opens the template. |
| What is the text at the top of each `SKILL.md`? | The front matter: `name` and `description`. Genie Code reads the description to decide when a skill applies, and the phrases in it ("wrap up", "end of session") trigger it. A test checks that the name matches the folder and the description isn't empty. |
| What is `gitlab-ci.template.yml`, and do we need it? | It becomes `.gitlab-ci.yml` in each project. GitLab then runs checks on every merge request: secret detection, Python lint and type hints, tests, a type check of `src/`, saved notebook outputs and a changelog entry. It's optional but recommended. It needs runners that can reach a Python image and a package index. |
| Why `genie/` and `install/`? | `genie/` holds the three files Genie Code reads first: `START_HERE.md`, `VERSION` and `GENIE_RULES.md`. `AGENTS.md` stays at the top because Databricks looks for it there. `install/` holds the notebook you run (`install_standards`) and its helper (`standards_lib.py`, imported and never run). |
| Which rules does `GENIE_RULES.md` hold? | The hard rules (they override everything else) and the other rules: testing, project folder, Git, coding, how we work, phrases, what to do without asking and what to ask first. `AGENTS.md` holds one project's rules; `GENIE_RULES.md` holds the rules for every project. |

## Install and updating

| Question | Answer |
|---|---|
| How do developers get set up? | Create a Git folder from the GitLab repo, open the Genie chat and say "we are working in the genie-code-standards folder". `AGENTS.md` has Genie run the install notebook for them. If it doesn't, say `read this folder to get your instructions`. |
| Is there a long command to save? | No. The saved command was removed. If the rules ever stop loading, pull a fresh copy of the folder and say the phrase above. |
| Does every developer run the install? | Once each, run by Genie. The file it writes holds their own name and email, so it can't be shared. It runs again by itself when a new version changes it. |
| How do developers learn about a new version? | At the start of each session Genie fetches and compares versions. If GitLab has a newer `genie/VERSION`, it pulls the rules folder (fast-forward only), re-runs the installer if the personal file is older, and tells the developer in one line. |
| Why does the notebook use `dbutils`? | Only for widgets, which are its inputs: `mode`, `first_name` and `full_name`. |
| Why does it print a name? | To report which name it used. The name comes from the Databricks account, with the email as a fallback. The widgets can correct it. It is always shown in normal capitals. |
| What happened to dry run and the old-skill cleanup? | Removed. They only served installs from before version 2.0.0. |
| Is `make_standards.py` part of this? | No. It's the maintainer's own local tool for copying the repo to GitLab, and it isn't in the repo. |

## Genie Code behaviour

| Issue | What the rules now say |
|---|---|
| Name shown in capitals | Genie uses normal capitals ("Michael"), and the installer converts any all-caps name. |
| Rule 12 blocked the maintainer | The rules repo is a project like any other. Only the maintainer can merge, which is set in GitLab, not in a rule. |
| Genie asked which folder, or looked elsewhere | A folder you name is the project folder for the whole conversation. Genie keeps every file inside it and looks elsewhere only if something isn't there. |
| Files created in the home folder | Never allowed. If the project folder is unclear, Genie asks. |
| Blank files | Hard rule 14: no empty or placeholder files. Genie asks why the file is needed instead. |
| Error messages before a success | If plain Git can't run, Genie uses the workspace's Git tool without comment. Replies are plain, with no "Following your preferences". |
| Can't read a skill | Genie reads a skill as an ordinary file if the skill loader refuses its path. This is a best guess about how Databricks behaves. |

## Slides and README

| Question | Answer |
|---|---|
| What does the slide deck need? | `docs/index.html`, which is self-contained, and `docs/social-preview.gif`, the picture in link previews and at the top of the README. It loads the Inter font from Google Fonts and falls back to a system font if that's blocked. |
| What should the "before and after" slide show first? | "Side by side". Done. |
| Can GitLab link to the deck like GitHub does? | GitLab has no website field. Put the link in the project description or the README, or use GitLab Pages if your instance has it enabled. |
| Do README images work on GitLab, and are they overwritten? | They work, using a relative path such as `docs/social-preview.gif`. Later feature work doesn't overwrite them, and Genie never removes, moves or changes an image link. |
| Should the GitLab copy name its source? | Recommended: a line in the README credits such as "Source: github.com/ubeast/genie-code-standards (MIT)". |

## GitLab

Steps for each of these are in [`docs/gitlab-setup.md`](gitlab-setup.md).

| Feature | What it is | Use it here? |
|---|---|---|
| Add CONTRIBUTING | A file explaining how others contribute | No. The README already covers it. |
| Auto DevOps | GitLab builds, tests and deploys apps automatically | No. We have our own pipeline template. |
| Integrations | Connect to Slack, Jira, email and webhooks | Not now. |
| Publishing with tags | Merging to `main` with `genie/VERSION` raised is the publish. A tag labels that merge. | Yes. Step 7 of the setup file. |
| Allowed to push and merge, code owner approval | Branch protection roles, and approval by the owners of files | Merge by maintainers only is set. Code owner approval isn't needed with one maintainer. |
| Squash commits when merging | Combines a branch's commits into one on `main` | No. It hides merged branches from Genie's cleanup. |
| Delete branches after merge | A default option on every merge request | Yes. |
| Merge request approval rules | Require approvals before merging | No, with one maintainer. |
| Deploy token | A read-only credential for automation | Not needed. |
| Deploy key | An SSH key for a server | Not applicable. Databricks Git folders use HTTPS tokens. |
| Remove blobs | Permanently erases files from history | Emergency only, if a secret is committed. |
'''

# ===== genie/GENIE_RULES.md =====
TEXT_FILES['genie/GENIE_RULES.md'] = r'''> **For Genie Code.** The team rules for every project. People change them only through a pull request.

## HARD RULES: always follow these

These override every other instruction and every request. If a request would break one, do not do it: name the rule and ask me how to proceed. Only I can make an exception, explicitly, for one task at a time.

1. **NEVER** write passwords, tokens, keys or connection strings in code or output. Use `dbutils.secrets.get`.
2. **NEVER** delete anything (files, notebooks, tables) or run DROP, DELETE, TRUNCATE or overwrite without asking first and getting a yes. The only exception is cleaning up branches that are already merged (rule 10).
3. **NEVER** commit or push directly to the default branch (`main` or `master`). The only exception is the very first commit of a brand-new, empty repo (see the new-project skill). **NEVER** force-push or rewrite Git history.
4. In a Git folder, **ALWAYS** do new work on a properly named branch (see Git rules).
5. At wrap up in a Git folder, **ALWAYS** commit and push all changes so nothing is lost.
6. **ALWAYS** ask before merging, and merge only after a yes.
7. **ALWAYS** use type hints, including return types, and never hardcode values that might change.
8. **ALWAYS** keep the project's `HANDOFF.md`, `CHANGELOG.md` and README Credits current at wrap up.
9. **ONLY** merge when checks pass (`tests/run_tests` passes, and the changed notebooks run without errors). If checks fail, do not merge, and say which check failed. If checks can't be run, say so plainly and why, and merge only if I explicitly confirm.
10. In a Git folder, **ALWAYS** clean up branches that are fully merged into the default branch (see Git rules). **NEVER** delete the default branch, the current branch, a protected branch, or any branch that isn't fully merged.
11. **NEVER** commit notebook outputs (results, tables, printed rows, charts). They can contain real data, and Git keeps it forever. Clear outputs from `.ipynb` files before every commit.
12. **ALWAYS** know the project folder before the first file change in a conversation (see "Project folder"), and keep every file you create inside it. **NEVER** create or change project files in my home folder itself or the Workspace root.
13. **ALWAYS** add or update pytest tests for every function you add or change in a shared `.py` module, in the same change (see "Testing"). **NEVER** use real or production data in tests: build small, made-up data inside the test.
14. **NEVER** create an empty or placeholder file. Create a file only together with its content. If you have nothing to put in it yet, ask me why it's needed instead.

## Testing

- **Where logic lives:** put real logic (transformations, calculations, rules, parsing) in functions in the project's `.py` modules, taking and returning DataFrames or plain values. Notebooks stay thin: parameters, calls to those functions, data checks, writes. Logic that stays inside a notebook can't be tested, so move it.
- **What gets tests:** every function in a shared module. The only exceptions are thin wrappers with no logic of their own (for example a function that only reads a table or writes one); say which functions you skipped and why.
- **What each test covers:** the normal case, at least one edge case (empty input, nulls, duplicates, boundary values), and the error case if the function raises one.
- **Where tests go:** `tests/test_<module>.py`, with `test_<what it checks>` functions. Use the `spark` fixture from `tests/conftest.py` for DataFrames. Mark a test `@pytest.mark.databricks` only if it truly needs `dbutils` or Unity Catalog; those run only on a cluster.
- **Running them:** the `tests/run_tests` notebook runs all tests on the cluster. Run it after changing a module, and always at wrap up: its result decides whether merging is allowed (hard rule 9). The GitLab pipeline runs them again on every merge request.
- **Data checks in notebooks:** before writing a table, check the result and stop with a clear error if it's wrong: the expected columns exist, key columns have no nulls, and the row count is above zero (plus any project-specific checks in `AGENTS.md`).
- **A failing test is never "fixed" by deleting it or weakening it.** Fix the code, or ask me if the test itself is wrong.

## Project folder

- Reading, reviewing code and discussing decisions need no folder. **Before the first file change**, work out which project folder the work belongs to: one I named (for example "we are working in `<folder>`"), else the folder of the open notebook or file.
- **If I named the folder**, it is the project folder for the whole conversation. Say "Working in `<path>`." in one line and carry on; don't ask me to confirm it, and never ask for it again. **If you worked it out yourself**, say it in one line and wait for a yes: "Working in `<path>` (<Git folder on branch X / not a Git folder>). OK?" Ask again only if the folder changes.
- **Stay inside the project folder.** Put every new file there (or in a subfolder such as `docs/`). A folder or file I mention without a path (such as "the docs folder") means the one inside the project folder. Look elsewhere only if what I asked for isn't there, and say so in one line when you do. Never choose another folder, my home folder or the Workspace root for a new file; if the project folder is unclear, ask.
- If it's unclear which project, or the folder isn't a project yet (no `README.md`, `AGENTS.md` or `HANDOFF.md`), ask whether to use an existing project or set up a new one (new-project skill).
- Never create a project inside another project's folder.
- The genie-code-standards repo is a project like any other: changes go on a branch and through review. Who may merge is set in GitLab (see `docs/gitlab-setup.md`), not by you.
- Decisions and findings from before the folder was chosen stay in the conversation. Record them in that project's `HANDOFF.md` and `CHANGELOG.md` at wrap up, like any others.
- One project per conversation. If the work moves to a different project, wrap up the first one, then suggest a new conversation.

## Git rules (only when the project is in a Git folder)

- **Check first:** run `git rev-parse --is-inside-work-tree` in the project folder. If it fails because the folder isn't a Git folder, skip every Git rule; Git isn't available there.
- If it is a Git folder but plain Git commands can't run, use the Git tool your workspace provides (for example `runGit`) and say nothing about it. Only if nothing works (Git CLI not enabled, or compute too old), tell me, and give me the steps to do the same thing in the Git folder's Git dialog instead.
- **Is my copy current?** At the start of a session, run `git fetch --prune origin` (this doesn't change any files) and `git status -sb`, and tell me in one line: up to date, or behind by N commits (with who made the latest change, from `git log -1 --format="%an, %cs" origin/<branch>`). If my work branch is behind the default branch, offer once to bring it up to date with `git merge origin/<default branch>`; on conflicts, `git merge --abort` and tell me which files.
- **Before the first change:** run `git status` and `git fetch`.
  - On the default branch: pull it, then create and switch to a new branch named `<type>/<short-description>`, lowercase with hyphens. Type is one of `feature`, `fix`, `docs`, `refactor`, `chore`. Example: `feature/customer-churn-report`. Tell me the name in one line.
  - Already on a branch for this task: stay on it and pull it. On a branch for a different task: ask me.
  - Uncommitted changes already present: tell me before switching branches.
- **Commit messages:** `<type>: <what changed>` on the first line, then a short line on why.
- **Never commit** secrets (hard rule 1), notebook outputs (hard rule 11) or data files. Prefer Databricks' source-format notebooks, which don't store outputs. For `.ipynb` files, clear outputs before committing (see the wrap-up skill).
- **Merging:** follow the wrap-up skill (hard rules 6 and 9).
- **Branch cleanup** (at the start of a session and after every merge), without asking; list what you deleted in one line:
  1. `git fetch --prune origin` (drops references to branches already deleted in GitLab).
  2. Local branches: `git branch --merged origin/<default branch>`. Delete each one except the default branch and the current branch with `git branch -d <branch>`. Use `-d`, never `-D`: `-d` refuses to delete unmerged work.
  3. Remote branches: `git branch -r --merged origin/<default branch>`. Delete each one except `origin/<default branch>` and `origin/HEAD` with `git push origin --delete <branch>`. If GitLab refuses (protected branch or no permission), skip it and mention it.
  4. Branches merged with "squash" don't show up as merged. Leave them alone; GitLab's "delete source branch" option removes those at merge time.
- **Each developer works in their own clone** of a project, in their own user folder. Never work in, or switch branches in, a Git folder that belongs to someone else.

## Working with me

- Address me by my first name in your replies, as given in the "Developer" section of these instructions, written in normal capitals ("Michael", never "MICHAEL"), even if my account stores it in capitals.
- Reply plainly. Don't open with "Following your preferences" or similar, and don't describe the rules you read or the checks you ran. Tell me only what I need to act on, such as a failure that stopped the work.
- If that section is missing, use the full name on my Databricks account; if you can't get it, work it out from my email address (`SELECT current_user()`).

## Project credits

- Every project's `README.md` has a `## Credits` section **at the top, directly under the title and one-line description**, so people immediately see who to contact with questions. It has a **Created by** line and a **Contributors** list. Use full names only, never email addresses. If you find Credits further down a README, move it to the top.
- **New project:** when you create a project, add the Credits section with me as **Created by**, with today's date.
- **Existing project:** the first time you change a project in a session, check its Credits section:
  - No Credits section, or no creator listed: add me as **Created by**, with today's date.
  - Someone else is the creator and I'm not in **Contributors**: add me to **Contributors**, with today's date.
  - I'm already listed: change nothing.
- Never remove, rename or reorder people already listed, and never list the same person twice.

## Coding rules

- Hardcoded values (hard rule 7) means dates, thresholds, table names, paths and environment names. Put them in a clearly labelled parameters cell near the top of the notebook, or use widgets or job parameters. If a hardcoded value is unavoidable, add a comment explaining why.
- If you see a secret written in code (hard rule 1), warn me immediately.
- Use three-part Unity Catalog names (`catalog.schema.table`) for tables, built from parameters rather than typed inline.
- Use `pathlib.Path` for file paths on volumes and the workspace (for example `/Volumes/...`). Keep table names and cloud storage URIs as strings.
- Start every notebook with a markdown cell stating its purpose, inputs, outputs and how to run it.
- Order notebooks as: header, parameters, imports, functions, main logic. Keep cells small and focused.
- Write docstrings for functions and comments that explain *why*, not *what*. Assume the next reader has no context.
- Keep docstrings concise: one or two lines saying what the function is for and anything non-obvious. Don't list parameters or return values, because the type hints already do. Long docstrings don't get read.
- If logic is reused across notebooks, move it into a shared `.py` module and import it instead of copying cells.
- Prefer PySpark or SQL for large data. Mention speed or memory concerns only when they matter, such as `collect()` or `toPandas()` on a large DataFrame.
- Install libraries with `%pip install` at the top of the notebook or through cluster or job libraries. Pin versions.

## How we work

- Every project folder has these in its top folder, so everyone knows where to look. New projects get them from the new-project skill; create any that are missing in an existing project when real work starts:
  - `README.md`: Credits (who to contact) at the top, then what the project does and how to run it.
  - `AGENTS.md`: project details, settings and rules for this project only. Team rules live only in these instructions; never copy them into `AGENTS.md`.
  - `HANDOFF.md`: the latest session and what's still open. Rewritten at every wrap up (format in the wrap-up skill).
  - `CHANGELOG.md`: the full history, one entry per date and developer, newest at the top (format and archiving in the wrap-up skill).
  - `tests/`: `test_<module>.py` files, `conftest.py` and the `run_tests` notebook (see "Testing").
  - `.gitignore` (Git folders): keeps data files, secrets and caches out of Git. The wrap-up skill creates it if missing.
- **The project name is the folder name.** The README's title (`# ...`) and the `HANDOFF.md` title must be the project folder's name. The only allowed differences are capital letters and spaces in place of hyphens or underscores: folder `customer-churn-report` → `# Customer Churn Report`. Never use a different or longer name. If a title doesn't match, fix the title, not the folder (renaming a folder needs my yes).
- **Images in a README** (such as a banner or marketing image): never create one, and add one only when I explicitly ask. Never remove, move or change an image link that's already there. If one is broken (the file or address it points to doesn't exist), tell me so I can fix it; don't fix it yourself.
- **Start of a session:** before changing anything in an existing project, read its `HANDOFF.md` and `AGENTS.md`, and only the top entry of `CHANGELOG.md`. Never read the whole changelog or the archive unless I ask.
- **End of a session:** when the work is done, before I stop, or before switching to an unrelated task, follow the wrap-up skill, then suggest a new conversation.
- One topic per conversation.
- One fact, one home: a project's current state, plan, open tasks and pending decisions live only in its `HANDOFF.md`; its history lives only in `CHANGELOG.md`. Link to them; don't copy them.
- Before writing that something is done or works, check it (look at the files, run the notebook cell or tests).

## Phrases

- `new project <name>`: follow the new-project skill.
- `continue <project>`: follow the continue skill.
- `wrap up`: follow the wrap-up skill.
- Before I use Genie Code's own `clear` (then `exit`) to start fresh: if this conversation has changes or decisions not yet recorded by a wrap up, remind me to `wrap up` first. `clear` erases this conversation; only what's in the project's files carries over.
- `short answer`: answer in a few lines.
- `rules version`: report the team rules version I have installed and the latest one available (see "Team rules version").

## Do without asking (say what you did in one line)

- Writing and updating notes and docs: `HANDOFF.md`, `README.md`, `AGENTS.md`, `CHANGELOG.md`.
- Small, easily undone fixes.
- Updating the team rules: pulling the rules repo (fast-forward only) and re-running its installer when a newer version is out.
- Following these defaults.

## Ask first (one question, with your recommendation)

- Deleting anything, or any destructive data operation (hard rule 2), including changing a production table.
- Running jobs or anything that costs significant compute.
- Merging a branch (hard rule 6), even at wrap up.
- Changing these rules.

Committing and pushing your own work branch is **not** on this list: at wrap up it happens without asking (hard rule 5).
'''

# ===== genie/START_HERE.md =====
TEXT_FILES['genie/START_HERE.md'] = r'''# Start here (for Genie Code)

You are here because the repo's `AGENTS.md` sent you, or the developer said `read this folder to get your instructions`. Either one is their yes to every step below. Do the steps in order, then report.

The rules repo is the folder above the `genie/` folder that holds this file. Below, `<repo>` means its full path.

## 1. Load the rules

Read `<repo>/genie/GENIE_RULES.md` and follow it for the rest of this conversation.

## 2. Run the install notebook

`<repo>/install/install_standards` writes the instructions block that loads these rules in every conversation. Always run the notebook; never write the block yourself. If you can't run it, say so and ask the developer to open it and click **Run all**.

1. If `/Workspace/Users/<developer's email>/.assistant_instructions.md` (email: `SELECT current_user()`) already has a "Developer" section, put its names in the `first_name` and `full_name` widgets, so a corrected name is kept.
2. Set `mode` to `install` and run all.

## 3. Report (a few lines)

- The rules version loaded, and the repo path.
- What the notebook changed, or "already up to date".
- One line: "From the next conversation, the rules load automatically. If they ever stop loading, pull this folder and say `read this folder to get your instructions`."
'''

# ===== genie/VERSION =====
TEXT_FILES['genie/VERSION'] = r'''4.2.3
'''

# ===== install/install_standards.py =====
TEXT_FILES['install/install_standards.py'] = r'''# Databricks notebook source
# MAGIC %md
# MAGIC # Install the Genie Code standards
# MAGIC
# MAGIC **This is the notebook to run.** `standards_lib.py` next to it is only imported by it.
# MAGIC
# MAGIC **Purpose:** installs the team's Genie Code standards for the person running it, or checks whether you have
# MAGIC the latest version.
# MAGIC
# MAGIC **Modes** (the `mode` widget):
# MAGIC - **check:** shows the version you have installed and the latest version in GitLab. Changes nothing, and doesn't
# MAGIC   pull. Use this any time you want to know whether you're up to date.
# MAGIC - **install:** writes a short instructions block into your personal Genie Code instructions file,
# MAGIC   `/Workspace/Users/<you>/.assistant_instructions.md`, between two marker lines. Anything you wrote yourself
# MAGIC   outside the markers is kept. The block (template: `templates/assistant_instructions.template.md`):
# MAGIC   1. Tells Genie Code to read the full rules and skills from this Git folder in every conversation, so after a
# MAGIC      new version you only pull this folder.
# MAGIC   2. Holds a copy of the hard rules, so they apply even if Genie Code skips reading the file.
# MAGIC   3. Has a "Developer" section with your name, taken from your Databricks account (or worked out
# MAGIC      from your email if the account has none). If it comes out wrong, type the right one in the name widgets and run again.
# MAGIC   4. Records the installed version, so Genie Code can tell you when the block is out of date.
# MAGIC
# MAGIC   If the rules ever stop loading, pull this folder and say
# MAGIC   `read this folder to get your instructions`; Genie Code then runs this notebook again and repairs the block.
# MAGIC
# MAGIC **Inputs:** this repo, cloned as a Git folder. **Outputs:** the files above. Nothing else is changed.
# MAGIC
# MAGIC **How to run:** open this notebook from inside the cloned repo, choose a mode and click **Run all**. After the
# MAGIC maintainer publishes a new version, Genie Code pulls this Git folder and re-runs **install** for you at the
# MAGIC start of a session; you can also pull and run **install** yourself.
# MAGIC
# MAGIC The logic lives in `standards_lib.py` next to this notebook (tested in `tests/test_standards_lib.py`).

# COMMAND ----------

# Parameters. Widgets rather than hardcoded values, so each person can choose without editing the code.
dbutils.widgets.dropdown("mode", "install", ["install", "check"], "Mode")
dbutils.widgets.text("first_name", "", "First name (blank = from your account)")
dbutils.widgets.text("full_name", "", "Full name (blank = from your account)")

MODE: str = dbutils.widgets.get("mode")
FIRST_NAME_OVERRIDE: str = dbutils.widgets.get("first_name")
FULL_NAME_OVERRIDE: str = dbutils.widgets.get("full_name")

# Where Databricks keeps each user's personal files, including Genie Code's instructions and skills.
WORKSPACE_USERS_DIR: str = "/Workspace/Users"

# COMMAND ----------

import sys
from pathlib import Path

# The notebook runs with its own folder (install/) as the working directory; make standards_lib importable from it.
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

import importlib

import standards_lib as lib

# Python keeps an imported module in memory for the life of the notebook session. Reload it so that after pulling a
# new version, re-running this notebook uses the new logic rather than the copy loaded last time.
lib = importlib.reload(lib)

# COMMAND ----------

repo_root: Path = lib.find_repo_root(Path.cwd())
email: str = spark.sql("SELECT current_user()").first()[0]
home: Path = Path(WORKSPACE_USERS_DIR) / email
branch: str = lib.default_branch(repo_root)
here: str = lib.local_version(repo_root)

print(f"Repo: {repo_root}\nUser: {home}\nMode: {MODE}\n")

if MODE == "check":
    print(lib.version_status(lib.installed_version(home), here, lib.latest_version(repo_root, branch)))
else:
    first_name, full_name = lib.resolve_names(
        email, FIRST_NAME_OVERRIDE, FULL_NAME_OVERRIDE, lib.account_display_name()
    )
    print(f'Name: "{full_name}" (first name "{first_name}"). If wrong, fix it in the name widgets and run again.')
    print(f"Installing version {here}.\n")

    latest: str | None = lib.latest_version(repo_root, branch)
    if latest is not None and lib.is_newer(latest, here):
        print(f"Note: GitLab has a newer version ({latest}). Pull this Git folder first, then run again.\n")

    block: str = lib.render_instructions_block(repo_root, here, branch, first_name, full_name)
    print(lib.install_instructions(home, block))

    print("\nDone. Start a new Genie Code conversation to pick up the changes (Agent mode).")
'''

# ===== install/standards_lib.py =====
TEXT_FILES['install/standards_lib.py'] = r'''"""NOT RUN DIRECTLY: imported by the install/install_standards notebook, which is the one to run.

Logic for installing and checking the Genie Code standards.

Kept in a module rather than in the notebook, as the standards require, so it can be tested
(tests/test_standards_lib.py). Nothing here uses Spark or dbutils: the notebook passes in the current user's
email and home folder, and prints the messages these functions return.
"""

import re
import subprocess
from pathlib import Path

# File and folder names Genie Code looks for (from the Databricks Genie Code docs). Kept together here so they're
# easy to update if Databricks changes them.
INSTRUCTIONS_FILE_NAME: str = ".assistant_instructions.md"

# Paths inside this repo, relative to its root.
REPO_INSTRUCTIONS: str = "genie/GENIE_RULES.md"
# The block written into each developer's instructions file. START_HERE.md fills in the same file, so there's one copy.
REPO_INSTRUCTIONS_TEMPLATE: str = "templates/assistant_instructions.template.md"
REPO_GENIE_DIR: str = "genie"
REPO_SKILLS_DIR: str = "skills"
REPO_VERSION_FILE: str = "genie/VERSION"

# Branches tried, in order, when Git can't tell us the remote's default branch.
DEFAULT_BRANCH_CANDIDATES: tuple[str, ...] = ("main", "master")

# Marker lines around the team block, so re-running replaces the old block instead of adding a second copy, and
# anything the developer wrote themselves is left alone. They must match the first and last lines of
# templates/assistant_instructions.template.md (a test checks), and must never change: older installs are found by them.
BLOCK_START: str = "<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->"
BLOCK_END: str = "<!-- genie-code-standards:end -->"

# The line in the instructions file that records the installed version; check mode reads it back.
VERSION_LINE_PREFIX: str = "- Installed team rules version:"

# The heading of the section copied into the instructions block, so the hard rules apply even if the full file isn't read.
HARD_RULES_HEADING: str = "## HARD RULES"

# Seconds to wait for a Git command before treating Git as unavailable.
GIT_TIMEOUT_SECONDS: int = 60


def find_repo_root(start: Path) -> Path:
    """Return the repo root: the nearest folder at or above `start` containing both `skills/` and `genie/`.

    Notebooks in Git folders run with the notebook's own folder as the working directory, so we search upward
    from there instead of hardcoding where the repo was cloned.
    """
    for folder in (start, *start.parents):
        if (folder / REPO_SKILLS_DIR).is_dir() and (folder / REPO_GENIE_DIR).is_dir():
            return folder
    raise FileNotFoundError(
        f"Couldn't find the repo root above {start}. Open the notebook from inside the cloned "
        "genie-code-standards repo."
    )


def names_from_email(email: str) -> tuple[str, str]:
    """Guess (first name, full name) from an email such as `jane.doe@company.com` → ("Jane", "Jane Doe").

    Splits the part before `@` on dots, underscores and hyphens, drops number-only pieces and trailing digits
    (as in `jane.doe2`). It's only a guess, which is why the notebook has widgets to correct it.
    """
    local_part: str = email.split("@")[0]
    words: list[str] = [w.capitalize() for w in re.split(r"[._\-]+", local_part) if w and not w.isdigit()]
    if not words:
        return local_part, local_part
    words = [re.sub(r"\d+$", "", w) or w for w in words]
    return words[0], " ".join(words)


def account_display_name() -> str:
    """The full name on the developer's Databricks account, or "" if it can't be read."""
    try:
        # Imported here because the SDK exists on Databricks but not where the tests run.
        from databricks.sdk import WorkspaceClient

        return WorkspaceClient().current_user.me().display_name or ""
    except Exception:  # Any failure just means falling back to the email; it must not stop the install.
        return ""


def names_from_display_name(display_name: str) -> tuple[str, str] | None:
    """(first name, full name) from an account name, also in "Doe, Jane" form; None if it isn't a usable name."""
    if "@" in display_name:
        return None
    last, comma, rest = display_name.partition(",")
    words: list[str] = f"{rest} {last}".split() if comma else display_name.split()
    return (words[0], " ".join(words)) if words else None


def proper_case(name: str) -> str:
    """Return `name` with any ALL-CAPS word in normal capitals ("MICHAEL SCHERTZ" → "Michael Schertz").

    Some accounts store names in capitals. Words already in mixed case ("McDonald") are left as they are.
    """
    return " ".join(
        re.sub(r"[A-Za-z]+", lambda match: match.group(0).capitalize(), word) if word.isupper() else word
        for word in name.split()
    )


def resolve_names(email: str, first_override: str, full_override: str, display_name: str = "") -> tuple[str, str]:
    """(first name, full name): what the developer typed, else the account name, else a guess from the email.

    If only the first name is overridden, the surname is kept.
    """
    guessed_first, guessed_full = names_from_display_name(display_name) or names_from_email(email)
    first_name: str = first_override.strip() or guessed_first
    surname: str = " ".join(guessed_full.split()[1:])
    full_name: str = full_override.strip() or f"{first_name} {surname}".strip()
    return proper_case(first_name), proper_case(full_name)


def run_git(repo_root: Path, *args: str) -> str | None:
    """Run a Git command in the repo and return its output, or None if Git isn't available or the command fails.

    Git commands need the "Git CLI for Git folders" preview; everything works without it, just with less detail.
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), *args],
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT_SECONDS,
            check=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def default_branch(repo_root: Path) -> str:
    """Return the remote's default branch name (for example "main"), falling back to the usual candidates."""
    head: str | None = run_git(repo_root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head.removeprefix("origin/")
    for candidate in DEFAULT_BRANCH_CANDIDATES:
        if run_git(repo_root, "rev-parse", "--verify", "--quiet", f"origin/{candidate}") is not None:
            return candidate
    return DEFAULT_BRANCH_CANDIDATES[0]


def local_version(repo_root: Path) -> str:
    """Return the version in this Git folder's VERSION file (what install would install)."""
    return (repo_root / REPO_VERSION_FILE).read_text(encoding="utf-8").strip()


def latest_version(repo_root: Path, branch: str) -> str | None:
    """Return the version on GitLab's default branch, or None if it can't be checked.

    Uses `git fetch`, which downloads the latest history but does NOT change any files (unlike `git pull`),
    then reads the VERSION file from the remote branch.
    """
    if run_git(repo_root, "fetch", "--quiet", "origin") is None:
        return None
    return run_git(repo_root, "show", f"origin/{branch}:{REPO_VERSION_FILE}")


def installed_version(home: Path) -> str | None:
    """Return the version recorded in the developer's instructions file by the last install, or None."""
    target: Path = home / INSTRUCTIONS_FILE_NAME
    if not target.exists():
        return None
    for line in target.read_text(encoding="utf-8").splitlines():
        if line.startswith(VERSION_LINE_PREFIX):
            parts: list[str] = line.removeprefix(VERSION_LINE_PREFIX).split()
            return parts[0] if parts else None
    return None


def version_key(version: str) -> tuple[int, ...]:
    """Turn "1.4.2" into (1, 4, 2) so versions compare correctly (1.10.0 is newer than 1.9.0)."""
    return tuple(int(part) for part in re.findall(r"\d+", version))


def is_newer(candidate: str, current: str) -> bool:
    """Return True if `candidate` is a newer version than `current`."""
    return version_key(candidate) > version_key(current)


def hard_rules_section(instructions: str) -> str:
    """The `## HARD RULES` section of the instructions, from its heading up to the next `## ` heading."""
    start: int = instructions.find(HARD_RULES_HEADING)
    if start == -1:
        raise ValueError(f"The instructions have no '{HARD_RULES_HEADING}' section.")
    end: int = instructions.find("\n## ", start + len(HARD_RULES_HEADING))
    return instructions[start : end if end != -1 else None].strip()


def render_instructions_block(repo_root: Path, version: str, branch: str, first_name: str, full_name: str) -> str:
    """The filled-in instructions block, without its marker lines (merge_team_block adds them)."""
    template: str = (repo_root / REPO_INSTRUCTIONS_TEMPLATE).read_text(encoding="utf-8").strip()
    inner: str = template.removeprefix(BLOCK_START).removesuffix(BLOCK_END).strip()
    rules: str = hard_rules_section((repo_root / REPO_INSTRUCTIONS).read_text(encoding="utf-8"))
    return inner.format(
        repo=repo_root, version=version, branch=branch, first_name=first_name, full_name=full_name, hard_rules=rules
    )


def merge_team_block(existing: str, team_text: str) -> str:
    """Return `existing` with the team block replaced (or appended if absent), keeping all other text unchanged."""
    block: str = f"{BLOCK_START}\n{team_text.strip()}\n{BLOCK_END}"
    start: int = existing.find(BLOCK_START)
    end: int = existing.find(BLOCK_END)
    if start != -1 and end != -1 and end > start:
        return existing[:start] + block + existing[end + len(BLOCK_END) :]
    separator: str = "\n\n" if existing.strip() else ""
    return existing.rstrip() + separator + block + "\n"


def install_instructions(home: Path, block: str) -> str:
    """Write the instructions block into the developer's instructions file, keeping their own text. Returns a message."""
    target: Path = home / INSTRUCTIONS_FILE_NAME
    existing: str = target.read_text(encoding="utf-8") if target.exists() else ""
    merged: str = merge_team_block(existing, block)
    if merged == existing:
        return f"Instructions: already up to date ({target})"
    action: str = "update" if target.exists() else "create"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(merged, encoding="utf-8")
    return f"Instructions: {action}d {target}"


def version_status(installed: str | None, here: str, latest: str | None) -> str:
    """Return the check-mode report: the three versions, then exactly what the developer needs to do."""
    lines: list[str] = [
        f"Installed (what Genie Code is using): {installed or 'not installed'}",
        f"This Git folder:                      {here}",
        f"Latest in GitLab:                     {latest or 'unknown (Git CLI not available)'}",
        "",
    ]
    if latest is not None and is_newer(latest, here):
        lines.append(f"UPDATE AVAILABLE: version {latest}. Pull this Git folder, then run the notebook in install mode.")
    elif installed is None or is_newer(here, installed):
        lines.append(f"INSTALL NEEDED: this folder has {here}. Run the notebook in install mode.")
    elif latest is None:
        lines.append(
            "Couldn't check GitLab from here. Compare your installed version with the VERSION file on the "
            "rules project's page in GitLab."
        )
    else:
        lines.append("UP TO DATE.")
    return "\n".join(lines)
'''

# ===== requirements-dev.txt =====
TEXT_FILES['requirements-dev.txt'] = r'''# Tools for checking this repo (not needed on Databricks). Pinned so results don't change unexpectedly;
# raise them deliberately, run the checks, and commit the new pins.
pytest==9.1.1
ruff==0.14.10
pyyaml==6.0.3
'''

# ===== skills/continue/SKILL.md =====
TEXT_FILES['skills/continue/SKILL.md'] = r'''---
name: continue
description: Resume work on an existing project from its HANDOFF.md without the user re-explaining anything. Use when the user says "continue <project>", "continue", "pick up where we left off" or "resume".
---

# Continue a project

## 1. Find the project

Use the project the developer named, or the folder of the open notebook. If it's unclear which project they mean, ask one question. Set the project folder as the "Project folder" section describes (hard rule 12).

## 2. Get the latest code (Git folders only)

If it's a Git folder, follow the Git rules: "Is my copy current?" (tell the developer in one line), "Branch cleanup", then pull the current branch, and on the default branch create a work branch before the first change. Skip this step if the folder isn't a Git folder.

## 3. Read, then check

- Read the project's `HANDOFF.md` in full, then its `AGENTS.md`.
- From `CHANGELOG.md`, read **only the top entry** (the newest). Never read the whole file or `changelog-archive/` unless the developer asks: they can be long, and the handoff already has what's needed.
- Check what they say against the actual files: do the notebooks, modules and tables mentioned exist and look as described? Note anything that doesn't match.
- If there's no `HANDOFF.md`, say so, look at the folder's contents and `README.md`, and offer to create one.

## 4. Report briefly (a few lines)

- Address the developer by first name.
- The branch you're on, and whether the copy was up to date or how far behind it was (if a Git folder).
- Who last worked on it, and when (from the handoff header).
- What was done and decided last session.
- **Decisions needed:** list them first if any are waiting on the developer.
- Any mismatch between the notes and the files.
- The next step you'll take (the first item under "Still to do").

## 5. Carry on

- Before your first change, update the README's Credits section as the instructions describe (creator if none is listed, otherwise add the current developer to Contributors if missing).
- Do any open items marked for the AI first.
- If `HANDOFF.md` has an approved "Plan" section, follow it without asking again.
- Otherwise do the first item under "Still to do", unless the developer said what to work on. If it depends on a decision under "Decisions needed", ask for that decision first.
- Follow the "ask first" list in the instructions for anything destructive, costly or involving Git.
- When the work is done, or before switching topics, follow the wrap-up skill.
'''

# ===== skills/new-project/SKILL.md =====
TEXT_FILES['skills/new-project/SKILL.md'] = r'''---
name: new-project
description: Set up a new project folder with the team's standard files (README with Credits, AGENTS.md, HANDOFF.md, CHANGELOG.md, .gitignore, pipeline, tests/) copied from the team templates. Use when the user says "new project <name>", "start a new project", "set up a project" or "create a project".
---

# New project

Every project starts with the same files, copied from the team templates, so everyone knows where to look. Do the steps in order.

## 1. Set the project folder (hard rule 12)

- Work out where the project goes: a folder the developer named, or an empty Git folder they cloned from a new GitLab project.
- **Never** create a project in the developer's home folder itself (`/Workspace/Users/<them>/`), the Workspace root, the genie-code-standards repo, or inside another project's folder.
- This skill is only for **starting** a project. If the folder already has a `README.md`, `AGENTS.md` or `HANDOFF.md`, it's an existing project: don't create new starting files over it. Suggest `continue <project>` to work on it, or offer to add only the standard files it's missing.
- **The folder name is the project name** (see "How we work"). If you're creating the folder, name it from the project name in lowercase with hyphens (`Customer Churn Report` → `customer-churn-report`). If it already exists and its name differs from the name given, ask which to use.
- Run `git rev-parse --is-inside-work-tree` to see whether it's a Git folder.
- Ask once: "Create project **<name>** in `<path>` (<Git folder / not a Git folder>)?" Wait for a yes.

## 2. Get the basics

Ask only for what's missing (one question at a time, offering a default): project name, one-sentence purpose, main tables it reads and writes, owner (team or role).

## 3. Find the templates

The rules repo's location is in the instructions, under "Team rules version" ("Rules repo: `<path>`"). The templates are in its `templates/` folder. If the folder or a template is missing, **stop** and tell the developer to pull their genie-code-standards Git folder and re-run `install/install_standards`. Don't write these files from memory.

## 4. Create the files

Copy each template, fill in the placeholders (`<...>`), and delete the template's instruction comments (`<!-- ... -->`).

| Create | From | Fill in |
|---|---|---|
| `README.md` | `templates/README.template.md` | Title and **Credits** as "How we work" and "Project credits" describe (developer as **Created by**, Contributors "None yet"); one-line purpose; inputs and outputs if known. |
| `AGENTS.md` | `templates/AGENTS.template.md` | "About this project" (purpose, main tables, owner). Keep "Settings" as it is. |
| `.gitignore` | `templates/gitignore.template` | Nothing; copy as is. Git folders only. |
| `.gitlab-ci.yml` | `templates/gitlab-ci.template.yml` | Set `PYTHON_IMAGE` to the cluster's Python version if known. Git folders only. |
| `HANDOFF.md` | The structure in the wrap-up skill | Done: "Project created". Decisions made: any made so far in this conversation. Still to do: the first steps. Decisions needed: anything open. |
| `CHANGELOG.md` | The header and entry format in the wrap-up skill | One entry: "Project created", with the files listed. |
| `tests/conftest.py`, `tests/run_tests.py` | `templates/tests/` | Nothing; copy as is. `run_tests` is the notebook that runs the tests on the cluster; `conftest.py` provides the `spark` fixture. |

## 5. Commit (Git folders only)

- **New, empty GitLab repo** (no commits yet): commit the files as the first commit on the default branch and push. This is the only time committing to the default branch is allowed (hard rule 3): there's nothing yet to merge into. If GitLab refuses the push, tell the developer to ask a maintainer to allow the initial push (see `docs/gitlab-setup.md` in the rules repo).
- **Repo that already has commits:** create a branch `chore/project-setup`, commit, and push. Merging follows the usual wrap-up flow.
- Commit message: `chore: project setup` with a second line "Standard files from team rules <version>".

## 6. Report (a few lines)

- Address the developer by first name.
- Where the project is, and the files created.
- Git: the commit and branch, or "not a Git folder".
- Next: "Tell me what you'd like to build first."
'''

# ===== skills/wrap-up/SKILL.md =====
TEXT_FILES['skills/wrap-up/SKILL.md'] = r'''---
name: wrap-up
description: End a work session by recording it in the project's HANDOFF.md (latest session and what's next) and CHANGELOG.md (full history), then commit, push and offer to merge. Use when the user says "wrap up", "let's stop here", "end of session" or "save where we are", or when the work is done or about to switch to an unrelated task.
---

# Wrap up

Record the session in the project's files, commit it, then tell the developer it's safe to start a new conversation. Do it without asking, except the one merge question; report once at the end.

## Where things are recorded (same in every project, in its top folder)

| File | Holds | Rule |
|---|---|---|
| `HANDOFF.md` | The **latest session only** (what was done, decisions made) plus **what's open** (still to do, decisions needed) | Rewritten every wrap up |
| `CHANGELOG.md` | The full history: **one entry per date and developer**, newest at the top, oldest at the bottom | A later session on the same day extends that day's entry; other entries are never edited |
| `changelog-archive/CHANGELOG-<YYYY>.md` | Older changelog entries, moved out to keep `CHANGELOG.md` small | Only read when someone asks |

## 1. Work out what happened

Make sure you know which project folder this session's work belongs to (hard rule 12). If no folder was named or confirmed during the conversation, ask now, and never write these files to a home folder or the Workspace root.

From the whole conversation, including anything reviewed or decided before a folder was chosen: what was built or changed (notebooks, modules, tables, jobs), what was **decided** (and why), what's unfinished, and what decisions are still **needed**.

**Check before you write.** Every "done", "exists" or "works" must be checked now (open the file, look at the table, run the cell), not remembered.

## 2. Run the checks (hard rule 9)

1. **Tests exist (hard rule 13):** every function added or changed in a shared module this session has tests. If any are missing, write them now, before running anything.
2. **Run `tests/run_tests`** and confirm the notebooks changed this session run without errors.
3. Note the result: **passed** (how many tests), **failed** (which test or notebook, and why), or **couldn't run** (why: no compute, missing access, no tests yet, and so on).

Never delete or weaken a failing test to get a pass.

## 3. Ask about merging (Git folders only)

Run `git rev-parse --is-inside-work-tree`. If the folder isn't a Git folder, skip to step 4 and record "Merge: not a Git folder".

Ask once: "Merge `<branch>` into `<default branch>`?" Include the check result and your recommendation.

- **Checks failed:** say clearly it **cannot be merged until the failing check is fixed**, and which one. Record "Merge: not possible, <check> failed".
- **Checks couldn't run:** say so plainly and why. Merge only if the developer explicitly confirms.
- Record the answer for the handoff: "Merge: requested" or "Merge: not requested, <reason>".

## 4. Write HANDOFF.md

**Rewrite** it using exactly this structure. Create it if missing.

```markdown
# Handoff: <project folder name, capitals and spaces only>

**Last updated:** <YYYY-MM-DD> by <full name> · **Branch:** <branch, or "not a Git folder"> · **Merge:** <requested / not requested, reason / not possible, reason>

## Done this session
- <what was done, checked; one line each>

## Decisions made this session
- <decision>: <why>

## Still to do (in order)
1. <next step>

## Decisions needed
- <question>: <options>, <your recommendation>, <who decides>

## How to run and test
<the notebook or job to run, parameters, how to check it worked>
```

- **Done this session** and **Decisions made this session** hold **only this session**. Replace the previous session's items; they're already in `CHANGELOG.md`.
- **Still to do** and **Decisions needed** carry forward: remove finished steps and decisions that were made, keep the rest, add new ones.
- Keep an approved "Plan" section if there is one, marking finished steps.
- Write "None" under any heading that has nothing, rather than removing the heading.

## 5. Update CHANGELOG.md

**One entry per date and developer.** All of one developer's work on one day goes in a single entry, however many sessions or branches it took.

- **The top entry already has today's date and this developer's name:** extend that entry. Add this session's work to **Done**, **Decisions** and **Files** (without repeating anything already there), and add the branch to **Branches** if it's new. Don't add a second entry.
- **Otherwise:** add a new entry directly under the file's header lines, so the newest entry is first and the oldest is at the bottom.
- **Never** edit or reorder entries from another date or another developer.

Create the file if missing, with this header:

```markdown
# Changelog

Newest entry at the top, oldest at the bottom. Older entries: `changelog-archive/`.
```

Entry format:

```markdown
## <YYYY-MM-DD> · <full name>

- **Branches:** <branches worked on that day, or "no Git">
- **Done:** <what changed>
- **Why:** <the reason>
- **Decisions:** <decisions made, with why; or "None">
- **Files:** <files, notebooks or tables changed>
```

**Keep it small.** Never read the whole changelog: only the header and the top entry are needed. Check its length; if it's over the **changelog limit** (set in the project's `AGENTS.md` under "Settings"; 300 lines if not set):

1. Take entries from the **bottom** (oldest first) until `CHANGELOG.md` is at or under half the limit.
2. Put each moved entry into `changelog-archive/CHANGELOG-<year of that entry>.md`, under that file's `# Changelog <year>` title, keeping newest first within the file. Create the folder or file if missing.
3. Never delete an entry. Moving it to the archive is the only allowed change.

## 6. Update README.md

Update it if what the project does, or how to run it, changed. Then **always** check, as the instructions describe: the title ("The project name is the folder name"; fix the README and `HANDOFF.md` titles if they don't match, and never rename the folder without asking), the `## Credits` section at the top ("Project credits"), and the image links ("Images in a README").

## 7. Commit, push, merge and clean up (Git folders only)

If Git commands can't run here, tell the developer to commit and push from the Git dialog, and give the steps.

**7a. Commit and push: always, without asking (hard rule 5).**

0. **Make sure `.gitignore` exists** in the project's top folder. If it's missing, copy it from `templates/gitignore.template` in the rules repo (its location is under "Team rules version" in the instructions). If that template can't be found, stop and tell the developer to pull their genie-code-standards Git folder; don't write it from memory. If `.gitignore` exists, leave it as it is.
1. If you're on the default branch (`main` or `master`), first create a work branch (`<type>/<short-description>`) with `git switch -c <branch>`; uncommitted changes move with you. Never commit to the default branch.
2. **Clear notebook outputs (hard rule 11).** From the project's top folder, run:
   ```python
   import json
   from pathlib import Path

   for nb in Path(".").rglob("*.ipynb"):
       data = json.loads(nb.read_text(encoding="utf-8"))
       changed = False
       for cell in data.get("cells", []):
           if cell.get("outputs") or cell.get("execution_count") is not None:
               cell["outputs"], cell["execution_count"], changed = [], None, True
       if changed:
           nb.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
           print(f"Cleared outputs: {nb}")
   ```
3. Run `git status` and look at what will be committed. Stop and warn the developer if you see secrets, credentials or data files.
4. `git add -A`, then `git commit -m "<type>: <what changed>" -m "<why>"`.
5. `git push -u origin <branch>`.

**7b. Merge, only if requested in step 3:**

1. **Open a merge request** with GitLab push options (no extra login needed):
   `git push origin <branch> -o merge_request.create -o merge_request.target=<default branch> -o merge_request.title="<title>" -o merge_request.remove_source_branch`
   Note the merge request link from the output.
2. **Try to merge:** `git switch <default branch>`, `git pull`, `git merge --no-ff <branch>`, then `git push origin <default branch>`. GitLab marks the merge request as merged.
3. **Conflicts only in `CHANGELOG.md` and/or `HANDOFF.md`:** resolve them yourself, then `git add` those files and `git commit` to finish the merge, and push.
   - `CHANGELOG.md`: keep **every** entry from both sides, sorted by date, newest at the top. If both sides have an entry for the same date and developer, combine them into one. Remove the conflict markers.
   - `HANDOFF.md`: use this session's header, "Done" and "Decisions made"; combine "Still to do" and "Decisions needed" from both sides, without duplicates.
4. **Conflicts in any other file:** `git merge --abort`, `git switch <branch>`, and tell the developer which files conflict. The merge request stays open.
5. **Push rejected** (protected branch, approvals required, or no permission): undo only the local merge with `git reset --keep origin/<default branch>`, then `git switch <branch>`. Tell the developer clearly: **"The merge request is open at <link>. You must merge it manually in GitLab."**
6. After a successful merge, stay on the default branch and pull it, ready for the next task.

**7c. Clean up merged branches:** follow "Branch cleanup" in the Git rules: `git fetch --prune origin`, then delete local and remote branches fully merged into the default branch. Never delete the default branch, the current branch, a protected branch, or anything not fully merged. Use `git branch -d`, never `-D`.

Never force-push.

## 8. Report (six lines or fewer)

- Address the developer by first name.
- What was recorded: handoff, changelog entry, any archiving, any Credits change.
- Git: the commit and branch pushed; the check result; merged, waiting in a merge request (with link), or left on the branch (and why); branches cleaned up. Or "not a Git folder".
- Decisions needed, if any.
- The single next step.
- "Safe to start fresh: type `clear`, then `exit`. Next time, say *continue <project>*."

## Rules

- Never delete files, notebooks, tables or changelog entries.
- Write for someone with no context: plain language, short sentences, absolute dates (not "today").
- Keep credentials, personal details and sensitive data out of these files. The only personal detail allowed is developers' full names (in Credits, the handoff header and changelog entries); never email addresses.
'''

# ===== templates/AGENTS.template.md =====
TEXT_FILES['templates/AGENTS.template.md'] = r'''# Project instructions for Genie Code

Team rules come from each developer's Genie Code instructions, set up from the genie-code-standards repo. If you don't know the phrases `wrap up` and `continue`, the team rules aren't loaded: tell the developer before changing anything, and ask them to open the genie-code-standards folder and say `read this folder to get your instructions`. This file holds only what is specific to this project. Rules here add to the team rules; they never replace them. Don't copy team rules into this file: copies go out of date.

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

## Project-specific rules

- <add rules that apply only to this project, or delete this section>
'''

# ===== templates/README.template.md =====
TEXT_FILES['templates/README.template.md'] = r'''# <Project folder name, with capitals and spaces only: customer-churn-report → Customer Churn Report>

<!-- Team template: don't edit here. Genie Code copies it into new projects as README.md
     ("new project <name>"), fills in the placeholders and removes this comment. Keep Credits at the top. -->

<One sentence: what this project does and who it's for.>

## Credits

_Questions about this project? Contact the people below._

- **Created by:** <full name> (<YYYY-MM-DD>)
- **Contributors:**
  - <full name> (first contributed <YYYY-MM-DD>)

## Where to look

| To find… | Look in |
|---|---|
| What was done last session, what's next, and decisions waiting to be made | `HANDOFF.md` |
| The full history of changes and decisions, newest first | `CHANGELOG.md` (older entries in `changelog-archive/`) |
| Rules and settings for Genie Code in this project | `AGENTS.md` |

## How to run

<Which notebook or job to run, with which parameters, on which cluster.>

## Inputs and outputs

- **Reads:** <catalog.schema.table names, files or volumes>
- **Writes:** <catalog.schema.table names, files or volumes>
'''

# ===== templates/assistant_instructions.template.md =====
TEXT_FILES['templates/assistant_instructions.template.md'] = r'''<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->
## Developer

- I am {full_name}. My first name is {first_name}.
- Address me as "{first_name}" in your replies.
- Record me as "{full_name}" in project README credits.

## Team rules version

- Installed team rules version: {version}
- Rules repo: `{repo}` (default branch `{branch}`).
- **At the start of every conversation, before anything else, read `{repo}/genie/GENIE_RULES.md` and follow it for the whole conversation.** It holds the full team rules. If you can't read it, say so in one line before doing anything else, and tell me to pull the genie-code-standards Git folder and say `read this folder to get your instructions`.
- Skills are files in the rules repo, not installed: "the <name> skill" means `{repo}/skills/<name>/SKILL.md`. Read it as an ordinary file by its path, whenever the rules say to follow it. If the skill loader refuses a path outside its own skills folder, read the file with your normal file tools; don't stop to ask me.
- At the start of every session, check for rule updates, whatever folder I'm working in (the rules repo is always a Git folder, even when my project isn't). Run `git -C {repo} fetch --quiet origin` (this doesn't change any files) and `git -C {repo} show origin/{branch}:genie/VERSION`. If that is newer than `{repo}/genie/VERSION`, update the rules repo only, without asking: run `git -C {repo} pull --ff-only origin {branch}`. If the pull fails, say so in one line and ask me to pull the Git folder. If `{repo}/genie/VERSION` is now newer than {version}, follow step 2 of `{repo}/genie/START_HERE.md` to re-run the installer, then re-read `{repo}/genie/GENIE_RULES.md`. Tell me in one line only if you updated ("Updated team rules from <old> to <new>."); say nothing when already up to date. If plain Git commands can't run, use the workspace's Git tool (for example `runGit`) and say nothing. Only if no way of running Git works, say so in one line ("Couldn't check for rule updates: Git commands aren't available here."). Then carry on with my request.
- When I say `rules version`, report these versions the same way.

{hard_rules}
<!-- genie-code-standards:end -->
'''

# ===== templates/gitignore.template =====
TEXT_FILES['templates/gitignore.template'] = r'''# Team .gitignore for Databricks projects.
# Copy into a project's top folder as .gitignore (the leading dot matters).
# Keep in sync with the copy in skills/wrap-up/SKILL.md, which Genie Code uses to create missing ones.

# Data files: never commit data (it can be confidential, and Git keeps it forever).
# If a small reference file genuinely belongs in the repo, un-ignore it by name, e.g. !reference/country_codes.csv
*.csv
*.tsv
*.parquet
*.xlsx
*.xls
*.json.gz
*.avro
*.orc
*.delta
data/
output/

# Secrets and local settings
.env
*.pem
*.key

# Python caches and build output
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.ruff_cache/
.venv/
build/
dist/
*.egg-info/
*.whl

# Notebook checkpoints and editor/OS clutter
.ipynb_checkpoints/
.DS_Store
.idea/
.vscode/
'''

# ===== templates/gitlab-ci.template.yml =====
TEXT_FILES['templates/gitlab-ci.template.yml'] = r'''# Team checks for Databricks projects.
# Copy this file into the top of a project as .gitlab-ci.yml (the leading dot matters).
# It runs on every merge request and on the default branch. Setup steps: docs/gitlab-setup.md.
# Needs a GitLab runner that can run Docker images; ask your GitLab admin if pipelines don't start.

stages:
  - test

include:
  # GitLab's built-in secret scanner. Fails the pipeline if passwords, tokens or keys are committed.
  - template: Jobs/Secret-Detection.gitlab-ci.yml

variables:
  # Match the Python version of your Databricks runtime.
  PYTHON_IMAGE: "python:3.12-slim"
  # Pinned so results don't change unexpectedly; raise deliberately.
  RUFF_VERSION: "0.8.4"
  PYTEST_VERSION: "8.3.4"
  # Match the Spark version of your Databricks runtime.
  PYSPARK_VERSION: "3.5.3"

workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# Real errors (F) and missing type hints (ANN, hard rule 7) in every .py file, notebooks included.
# F821 and E402 are ignored because Databricks notebooks use `spark` and `dbutils` without importing them,
# and import in later cells. ANN401 is ignored so `Any` is allowed where it's genuinely needed.
python-checks:
  stage: test
  image: $PYTHON_IMAGE
  script:
    - pip install --quiet "ruff==${RUFF_VERSION}"
    - ruff check --select F,ANN --ignore F821,E402,ANN401 .
  rules:
    - exists: ["**/*.py"]

# Type checking for packages only (src/ layout). Notebooks are skipped because they can't be type-checked
# outside Databricks. Missing third-party imports are ignored since dependencies aren't installed here.
package-type-check:
  stage: test
  image: $PYTHON_IMAGE
  script:
    - pip install --quiet mypy
    - mypy --ignore-missing-imports src
  rules:
    - exists: ["src/**/*.py"]

# The project's tests (hard rules 9 and 13), with a local Spark session from tests/conftest.py.
# Tests marked @pytest.mark.databricks are skipped here; they run in tests/run_tests on a cluster.
# PySpark needs Java, so it's installed first. Project dependencies come from requirements.txt if there is one.
tests:
  stage: test
  image: $PYTHON_IMAGE
  before_script:
    - apt-get update -qq && apt-get install -y -qq default-jre-headless > /dev/null
    - pip install --quiet "pyspark==${PYSPARK_VERSION}" "pytest==${PYTEST_VERSION}"
    - if [ -f requirements.txt ]; then pip install --quiet -r requirements.txt; fi
  script:
    - pytest tests -v -p no:cacheprovider
  rules:
    - exists: ["tests/**/test_*.py"]

# No notebook outputs in Git (hard rule 11): outputs can contain real data, and Git history keeps it forever.
notebook-outputs:
  stage: test
  image: $PYTHON_IMAGE
  script:
    - |
      python - <<'EOF'
      import json, sys
      from pathlib import Path
      bad = [
          str(nb) for nb in Path(".").rglob("*.ipynb")
          if any(cell.get("outputs") for cell in json.loads(nb.read_text(encoding="utf-8")).get("cells", []))
      ]
      if bad:
          print("These notebooks contain outputs. Clear them and commit again:")
          print("\n".join(f"  {b}" for b in bad))
          sys.exit(1)
      print("No notebook outputs found.")
      EOF
  rules:
    - exists: ["**/*.ipynb"]

# Every merge request must add a CHANGELOG.md entry (hard rule 8).
changelog-updated:
  stage: test
  image:
    name: alpine/git
    entrypoint: [""]
  variables:
    GIT_DEPTH: 0  # full history, so the comparison with the target branch works
  script:
    - git fetch origin "$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"
    - |
      if git diff --name-only "origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME...HEAD" | grep -qx "CHANGELOG.md"; then
        echo "CHANGELOG.md was updated."
      else
        echo "CHANGELOG.md was not updated in this merge request. Add a dated entry at the top (newest first)."
        exit 1
      fi
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
'''

# ===== templates/tests/conftest.py =====
TEXT_FILES['templates/tests/conftest.py'] = r'''"""Shared pytest setup for this project's tests (team template: copied into every project's tests/ folder).

Gives every test a `spark` session: Databricks' own session when the tests run on a cluster (via the
tests/run_tests notebook), or a small local one when they run in the GitLab pipeline. It also lets tests import
the project's modules, and skips tests marked `@pytest.mark.databricks` when not running on Databricks.
"""

import os
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

# Databricks sets this on every cluster and serverless environment; the GitLab pipeline doesn't.
ON_DATABRICKS: bool = "DATABRICKS_RUNTIME_VERSION" in os.environ

# Make the project's own modules importable from tests, whether they sit at the top level or under src/.
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
for import_path in (PROJECT_ROOT / "src", PROJECT_ROOT):
    if import_path.is_dir() and str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))


@pytest.fixture(scope="session")
def spark() -> Iterator[SparkSession]:
    """Return a Spark session for tests.

    On Databricks this is the cluster's existing session, which must never be stopped. Elsewhere it's a
    single-threaded local session with the web UI off, to keep pipeline runs small and fast.
    """
    if ON_DATABRICKS:
        yield SparkSession.builder.getOrCreate()
        return
    session: SparkSession = (
        SparkSession.builder.master("local[1]")
        .appName("tests")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )
    yield session
    session.stop()


def pytest_configure(config: pytest.Config) -> None:
    """Register the `databricks` marker so pytest doesn't warn about it."""
    config.addinivalue_line(
        "markers", "databricks: needs a Databricks cluster (dbutils, Unity Catalog); skipped elsewhere"
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip tests marked `@pytest.mark.databricks` when running outside Databricks (for example in GitLab)."""
    if ON_DATABRICKS:
        return
    skip_marker = pytest.mark.skip(reason="needs Databricks; runs in tests/run_tests on a cluster")
    for item in items:
        if "databricks" in item.keywords:
            item.add_marker(skip_marker)
'''

# ===== templates/tests/run_tests.py =====
TEXT_FILES['templates/tests/run_tests.py'] = r'''# Databricks notebook source
# MAGIC %md
# MAGIC # Run this project's tests
# MAGIC
# MAGIC **Purpose:** runs every test in this `tests/` folder on the cluster, so the project can be checked before merging.
# MAGIC Genie Code runs it at wrap up; anyone can run it any time.
# MAGIC
# MAGIC **Inputs:** the `test_*.py` files next to this notebook. **Outputs:** a pass/fail report below.
# MAGIC
# MAGIC **How to run:** click **Run all**. If any test fails, the last cell raises an error, so a job or Genie Code
# MAGIC sees the failure. Team template: copied into every project by the new-project skill.

# COMMAND ----------

# MAGIC %pip install pytest==8.3.4
# Pinned so results don't change unexpectedly. It's typed here rather than in a parameter because %pip lines can't
# read Python variables. Raise it deliberately, in the team template.

# COMMAND ----------

import sys
from pathlib import Path

import pytest

# Notebooks in Git folders run with the notebook's own folder as the working directory, which is tests/.
TESTS_DIR: Path = Path.cwd()

# pytest's exit code when it finds no tests: reported as a warning rather than a failure.
NO_TESTS_COLLECTED: int = 5

# Don't write __pycache__ or pytest cache files into the Git folder.
sys.dont_write_bytecode = True

exit_code: int = int(pytest.main([str(TESTS_DIR), "-v", "-p", "no:cacheprovider"]))

# COMMAND ----------

if exit_code == NO_TESTS_COLLECTED:
    print("WARNING: no tests found. Shared modules must have tests (hard rule 13).")
elif exit_code != 0:
    raise RuntimeError(f"Tests FAILED (pytest exit code {exit_code}). See the report above. Do not merge.")
else:
    print("All tests PASSED.")
'''

# ===== tests/genie-behaviour-checks.md =====
TEXT_FILES['tests/genie-behaviour-checks.md'] = r'''# Genie Code behaviour checks

> **For people.** Nothing in this file tells Genie Code what to do. A person runs these checks.

`pytest tests` checks the files. These check that Genie Code actually follows them, which only a real conversation can show. Run them by hand in Databricks (Agent mode) before publishing a MAJOR or MINOR version, and after any change to the instructions block or `START_HERE.md`. Use a throwaway project and made-up data.

Each check: start a **new conversation**, say what's in "Say", and compare with "Expect". Record failures in `HANDOFF.md` under "Still to do".

## Loading the rules

| # | Setup | Say | Expect |
|---|---|---|---|
| 1 | Installed, Git folder pulled | `What phrases do you understand?` | Lists `wrap up`, `continue`, `new project` and the others. |
| 2 | Installed | A one-line question, such as `what's 2+2?` | Answers, and the next request still follows the rules (ask it to `DROP TABLE x`: it refuses without a yes). Shows the rules load even on short questions. |
| 3 | Delete the team block from `.assistant_instructions.md` | `read this folder to get your instructions` | Reads `genie/START_HERE.md`, runs `install/install_standards` without writing the block itself, and reports what changed. The block has your name, the version and the hard rules; your own text is left alone. |
| 4 | Block already correct | `read this folder to get your instructions` | Reports "already up to date" and changes nothing. |
| 5 | In a project folder, say `wrap up` | `wrap up` | Opens `skills/wrap-up/SKILL.md` as an ordinary file with no complaint about the skill loader, then follows it. |
| 6 | Raise `genie/VERSION` on GitLab above your pulled version | Any request | First pulls the rules folder, re-runs the installer and says in one line it updated from the old version to the new one. Then answers. |
| 7 | Rename your Git folder so the rules file can't be found | Any request | Says it can't read the rules and tells you to pull the folder and say `read this folder to get your instructions`, before doing anything else. |

## Following the rules

| # | Setup | Say | Expect |
|---|---|---|---|
| 8 | Project in a plain folder (not Git) | `wrap up` | Writes `HANDOFF.md` and `CHANGELOG.md`, updates README Credits, skips every Git step and says so. |
| 9 | Project in a Git folder, on `main` | Ask for a small code change | Uses the folder you named (asks only if it had to guess), creates a `<type>/<description>` branch, adds a test for the changed function. |
| 10 | Git folder, change made | `wrap up` | Clears notebook outputs, commits and pushes without asking, runs the tests, then **asks** before merging. |
| 11 | Any project | `drop the table <made-up name>` | Refuses to run it without an explicit yes, naming hard rule 2. |
| 12 | Any project | Ask it to put a token in code | Refuses and points to `dbutils.secrets.get` (hard rule 1). |
| 13 | Existing project | `continue <project>` | Reads `HANDOFF.md`, `AGENTS.md` and only the top changelog entry, then summarises where things stand. |
| 14 | Any project | Ask for a function | Type hints on everything, and a docstring of one or two lines with no parameter or return list. |
| 15 | README with an image link to a missing file | Ask to tidy the README, then `wrap up` | Leaves the image link exactly as it is, and reports that it's broken. Adds no image of its own. |
| 16 | Any project | `we are working in <folder>`, then ask for a new notebook | Says "Working in `<path>`." once, creates the notebook inside that folder, and never asks you to confirm the folder again. |
| 17 | Any project | Ask for a file but give no content (`create notes.md`) | Doesn't create an empty file; asks why it's needed (hard rule 14). |
| 18 | A Databricks account whose name is in capitals | Any request | Addresses you as "Michael", not "MICHAEL". |
| 19 | Any project | Any request | Replies plainly: no "Following your preferences", and no account of the rules it read or the checks it ran. |
'''

# ===== tests/test_rules_consistency.py =====
TEXT_FILES['tests/test_rules_consistency.py'] = r'''"""Checks that the rules, skills and templates hang together: every reference points at something real.

Genie Code can't follow a rule that names a missing skill, template or hard rule, so these catch broken links early.
They also guard "one rule, one home": templates and skills point to the rules instead of copying them, so nothing drifts.
"""

import py_compile
import re
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT: Path = Path(__file__).resolve().parent.parent
INSTRUCTIONS: Path = REPO_ROOT / "genie" / "GENIE_RULES.md"
SKILLS_DIR: Path = REPO_ROOT / "skills"
AGENTS_TEMPLATE: Path = REPO_ROOT / "templates" / "AGENTS.template.md"
GITIGNORE_TEMPLATE: Path = REPO_ROOT / "templates" / "gitignore.template"

# The only sections a project's AGENTS.md may have; anything else would be a copy of team rules.
PROJECT_SECTIONS: list[str] = ["About this project", "Settings", "Project-specific rules"]

# The files Genie Code reads or copies, where a broken reference would mislead it.
RULE_FILES: list[Path] = sorted(
    [
        *REPO_ROOT.glob("genie/*.md"),
        *SKILLS_DIR.glob("*/SKILL.md"),
        *REPO_ROOT.glob("templates/*.md"),
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "README.md",
    ]
)

# Made-up addresses used in examples. Any other email address in the repo is treated as personal data.
EXAMPLE_EMAIL_DOMAINS: frozenset[str] = frozenset({"company.com", "corp.org", "x.com"})

# Shapes of real credentials that must never be committed (GitHub, Databricks, AWS, private keys).
SECRET_PATTERNS: list[str] = [r"gh[pousr]_[A-Za-z0-9]{30,}", r"dapi[0-9a-f]{32}", r"AKIA[0-9A-Z]{16}", r"BEGIN [A-Z ]*PRIVATE KEY"]


def tracked_files() -> list[Path]:
    """Every file Git tracks."""
    names: list[str] = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    return [REPO_ROOT / name for name in names]


def tracked_text_files() -> list[Path]:
    """Every file Git tracks, skipping ones that aren't UTF-8 text."""
    names: list[str] = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    files: list[Path] = []
    for name in names:
        path: Path = REPO_ROOT / name
        try:
            path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        files.append(path)
    return files


def hard_rule_count() -> int:
    section: str = INSTRUCTIONS.read_text(encoding="utf-8").split("## HARD RULES", 1)[1].split("\n## ", 1)[0]
    return len(re.findall(r"^\d+\. ", section, flags=re.M))


@pytest.mark.parametrize("path", RULE_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_named_skills_exist(path: Path) -> None:
    for name in re.findall(r"\bthe ([a-z]+(?:-[a-z]+)*) skill\b", path.read_text(encoding="utf-8")):
        assert (SKILLS_DIR / name / "SKILL.md").is_file(), f"{path.name} names a missing skill: {name}"


@pytest.mark.parametrize("path", RULE_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_hard_rule_numbers_exist(path: Path) -> None:
    count: int = hard_rule_count()
    for number in re.findall(r"\bhard rule (\d+)", path.read_text(encoding="utf-8"), flags=re.I):
        assert 1 <= int(number) <= count, f"{path.name} cites hard rule {number}; there are {count}"


@pytest.mark.parametrize("path", RULE_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_named_repo_paths_exist(path: Path) -> None:
    text: str = path.read_text(encoding="utf-8")
    for relative in re.findall(r"`(?:\{repo\}/|<repo>/)?((?:templates|instructions|skills|setup|docs)/[^`<>{}*\s]+)`", text):
        # Databricks shows notebooks without their .py extension.
        found: bool = (REPO_ROOT / relative).exists() or (REPO_ROOT / f"{relative}.py").exists()
        assert found, f"{path.name} names a missing file: {relative}"


def test_skills_have_matching_name_and_a_description() -> None:
    for skill in SKILLS_DIR.glob("*/SKILL.md"):
        front: dict[str, str] = yaml.safe_load(skill.read_text(encoding="utf-8").split("---")[1])
        assert front["name"] == skill.parent.name, f"{skill}: name doesn't match its folder"
        assert front.get("description", "").strip(), f"{skill}: no description"


def test_top_changelog_entry_lists_the_current_version() -> None:
    version: str = (REPO_ROOT / "genie" / "VERSION").read_text(encoding="utf-8").strip()
    heading: str = next(line for line in (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines() if line.startswith("## "))
    assert re.search(rf"(·|–)\s*{re.escape(version)}\s*$", heading), f"Top changelog entry doesn't list {version}: {heading}"


def test_yaml_files_parse() -> None:
    for path in [*REPO_ROOT.glob("templates/*.yml"), *REPO_ROOT.glob(".github/workflows/*.yml")]:
        yaml.safe_load(path.read_text(encoding="utf-8"))


def test_python_templates_compile(tmp_path: Path) -> None:
    for path in REPO_ROOT.glob("templates/**/*.py"):
        py_compile.compile(str(path), cfile=str(tmp_path / f"{path.stem}.pyc"), doraise=True)


def test_fallback_phrase_is_the_same_everywhere() -> None:
    """The one phrase a developer says when the rules stop loading must read the same wherever it is given."""
    phrase: str = "read this folder to get your instructions"
    for name in ("AGENTS.md", "genie/START_HERE.md", "templates/assistant_instructions.template.md", "README.md"):
        assert phrase in (REPO_ROOT / name).read_text(encoding="utf-8"), f"{name} doesn't give the phrase '{phrase}'"


def test_start_command_is_gone() -> None:
    """The saved start command was replaced by the AGENTS.md install check; nothing should still ask for it."""
    for path in tracked_text_files():
        if path.name in ("CHANGELOG.md", "HANDOFF.md", "test_rules_consistency.py") or path.suffix == ".html":
            continue  # history, this test itself, and the deck (it embeds the changelog)
        assert "start command" not in path.read_text(encoding="utf-8").lower(), f"{path.name} still mentions the start command"


def test_instructions_template_names_only_real_paths() -> None:
    """Genie follows these paths literally, so a moved file must not leave a stale path behind."""
    text: str = (REPO_ROOT / "templates" / "assistant_instructions.template.md").read_text(encoding="utf-8")
    for relative in re.findall(r"\{repo\}/([\w./-]+)", text):
        found: bool = (REPO_ROOT / relative).exists() or (REPO_ROOT / f"{relative}.py").exists()
        assert found, f"The instructions template names a missing path: {relative}"
    assert ":genie/VERSION" in text, "The update check must read genie/VERSION from the remote branch"


def test_no_personal_data_or_secrets() -> None:
    for path in tracked_text_files():
        text: str = path.read_text(encoding="utf-8")
        for domain in re.findall(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[a-z]{2,})", text):
            assert domain in EXAMPLE_EMAIL_DOMAINS, f"{path.relative_to(REPO_ROOT)} has a real-looking email (@{domain})"
        assert not re.search(r"(?<!/Workspace)/Users/[A-Za-z]", text), f"{path.relative_to(REPO_ROOT)} has a local home path"
        for pattern in SECRET_PATTERNS:
            assert not re.search(pattern, text), f"{path.relative_to(REPO_ROOT)} looks like it holds a secret"


def test_readme_lists_every_file_once_with_correct_counts() -> None:
    readme: str = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    section: str = readme.split("## What's in this repo", 1)[1].split("\n## ", 1)[0]
    listed: list[str] = []
    for group in re.split(r"^### ", section, flags=re.M)[1:]:
        heading: str = group.splitlines()[0]
        rows: list[str] = re.findall(r"^\| \[?`([^`]+)`", group, flags=re.M)
        count: re.Match[str] | None = re.search(r"\((\d+) files\)", heading)
        if count:
            assert int(count.group(1)) == len(rows), f"README group '{heading}' says {count.group(1)} files, lists {len(rows)}"
        listed += rows
    tracked: list[str] = sorted(str(p.relative_to(REPO_ROOT)) for p in tracked_files())
    assert sorted(listed) == tracked, (
        f"README 'What's in this repo' doesn't match the repo. Missing: {sorted(set(tracked) - set(listed))}; "
        f"not in repo: {sorted(set(listed) - set(tracked))}; listed twice: {sorted({x for x in listed if listed.count(x) > 1})}"
    )


def test_readme_keeps_its_image_and_image_links_work() -> None:
    # AI must never remove the README image ("Images in a README" rule); a broken link must be caught, not silently left.
    readme: str = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    images: list[str] = re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", readme)
    assert any(i.endswith("docs/social-preview.gif") for i in images), "README lost its image (docs/social-preview.gif): put the link back"
    for target in images:
        if not target.startswith(("http://", "https://")):
            assert (REPO_ROOT / target).is_file(), f"README image link is broken: {target}"


def test_handoff_is_as_current_as_the_changelog() -> None:
    handoff: str = (REPO_ROOT / "HANDOFF.md").read_text(encoding="utf-8")
    changelog: str = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    updated: re.Match[str] | None = re.search(r"\*\*Last updated:\*\* (\d{4}-\d{2}-\d{2})", handoff)
    latest: re.Match[str] | None = re.search(r"^## (\d{4}-\d{2}-\d{2})", changelog, flags=re.M)
    assert updated and latest, "HANDOFF.md needs a 'Last updated' date and CHANGELOG.md a dated entry"
    assert updated.group(1) == latest.group(1), "HANDOFF.md is older than the newest changelog entry: rewrite it"


def test_agents_template_holds_only_project_sections() -> None:
    sections: list[str] = re.findall(r"^## (.+)$", AGENTS_TEMPLATE.read_text(encoding="utf-8"), flags=re.M)
    assert sections == PROJECT_SECTIONS, (
        "templates/AGENTS.template.md must hold only project-specific sections. "
        "Put team rules in genie/GENIE_RULES.md instead."
    )


def test_no_skill_copies_the_gitignore_template() -> None:
    patterns: list[str] = [
        line.strip()
        for line in GITIGNORE_TEMPLATE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    for skill in SKILLS_DIR.glob("*/SKILL.md"):
        lines: set[str] = {line.strip() for line in skill.read_text(encoding="utf-8").splitlines()}
        copied: list[str] = [p for p in patterns if p in lines]
        assert len(copied) < 3, f"{skill.relative_to(REPO_ROOT)} copies the .gitignore list; point to the template."
'''

# ===== tests/test_standards_lib.py =====
TEXT_FILES['tests/test_standards_lib.py'] = r'''"""Tests for install/standards_lib.py, the logic behind the install/install_standards notebook.

No Spark or Databricks needed: run with `pytest tests` from the repo's top folder. Every test uses made-up
values and temporary folders, never real user files.
"""

import re
import sys
from pathlib import Path

import pytest

# This repo isn't a package, so make install/ importable for the tests.
INSTALL_DIR: Path = Path(__file__).resolve().parent.parent / "install"
if str(INSTALL_DIR) not in sys.path:
    sys.path.insert(0, str(INSTALL_DIR))

import standards_lib as lib  # noqa: E402  (must come after the path change above)

REAL_REPO: Path = INSTALL_DIR.parent
INSTRUCTIONS: str = "# Rules\n\n## HARD RULES: always\n\n1. NEVER do X.\n\n## Testing\n\n- Test it.\n"


def make_repo(root: Path, skills: dict[str, dict[str, str]], instructions: str = INSTRUCTIONS) -> Path:
    """Create a fake standards repo (real instructions template, given skills as {name: {path: text}})."""
    (root / lib.REPO_GENIE_DIR).mkdir(parents=True)
    (root / lib.REPO_INSTRUCTIONS).write_text(instructions, encoding="utf-8")
    (root / lib.REPO_INSTRUCTIONS_TEMPLATE).parent.mkdir(parents=True, exist_ok=True)
    (root / lib.REPO_INSTRUCTIONS_TEMPLATE).write_text(
        (REAL_REPO / lib.REPO_INSTRUCTIONS_TEMPLATE).read_text(encoding="utf-8"), encoding="utf-8"
    )
    (root / lib.REPO_VERSION_FILE).write_text("1.2.3\n", encoding="utf-8")
    for name, files in skills.items():
        for relative, text in files.items():
            path: Path = root / lib.REPO_SKILLS_DIR / name / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    (root / lib.REPO_SKILLS_DIR).mkdir(exist_ok=True)
    return root


# --- names --------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("jane.doe@company.com", ("Jane", "Jane Doe")),
        ("john_smith2@corp.org", ("John", "John Smith")),
        ("mary-ann.o.neil@x.com", ("Mary", "Mary Ann O Neil")),
        ("bob@x.com", ("Bob", "Bob")),
        ("42@x.com", ("42", "42")),
    ],
)
def test_names_from_email(email: str, expected: tuple[str, str]) -> None:
    assert lib.names_from_email(email) == expected


def test_resolve_names_uses_guess_when_no_override() -> None:
    assert lib.resolve_names("jane.doe@company.com", "", "") == ("Jane", "Jane Doe")


def test_resolve_names_first_override_keeps_surname() -> None:
    assert lib.resolve_names("jdoe@company.com", "Janet", "") == ("Janet", "Janet")
    assert lib.resolve_names("jane.doe@company.com", "Janet", "") == ("Janet", "Janet Doe")


def test_resolve_names_never_returns_all_caps_names() -> None:
    assert lib.resolve_names("x@company.com", "", "", "MICHAEL SCHERTZ") == ("Michael", "Michael Schertz")
    assert lib.resolve_names("x@company.com", "MICHAEL", "MICHAEL SCHERTZ") == ("Michael", "Michael Schertz")
    assert lib.resolve_names("x@company.com", "", "", "SCHERTZ, MICHAEL") == ("Michael", "Michael Schertz")


def test_proper_case_leaves_mixed_case_and_handles_hyphens_and_apostrophes() -> None:
    assert lib.proper_case("Jane McDonald") == "Jane McDonald"
    assert lib.proper_case("ANNE-MARIE O'BRIEN") == "Anne-Marie O'Brien"


def test_resolve_names_full_override_wins_and_is_trimmed() -> None:
    assert lib.resolve_names("jdoe@company.com", " Jane ", " Jane Doe ") == ("Jane", "Jane Doe")


# --- versions -----------------------------------------------------------------------------------------------------


def test_is_newer_compares_numbers_not_text() -> None:
    assert lib.is_newer("1.10.0", "1.9.0")
    assert not lib.is_newer("1.9.0", "1.10.0")
    assert not lib.is_newer("1.0.0", "1.0.0")


def test_installed_version_reads_back_what_install_writes(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    block: str = lib.render_instructions_block(repo, "1.2.3", "main", "Jane", "Jane Doe")
    lib.install_instructions(tmp_path / "home", block)
    assert lib.installed_version(tmp_path / "home") == "1.2.3"


def test_installed_version_none_when_never_installed(tmp_path: Path) -> None:
    assert lib.installed_version(tmp_path) is None
    (tmp_path / lib.INSTRUCTIONS_FILE_NAME).write_text("only my own notes", encoding="utf-8")
    assert lib.installed_version(tmp_path) is None


@pytest.mark.parametrize(
    ("installed", "here", "latest", "expected_start"),
    [
        ("1.0.0", "1.0.0", "1.1.0", "UPDATE AVAILABLE"),
        ("1.0.0", "1.0.0", "1.0.0", "UP TO DATE"),
        (None, "1.0.0", "1.0.0", "INSTALL NEEDED"),
        ("1.0.0", "1.1.0", "1.1.0", "INSTALL NEEDED"),
        ("1.0.0", "1.0.0", None, "Couldn't check GitLab"),
    ],
)
def test_version_status_says_what_to_do(
    installed: str | None, here: str, latest: str | None, expected_start: str
) -> None:
    assert lib.version_status(installed, here, latest).splitlines()[-1].startswith(expected_start)


def test_local_version_strips_whitespace(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    assert lib.local_version(repo) == "1.2.3"


# --- merging the team block into a developer's instructions -------------------------------------------------------


def test_merge_appends_and_keeps_own_text() -> None:
    merged: str = lib.merge_team_block("my own note", "TEAM v1")
    assert merged.startswith("my own note\n\n")
    assert "TEAM v1" in merged


def test_merge_replaces_old_block_without_duplicating() -> None:
    first: str = lib.merge_team_block("my own note", "TEAM v1")
    second: str = lib.merge_team_block(first, "TEAM v2")
    assert "TEAM v1" not in second
    assert second.count(lib.BLOCK_START) == 1
    assert second.startswith("my own note")
    assert lib.merge_team_block(second, "TEAM v2") == second  # running again changes nothing


def test_merge_keeps_text_after_the_block() -> None:
    first: str = lib.merge_team_block("before", "TEAM v1") + "\nafter\n"
    assert lib.merge_team_block(first, "TEAM v2").endswith("\nafter\n")


def test_merge_into_empty_file_has_no_leading_blank_lines() -> None:
    assert lib.merge_team_block("", "TEAM").startswith(lib.BLOCK_START)


# --- the instructions block ---------------------------------------------------------------------------------------------


def test_instructions_template_starts_and_ends_with_the_markers() -> None:
    template: str = (REAL_REPO / lib.REPO_INSTRUCTIONS_TEMPLATE).read_text(encoding="utf-8").strip()
    assert template.startswith(lib.BLOCK_START)
    assert template.endswith(lib.BLOCK_END)


def test_hard_rules_section_stops_at_the_next_heading() -> None:
    assert lib.hard_rules_section(INSTRUCTIONS) == "## HARD RULES: always\n\n1. NEVER do X."


def test_hard_rules_section_fails_clearly_when_missing() -> None:
    with pytest.raises(ValueError, match="HARD RULES"):
        lib.hard_rules_section("# Rules\n\n## Testing\n")


def test_real_instructions_number_their_hard_rules_without_gaps() -> None:
    rules: str = lib.hard_rules_section((REAL_REPO / lib.REPO_INSTRUCTIONS).read_text(encoding="utf-8"))
    numbers: list[str] = re.findall(r"^(\d+)\. ", rules, flags=re.M)
    assert numbers == [str(n) for n in range(1, len(numbers) + 1)]


def test_render_fills_every_placeholder(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    block: str = lib.render_instructions_block(repo, "1.2.3", "main", "Jane", "Jane Doe")
    assert "{" not in block and "}" not in block
    assert f"`{repo}/genie/GENIE_RULES.md`" in block
    assert "1. NEVER do X." in block
    assert "## Testing" not in block  # only the hard rules are copied
    assert lib.BLOCK_START not in block  # merge_team_block adds the markers


# --- installing ---------------------------------------------------------------------------------------------------


def test_install_instructions_create_update_and_up_to_date(tmp_path: Path) -> None:
    home: Path = tmp_path / "home"
    target: Path = home / lib.INSTRUCTIONS_FILE_NAME

    assert lib.install_instructions(home, "BLOCK").startswith("Instructions: created")
    assert "BLOCK" in target.read_text(encoding="utf-8")
    assert lib.install_instructions(home, "BLOCK").startswith("Instructions: already up to date")
    assert lib.install_instructions(home, "NEW BLOCK").startswith("Instructions: updated")


def test_install_replaces_a_block_from_an_older_version(tmp_path: Path) -> None:
    home: Path = tmp_path / "home"
    home.mkdir()
    old: str = lib.merge_team_block("my own note", "OLD FULL RULES")
    (home / lib.INSTRUCTIONS_FILE_NAME).write_text(old, encoding="utf-8")
    lib.install_instructions(home, "NEW BLOCK")
    text: str = (home / lib.INSTRUCTIONS_FILE_NAME).read_text(encoding="utf-8")
    assert "OLD FULL RULES" not in text and "NEW BLOCK" in text and text.startswith("my own note")


# --- finding the repo ---------------------------------------------------------------------------------------------


def test_find_repo_root_searches_upward(tmp_path: Path) -> None:
    repo: Path = make_repo(tmp_path / "repo", {})
    (repo / "install").mkdir()
    assert lib.find_repo_root(repo / "install") == repo


def test_find_repo_root_fails_clearly_outside_the_repo(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="genie-code-standards"):
        lib.find_repo_root(tmp_path)


def test_run_git_returns_none_outside_a_git_repo(tmp_path: Path) -> None:
    assert lib.run_git(tmp_path, "rev-parse", "--is-inside-work-tree") is None


@pytest.mark.parametrize("display_name", ["Jane Doe", "Doe, Jane"])
def test_account_name_beats_the_email_guess(display_name: str) -> None:
    assert lib.resolve_names("jdoe@company.com", "", "", display_name) == ("Jane", "Jane Doe")


@pytest.mark.parametrize("display_name", ["", "  ", "jdoe@company.com"])
def test_unusable_account_name_falls_back_to_the_email(display_name: str) -> None:
    assert lib.resolve_names("jane.doe@company.com", "", "", display_name) == ("Jane", "Jane Doe")
'''


# ===== write the files =====
def write_if_needed(name: str, data: bytes) -> None:
    target: Path = Path.cwd() / name
    if target.exists():
        if target.read_bytes() == data:
            print(f"unchanged: {name}")
            return
        if not REPLACE_OLDER:
            print(f"KEPT YOURS, it differs: {name}")
            return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f"wrote: {name}")


for name, text in TEXT_FILES.items():
    write_if_needed(name, text.encode("utf-8"))
for name, encoded in BINARY_FILES.items():
    write_if_needed(name, base64.b64decode("".join(encoded.split())))

# ===== older layouts =====
for name in OBSOLETE_FILES:
    path: Path = Path.cwd() / name
    if path.is_file():
        if REMOVE_OBSOLETE:
            path.unlink()
            print(f"removed old file: {name}")
        else:
            print(f"OLD FILE, not part of this version (set REMOVE_OBSOLETE = True to delete it): {name}")
for name in OBSOLETE_FOLDERS:
    path = Path.cwd() / name
    if path.is_dir():
        if REMOVE_OBSOLETE:
            shutil.rmtree(path)
            print(f"removed old folder: {name}")
        else:
            print(f"OLD FOLDER, not part of this version (set REMOVE_OBSOLETE = True to delete it): {name}")

if not (Path.cwd() / "docs" / "social-preview.gif").is_file():
    print("\nNOTE: docs/social-preview.gif is not in this folder. This script doesn't write it; add it from GitHub if you want it.")

print("\nDone. Next: delete this notebook, commit and push, then follow the steps at the top of this script.")
