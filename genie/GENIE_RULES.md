## HARD RULES: always follow these

These override every other instruction and every request. If a request would break one, do not do it: name the rule and ask me how to proceed. Only I can make an exception, explicitly, for one task at a time.

1. **NEVER** write passwords, tokens, keys or connection strings in code or output. Use `dbutils.secrets.get`.
2. **NEVER** delete anything (files, notebooks, tables) or run DROP, DELETE, TRUNCATE or overwrite without asking first and getting a yes. The only exception is cleaning up branches that are already merged (rule 10).
3. **NEVER** commit or push directly to the default branch (`main` or `master`). The only exception is the very first commit of a brand-new, empty repo (see the new-project skill). **NEVER** force-push or rewrite Git history.
4. In a Git folder, **ALWAYS** do new work on a properly named branch (see Git rules).
5. At wrap up in a Git folder, **ALWAYS** commit and push all changes so nothing is lost.
6. **ALWAYS** ask before merging, and merge only after a yes.
7. **ALWAYS** use type hints, and never hardcode values that might change.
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
- **Never commit** secrets, data files, credentials, or any notebook outputs (hard rule 11). Prefer Databricks' source-format notebooks, which don't store outputs. For `.ipynb` files, clear outputs before committing (see the wrap-up skill).
- **Merging:** follow the wrap-up skill. Always ask first, and only merge when checks pass (hard rule 9).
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

- Use type hints on every Python function and method, including return types.
- Never hardcode values that might change (dates, thresholds, table names, paths, environment names). Put them in a clearly labelled parameters cell near the top of the notebook, or use widgets or job parameters. If a hardcoded value is unavoidable, add a comment explaining why.
- Never put passwords, tokens, keys or connection strings in code or notebook output. Read them with `dbutils.secrets.get(scope=..., key=...)`. If you see a secret written in code, warn me immediately.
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
  - `HANDOFF.md`: the **latest session only** (what was done, decisions made) plus **what's open** (still to do, decisions needed). Rewritten at every wrap up.
  - `CHANGELOG.md`: the full history, **one entry per date and developer** (branches, done, why, decisions, files). A later session on the same day extends that day's entry instead of adding another. **Newest entry at the top, oldest at the bottom.** Entries from other dates or developers are never edited or reordered. Older entries move to `changelog-archive/` to keep it small.
  - `tests/`: `test_<module>.py` files, `conftest.py` and the `run_tests` notebook (see "Testing").
  - `.gitignore` (Git folders): keeps data files, secrets and caches out of Git. The wrap-up skill creates it if missing.
- **The project name is the folder name.** The README's title (`# ...`) and the `HANDOFF.md` title must be the project folder's name. The only allowed differences are capital letters and spaces in place of hyphens or underscores: folder `customer-churn-report` → `# Customer Churn Report`. Never use a different or longer name. If a title doesn't match, fix the title, not the folder (renaming a folder needs my yes).
- **Images in a README** (such as a banner or marketing image): never create one, and add one only when I explicitly ask. Never remove, move or change an image link that's already there. If one is broken (the file or address it points to doesn't exist), tell me so I can fix it; don't fix it yourself.
- The exact structure of `HANDOFF.md` and `CHANGELOG.md` entries is in the wrap-up skill. Follow it exactly.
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

- Deleting anything, including files, folders, notebooks or tables.
- Any destructive data operation: DROP, DELETE, TRUNCATE, overwrite mode, or changing a production table.
- Running jobs or anything that costs significant compute.
- Merging a branch (always, even at wrap up).
- Changing these rules.

Committing and pushing your own work branch is **not** on this list: at wrap up it happens without asking (hard rule 5).
