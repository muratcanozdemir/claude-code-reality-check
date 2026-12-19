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
sys.path.insert(0, str(root))
from clashlint.rules import RULES, clean, encode, sentences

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
