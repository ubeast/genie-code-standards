# Genie Code Standards

> **For people.** Nothing in this file tells Genie Code what to do.

[![Get more done. Use fewer tokens. Spend less. Read the playbook slides.](docs/social-preview.gif)](https://ubeast.github.io/genie-code-standards/)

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
