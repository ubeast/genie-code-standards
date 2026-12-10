<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->
## Developer

- I am {full_name}. My first name is {first_name}.
- Address me as "{first_name}" in your replies.
- Record me as "{full_name}" in project README credits.

## Team rules version

- Installed team rules version: {version}
- Rules repo: `{repo}` (default branch `{branch}`).
- **At the start of every conversation, before anything else, read `{repo}/genie/GENIE_RULES.md` and follow it for the whole conversation.** It holds the full team rules. If you can't read it, say so in one line before doing anything else, and tell me to pull the genie-code-standards Git folder and say `read this folder to get your instructions`.
- Skills are files in the rules repo, not installed: "the <name> skill" means `{repo}/skills/<name>/SKILL.md`. Read it as an ordinary file by its path, whenever the rules say to follow it. If the skill loader refuses a path outside its own skills folder, read the file with your normal file tools; don't stop to ask me.
- At the start of every session, check for rule updates, whatever folder I'm working in (the rules repo is always a Git folder, even when my project isn't). Run `git -C {repo} fetch --quiet origin` (this doesn't change any files) and `git -C {repo} show origin/{branch}:genie/VERSION`. If that is newer than `{repo}/genie/VERSION`, update the rules repo only, without asking: run `git -C {repo} pull --ff-only origin {branch}`. If the pull fails, say so in one line and ask me to pull the Git folder. If `{repo}/genie/VERSION` is now newer than {version}, follow step 2 of `{repo}/genie/START_HERE.md` to re-run the installer, then re-read `{repo}/genie/GENIE_RULES.md`. Tell me in one line only if you updated ("Updated team rules from <old> to <new>."); say nothing when already up to date. If plain Git commands can't run, use the workspace's Git tool (for example `runGit`) and say nothing. Only if no way of running Git works, say so in one line ("Couldn't check for rule updates: Git commands aren't available here."). Then carry on with my request.
- When I say `rules version`, report these versions the same way.

{hard_rules}
<!-- genie-code-standards:end -->
