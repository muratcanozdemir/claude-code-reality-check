#!/usr/bin/env python3
"""Mine advice from many repositories and encode it by rule, not by hand.

Usage: mine.py CLONES_DIR      (clones named owner__repo; reads *.md only)
A line is kept only if it matches a narrow pattern for a demand already in the vocabulary.
Writes evidence/mined.jsonl and ClaudeCode/Mined.lean. Precision is estimated separately.
"""
import collections, hashlib, json, multiprocessing, pathlib, re, subprocess, sys

CAP = 5000
PER_REPO_POSITION = 10
root = pathlib.Path(__file__).parent.parent

SKIP_PATH = re.compile(
    r"(^|/)(\.github|node_modules|vendor|fixtures?|tests?|changelog|translations?|i18n|locales?|zh|ja|ko|fr|es|de|pt|research|"
    r"releases?|evals?(?:[-_][\w.-]+)?|benchmarks?)(/|$)|(^|/)(CHANGELOG|RELEASE|CONTRIBUTING|SECURITY|"
    r"CODE_OF_CONDUCT)[^/]*\.md$|[._-](zh|cn|ja|ko|fr|es|de|pt|ru|tr)(-[a-z]{2})?\.md$", re.I)

# Files that instruct an agent in one project, as opposed to advice written for readers.
INSTRUCTION = re.compile(r"(^|/)[^/]*(claude|agents?|skills?|commands?|prompts?|rules|instructions?|personas?|roles?|harness|"
                         r"plugins?|templates?|examples?|hooks)[^/]*(/|$)|(^|/)(GEMINI)[^/]*\.md$", re.I)
# The path is not enough: a file that addresses an agent, or has agent/skill frontmatter, is instructions too.
ADDRESSES_AGENT = re.compile(r"\byou are (?:a|an|the|now|running|claude)\b|\A---\n(?:[^\n]*\n){0,8}?(?:name|allowed-tools|tools|model):|"
                             r"\$ARGUMENTS", re.I)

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

