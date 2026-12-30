# Claude Code reality check

**[Interactive dashboard](https://muratcanozdemir.github.io/claude-code-reality-check/)** · **[Book](https://muratcanozdemir.github.io/claude-code-reality-check/book/)** · [more projects by Murat Can Ozdemir](https://muratcanozdemir.github.io/)

## Check your own CLAUDE.md

A GitHub Action that catches a few kinds of direct conflict, such as two package managers or two
indent widths. It does not find contradictions in general.

    - uses: actions/checkout@v7
    - uses: muratcanozdemir/claude-code-reality-check@<commit>

[What it checks](clashlint/README.md) · [What we found](doc/introduction.md)
Tests: `python3 -m unittest discover tests`.

## The Lean check

The results are in [the book](doc/introduction.md); build it with `mdbook build`.

    lake build
    python3 evidence/check_sources.py
    python3 tools/gen.py path/to/README.md   # regenerate after editing the table

## Dashboard

`python3 tools/contested.py && python3 tools/dashboard.py` writes `docs/data.json`, which `docs/index.html` reads, and
[`ClaudeCode/Certificates.lean`](ClaudeCode/Certificates.lean): one kernel-checked theorem per
clashing pair, each with a witness situation. Run `lake build` afterwards. To view
locally: `python3 -m http.server -d docs`.

## Sources

No source text is republished: files hold links, line numbers, SHA-256 hashes of the cited lines
and our own encodings. See [`THIRD_PARTY.md`](THIRD_PARTY.md).
