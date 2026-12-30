# Contradictions in instruction files

On 568 public repositories, from owners not used to tune the matching model, one AI reader judged
the flagged pairs without knowing which method flagged them.

| Method | Flagged pairs | Real contradictions |
|---|---|---|
| Same verb and object, do against don't | none | none |
| Matching by meaning, threshold 0.8 | 24 | 1 |
| Matching by meaning, threshold 0.9 | 4 | 0 |

This does not show that contradictions are absent. Missed contradictions were not measured, the
methods read only some wordings, and there was one reader, not checked by a second.

The GitHub Action therefore promises only [narrow checks](https://github.com/muratcanozdemir/claude-code-reality-check/tree/main/clashlint#what-it-checks).
