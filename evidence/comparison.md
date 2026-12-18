# Comparison results

56 clashing pairs involve a collected quote. A clash means some situation makes one side demand what the other forbids, under our hand encoding.

## Clash in every situation

- asks for: show intermediate, thinking on, verbose output ([README L313](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L313))
  - against: asks for: not verbose output ([ykdojo/claude-code-tips L1021](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/README.md?plain=1#L1021))
- asks for: not extended planning, output early ([FlorianBruniaux/claude-code-ultimate-guide L171](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/AGENTS.md?plain=1#L171))
  - against: asks for: plan mode, extended planning ([ykdojo/claude-code-tips L11](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/content/boris-claude-code-tips.md?plain=1#L11))

## All pairs, grouped by one side

### asks for: compact, not clear (when mid task); asks for: clear, not compact (when high stakes next) ([README L250](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L250))

- asks for: compact (when claude md dropped) ([MuhammadUsmanGM/claude-code-best-practices L140](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/troubleshooting.md?plain=1#L140))
- asks for: compact (when high context) ([FlorianBruniaux/claude-code-ultimate-guide L626](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/cheatsheet.md?plain=1#L626))
- asks for: compact (when compaction) ([FlorianBruniaux/claude-code-ultimate-guide L673](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ops/devops-sre.md?plain=1#L673))
- asks for: compact (when high context) ([FlorianBruniaux/claude-code-ultimate-guide L92](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ultimate-guide.md?plain=1#L92))
- asks for: compact (when every few messages) ([MuhammadUsmanGM/claude-code-best-practices L142](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/cost-management.md?plain=1#L142))
- asks for: clear (when switching task and not related task) ([MuhammadUsmanGM/claude-code-best-practices L81](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/performance-tuning.md?plain=1#L81))
- asks for: compact (when compaction) ([MuhammadUsmanGM/claude-code-best-practices L181](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/performance-tuning.md?plain=1#L181))
- asks for: compact, optimize cost (when compaction) ([MuhammadUsmanGM/claude-code-best-practices L27](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/troubleshooting.md?plain=1#L27))
- asks for: clear, fresh session (when compact not enough) ([MuhammadUsmanGM/claude-code-best-practices L40](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/troubleshooting.md?plain=1#L40))
- asks for: compact (when confused context) ([MuhammadUsmanGM/claude-code-best-practices L149](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/troubleshooting.md?plain=1#L149))
- asks for: clear (when switching task) ([Njengah/claude-code-cheat-sheet L708](https://github.com/Njengah/claude-code-cheat-sheet/blob/4db86541870c6ca2409025421bf6de9eab96e850/README.md?plain=1#L708))

### asks for: use settings, not rule in claude md (when harness enforceable) ([README L265](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L265))

- asks for: rule in claude md, share claude md ([FlorianBruniaux/claude-code-ultimate-guide L47](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/docs/for-tech-leads.md?plain=1#L47))
- asks for: rule in claude md (when must remember) ([MuhammadUsmanGM/claude-code-best-practices L84](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/context-management.md?plain=1#L84))
- asks for: rule in claude md (when repeated instruction) ([MuhammadUsmanGM/claude-code-best-practices L126](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/cost-management.md?plain=1#L126))
- asks for: rule in claude md ([MuhammadUsmanGM/claude-code-best-practices L105](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/troubleshooting.md?plain=1#L105))
- asks for: rule in claude md (when repeated instruction) ([ykdojo/claude-code-tips L37](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/content/10-tips-for-newer-users.md?plain=1#L37))
- asks for: rule in claude md (when claude deviates) ([ykdojo/claude-code-tips L15](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/content/boris-claude-code-tips.md?plain=1#L15))
- asks for: rule in claude md (when must remember) ([zebbern/claude-code-guide L407](https://github.com/zebbern/claude-code-guide/blob/1aa968cfceb7ed877afcd502cfe697f8a897ccd1/README.md?plain=1#L407))
- asks for: rule in claude md (when claude deviates) ([MuhammadUsmanGM/claude-code-best-practices L193](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/custom-instructions.md?plain=1#L193))

### asks for: use command, not run in subagent (when workflow) ([README L280](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L280))

- asks for: run in subagent, feature agents ([Njengah/claude-code-cheat-sheet L193](https://github.com/Njengah/claude-code-cheat-sheet/blob/4db86541870c6ca2409025421bf6de9eab96e850/subagents.md?plain=1#L193))
- asks for: run in subagent (when only conclusion needed) ([zebbern/claude-code-guide L1164](https://github.com/zebbern/claude-code-guide/blob/1aa968cfceb7ed877afcd502cfe697f8a897ccd1/README.md?plain=1#L1164))
- asks for: run in subagent (when only conclusion needed) ([FlorianBruniaux/claude-code-ultimate-guide L1478](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/core/context-engineering.md?plain=1#L1478))
- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: allowlist, not skip permissions (when permission prompts) ([README L325](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L325))

- asks for: skip permissions (when isolated environment) ([ykdojo/claude-code-tips L518](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/README.md?plain=1#L518))
- asks for: skip permissions (when isolated environment); asks for: not skip permissions (when not isolated environment) ([zebbern/claude-code-guide L3184](https://github.com/zebbern/claude-code-guide/blob/1aa968cfceb7ed877afcd502cfe697f8a897ccd1/README.md?plain=1#L3184))

### asks for: auto mode, not skip permissions (when permission prompts) ([README L328](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L328))

- asks for: skip permissions (when isolated environment) ([ykdojo/claude-code-tips L518](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/README.md?plain=1#L518))
- asks for: skip permissions (when isolated environment); asks for: not skip permissions (when not isolated environment) ([zebbern/claude-code-guide L3184](https://github.com/zebbern/claude-code-guide/blob/1aa968cfceb7ed877afcd502cfe697f8a897ccd1/README.md?plain=1#L3184))

### asks for: agentic search, not rag ([README L351](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L351))

- asks for: not rag (when not corpus outgrown); asks for: rag (when corpus outgrown) ([FlorianBruniaux/claude-code-ultimate-guide L359](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ecosystem/team-knowledge-base.md?plain=1#L359))

### asks for: show intermediate, thinking on, verbose output ([README L313](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L313))

- asks for: not verbose output ([ykdojo/claude-code-tips L1021](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/README.md?plain=1#L1021))

### asks for: not verbose output ([ykdojo/claude-code-tips L1021](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/README.md?plain=1#L1021))

- asks for: verbose output (when wants to learn) ([ykdojo/claude-code-tips L43](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/content/boris-claude-code-tips.md?plain=1#L43))

### asks for: compact, optimize cost (when compaction) ([MuhammadUsmanGM/claude-code-best-practices L27](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/troubleshooting.md?plain=1#L27))

- asks for: not optimize cost (when early stage) ([FlorianBruniaux/claude-code-ultimate-guide L6353](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ultimate-guide.md?plain=1#L6353))

### asks for: not optimize cost (when early stage) ([FlorianBruniaux/claude-code-ultimate-guide L6353](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ultimate-guide.md?plain=1#L6353))

- asks for: not use opus, optimize cost (when not reason for opus and not architectural decision) ([MuhammadUsmanGM/claude-code-best-practices L74](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/goal-mode.md?plain=1#L74))
- asks for: use haiku, optimize cost (when simple task) ([MuhammadUsmanGM/claude-code-best-practices L252](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/ci-and-automation.md?plain=1#L252))

### asks for: skip permissions (when isolated environment) ([ykdojo/claude-code-tips L518](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/README.md?plain=1#L518))

- asks for: allowlist, not skip permissions (when permission prompts) ([FlorianBruniaux/claude-code-ultimate-guide L5892](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ultimate-guide.md?plain=1#L5892))

### asks for: allowlist, not skip permissions (when permission prompts) ([FlorianBruniaux/claude-code-ultimate-guide L5892](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/ultimate-guide.md?plain=1#L5892))

- asks for: skip permissions (when isolated environment); asks for: not skip permissions (when not isolated environment) ([zebbern/claude-code-guide L3184](https://github.com/zebbern/claude-code-guide/blob/1aa968cfceb7ed877afcd502cfe697f8a897ccd1/README.md?plain=1#L3184))

### asks for: not extended planning, output early ([FlorianBruniaux/claude-code-ultimate-guide L171](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/AGENTS.md?plain=1#L171))

- asks for: plan mode, extended planning ([ykdojo/claude-code-tips L11](https://github.com/ykdojo/claude-code-tips/blob/577ac89252195d61283b334c4b9d292b52c82203/content/boris-claude-code-tips.md?plain=1#L11))

### asks for: parallel agents, worktrees (when parallel) ([README L273](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L273))

- asks for: not parallel agents (when simple task) ([FlorianBruniaux/claude-code-ultimate-guide L65](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/core/loop-graph-engineering.md?plain=1#L65))
- asks for: not parallel agents (when not independent) ([FlorianBruniaux/claude-code-ultimate-guide L523](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/workflows/agent-teams-quick-start.md?plain=1#L523))
- asks for: parallel agents (when independent); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L273](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/case-studies.md?plain=1#L273))
- asks for: not parallel agents (when simple task); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L14](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/multi-agent.md?plain=1#L14))

### asks for: parallel agents, worktrees (when parallel) ([wesammustafa/Claude-Code-Quest L44](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/advanced/README.md?plain=1#L44))

- asks for: not parallel agents (when simple task) ([FlorianBruniaux/claude-code-ultimate-guide L65](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/core/loop-graph-engineering.md?plain=1#L65))
- asks for: not parallel agents (when not independent) ([FlorianBruniaux/claude-code-ultimate-guide L523](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/workflows/agent-teams-quick-start.md?plain=1#L523))
- asks for: parallel agents (when independent); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L273](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/case-studies.md?plain=1#L273))
- asks for: not parallel agents (when simple task); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L14](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/multi-agent.md?plain=1#L14))

### asks for: not parallel agents (when simple task) ([FlorianBruniaux/claude-code-ultimate-guide L65](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/core/loop-graph-engineering.md?plain=1#L65))

- asks for: parallel agents (when independent) ([FlorianBruniaux/claude-code-ultimate-guide L173](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/diagrams/07-multi-agent-patterns.md?plain=1#L173))
- asks for: parallel agents (when independent); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L273](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/case-studies.md?plain=1#L273))

### asks for: parallel agents (when independent); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L273](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/case-studies.md?plain=1#L273))

- asks for: not parallel agents (when simple task); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L14](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/multi-agent.md?plain=1#L14))

### asks for: parallel agents (when independent) ([FlorianBruniaux/claude-code-ultimate-guide L173](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/diagrams/07-multi-agent-patterns.md?plain=1#L173))

- asks for: not parallel agents (when simple task); asks for: not parallel agents (when not independent) ([MuhammadUsmanGM/claude-code-best-practices L14](https://github.com/MuhammadUsmanGM/claude-code-best-practices/blob/8e7d4bf8ed384d08bdbb23f8408ec715fc259bc3/guides/multi-agent.md?plain=1#L14))

### asks for: run in subagent (when only conclusion needed) ([README L241](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L241))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent (when more compute) ([README L272](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L272))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent (when more compute) ([README L274](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L274))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent (when authoring skill and isolation wanted) ([README L288](https://github.com/shanraisshan/claude-code-best-practice/blob/8836a5356a709518c3b9b90090ae453f8e73ce82/README.md?plain=1#L288))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent, feature agents ([Njengah/claude-code-cheat-sheet L193](https://github.com/Njengah/claude-code-cheat-sheet/blob/4db86541870c6ca2409025421bf6de9eab96e850/subagents.md?plain=1#L193))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent (when only conclusion needed) ([zebbern/claude-code-guide L1164](https://github.com/zebbern/claude-code-guide/blob/1aa968cfceb7ed877afcd502cfe697f8a897ccd1/README.md?plain=1#L1164))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent (when only conclusion needed) ([FlorianBruniaux/claude-code-ultimate-guide L1478](https://github.com/FlorianBruniaux/claude-code-ultimate-guide/blob/e403971f36c78cac1e22ce270be03865b9492c96/guide/core/context-engineering.md?plain=1#L1478))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

### asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

- asks for: run in subagent (when only conclusion needed); asks for: not run in subagent (when needs back and forth) ([wesammustafa/Claude-Code-Quest L33](https://github.com/wesammustafa/Claude-Code-Quest/blob/287b474b2cb34356cf032a43676f859c3144c4c1/docs/intermediate/06-subagents.md?plain=1#L33))

