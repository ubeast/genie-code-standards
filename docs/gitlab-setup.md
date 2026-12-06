# GitLab and Databricks setup

One-time settings that turn the team rules into real guardrails. Genie Code follows the rules in its instructions, but these settings **block** mistakes whatever Genie Code does.

Do steps 1–3 for **every project repo**, and steps 1–4 for **this rules repo**. Steps 5–6 are done once per workspace and once per developer.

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

- **Merge method:** "Merge commit". **Squash commits when merging:** "Do not allow". Why: Genie Code finds merged branches to clean up with `git branch --merged`, which can't see squashed merges. Squashed branches would pile up.
- **Enable "Delete source branch" option by default:** on. GitLab then deletes the branch as soon as it's merged.
- **Merge checks:** turn on **Pipelines must succeed** (after step 3) and **All threads must be resolved**.
- **Approvals** (paid tiers): **Settings → Merge requests → Merge request approvals**: add a rule requiring at least 1 approval, and turn on "Prevent approval by author". On the free tier, use step 1's "Allowed to merge: Maintainers" so only maintainers can merge.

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
