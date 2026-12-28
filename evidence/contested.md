# Contested practices

Of the things the 3367 mined claims ask for, 2 are asked both ways. Ranked by the repositories giving general advice on the smaller side.

Each cell is repositories matched by rule → repositories left after reading the lines. The labels are in [`contested_review.json`](contested_review.json): one reader (an AI model), not checked by a second.

| Rank | Practice | Do | Don't | Smaller side, before → after |
|---|---|---|---|---|
| 1 | run in subagent | 30 (not reviewed) | 9 → 1 | 9 → 1 |
| 2 | parallel agents | 5 → 2 | 2 → 0 | 2 → 0 |

## What the claims on each side turned out to be

| Practice | Side | Claims | General | Scoped | Misread | Examples of general |
|---|---|---|---|---|---|---|
| run in subagent | don't | 10 | 1 | 9 | 0 | [itseffi](https://github.com/itseffi/agentic-os/blob/e54d0acfa6e8e61ac9085e7f69fbc10018050c93/Tutorials/subagents.md?plain=1#L18) |
| parallel agents | do | 6 | 2 | 3 | 1 | [abhayla](https://github.com/abhayla/claude-best-practices/blob/392d01cdaee2982fb39433d211028461666b32e3/docs/claude-references/best-practices.md?plain=1#L437), [foreveryh](https://github.com/foreveryh/claude-code-best-practices/blob/d8064953ae891020caf84a75a267c522066ba965/content/sources/best-practices-cal-rueb.md?plain=1#L64) |
| parallel agents | don't | 2 | 0 | 2 | 0 | none |

## Reading

- **run in subagent**: the general "don't" line limits delegation to work that is worth it, so the disagreement is about where the line is.
- **parallel agents**: every "don't" line is about particular work. No general dispute.
- **skip permissions** and **written spec** are no longer matched both ways. The rules now drop a line whose restriction they cannot encode, so conditional disagreements there are not counted.

Counts come from a narrow rule-based miner, so they show what it matched, not how common a view is.
