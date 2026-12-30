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
 ("spec",        A+r"(?:write|create) (?:a )?(?:detailed )?spec(?:ification)?s? (?:first\b|before(?: (?:coding|code|implementing|implementation|you code|writing code))?\b)", "writtenSpec"),
 ("nospec",      NO+r"(?:write|spend time on) (?:long |detailed )?(?:specs?|specifications?|prds?)\b", "!writtenSpec"),
 ("proto",       A+r"(?:(?:build|make|create) (?:a )?(?:quick |throwaway )?prototypes?\b|prototype (?:first\b|before\b|early\b))", "prototype"),
 ("explore",     A+r"(?:(?:explore|read|understand) (?:the )?(?:existing )?(?:code|codebase|relevant files)\b[^.]{0,30}before|ask claude to (?:explore|read)\b)", "exploreFirst"),
 ("paste",       NO+r"(?:paste|dump) (?:\w+ )?(?:large|whole|entire|huge)\b", "!pasteLargeFiles"),
 ("cite",        A+r"(?:cite (?:your )?sources?|verify (?:facts|claims))\b", "citeSources"),
 ("opus",        A+r"(?:use|switch to) opus\b", "useOpus"),
 ("haiku",       A+r"(?:use|switch to) haiku\b", "useHaiku"),
 ("ultrathink",  A+r"(?:use )?(?:`)?ultrathink\b", "ultrathink"),
 ("voice",       A+r"(?:use (?:`/voice|voice (?:input|dictation|prompting))|`/voice)", "voice"),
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
 (r"\bfor (?:research|exploration|investigations?|(?:codebase |code )?search(?:es|ing)?)\b(?: tasks?)?", "onlyConclusionNeeded"),
 (r"\bin (?:an )?(?:isolated (?:environment|container)|containers?|sandbox(?:es|ed environments?)?|vms?)\b", "isolatedEnvironment"),
]
CONDITION_WORDS = re.compile(r"\b(if|when|whenever|unless|except|only|while|until|once|after|during|outside|instead|rather|but|without)\b")
NEGATION = re.compile(r"\b(not|never|no|don'?t|avoid|skip|stop)\b")

# Actions that can be asked both ways, so a dropped restriction makes a false clash. A rule for one of
# them fires only when nothing but a condition it understands, or a reason, follows the match.
STRICT = {"plan", "plan2", "noplan", "subagent", "nosubagent", "parallel", "noparallel", "spec", "nospec",
          "skipperm", "noskipperm"}
# Where the request ends and its explanation begins.
BOUNDARY = re.compile(r"(?<=[.!;])\s|\s[—–-]{1,2}\s|\s\(|:\s|,?\s(?=(?:so|because|since)\b)|"
                      r",?\s(?=to (?:keep|avoid|save|preserve|reduce|protect|isolate|speed)\b)|,\s(?=then\b)")
# Words after a match that restrict nothing.
HARMLESS = re.compile(r"\bby default\b|\bwith `?/plan`?(?: or shift\+tab)?|\bor `?bypasspermissions`?")
# A heading or lead-in under which "Use X" means the opposite.
DONT = re.compile(r"^(?:❌\s*)?(?:(?:what )?(?:not to do|to avoid)|don['’]?ts?|do not|never(?: do)?|avoid|"
                  r"anti[- ]?patterns?|(?:common )?(?:mistakes|pitfalls)(?: to avoid)?|bad)$", re.I)
NEGATED = re.compile(r"^[^a-z0-9]*(never|do not|don['’]?t|avoid|no)\b", re.I)

LINK_ONLY = re.compile(r"^\[[^\]]*\]\([^)]*\)\.?$|^[^()]*\(/[\w/.#-]+\)$")  # a table of contents, not advice

