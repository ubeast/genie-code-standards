# Start here (for Genie Code)

A developer sent you here with the start command: `genie read the development instructions: <path to this file>`. That command is their yes to every step below. Do the steps in order, then report.

The rules repo is the folder holding this file. Below, `<repo>` means its full path.

## 1. Load the rules

Read `<repo>/instructions/genie-instructions.md` and follow it for the rest of this conversation.

## 2. Repair the pointer in the developer's instructions

The pointer is a block in `/Workspace/Users/<developer's email>/.assistant_instructions.md` that loads these rules in every conversation. Get the email with `SELECT current_user()`.

1. Read `<repo>/instructions/pointer-block.md`. It is the block to write, with placeholders in braces.
2. Fill in the placeholders:
   - `{repo}`: `<repo>`.
   - `{version}`: the contents of `<repo>/VERSION`.
   - `{branch}`: the output of `git -C <repo> symbolic-ref --short refs/remotes/origin/HEAD` without `origin/`; if that fails, `main`.
   - `{first_name}`, `{full_name}`: keep the names in the existing block's "Developer" section if there is one. Otherwise work them out from the email (`jane.doe@company.com` → Jane, Jane Doe) and ask the developer to confirm once.
   - `{hard_rules}`: the whole `## HARD RULES` section of `<repo>/instructions/genie-instructions.md`, copied exactly, from its heading up to the next `## ` heading.
3. Write it into the instructions file:
   - Replace everything from the `genie-code-standards:start` marker line through the `genie-code-standards:end` marker line.
   - If there are no markers, add the block at the end. If the file doesn't exist, create it.
   - Never change anything outside the markers: that's the developer's own text.
   - If the block is already exactly right, change nothing.

## 3. Old skill copies

Older versions copied the team's skills into `/Workspace/Users/<email>/.assistant/skills/`. Copies go out of date, so they must go.

- Look for folders there named like a folder in `<repo>/skills/`.
- If you find any, list them and ask once before deleting them (hard rule 2). Leave every other skill alone.

## 4. Report (a few lines)

- The rules version loaded, and the repo path.
- What you repaired in the instructions file, or "already correct".
- Any old skill copies found, and what happened to them.
- One line: "From the next conversation, the rules load automatically. If they ever stop loading, say the start command again."
