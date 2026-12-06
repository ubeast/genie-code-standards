# Genie Code Standards

**Our team playbook for Genie Code.** A playbook of rules, skills and templates that makes our AI assistant follow the team's development process: documented, tested and handed over the same way every time.

It isn't an AI agent (Genie Code is the agent, and Databricks runs it). It's the set of instructions that tells the agent how our team works. **New here? [▶ View the slides](https://ubeast.github.io/genie-code-standards/why-genie-code-standards.html)**: what it is, why we use it, and the real files it writes. (Offline or at work, open `docs/why-genie-code-standards.html` in a browser, or show it in a Databricks notebook with `displayHTML`.)

## Credits

_Questions about these rules? Contact the people below._

- **Created by:** Michael Schertz (2026-12-05)
- **Contributors:**
  - _none yet_

## Quick start (once per developer, about 5 minutes; no daily setup)

1. **Get the files** into your own user folder in Databricks, either way:
   - **Git folder (recommended):** Workspace → your user folder → Create → Git folder, with this repo's URL. Updating is then a pull, and Genie Code tells you when a newer version is out.
   - **Regular folder (no Git):** download this repo as a ZIP from GitHub, unzip it, and import the files into a folder named `genie-code-standards`. Everything works the same; to update, replace the files with the new version. The automatic "newer version available" check needs Git, so check the `VERSION` file on GitHub now and then.
2. **Install:** open `setup/install_standards` and click **Run all**.
   - It writes a short pointer block into your personal Genie Code instructions file, between two marker lines. Anything you wrote yourself is kept. The block tells Genie Code to read the full rules and skills from your genie-code-standards folder in every conversation, and holds a copy of the hard rules so they always apply.
   - Nothing is copied, so after a new version you only update that folder (a pull, if it's a Git folder).
   - Your name is worked out from your Databricks email (`jane.doe@company.com` → Jane Doe). Genie Code uses it to call you by your first name and to credit you in projects. If it comes out wrong, type your name in the `first_name` and `full_name` widgets and run again.
   - To preview first, set the `dry_run` widget to `true`.
   - **Save the start command it prints**: `genie read the development instructions: /Workspace/Users/<you>/genie-code-standards/START_HERE.md`. Saying it to Genie Code loads the rules and repairs the pointer block, so it fixes things if your `.assistant` folder was changed. It also works instead of running the notebook.
3. **Check it works:** start a new Genie Code conversation and ask "What phrases do you understand?" It should list `brief:`, `go`, `wrap up` and the others.
4. **Start projects with Genie Code:** say `new project <name>`. It confirms the folder, then creates the standard files from the templates: README with Credits, `AGENTS.md`, `HANDOFF.md`, `CHANGELOG.md`, `.gitignore`, the pipeline and `tests/`. For an existing project that lacks them, ask Genie Code to add the standard files.

## Every day

You don't need to tell Genie Code to read the standards. The pointer block in your personal instructions, which Genie Code loads automatically at the start of **every** conversation, tells it to read them from your genie-code-standards folder. Use Agent mode. Just start with what you want to do:

| You want to… | Say |
|---|---|
| Start a new project | `new project <name>` |
| Work on an existing project | `continue <project>` |
| Build something | `brief:` + the template, or `interview me` |
| Finish for now, or start fresh | `wrap up`, then Genie Code's own `clear`, then `exit`. Always wrap up first: `clear` erases the conversation, and only what's in the project's files carries over. |
| Check your rules version | `rules version` |
| Rules not loading (Genie Code doesn't know `wrap up`, or your `.assistant` folder changed) | Your start command: `genie read the development instructions: <path to START_HERE.md>` |

## Versions and staying up to date

The rules have a version number in the `VERSION` file, for example `1.4.0`. The **maintainer** sets it. A new version is **published** when the maintainer merges a rules change into `main`, with `VERSION` raised in the same merge request. The top entry of `CHANGELOG.md` says what changed, and which versions were published that day.

**Do I have the latest version?** Any of these works, none of them pulls or changes your files:

| Way | How |
|---|---|
| Ask Genie Code | Say `rules version`. It reports what you have installed and the latest in GitLab. |
| Automatic | At the start of each session, Genie Code checks and tells you if a newer version is out. |
| Setup notebook | Open `setup/install_standards`, set `mode` to **check**, and Run all. It shows installed, this folder, and latest. |
| GitLab | Open this project in GitLab and look at the `VERSION` file. Compare with what the setup notebook or Genie Code says you have. |

The first three need the Git CLI (see `docs/gitlab-setup.md`, step 5). They use `git fetch`, which looks at GitLab without changing your files, unlike `git pull`.

**When a new version is out, every developer must update:** pull your genie-code-standards Git folder (or, without Git, replace its files with the new version). That's all for the rules and skills, which are read from the folder. If Genie Code then says your rules block is out of date (the hard rules or the block itself changed), say your start command or run the setup notebook in **install** mode.

## Is my project copy current?

Projects don't have version numbers; "current" means your copy matches GitLab. At the start of every session (`continue <project>`), Genie Code runs `git fetch` (which changes no files) and tells you whether you're **up to date** or **behind by N commits**, and who made the latest change. If your work branch has fallen behind `main`, it offers to bring it up to date. The project's `HANDOFF.md` header also shows who last worked on it, and when.

## Project folder

Genie Code always confirms which folder it's working in before changing any file ("Working in `<path>`. OK?"), and never creates project files in your home folder, the Workspace root or this rules repo. Reviewing code and making decisions needs no folder. When you then point Genie Code at a project, those decisions are recorded in that project's handoff and changelog at wrap up.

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

| Path | What it is | Where it ends up |
|---|---|---|
| `instructions/genie-instructions.md` | The team's hard rules, coding rules, way of working and phrases: the one home for every team rule | Read from your genie-code-standards folder in every conversation |
| `instructions/pointer-block.md` | The block setup (or the start command) writes into your personal instructions: where to read the rules, your name, the version and the hard rules | Your personal instructions, filled in |
| `START_HERE.md` | What Genie Code does when you say the start command: load the rules and repair the pointer block | Stays here |
| `skills/wrap-up/` | End a session: handoff, changelog, credits, commit, merge, cleanup. Defines the exact `HANDOFF.md` and changelog formats. | Read from your genie-code-standards folder when needed (not copied) |
| `skills/continue/` | Resume a project from its `HANDOFF.md` | Read from your genie-code-standards folder when needed (not copied) |
| `skills/new-project/` | Set up a new project with all the standard files | Read from your genie-code-standards folder when needed (not copied) |
| `skills/create-package/` | Turn notebook code into an installable Python package | Read from your genie-code-standards folder when needed (not copied) |
| `templates/AGENTS.template.md` | Project details, settings and project-only rules | Copied into each new project as `AGENTS.md` by Genie Code |
| `templates/README.template.md` | Starting README, Credits at the top | Copied into each new project as `README.md` by Genie Code |
| `templates/gitlab-ci.template.yml` | Pipeline that checks every merge request | Copied into each new project as `.gitlab-ci.yml` by Genie Code |
| `templates/gitignore.template` | Keeps data, secrets and caches out of Git | Copied into each new project as `.gitignore` by Genie Code (also added at wrap up if missing) |
| `templates/tests/` | `conftest.py` (the `spark` fixture) and the `run_tests` notebook | Copied into each new project's `tests/` folder by Genie Code |
| `VERSION` | The current rules version | Stays here; recorded in your instructions at install |
| [`docs/why-genie-code-standards.html`](https://ubeast.github.io/genie-code-standards/why-genie-code-standards.html) (opens the slides; GitHub's own file view shows only the source) | The pitch: what this does for you and why the team uses it, as a slide deck with an interactive route map. Start here if you're new. Open it in a browser, or in a Databricks notebook cell run `displayHTML(open("<path to repo>/docs/why-genie-code-standards.html").read())`. | Stays here |
| [`docs/index.html`](https://ubeast.github.io/genie-code-standards/), `docs/.nojekyll` | Make GitHub Pages open the slides at the site's main address and serve `docs/` as plain files | Stays here |
| `docs/embed_files.py` | Copies this repo's real `README.md`, `HANDOFF.md` and `CHANGELOG.md` into the pitch deck, so people can open them there. Run it after changing those files; a test fails if you forget. | Stays here |
| `docs/gitlab-setup.md` | Step-by-step GitLab and Databricks settings that enforce the rules | Stays here |
| `setup/install_standards` | The installer notebook (thin: widgets and calls) | Stays here |
| `setup/standards_setup.py` | The installer's logic, kept in a module so it can be tested | Stays here |
| `tests/` | Tests for the installer's logic, the deck's copied files, the one-home rule and that every reference in the rules points at something real. Run with `pytest tests`; no Spark needed. `tests/genie-behaviour-checks.md` lists the by-hand checks of Genie Code itself | Stays here |
| `requirements-dev.txt` | Pinned versions of the tools that check this repo (pytest, ruff) | Stays here |
| `.github/workflows/checks.yml` | Runs the lint and tests on every push and pull request on GitHub | Stays here |
| `LICENSE` | MIT licence | Stays here; keep it with any copy |
| `AGENTS.md` | Rules for Genie Code when editing this repo | Stays here |
| `HANDOFF.md` | Where this repo stands, what's next, decisions needed | Stays here |
| `CHANGELOG.md` | History of rule changes, newest first | Stays here |

**Don't edit anything in this repo directly**, templates included. Copy a template into your project and edit the copy there. Changes to the rules or templates themselves go through the maintainer as a merge request, and are published as a new version.

## How we work (short version)

- Start a project with `new project <name>`. Start a session with `continue <project>`. End it with `wrap up`, then `clear` and `exit`.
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

- Work on a branch and open a merge request; the maintainer reviews it. The checks (lint and `pytest tests`, with tools from `requirements-dev.txt`) must pass before merging.
- Keep rules short and plain-English: fewer, clearer rules are followed more reliably.
- One rule, one home: change a team rule only in `instructions/genie-instructions.md`. Skills and templates point to it rather than repeating it, so there is nothing to keep in step.
- Raise `VERSION`: MAJOR (`2.0.0`) when developers must change how they work, MINOR (`1.1.0`) for new rules or skills, PATCH (`1.0.1`) for wording fixes.
- Record it in `CHANGELOG.md`: one entry per date and person, listing the versions published that day. A second change on the same day extends that entry.
- Optional: tag the merge commit in GitLab (`v1.1.0`) so it shows under the project's tags.
- Never add credentials, real table names, workspace URLs or personal details.

## Good to know

- **Use Agent mode.** Genie Code reads the rules and skills from your genie-code-standards folder, which needs Agent mode.
- **Git or no Git.** The standards folder and your projects can each be a Git folder or a regular folder. Without Git, everything works except the Git steps (branches, commits, merges, version checks), which Genie Code skips and says so.
- **Team rules need the pointer block.** A project's `AGENTS.md` holds only project details. Each developer gets the team rules once they run setup or say the start command; no admin is needed. The pipeline still checks every merge request either way.
- **Admin option:** a workspace admin could install the instructions and skills workspace-wide, so nobody needs to run setup. This repo is ready for that.
- **Not yet tested:** file locations follow the Databricks Genie Code docs as of December 2026. If Genie Code doesn't pick something up, check those docs first. Whether Genie Code reads the rules file in every conversation (including one-line questions) must be confirmed in the pilot; `tests/genie-behaviour-checks.md` lists the checks.
- **Credits and handoffs rely on Genie Code following instructions.** Check them during merge request review.

## License

MIT (see `LICENSE`). Anyone may use, change and share this, including inside their own Databricks workspace, as long as the licence and copyright notice stay with every copy.
