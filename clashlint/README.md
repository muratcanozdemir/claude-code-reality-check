# claude-md-clash

Finds lines in `CLAUDE.md`, `AGENTS.md` and `.claude/rules/` that ask for opposite things.
Standard library only, Python 3.10+.

    pipx install git+https://github.com/muratcanozdemir/claude-code-reality-check
    claude-md-clash                 # the instruction files here
    claude-md-clash a.md b.md       # or named files

As a GitHub Action (pin a commit):

    - uses: actions/checkout@v7
    - uses: muratcanozdemir/claude-code-reality-check@<commit>
      with:
        fail-on-clash: "true"

**It reads very little.** Only about fifty kinds of sentence are understood, and only where the
line starts with them; a line with an unfamiliar condition is skipped. The report says how many
lines were read. "0 clashes" does not mean the file is consistent. It can also misread a line:
put `<!-- clashlint-ignore -->` on it to skip it.

Exit status: 0 no clash, 1 clash, 2 a named path is missing.
