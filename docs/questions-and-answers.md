# Questions and answers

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
