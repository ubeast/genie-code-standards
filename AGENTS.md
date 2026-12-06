# Instructions for Genie Code in this repo

This repo holds the team's shared Genie Code standards. It is not a data project, but it follows the same standards as one: `README.md`, `HANDOFF.md`, `CHANGELOG.md`, and tests for its code.

- **Core principle: keep it simple.** Simple over complex, minimal over clutter: fewer files, fewer rules, no copies. Before adding a file or rule, check whether an existing one can hold it.
- Edit these files only when asked. Keep rules short and plain-English: fewer, clearer rules are followed more reliably.
- One rule, one home: team rules live only in `instructions/genie-instructions.md`. Each developer's instructions hold only a pointer to it (`instructions/pointer-block.md`, written by `setup/install_standards` or the start command in `START_HERE.md`). Never change the pointer block's marker lines: older installs are found by them. Skills and templates point to a rule instead of restating it, so nothing can drift. `templates/AGENTS.template.md` (copied into projects) holds only project-specific sections; `tests/test_single_source.py` checks this.
- Skills live in `skills/<name>/SKILL.md`, one folder per skill.
- The installer's logic lives in `setup/standards_setup.py`; the notebook only reads widgets and calls it. Any change to that module needs matching tests in `tests/test_standards_setup.py`, and `pytest tests` must pass.
- Changes go on a branch and through a merge request (pull request on GitHub) and the maintainer's review; never commit to `main`. The checks in `.github/workflows/checks.yml` must pass.
- Every pull request raises `VERSION` (MAJOR.MINOR.PATCH; the checks fail if it doesn't): MAJOR when developers must change how they work, MINOR for new rules or skills, PATCH for fixes and wording. Record it in `CHANGELOG.md`: one entry per date and person, headed `## <date> · <name> · <versions published that day>`; a later change on the same day extends that entry and adds its version. Rewrite `HANDOFF.md` in the same pull request, so `main` never has a stale handoff (a test checks its date matches the changelog). Never edit entries from other dates or people.
- After merging, tag the merge commit with the version (`v<version>`).
- Never add credentials, real table names, workspace URLs or personal details (beyond names in Credits and changelog entries).
