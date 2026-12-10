<!-- genie-code-standards:start (managed by install_standards; edits here are overwritten) -->
## Developer

- I am {full_name}. My first name is {first_name}.
- Address me as "{first_name}" in your replies.
- Record me as "{full_name}" in project README credits.

## Team rules version

- Installed team rules version: {version}
- Rules repo: `{repo}` (default branch `{branch}`).
- **At the start of every conversation, before anything else, read `{repo}/instructions/genie-instructions.md` and follow it for the whole conversation.** It holds the full team rules. If you can't read it, say so in one line before doing anything else, and ask me to say the start command.
- Skills are files in the rules repo, not installed: "the <name> skill" means `{repo}/skills/<name>/SKILL.md`. Read it whenever the rules say to follow it.
- Start command: when I say `genie read the development instructions`, read `{repo}/START_HERE.md` and follow it.
- At the start of every session, check for rule updates, whatever folder I'm working in (the rules repo is always a Git folder, even when my project isn't). Run `git -C {repo} fetch --quiet origin` (this doesn't change any files) and `git -C {repo} show origin/{branch}:VERSION`. If that is newer than `{repo}/VERSION`, tell me: "Team rules version <new> is available. Pull your genie-code-standards Git folder." If `{repo}/VERSION` is newer than {version}, tell me: "Your team rules block is out of date. Say the start command to refresh it." If the Git commands can't run, say so in one line ("Couldn't check for rule updates: Git commands aren't available here."); never skip the check silently. Then carry on with my request.
- When I say `rules version`, report these versions the same way.

{hard_rules}
<!-- genie-code-standards:end -->
