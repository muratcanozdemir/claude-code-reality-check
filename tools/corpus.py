#!/usr/bin/env python3
"""Collect advice lines from the cloned projects into evidence/corpus.jsonl.

Usage: corpus.py CLONES_DIR [TARGET]
Selection is by pattern matching, not by reading each line. Only links and line hashes are written.
"""
import collections, hashlib, json, pathlib, re, subprocess, sys

SKIP_PATH = re.compile(
    r"(^|/)(\.claude|\.github|\.agents|node_modules|skills|agents|examples?|templates?|fixtures?|"
    r"test|tests|changelog|translations?|i18n|zh|ja|ko|fr|es|research|resource-evaluations|"
    r"releases?|whitepapers|run|real-world/project|steps|landscape)(/|$)|(^|/)[^/]*(lab-|capstone)[^/]*\.md$|CHANGELOG|RELEASE|BACKUP|CONTRIBUTING|SECURITY|CODE_OF|"
    r"\.(fr|zh|ja|ko|es)\.md$|-(fr|zh|cn|ja|ko)\.md$", re.I)
# A line is advice if it opens with an imperative or contains a recommending word.
IMPERATIVE = re.compile(
    r"^(always|never|avoid|use|prefer|keep|start|run|write|don'?t|do not|ask|give|let|make|"
    r"create|add|check|review|test|verify|plan|break|be|set|limit|split|commit|read|clear|"
    r"compact|delegate|define|include|treat|choose|pick|switch|enable|disable|document|"
    r"update|monitor|provide|reference|store|scope|name|put|move|load|reserve|skip|stop|"
    r"treat|save|resume|iterate|invest|match|combine|separate)\b", re.I)
ADVICE = re.compile(r"\b(should|always|never|avoid|prefer|recommend(ed)?|best practice|"
                    r"don'?t|do not|instead of|rather than|works best|is better)\b", re.I)
TOPICS = [  # first match wins
    ("CLAUDE.md and memory", r"claude\.md|\bmemory\b|\.claude/rules"),
    ("Plan mode and specs", r"plan mode|\bplan(ning)?\b|\bspecs?\b|prototype|\bPRD\b"),
    ("Context, compaction and sessions", r"context|compact|/clear|\bsessions?\b|/resume|rewind"),
    ("Subagents and parallel work", r"sub-?agents?|agent teams?|parallel|worktree|multi-agent"),
    ("Skills, commands and hooks", r"\bskills?\b|slash command|\bcommands?\b|\bhooks?\b|plugin"),
    ("Testing and review", r"\btests?\b|\bTDD\b|verif|\breview|\bdebug"),
    ("Permissions and safety", r"permission|sandbox|secret|security|dangerously|credential|approv"),
    ("Models, cost and tokens", r"\b(opus|sonnet|haiku|fable)\b|\bmodel\b|\btokens?\b|\bcost"),
    ("Prompting", r"\bprompts?\b|\bask claude\b|\binstructions?\b"),
    ("Git, MCP and other", r"\bgit\b|commit|\bPRs?\b|pull request|\bMCP\b|\bclaude\b"),
]

def clean(line):
    s = line.strip()
    s = re.sub(r"^(>\s*)+", "", s)
    s = re.sub(r"^([-*+]|\d+[.)])\s+(\[[ x]\]\s+)?", "", s)
    if s.startswith("|"):
        s = s.strip("| ").strip()
    return s

def candidates(root):
    for f in sorted(root.rglob("*.md")):
        rel = f.relative_to(root).as_posix()
        if f.is_symlink() or SKIP_PATH.search(rel):
            continue
        fenced = False
        for n, line in enumerate(f.read_text(errors="replace").split("\n"), 1):
            if line.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                continue
            if fenced or line.lstrip().startswith(("#", "<", "!", "[!", "    $")):
                continue
            s = clean(line)
            plain = re.sub(r"[*_`✅❌⚠️\"“]", "", s).strip()
            if not (35 <= len(s) <= 400 and len(plain.split()) >= 6):
                continue
            if s.endswith((":", "?")) or plain.startswith("[") or s.count("|") > 2 or "](#" in s:
                continue
            if not (IMPERATIVE.match(plain) or ADVICE.search(plain)):
                continue
            # A wrapped sentence fragment is not a claim on its own.
            if plain[0].islower() or not (s.rstrip("*_`)\"” |").endswith((".", "!")) or
                                          re.match(r"\s*([-*+|]|\d+\.)", line)):
                continue
            if re.search(r"^\W*(fixed|added|improved|changed|removed|update)\b|moved to|^`[^`]+`\s*[:|]", plain, re.I) \
                    or re.match(r"\W*`/", s):
                continue  # release notes, stubs and command reference entries
            if re.search(r"claude (code )?now\b|\bretired\b|practice (copy|folder|project)|this lesson|teardown|"
                         r"bakery|\.practice", s, re.I) or s.startswith("`"):
                continue  # feature news, tutorial exercises and setting descriptions
            topic = next((t for t, p in TOPICS if re.search(p, plain, re.I)), None)
            if topic:
                yield rel, n, s, topic

def main():
    base = pathlib.Path(sys.argv[1])
    target = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    pools, meta, seen = collections.defaultdict(list), {}, set()
    for d in sorted(base.iterdir()):
        repo = d.name.replace("__", "/")
        meta[repo] = subprocess.check_output(["git", "-C", str(d), "rev-parse", "HEAD"], text=True).strip()
        for rel, n, s, topic in candidates(d):
            key = re.sub(r"\W+", "", s.lower())
            if key not in seen:
                seen.add(key)
                pools[repo, topic].append((rel, n, s))
    available = sum(map(len, pools.values()))
    # Round-robin over (repo, topic), spreading picks across each pool, so no big repo dominates.
    order = {k: [v[i] for i in sorted(range(len(v)), key=lambda i: (i * 0.6180339887) % 1)]
             for k, v in pools.items()}
    picked = []
    while len(picked) < target and any(order.values()):
        for k in sorted(order):
            if order[k] and len(picked) < target:
                rel, n, s = order[k].pop(0)
                repo, topic = k
                picked.append({"repo": repo, "commit": meta[repo], "path": rel, "line": n,
                               "topic": topic, "quote": s,
                               "url": f"https://github.com/{repo}/blob/{meta[repo]}/{rel}?plain=1#L{n}"})
    for c in picked:  # every quote must be on its cited line
        lines = (base / c["repo"].replace("/", "__") / c["path"]).read_text(errors="replace").split("\n")
        assert c["quote"] in lines[c["line"] - 1], c["url"]
    for c in picked:  # publish a hash of the line, never the line
        lines = (base / c["repo"].replace("/", "__") / c["path"]).read_text(errors="replace").split("\n")
        del c["quote"]
        c["line_sha256"] = hashlib.sha256(lines[c["line"] - 1].encode()).hexdigest()
    ev = pathlib.Path(__file__).parent.parent / "evidence"
    picked.sort(key=lambda c: (c["topic"], c["repo"], c["path"], c["line"]))
    (ev / "corpus.jsonl").write_text("".join(json.dumps(c) + "\n" for c in picked))
    print(len(picked), "picked of", available)
    print(collections.Counter(c["repo"] for c in picked))
    print(collections.Counter(c["topic"] for c in picked))

main()
