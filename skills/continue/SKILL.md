---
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
