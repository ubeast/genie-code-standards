---
name: new-project
description: Set up a new project folder with the team's standard files (README with Credits, AGENTS.md, HANDOFF.md, CHANGELOG.md, .gitignore, pipeline, tests/) copied from the team templates. Use when the user says "new project <name>", "start a new project", "set up a project" or "create a project".
---

# New project

Every project starts with the same files, copied from the team templates, so everyone knows where to look. Do the steps in order.

## 1. Confirm the folder (hard rule 12)

- Work out where the project goes: a folder the developer named, or an empty Git folder they cloned from a new GitLab project.
- **Never** create a project in the developer's home folder itself (`/Workspace/Users/<them>/`), the Workspace root, the genie-code-standards repo, or inside another project's folder.
- This skill is only for **starting** a project. If the folder already has a `README.md`, `AGENTS.md` or `HANDOFF.md`, it's an existing project: don't create new starting files over it. Suggest `continue <project>` to work on it, or offer to add only the standard files it's missing.
- **The folder name is the project name.** If you're creating the folder, name it from the project name in lowercase with hyphens (`Customer Churn Report` → `customer-churn-report`). If the folder already exists (for example a cloned Git folder) and its name differs from the name the developer gave, point it out and ask which to use. Never rename a folder without a yes.
- Run `git rev-parse --is-inside-work-tree` to see whether it's a Git folder.
- Ask once: "Create project **<name>** in `<path>` (<Git folder / not a Git folder>)?" Wait for a yes.

## 2. Get the basics

Ask only for what's missing (one question at a time, offering a default): project name, one-sentence purpose, main tables it reads and writes, owner (team or role). If the developer gave a `brief:`, take these from it.

## 3. Find the templates

The rules repo's location is in the instructions, under "Team rules version" ("Rules repo: `<path>`"). The templates are in its `templates/` folder. If the folder or a template is missing, **stop** and tell the developer to pull their genie-code-standards Git folder and re-run `setup/install_standards`. Don't write these files from memory.

## 4. Create the files

Copy each template, fill in the placeholders (`<...>`), and delete the template's instruction comments (`<!-- ... -->`).

| Create | From | Fill in |
|---|---|---|
| `README.md` | `templates/README.template.md` | Title = the folder name, with capitals and spaces only (`customer-churn-report` → `Customer Churn Report`); one-line purpose; **Credits** with the developer as **Created by** and today's date (Contributors: "None yet"), inputs and outputs if known. Credits stays at the top. |
| `AGENTS.md` | `templates/AGENTS.template.md` | "About this project" (purpose, main tables, owner). Keep "Settings" and the rules as they are. |
| `.gitignore` | `templates/gitignore.template` | Nothing; copy as is. Git folders only. |
| `.gitlab-ci.yml` | `templates/gitlab-ci.template.yml` | Set `PYTHON_IMAGE` to the cluster's Python version if known. Git folders only. |
| `HANDOFF.md` | The structure in the wrap-up skill | Done: "Project created". Decisions made: any made so far in this conversation. Still to do: the first steps. Decisions needed: anything open. |
| `CHANGELOG.md` | The header and entry format in the wrap-up skill | One entry: "Project created", with the files listed. |
| `tests/README.md`, `tests/conftest.py`, `tests/run_tests.py` | `templates/tests/` | Nothing; copy as is. `run_tests` is the notebook that runs the tests on the cluster; `conftest.py` provides the `spark` fixture. |

## 5. Commit (Git folders only)

- **New, empty GitLab repo** (no commits yet): commit the files as the first commit on the default branch and push. This is the only time committing to the default branch is allowed (hard rule 3): there's nothing yet to merge into. If GitLab refuses the push, tell the developer to ask a maintainer to allow the initial push (see `docs/gitlab-setup.md` in the rules repo).
- **Repo that already has commits:** create a branch `chore/project-setup`, commit, and push. Merging follows the usual wrap-up flow.
- Commit message: `chore: project setup` with a second line "Standard files from team rules <version>".

## 6. Report (a few lines)

- Address the developer by first name.
- Where the project is, and the files created.
- Git: the commit and branch, or "not a Git folder".
- Next: "Say `brief:` or `interview me` to start building."
