# Contradictions in one tip list

A small Lean 4 check of tips in
[claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice),
pinned at commit `8836a53` (2026-12-18).

## Checking a list of claimed contradictions

| Claimed pair | In the README |
|---|---|
| Plan mode / prototype instead of PRDs | Both present (L225, L231). No clash unless plan mode counts as writing a spec. |
| Detailed specs / minimal specs | L226 says minimal prompt, *then* interview, then execute the spec. Compatible with L230. |
| Feature subagents / commands instead | Both present (L271, L280), about different things. |
| Context below 30–40% / use large windows | The second is not there. L237 is another upper limit (300–400k of 1M). |
| Subagents for compute / keep workflows simple | The second is not a tip. The closest is an open question (L471). |

## Results

| Pair | Literal reading | Charitable reading |
|---|---|---|
| L230 detailed specs / L231 prototype | clash on every handoff | no clash if **both** get a condition |
| L280 commands / L272 subagents | clash on workflows needing compute | no clash if L280 is about the entry point |

L230 against L231 is the strongest real tension found, and the table missed it.

| Requirement (first eight tips encoded) | Result |
|---|---|
| High-risk work is verified | holds through L227; across all tips L217, L306, L327 and L330 also require it |
| Repeated workflows are reusable | holds |
| Parallelism only for independent work | fails: L273 states no such condition |

## All 84 tips

`ClaudeCode/AllTips.lean` is generated from the table in `tools/gen.py`. `check_iff` proves the
computed clash test matches the definition of a clash, and `clashingPairs_eq` pins the result.

| Lines | Clash | When |
|---|---|---|
| 230 / 231 | write a detailed spec / don't write specs | handing work off |
| 226 / 231 | the interview produces a spec / don't write specs | always |
| 313 / 315 | watch the intermediate work / hide it | always |
| 241, 272, 274, 288 / 280 | run it in a subagent / use a command instead | repeated workflows, under each tip's condition |
| 218 / 239 | redo in place / rewind the failed attempt out | a mediocre fix that counts as a failed attempt |
| 250 / itself | /compact mid-task / /clear before a high-stakes step | both at once |

313/315 and 218/239 depend on a judgement call, recorded in `evidence/claims.yaml`.
313/315 may be a choice between two working styles more than a contradiction.

## Limits

- The vocabulary (41 conditions, 91 actions), the encodings and the readings are our choices.
- Two tips can only clash if they share an action name. Most actions belong to one tip, so
  "no clash" means none under this vocabulary, not that the advice was shown to be compatible.
- Conditions are treated as independent, so a clash means some combination of them allows it.
- A proof shows what follows from an encoding, not what the author meant.
- Nothing here says a tip works. The linked sources were not opened.
