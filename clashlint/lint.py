"""Read instruction files, encode the lines the rules understand, and report opposite demands.

Two demands clash when one asks for an action the other forbids and both conditions can hold.
This is the `check` of the Lean model, with one addition: a task is not both simple and complex.
"""
import argparse, json, pathlib, re, sys

from .rules import encode, sentences

DEFAULTS = ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", "AGENTS.md", ".claude/rules/**/*.md")
EXCLUSIVE = [{"complexTask", "simpleTask"}]
IGNORE = "clashlint-ignore"
# A heading or lead-in under which "Use X" means the opposite.
DONT = re.compile(r"^(?:❌\s*)?(?:(?:what )?(?:not to do|to avoid)|don['’]?ts?|do not|never(?: do)?|avoid|"
                  r"anti[- ]?patterns?|(?:common )?(?:mistakes|pitfalls)(?: to avoid)?|bad)$", re.I)
NEGATED = re.compile(r"^\W*(never|do not|don['’]?t|avoid|no)\b", re.I)


def discover(root):
    """Default instruction files under root, without repeats or links that leave it."""
    seen, out = set(), []
    for pattern in DEFAULTS:
        for f in sorted(root.glob(pattern)):
            real = f.resolve()
            if f.is_file() and real.is_relative_to(root.resolve()) and real not in seen:
                seen.add(real)
                out.append(f)
    return out


def parse(text):
    """(demands, lines of prose) for one file. A demand is a dict with line, text, cond, demands."""
    found, prose, fence, dont, comment = [], 0, None, None, False
    for n, line in enumerate(text.split("\n"), 1):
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
        label = re.sub(r"[*_:]", "", s[heading.end():] if heading else s).strip()
        if DONT.match(label):
            dont = len(heading.group(1)) if heading else 7  # 7: a lead-in, ended by any heading
            continue
        if heading:
            if dont and len(heading.group(1)) <= dont:
                dont = None
            continue
        if s.startswith(("<", "!")) or len(line) > 1000:
            continue
        prose += 1
        if IGNORE in line:
            continue
        for sentence in sentences(line):
            e = encode(sentence)
            if not e or (dont and not NEGATED.match(sentence)):
                continue
            found.append({"line": n, "text": s, "cond": list(e[0]), "demands": list(e[1])})
    return found, prose


def clash(a, b):
    """The actions a and b dispute, or [] if they cannot both apply or do not disagree."""
    cond = set(a["cond"]) | set(b["cond"])
    if any(pair <= cond for pair in EXCLUSIVE):
        return []
    other = set(b["demands"])
    return sorted({d.lstrip("!") for d in a["demands"] if (d[1:] if d[0] == "!" else "!" + d) in other})


def find_clashes(demands):
    out = []
    for i, a in enumerate(demands):
        for b in demands[i + 1:]:
            actions = clash(a, b)
            if actions:
                out.append({"actions": actions, "when": sorted(set(a["cond"]) | set(b["cond"])), "a": a, "b": b})
    return out


def words(name):
    return re.sub(r"([a-z])([A-Z])", r"\1 \2", name).lower()


def printable(text):
    """Drop control characters, so a file cannot drive the terminal or the CI log."""
    return "".join(c for c in text if c.isprintable() or c == " ")


def escape(text, prop=False):
    """Escape for a GitHub workflow command."""
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return text.replace(":", "%3A").replace(",", "%2C") if prop else text


def main(argv=None):
    ap = argparse.ArgumentParser(prog="claude-md-clash", description="Find instructions that ask for opposite things.")
    ap.add_argument("paths", nargs="*", help="files or directories (default: the instruction files here)")
    ap.add_argument("--format", choices=["text", "github", "json"], default="text")
    ap.add_argument("--no-fail", action="store_true", help="exit 0 even when there are clashes")
    args = ap.parse_args(argv)

    files = []
    for p in map(pathlib.Path, args.paths or ["."]):
        if p.is_dir():
            files += discover(p)
        elif p.is_file():
            files.append(p)
        else:
            print(f"claude-md-clash: no such file: {printable(str(p))}", file=sys.stderr)
            return 2
    demands, prose = [], 0
    for f in dict.fromkeys(files):
        found, n = parse(f.read_text(encoding="utf-8-sig", errors="replace"))
        prose += n
        demands += [{"path": f.as_posix(), **d} for d in found]
    clashes = find_clashes(demands)
    read = len({(d["path"], d["line"]) for d in demands})
    summary = (f"{len(clashes)} clash(es). {len(files)} file(s), {read} of {prose} lines understood; "
               "the rest were not checked.")

    if args.format == "json":
        print(json.dumps({"files": [f.as_posix() for f in files], "lines": prose, "understood": read,
                          "clashes": clashes}, indent=2))
        return 1 if clashes and not args.no_fail else 0
    for c in clashes:
        a, b = c["a"], c["b"]
        what = ", ".join(map(words, c["actions"]))
        when = " and ".join(map(words, c["when"])) or "always"
        if args.format == "github":
            msg = f"Opposite demands on {what} (when: {when}). Other line: {b['path']}:{b['line']}"
            print(f"::warning file={escape(a['path'], True)},line={a['line']},title=Instruction clash::{escape(msg)}")
        else:
            print(f"clash: {what} (when: {when})")
            for d in (a, b):
                print(f"  {printable(d['path'])}:{d['line']}  {printable(d['text'])[:160]}")
    if not files:
        summary = "No instruction files found."
    print(summary)
    return 1 if clashes and not args.no_fail else 0
