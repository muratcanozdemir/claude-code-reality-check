"""Rules that read a sentence of advice as a demand. Shared by the linter and tools/mine.py."""
import re

# (name, pattern, demands, needs_condition). Patterns are matched at the start of the line.
A = r"(?:always |you should (?:always )?|you must (?:always )?|must |please |make sure (?:to |you )|be sure to |first,? |then )?"
NO = r"(?:never|do not|don'?t|avoid|you should (?:never|not))\s+"
RULES = [
 ("plan",        A+r"(?:use|start (?:in|with)|enter|switch to) plan(?:ning)? mode\b", "planMode"),
 ("plan2",       A+r"(?:plan (?:first\b|before (?:coding|writing|implementing|you code))|(?:create|write|make|ask (?:claude )?for) an? (?:implementation )?plan before)", "planMode"),
 ("noplan",      r"(?:skip|"+NO+r"use) plan(?:ning)? mode\b", "!planMode"),
 ("tests",       A+r"(?:run (?:the |your |all )?(?:unit )?tests?\b|write (?:unit |automated )?tests\b|add (?:unit |regression )?tests\b|verify (?:that )?(?:your|the|its|claude'?s) (?:changes|work|output|code|fix)\b|test (?:your|the) (?:changes|code)\b|give claude a way to verify)", "verify"),
 ("tdd",         A+r"(?:write (?:the |a )?(?:failing )?tests? (?:first\b|before)|use (?:tdd\b|test[- ]driven)|follow (?:tdd\b|test[- ]driven)|practice tdd\b)", "testsFirst verify"),
 ("diff",        A+r"(?:review (?:all |every |the )?(?:diffs?\b|(?:ai|claude)[- ]generated code|claude'?s (?:changes|code|output))|read (?:the |every )?diffs?\b)", "reviewDiff"),
 ("shortmd",     A+r"keep (?:your |the )?`?claude\.md`?(?: files?)? (?:short|concise|small|lean|brief|focused|under \d+)", "shortClaudeMd"),
 ("rulemd",      A+r"(?:add|document|put|record|write) [^.]{0,60}\b(?:in|to) (?:your |the )?`?claude\.md\b", "ruleInClaudeMd"),
 ("compact",     A+r"(?:use|run) `?/compact\b", "compact"),
 ("noautocompact", r"(?:disable|turn off|"+NO+r"(?:rely on|let)) auto[- ]?compact", "!autoCompact"),
 ("clear",       A+r"(?:use|run) `?/clear\b|"+A+r"clear (?:the )?context\b", "clear"),
 ("fresh",       A+r"start (?:a )?(?:new|fresh) (?:session|conversation|chat)s?\b", "freshSession"),
 ("rewind",      A+r"(?:use `?/rewind\b|rewind (?:instead|rather))", "rewind"),
 ("subagent",    A+r"(?:use|spawn|delegate (?:\w+ ){0,3}to) (?:a )?(?:custom |specialized )?sub-?agents?\b", "runInSubagent"),
 ("nosubagent",  NO+r"(?:use|spawn|launch) (?:\w+ )?sub-?agents?\b", "!runInSubagent"),
 ("command",     A+r"(?:create|use|write) (?:custom )?(?:slash )?commands? (?:for|to)\b", "useCommand"),
 ("worktree",    A+r"use (?:git )?worktrees?\b", "worktrees"),
 ("parallel",    A+r"(?:use agent teams|run (?:multiple |several )?(?:claude )?(?:agents|sessions|instances) in parallel)", "parallelAgents"),
 ("noparallel",  NO+r"(?:use agent teams|run (?:\w+ )?(?:agents|sessions) in parallel|parallelize)", "!parallelAgents"),
 ("hookfmt",     A+r"(?:use|add|configure|set up) (?:a )?(?:posttooluse )?hooks? (?:for|to) (?:auto[- ]?)?format", "formatHook"),
 ("skipperm",    A+r"(?:use|run (?:claude )?with) `?--dangerously-skip-permissions\b", "skipPermissions"),
 ("noskipperm",  r"(?:"+NO+r"(?:use |run (?:claude )?with )?)`?--dangerously-skip-permissions\b", "!skipPermissions"),
 ("allow",       A+r"(?:use|configure|set up|add) (?:an? )?(?:permission )?allow ?lists?\b|"+A+r"(?:use|configure) `?/permissions\b", "allowlist"),
 ("sandbox",     A+r"(?:use|enable|run (?:claude )?in) (?:a |the )?(?:sandbox|`/sandbox|devcontainer|dev container)", "sandbox"),
 ("auto",        A+r"(?:use|enable) auto[- ]mode\b", "autoMode"),
 ("secrets",     NO+r"(?:commit|hard[- ]?code|store|check in|expose|log) (?:\w+ ){0,2}(?:secrets?|api keys?|credentials?|passwords?|tokens?|\.env)\b", "!secretsInRepo"),
 ("secrets2",    NO+r"(?:put|paste|include) (?:secrets?|api keys?|credentials?|passwords?)\b", "!secretsInRepo"),
 ("coauthor",    NO+r"(?:add|include) (?:the )?`?co-authored-by\b", "!coAuthorLine"),
 ("amend",       NO+r"(?:use )?(?:`?--amend\b|`?git commit --amend\b|amend (?:pushed |published )?commits?\b)", "!amendPushed"),
 ("noverify",    NO+r"(?:use )?(?:`?--no-verify\b|skip (?:the )?(?:tests|hooks|ci)\b|disable (?:ci|tests|hooks|checks)\b)", "!disableChecks"),
 ("commitoften", A+r"commit (?:early and )?(?:often|frequently)\b|"+A+r"commit (?:after (?:each|every))\b", "commitOften"),
 ("smallpr",     A+r"keep (?:your )?(?:prs?|pull requests?|commits?|changes|diffs) (?:small|focused|atomic)", "smallPR"),
 ("squash",      A+r"squash(?:[- ]merge)? (?:your |all |the )?(?:commits|prs|pull requests|before|every|feature)\b", "squashMerge"),
 ("specific",    A+r"be (?:specific|explicit|precise)\b(?=[^.]{0,60}\b(?:prompts?|requests?|instructions?|what you (?:want|need)|with claude|when asking|in your ask)\b)", "specificPrompt"),
 ("spec",        A+r"(?:write|create) (?:a )?(?:detailed )?spec(?:ification)?s? (?:first\b|before)", "writtenSpec"),
 ("nospec",      NO+r"(?:write|spend time on) (?:long |detailed )?(?:specs?|specifications?|prds?)\b", "!writtenSpec"),
 ("proto",       A+r"(?:(?:build|make|create) (?:a )?(?:quick |throwaway )?prototypes?\b|prototype (?:first\b|before\b|early\b))", "prototype"),
 ("explore",     A+r"(?:(?:explore|read|understand) (?:the )?(?:existing )?(?:code|codebase|relevant files)\b[^.]{0,30}before|ask claude to (?:explore|read)\b)", "exploreFirst"),
 ("paste",       NO+r"(?:paste|dump) (?:\w+ )?(?:large|whole|entire|huge)\b", "!pasteLargeFiles"),
 ("cite",        A+r"(?:cite (?:your )?sources?|verify (?:facts|claims))\b", "citeSources"),
 ("opus",        A+r"(?:use|switch to) opus\b", "useOpus"),
 ("haiku",       A+r"(?:use|switch to) haiku\b", "useHaiku"),
 ("ultrathink",  A+r"(?:use )?(?:`)?ultrathink\b", "ultrathink"),
 ("voice",       A+r"(?:use )?(?:`/voice|voice (?:input|dictation|prompting))", "voice"),
 ("statusline",  A+r"(?:use|configure|set up) (?:a |the )?status ?line\b", "statusLine"),
 ("thirdparty",  A+r"(?:review|vet|audit|inspect) (?:third[- ]party )?(?:mcp servers?|plugins?|skills?|dependencies) before", "reviewThirdParty"),
 ("skilldesc",   A+r"(?:write|keep|make) (?:clear |specific )?(?:skill )?(?:trigger )?descriptions?\b[^.]{0,30}(?:trigger|skill)", "triggerDescription"),
]
# Qualifiers we can interpret. Any other condition word makes us drop the line.
QUALIFIERS = [
 (r"\b(?:for|on|before) (?:any )?(?:complex|large|big|non-?trivial|multi-?step|multi-?file)\b[^.,;]*", "complexTask"),
 (r"\bfor (?:simple|trivial|small|one-?line)\b[^.,;]*", "simpleTask"),
 (r"\b(?:for|when fixing|after fixing) (?:a )?bugs?\b[^.,;]*", "bugfix"),
 (r"\bbetween (?:unrelated |different )?tasks\b|\bfor (?:each )?(?:new|unrelated|different) tasks?\b|\bwhen switching tasks\b", "switchingTask"),
 (r"\bfor independent (?:tasks|work)\b", "independent"),
 (r"\bin (?:an )?(?:isolated (?:environment|container)|containers?|sandbox(?:es|ed environments?)?|vms?)\b", "isolatedEnvironment"),
]
CONDITION_WORDS = re.compile(r"\b(if|when|whenever|unless|except|only|while|until|once|after|during|outside|instead|rather|but|without)\b")
NEGATION = re.compile(r"\b(not|never|no|don'?t|avoid|skip|stop)\b")

