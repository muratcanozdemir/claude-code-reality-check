# claude-md-clash

Finds instructions for Claude Code that ask for opposite things. Standard library only, Python 3.10+.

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

## What counts as a clash

Two lines clash only if they can apply to the same work. A subagent, skill or command file is
compared with itself only. A nested file is compared with its parents, not its siblings. Rules with
`paths:` are compared when their patterns could match the same files.

Besides opposite actions ("use plan mode", "skip plan mode"), it reports two values for one setting:
package manager, Python installer, tabs or spaces, indent width, line length, quotes and semicolons.
These need the whole sentence to be the choice. These settings are not part of the Lean model.

## Do and don't

Every instruction is also read as do or don't, a verb, an object and its clauses, with no model and no
list of practices: "When releasing, never push to main" is (don't, push, to main; when releasing).

- Two lines about the same verb and object, with the same clauses and opposite directions, are
  reported for you to check. They do not change the exit status.
- `usual.json` counts, for each verb and object that 10 or more owners in the corpus write about, how
  many say do and how many say don't. A line on the side that at most one owner in five takes is noted.

It reads imperatives with a known verb. Under a "Don't" or "Mistakes" heading it reads only lines that
say "don't" or carry a ❌, because a plain verb there may be the mistake or its remedy. Verbs with
close meanings count as one (`check`, `verify`, `test`), which can join things you would keep apart.
Rebuild the counts with `tools/usual.py`.

## Limits

**It reads very little, and rarely reports anything.** It knows only stock phrasings, and skips a
line with a restriction it cannot encode. "0 clashes" does not mean a file is consistent. It can
also misread a line: put `<!-- clashlint-ignore -->` on it to skip it.

Real contradictions also seem rare. In 3,882 pairs of similar lines from 384 public repositories,
where one line said "never" or "don't" and the other did not, 7 contradicted each other and 5 of
those were planted test files. It misses reworded contradictions: on 20 handwritten ones it finds
none. An embedding model found 15 of those 20, but on the repositories it flagged 1,002 pairs with
5 of them right, so it was left out.

Exit status: 0 no clash, 1 clash, 2 a named path is missing.
