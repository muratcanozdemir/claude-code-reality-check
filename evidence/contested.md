# Contested practices

Of the things the 3636 mined claims ask for, 4 are asked both ways. Ranked by the repositories giving general advice on the smaller side.

Each cell is repositories matched by rule → repositories left after reading the lines. The labels are in [`contested_review.json`](contested_review.json): one reader (an AI model), not checked by a second.

| Rank | Practice | Do | Don't | Smaller side, before → after |
|---|---|---|---|---|
| 1 | run in subagent | 85 (not reviewed) | 21 → 6 | 21 → 6 |
| 2 | skip permissions | 5 → 3 | 3 → 1 | 3 → 1 |
| 3 | parallel agents | 8 → 2 | 27 → 0 | 8 → 0 |
| 4 | written spec | 6 → 6 | 2 → 0 | 2 → 0 |

## What the claims on each side turned out to be

| Practice | Side | Claims | General | Scoped | Misread | Examples of general |
|---|---|---|---|---|---|---|
| run in subagent | don't | 29 | 7 | 22 | 0 | [CloudAI-X](https://github.com/CloudAI-X/claude-workflow-v2/blob/3b5a89ec1c106dd387e372aec073f9401336382a/agents/orchestrator.md?plain=1#L53), [Piebald-AI](https://github.com/Piebald-AI/claude-code-system-prompts/blob/0dae322439915f415fa1f8194dddb5b9539ce3fe/system-prompts/system-prompt-subagent-delegation-restraint.md?plain=1#L10), [Piebald-AI](https://github.com/Piebald-AI/claude-code-system-prompts/blob/0dae322439915f415fa1f8194dddb5b9539ce3fe/system-prompts/system-prompt-subagent-delegation-restraint.md?plain=1#L12) |
| skip permissions | do | 6 | 4 | 1 | 1 | [OriNachum](https://github.com/OriNachum/claude-code-guide/blob/4c14cb13dfc98edfb4eb60a032c5cda087442662/skills/ask/references/intermediate/github-actions.md?plain=1#L209), [luongnv89](https://github.com/luongnv89/claude-howto/blob/c537d312bff407d0cc914e5f91bbf11806c4e93e/10-cli/README.md?plain=1#L1141), [rbah31](https://github.com/rbah31/claude-code-workflow/blob/9f2946c7763b43219081ba90f0be47bc4a4b5b42/docs/WORKFLOW.md?plain=1#L673) |
| skip permissions | don't | 3 | 1 | 2 | 0 | [war851](https://github.com/war851/AI-Governance-Architecture/blob/8da91f1e19fa8b999ac0001cf5c4b24b196d39b9/docs/claude-code-configuration-guide.md?plain=1#L701) |
| parallel agents | do | 11 | 2 | 6 | 3 | [abhayla](https://github.com/abhayla/claude-best-practices/blob/392d01cdaee2982fb39433d211028461666b32e3/docs/claude-references/best-practices.md?plain=1#L437), [foreveryh](https://github.com/foreveryh/claude-code-best-practices/blob/d8064953ae891020caf84a75a267c522066ba965/content/sources/best-practices-cal-rueb.md?plain=1#L64) |
| parallel agents | don't | 30 | 0 | 30 | 0 | none |
| written spec | do | 7 | 7 | 0 | 0 | [FlorianBruniaux](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/workflows/README.md?plain=1#L64), [TerminalSkills](https://github.com/TerminalSkills/skills/blob/7e76370418c652bea0e656b351cdc1644b446fee/skills/spec-driven-dev/SKILL.md?plain=1#L4), [ao92265](https://github.com/ao92265/claude-code-playbook/blob/f2bcb9ca2d7d52e15cdf59c7ddaace4287e31c2e/docs/anti-patterns.md?plain=1#L238) |
| written spec | don't | 2 | 0 | 0 | 2 | none |

## Reading

- **run in subagent**: the general "don't" lines limit delegation to work that is worth it. None says never to use subagents, so the disagreement is about where the line is.
- **skip permissions**: the one practice where general advice says both "do" and "don't", mostly under different conditions (automation and headless runs against shared environments).
- **parallel agents**: every "don't" line is about particular work, such as dependent tasks or rate-limited calls. No general dispute.
- **written spec**: both "don't" lines are misreadings. No dispute.

Counts come from a narrow rule-based miner, so they show what it matched, not how common a view is.
