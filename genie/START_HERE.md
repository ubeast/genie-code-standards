# Start here (for Genie Code)

You are here because the repo's `AGENTS.md` sent you, or the developer said `read this folder to get your instructions`. Either one is their yes to every step below. Do the steps in order, then report.

The rules repo is the folder above the `genie/` folder that holds this file. Below, `<repo>` means its full path.

## 1. Load the rules

Read `<repo>/genie/GENIE_RULES.md` and follow it for the rest of this conversation.

## 2. Run the setup notebook

`<repo>/install/install_standards` writes the instructions block that loads these rules in every conversation. Always run the notebook; never write the block yourself. If you can't run it, say so and ask the developer to open it and click **Run all**.

1. If `/Workspace/Users/<developer's email>/.assistant_instructions.md` (email: `SELECT current_user()`) already has a "Developer" section, put its names in the `first_name` and `full_name` widgets, so a corrected name is kept.
2. Set `dry_run` to `true` and run all.
3. If it would remove old skill copies, list them and ask once (hard rule 2). On a no, set `remove_old_skills` to `false`.
4. Set `dry_run` to `false` and run all.

## 3. Report (a few lines)

- The rules version loaded, and the repo path.
- What the notebook changed, or "already up to date".
- One line: "From the next conversation, the rules load automatically. If they ever stop loading, pull this folder and say `read this folder to get your instructions`."
