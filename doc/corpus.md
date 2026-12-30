# Advice across many repositories


## Comparing the quotes in Lean

`tools/corpus_encoding.txt` encodes, by hand, the quotes that bear on a comparable question.
The rest have no demand and cannot clash. `ClaudeCode/Corpus.lean` holds all 800, and
`ClaudeCode/Compare.lean` finds the clashes.

Under this hand encoding, 56 clashing pairs involve a collected quote, meaning some situation makes
one side demand what the other forbids. Two of them clash in every situation: showing intermediate
and verbose output against no verbose output, and no extended planning against plan mode.

Each listed clash is checked by the kernel (`listed_pairs_clash`). That the list is complete
uses `native_decide`, which also trusts the Lean compiler.

"No clash" says little: only about one quote in six has a demand, and two can clash only
through a shared action.

## Contested practices

`python3 tools/contested.py` ranks the practices that mined claims take both sides of, after
reading the lines behind them. Little of the apparent dispute survives that.

Of the things the 3326 mined claims ask for, two are asked both ways. Each cell is repositories
matched by rule → repositories left after reading the lines. One AI reader, not checked by a second.

| Practice | Do | Don't |
|---|---|---|
| run in subagent | 27 (not reviewed) | 8 → 1 |
| parallel agents | 5 → 2 | 2 → 0 |

- **run in subagent:** the general "don't" line limits delegation to work that is worth it, so the
  disagreement is about where the line is.
- **parallel agents:** every "don't" line is about particular work. There is no general dispute.
- **skip permissions** and **written spec** are no longer matched both ways. The rules drop a line
  whose restriction they cannot encode, so conditional disagreements there are not counted.

These counts come from a narrow rule-based miner. They show what it matched, not how common a view is.

## Mined claims

`tools/mine.py` encodes advice from many more repositories **by rule**, into
`evidence/mined.jsonl`; `ClaudeCode/Mined.lean` and `MinedCompare.lean` compare the distinct
positions. That gave 3326 claims from 689 repositories, holding 64 distinct positions, with 27
clashing pairs. They are less reliable than the hand encodings, and a clash with only a claim or two
behind it may well be a misreading. In a random sample of 120 claims that
the rules were not tuned on, 7 were misread, judged by one AI reader. The current rules
still read 115 of those 120, 6 of them wrongly. `python3 tools/evaluate.py
CLONES_DIR` scores the rules on [`evidence/labels.jsonl`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/evidence/labels.jsonl).

## The signature

[`ClaudeCode/Signature.lean`](https://github.com/muratcanozdemir/claude-code-reality-check/blob/main/ClaudeCode/Signature.lean) states every formal finding in one
type, `Findings`, and proves it as `findings`. Some fields rest on `native_decide`, so they also
trust the Lean compiler. Observations that cannot be proved are listed there as `notProved`.
