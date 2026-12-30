# claude-md-clash

Catches a few kinds of direct conflict between Claude Code instructions. It is not a general
contradiction finder. Standard library only, Python 3.10+.

    pipx install git+https://github.com/muratcanozdemir/claude-code-reality-check
    claude-md-clash                 # the instruction files here
    claude-md-clash a.md b.md       # or named files

As a GitHub Action (pin a commit):

    - uses: actions/checkout@v7
    - uses: muratcanozdemir/claude-code-reality-check@<commit>
      with:
        fail-on-clash: "true"

## What it reads

Folders named `fixtures`, `__fixtures__` or `testdata` are skipped unless you name them.

- `CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` at any depth; `.claude/rules/`, `agents/`,
  `commands/`, `output-styles/` and each skill's `SKILL.md`.
- `@path` imports, four deep. A project file's import from outside the project is not read, except
  from your own `~/.claude` when that is being read.
- Your own `~/.claude/CLAUDE.md` and `rules/`, when run with no path outside CI (`--user`, `--no-user`).

## What it checks

Only these fail the job:

- two values for one setting: package manager, Python installer, tabs or spaces, indent width,
  line length, quotes, semicolons. The whole sentence has to be the choice.
- an action one line asks for and another forbids, such as using and skipping plan mode. Only
  about fifty kinds of sentence are understood, and only where the line starts with them.

Two lines clash only if they can apply to the same work. A subagent, skill or command file is
compared with itself only. A nested file is compared with its parents, not its siblings. Rules with
`paths:` are compared when their patterns could match the same files.

**"0 clashes" does not mean a file is consistent.** Most lines are not checked; the report says how
many were. If a line is misread, put `<!-- clashlint-ignore -->` on it.

## Notes that never fail the job

These are things to read, not findings. How often they are right is not known, or is low
([findings](../doc/instruction-files.md)).

- Two lines about the same verb and object, with the same clauses and opposite directions.
- A line that says do (or don't) where at most one owner in five in `usual.json` takes that side,
  counting only verbs and objects that 10 or more owners write about. Rebuild with `tools/usual.py`.

## Matching by meaning (experimental)

    claude-md-clash --model DIR [--threshold 0.9]

This also pairs a "do" line with a "don't" line that means the same thing in other words. It needs
`torch`, `transformers` and tuned weights in `DIR`. The weights are not in this repository, and the
GitHub Action does not offer it. Nothing is downloaded. Most of these pairs are wrong.

Exit status: 0 no clash, 1 clash, 2 a named path is missing.