PERMISSIVE = {"MIT", "Apache-2.0", "CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "Unlicense", "MIT-0", "BSD-3-Clause"}

def licence(d):
    texts = [f.read_text(errors="replace")[:4000] for f in d.glob("LICEN*") if f.is_file() and not f.is_symlink()]
    t = " ".join(" ".join(texts).split())
    for name, needle in [("MIT", "Permission is hereby granted, free of charge"), ("Apache-2.0", "Apache License"),
                         ("CC0-1.0", "CC0 1.0"), ("CC-BY-SA-4.0", "Attribution-ShareAlike 4.0"),
                         ("Unlicense", "free and unencumbered software")]:
        if needle.lower() in t.lower():
            return name
    if "Attribution 4.0 International" in t and "NonCommercial" not in t and "NoDeriv" not in t:
        return "CC-BY-4.0"
    return "other" if texts else "none"

ANY = re.compile("|".join(f"(?:{p})" for _, p, _ in RULES))

def scan(d):
    """All matching sentences in one repository, before de-duplication."""
    repo = d.name.replace("__", "/")
    try:
        sha = subprocess.check_output(["git", "-C", str(d), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
    except subprocess.CalledProcessError:
        return []
    out, per, lic = [], collections.Counter(), None
    for f in sorted(d.rglob("*.md")):
        rel = f.relative_to(d).as_posix()
        if f.is_symlink() or not f.is_file() or SKIP_PATH.search(rel) or f.stat().st_size > 300_000:
            continue
        fenced = False
        text = f.read_text(errors="replace")
        kind = "instruction" if INSTRUCTION.search(rel) or ADDRESSES_AGENT.search(text[:3000]) else "advice"
        for n, line in enumerate(text.split("\n"), 1):
            if line.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                continue
            if fenced or len(line) > 1000 or line.lstrip().startswith(("#", "<", "!")):
                continue
            for sentence in sentences(line):
                if not ANY.match(sentence):
                    continue
                e = encode(sentence)
                if not e or per[e[:2]] >= 4 * PER_REPO_POSITION:
                    continue
                per[e[:2]] += 1
                lic = lic or licence(d)
                out.append({"repo": repo, "commit": sha, "path": rel, "line": n, "licence": lic,
                            "kind": kind,
                            "sentence": sentence, "quote": clean(line),
                            "cond": list(e[0]), "demands": list(e[1]), "rule": e[2]})
    return out

def main():
    base = pathlib.Path(sys.argv[1])
    seen, found, per = set(), [], collections.Counter()
    for q in map(json.loads, (root / "evidence/corpus.jsonl").read_text().splitlines()):
        seen.add(q["url"])
    repos = [d for d in sorted(base.iterdir())
             if d.name.lower() != "shanraisshan__claude-code-best-practice"]
    with multiprocessing.Pool() as pool:
        results = pool.map(scan, repos, chunksize=4)
    for c in (c for r in results for c in r):
        meaning = (tuple(c["cond"]), tuple(c["demands"]))
        # the same sentence with the same meaning counts once, wherever it was copied
        key = (re.sub(r"\W+", "", c["sentence"]), meaning)
        url = f"https://github.com/{c['repo']}/blob/{c['commit']}/{c['path']}?plain=1#L{c['line']}"
        if key in seen or url in seen or per[c["repo"], meaning] >= PER_REPO_POSITION:
            continue
        seen.add(key)
        per[c["repo"], meaning] += 1
        found.append(c)
    available = len(found)
    found = found[:CAP] if available <= CAP else [found[i * available // CAP] for i in range(CAP)]
    positions = sorted({(tuple(c["cond"]), tuple(c["demands"])) for c in found})
    for c in found:
        assert c["quote"] in (base / c["repo"].replace("/", "__") / c["path"]).read_text(errors="replace").split("\n")[c["line"] - 1]
        c["position"] = positions.index((tuple(c["cond"]), tuple(c["demands"])))
        lines = (base / c["repo"].replace("/", "__") / c["path"]).read_text(errors="replace").split("\n")
        del c["quote"], c["sentence"]  # source text is never published
        c["line_sha256"] = hashlib.sha256(lines[c["line"] - 1].encode()).hexdigest()
        c["url"] = f"https://github.com/{c['repo']}/blob/{c['commit']}/{c['path']}?plain=1#L{c['line']}"
    (root / "evidence/mined.jsonl").write_text("".join(json.dumps(c) + "\n" for c in found))

    def lits(items):
        return ", ".join(f"(.{x.lstrip('!')}, {'false' if x[0] == '!' else 'true'})" for x in items)
    defs = [f"def m{i} : Tip := ⟨{100000 + i}, [⟨[{lits(c)}], [{lits(d)}]⟩]⟩" for i, (c, d) in enumerate(positions)]
    ids = [str(c["position"]) for c in found]
    chunks = [f"def claimChunk{k // 250} : List Nat :=\n  [{', '.join(ids[k:k + 250])}]" for k in range(0, len(ids), 250)]
    (root / "ClaudeCode/Mined.lean").write_text(
        "import ClaudeCode.AllClashes\n/- Generated by `tools/mine.py`. Claims mined by rule collapse into a few distinct\n"
        "positions `mN` (numbered 100000+N); `claimPositions` gives each claim's position. -/\n"
        "namespace ClaudeCode.All\n\n" + "\n".join(defs) + "\n\ndef positions : List Tip :=\n  ["
        + ", ".join(f"m{i}" for i in range(len(positions))) + "]\n\n" + "\n".join(chunks)
        + "\n\ndef claimPositions : List Nat := " + " ++ ".join(f"claimChunk{k}" for k in range(len(chunks)))
        + "\n\nend ClaudeCode.All\n")
    print(collections.Counter(c["kind"] for c in found), collections.Counter(c["licence"] for c in found))
    print(len(repos), "repos;", available, "claims matched;", len(found), "kept;", len(positions), "positions")
    print(len({c["repo"] for c in found}), "repos contribute;", collections.Counter(c["rule"] for c in found).most_common())

if __name__ == "__main__":
    main()
