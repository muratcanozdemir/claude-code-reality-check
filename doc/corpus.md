# Advice across many repositories


## Comparing the quotes in Lean

`tools/corpus_encoding.txt` encodes, by hand, the quotes that bear on a comparable question.
The rest have no demand and cannot clash. `ClaudeCode/Corpus.lean` holds all 800, and
`ClaudeCode/Compare.lean` finds the clashes. Results: [`evidence/comparison.md`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/evidence/comparison.md).

Each listed clash is checked by the kernel (`listed_pairs_clash`). That the list is complete
uses `native_decide`, which also trusts the Lean compiler.

"No clash" says little: only about one quote in six has a demand, and two can clash only
through a shared action.

## Contested practices

`python3 tools/contested.py` ranks the practices that mined claims take both sides of, after
reading the lines behind them. Little of the apparent dispute survives that.
Results: [`evidence/contested.md`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/evidence/contested.md).

## Mined claims

`tools/mine.py` encodes advice from many more repositories **by rule**, into
`evidence/mined.jsonl`; `ClaudeCode/Mined.lean` and `MinedCompare.lean` compare the distinct
positions. Results: [`evidence/mined.md`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/evidence/mined.md). In a random sample of 120 claims that
the rules were not tuned on, 7 were misread, judged by one AI reader. The current rules
still read 115 of those 120, 6 of them wrongly. `python3 tools/evaluate.py
CLONES_DIR` scores the rules on [`evidence/labels.jsonl`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/evidence/labels.jsonl).

## The signature

[`ClaudeCode/Signature.lean`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/ClaudeCode/Signature.lean) states every formal finding in one
type, `Findings`, and proves it as `findings`. Some fields rest on `native_decide`, so they also
trust the Lean compiler. Observations that cannot be proved are listed there as `notProved`.
