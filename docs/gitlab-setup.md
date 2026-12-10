# GitLab and Databricks setup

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
