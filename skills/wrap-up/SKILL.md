---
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

Make sure you know which project folder this session's work belongs to (hard rule 12). If no folder was confirmed during the conversation, ask now, and never write these files to a home folder, the Workspace root or the genie-code-standards repo.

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

Update it if what the project does, or how to run it, changed. **Always** check the title: it must be the project folder's name, with only capitals and spaces allowed to differ (`customer-churn-report` → `# Customer Churn Report`). Fix the README and `HANDOFF.md` titles if they don't match; never rename the folder without asking. **Always** check the `## Credits` section, which must be **at the top**, directly under the title and one-line description (move it there if it isn't), so people see who to contact first: if there's no creator, add the current developer as **Created by**; if someone else is the creator and the current developer isn't in **Contributors**, add them there. Full names and dates only; never remove or reorder anyone. **Always** check the README's image links: if one points to a file that doesn't exist, tell the developer. Never remove, move or change an image link (see "Images in a README" in the instructions).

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