def clean(line):
    s = re.sub(r"^(>\s*)+", "", line.strip())
    s = re.sub(r"^([-*+]|\d+[.)])\s+(\[[ x]\]\s+)?", "", s)
    return s.strip("| ").strip() if s.startswith("|") else s

def sentences(line):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", clean(line))
    text = re.sub(r"[*_✅❌⚠️🚫💡🔥\"“”]", "", text).strip().lower()
    text = re.sub(r"^[^.:|]{1,40}:\s+", "", text)  # a short label such as "testing:"
    return [t.strip() for t in re.split(r"(?<=[.!;])\s+", text)]

def encode(plain):
    """(conditions, demands, rule name) for one sentence, or None."""
    plain = plain.rstrip(";")
    if not (12 <= len(plain) <= 220 and len(plain.split()) >= 3) or plain.endswith(("?", ":")) or plain.count("|") > 0:
        return None
    for name, pattern, demands in RULES:
        m = re.match(r"(?:" + pattern + r")", plain)
        if not m:
            continue
        rest, cond = plain[m.end():], []
        head = re.split(r"(?<=[.!])\s|\s[—–-]\s|\s\(", rest)[0]  # only the first clause
        for q, flag in QUALIFIERS:
            if re.search(q, head):
                cond.append(flag)
                head = re.sub(q, "", head)
        if CONDITION_WORDS.search(head) or NEGATION.search(head):
            return None
        if name == "compact" and not cond:
            cond = ["compaction"]
        if name == "clear" and "switchingTask" not in cond and not re.search(r"context\b", plain):
            return None
        if name == "subagent" and not cond:
            cond = ["onlyConclusionNeeded"] if re.search(r"research|explor|investigat|search", plain) else []
        if name in ("command",):
            cond = ["workflow"]
        if name in ("worktree", "parallel", "noparallel"):
            cond = cond or ["parallel"]
        if name in ("skilldesc",):
            cond = ["authoringSkill"]
        return tuple(sorted(cond)), tuple(sorted(demands.split())), name
    return None