# A lead-in such as "**NEVER** (without asking):" or "Don't use:" bans each item of the list under it.
# One that ends in "when", "if" or "for" ("Do not use this skill for:") lists situations, not actions.
LEADIN = re.compile(r"^(?:❌\s*)?(?:(?:you|we|claude|agents?|the agent)\s+(?:must|should|shall|will|do|does)?\s*)?(never|not|do not|don['’]?ts?|avoid|must not|forbidden|prohibited|banned)\b(.{0,60})$", re.I)
SITUATIONS = re.compile(r"\b(?:when|whenever|if|for|where|unless|in which)$", re.I)
LIST = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s")


def lead_in(label):
    """What a negating lead-in does to the list under it: ("never", verb words, conditions) or "skip"."""
    m = LEADIN.match(label)
    if not m:
        return None
    rest = m.group(2).strip()
    if SITUATIONS.search(rest.rstrip(" )")):
        return "skip"
    cond = tuple(c.strip().lower() for c in re.findall(r"\(([^)]{1,60})\)", rest))
    rest = re.sub(r"\([^)]*\)", "", rest)
    rest = re.sub(r"^(?:do\s+)?(?:these|this|the following|any of these|any of the following)\b", "", rest.strip(), flags=re.I).split()
    if len(rest) > 3:  # "Don't mix fixtures and imports in one test:" asks something itself; what follows shows it
        return "skip"
    return ("never", " ".join(rest).lower(), cond)


def prose(text):
    """(number, line, under_dont, headings) for each line that can hold advice.

    under_dont is False, "mistake" (a list of mistakes: a plain verb may be the mistake or its remedy),
    "skip", or ("never", verb, conditions) under a lead-in that bans each item. headings also holds the
    lead-in a list is under, so "When deploying:" can be read as a condition. Code blocks, comments,
    frontmatter and headings are left out."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((i + 1 for i, l in enumerate(lines[1:], 1) if l.strip() == "---"), 0)
    fence, comment, dont, headings, lead = None, False, None, [], None
    for n, line in enumerate(lines[start:], start + 1):
        s = line.strip()
        mark = re.match(r"(`{3,}|~{3,})", s)
        if fence:
            if mark and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence):
                fence = None
            continue
        if mark:
            fence = mark.group(1)
            continue
        if comment or s.startswith("<!--"):
            comment = "-->" not in s
            continue
        if not s:
            continue
        heading = re.match(r"(#+)\s*", s)
        item = LIST.match(line)
        if lead and (heading or not item or len(item.group(1)) <= lead[0]):
            lead = None  # a lead-in covers the list under it, and no more
        label = re.sub(r"[*_]", "", clean(s[heading.end():] if heading else s)).strip()
        if heading:
            level = len(heading.group(1))
            headings = [h for h in headings if h[0] < level] + [(level, label.rstrip(":"))]
            if dont and level <= dont[0]:
                dont = None
        if not heading and label.endswith(":"):
            kind = lead_in(label.rstrip(": ")) or ("mistake" if DONT.match(label.rstrip(": ")) else None)
            lead = (len(item.group(1)) if item else -1, kind, label.rstrip(": "))
            continue
        if heading and (DONT.match(label.rstrip(":")) or lead_in(label.rstrip(":"))):
            dont = (level, lead_in(label.rstrip(":")) or "mistake")
            continue
        if heading or s.startswith(("<", "!")) or len(line) > 1000 or LINK_ONLY.match(clean(line)):
            continue
        negated = bool(NEGATED.match(clean(line).replace("*", "")))
        under = lead[1] if lead and lead[1] else dont[1] if dont else ("mistake" if s.lstrip("-*+ ").startswith("❌") else False)
        names = [h[1] for h in headings] + ([lead[2]] if lead and not lead[1] else [])
        yield n, line, False if negated else under, names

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
        head = BOUNDARY.split(rest)[0]  # only the first clause
        for q, flag in QUALIFIERS:
            if re.search(q, head):
                cond.append(flag)
                head = re.sub(q, "", head)
        if CONDITION_WORDS.search(head) or NEGATION.search(head):
            return None
        if name in STRICT and HARMLESS.sub("", head).strip(" .,:;!`)"):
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
