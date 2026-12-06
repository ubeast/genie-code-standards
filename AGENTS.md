# Instructions for Genie Code in this repo

This repo holds the team's shared Genie Code rules. It is not a data project.

- Edit these files only when asked. Keep rules short and plain-English: fewer, clearer rules are followed more reliably.
- `instructions/genie-instructions.md` is installed into everyone's personal instructions by `setup/install_standards`. `templates/AGENTS.template.md` is copied into project repos. Keep the two consistent.
- Skills live in `skills/<name>/SKILL.md`, one folder per skill.
- Changes go through a merge request and the maintainer's review.
- Every change that is published bumps `VERSION` (MAJOR.MINOR.PATCH): MAJOR when developers must change how they work, MINOR for new rules or skills, PATCH for wording fixes. Add an entry at the top of `CHANGELOG.md` headed with the new version. Never edit old entries.
- Never add credentials, real table names, workspace URLs or personal details.
