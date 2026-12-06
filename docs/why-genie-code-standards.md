# Genie Code Standards: build, don't babysit

**Genie Code Standards make our Genie Code assistant work the way a careful senior developer would. It documents your work, keeps it safe in Git, tests it, and hands it over cleanly to whoever works on it next. You do the building. The paperwork is handled.**

---

## The problem we all know

Every one of us has opened a notebook and thought:

- *Who wrote this, and who do I ask?*
- *Is this finished? Is it safe to run?*
- *Why did they do it this way?*
- *What was the next step meant to be?*
- *Which version is the right one?*

And at the end of a long session, nobody wants to write documentation. So it doesn't get written, and the next person (often you, three months later) pays for it.

Writing a "please document your work" rule doesn't fix this. People forget, people are busy, and everyone does it slightly differently.

## The fix: let Genie Code do it, the same way every time

We already use Genie Code. Genie Code Standards give it the team's rules and routines, so **every developer's Genie Code follows the same process automatically**. You don't have to remember the process. You just say a few words.

```mermaid
flowchart LR
    A["<b>new project</b><br/>Standard files created"] --> B["<b>Build</b><br/>On its own branch,<br/>with tests"]
    B --> C["<b>wrap up</b><br/>Tests run, docs written,<br/>work saved in Git"]
    C --> D["<b>continue</b><br/>Next developer picks up<br/>exactly where you left off"]
    D --> B
```

## What you say, what Genie Code does

| You say | Genie Code does |
|---|---|
| `new project <name>` | Creates the project with every standard file: README with Credits, handoff, changelog, tests, Git settings. Same layout in every project. |
| *(just work normally)* | Puts your work on its own Git branch, follows the coding rules, and writes tests for the functions it adds. |
| `wrap up` | Writes any missing tests and runs them, records the session in the handoff and changelog, adds you to Credits, saves and pushes everything to Git, then **asks** before merging. |
| `continue <project>` | Reads where the last person stopped and tells you: what was done, decisions waiting on you, and the next step. |
| `rules version` | Tells you whether your standards are up to date. |

That's it. Five phrases.

## What changes for you

### 1. Documentation writes itself

At `wrap up`, Genie Code writes it for you, from what actually happened in the session:

- **`HANDOFF.md`:** what was done, decisions made, what's still to do, and decisions still needed.
- **`CHANGELOG.md`:** the permanent record, one entry per day per developer, newest at the top.
- **`README.md`:** kept current, with **Credits at the top**, so anyone can see who to ask.

You review it in a minute instead of writing it from scratch. No templates to fill in, no format to remember.

### 2. Nothing is lost between developers

```mermaid
sequenceDiagram
    participant A as Developer A
    participant G as Genie Code
    participant F as Project files
    participant B as Developer B
    A->>G: wrap up
    G->>F: Handoff: done, decided, to do, open questions
    G->>F: Changelog entry, Credits, push to Git
    Note over F: Days or months later
    B->>G: continue the project
    G->>F: Reads the handoff
    G->>B: "Last worked on by A. 2 decisions need you. Next step: ..."
```

Holidays, sick days, reassignments and handovers stop being a risk. The next person starts in minutes, not days, and never has to guess why something was done.

### 3. Standards are met without anyone policing them

The standards include **hard rules** Genie Code follows every time, for example:

- No passwords or secrets in code, ever.
- Nothing deleted, dropped or overwritten without asking first.
- New work always on its own branch; nobody overwrites the main version.
- Tests for every shared function, and no merging when tests fail.
- No notebook outputs saved to Git, because they can contain real data.
- Type hints, and no hardcoded values.

And GitLab backs them up: protected branches, required reviews, and a pipeline that checks every merge request. **Code reviews can focus on the logic, not on formatting and missing docs.**

### 4. Your work is always safe

Every `wrap up` commits and pushes your work. A closed browser, an expired cluster or a lost laptop can't take a day's work with it. Merged branches are cleaned up automatically, so the repo never turns into a swamp of old branches.

### 5. Every project looks the same

Open any project and you know exactly where to look:

| Want to know... | Look in |
|---|---|
| Who to ask | `README.md`, Credits at the top |
| Where it stands and what's next | `HANDOFF.md` |
| Everything that ever changed, and why | `CHANGELOG.md` |
| The project's rules and settings | `AGENTS.md` |
| Whether it works | `tests/`, run with `run_tests` |

## Before and after

| | Today | With Genie Code Standards |
|---|---|---|
| Documentation | Written when someone remembers, if at all | Written at every wrap up, same format every time |
| Handover | A meeting, a chat thread, or nothing | `HANDOFF.md`, always current |
| Who to ask | Search Git history or ask around | Credits at the top of the README |
| Testing | Sometimes | Required for shared code, run before every merge |
| Saving work | Up to each person | Committed and pushed at every wrap up |
| Merging | Varies | Always asks first; only when checks pass |
| Old branches | Pile up | Cleaned up automatically |
| Project layout | Different every time | Identical in every project |
| Following standards | Relies on memory and reviews | Built into Genie Code and checked by GitLab |

## What it costs you

- **Setup:** about 5 minutes, once. Clone the repo into your Databricks folder and run one notebook.
- **Day to day:** saying `wrap up` at the end of a session, and reading what Genie Code wrote.
- **Updates:** when the maintainer publishes a new version, Genie Code tells you. You pull and re-run the setup notebook.

## Common questions

**Will Genie Code merge my work without asking?**
No. It always asks first, and only merges when tests pass. If it can't merge, it opens a merge request and tells you.

**Does it slow Genie Code down?**
No. It reads only the handoff and the newest changelog entry, never the whole history. Old changelog entries move to an archive automatically.

**Can I still work my own way?**
Yes, within the hard rules. Your personal notes in your Genie Code instructions are kept; setup only manages the team section.

**What if I'm not in a Git folder?**
Everything except the Git steps still works: documentation, tests, handoff.

**Who changes the rules?**
Anyone can suggest a change; the maintainer reviews and publishes it as a new version. Nobody edits the standards directly.

**What if Genie Code gets something wrong?**
You review before anything is merged, and nothing is deleted without your yes. The standards make mistakes easier to spot, not harder.

## Get started

1. Clone `genie-code-standards` into your Databricks user folder as a Git folder.
2. Open `setup/install_standards` and click **Run all**.
3. Start a Genie Code conversation in Agent mode and say `new project <name>`, or `continue <project>`.

Full instructions are in the repo's `README.md`. Questions: ask the maintainer listed in its Credits.
