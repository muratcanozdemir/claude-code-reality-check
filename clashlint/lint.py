"""Read instruction files, encode the lines the rules understand, and report opposite demands.

Two demands clash when one asks for an action the other forbids, both conditions can hold, and the
files they are in can apply to the same work. The first two are the `check` of the Lean model, with
one addition: a task is not both simple and complex. Settings such as the package manager also clash
when two different values are asked for.
"""
import argparse, json, os, pathlib, re, sys

from . import choices, meaning, usual
from .claims import claims, opposed
from .files import discover, load, overlap
from .rules import encode, prose, sentences

EXCLUSIVE = [{"complexTask", "simpleTask"}]
IGNORE = "clashlint-ignore"


def parse(text):
    """(demands, lines of prose) for one file. A demand has line, text, cond and demands or choice."""
    found, count = [], 0
    for n, line, inverted, headings in prose(text):
        count += 1
        if IGNORE in line:
            continue
        item = {"line": n, "text": line.strip()}
        for sentence in sentences(line):
            e = encode(sentence)
            if e and not inverted:
                found.append({**item, "cond": list(e[0]), "demands": list(e[1])})
        if not inverted:
            found += [{**item, "cond": [], "demands": [], "choice": c} for c in choices.read(line, headings)]
    return found, count


def clash(a, b):
    """What a and b dispute, or [] if they cannot both apply or do not disagree."""
    if "choice" in a or "choice" in b:
        if "choice" not in a or "choice" not in b:
            return []
        c = choices.clash(a["choice"], b["choice"])
        return [c] if c else []
    cond = set(a["cond"]) | set(b["cond"])
    if any(pair <= cond for pair in EXCLUSIVE):
        return []
    other = set(b["demands"])
    return sorted({d.lstrip("!") for d in a["demands"] if (d[1:] if d[0] == "!" else "!" + d) in other})


def find_clashes(demands):
    out = []
    for i, a in enumerate(demands):
        for b in demands[i + 1:]:
            if "scope" in a and not overlap(a["scope"], b["scope"]):
                continue
            actions = clash(a, b)
            if actions:
                out.append({"actions": actions, "when": sorted(set(a["cond"]) | set(b["cond"])), "a": a, "b": b})
    return out


def words(name):
    return name if " " in name else re.sub(r"([a-z])([A-Z])", r"\1 \2", name).lower()


def describe(c):
    what = ", ".join(map(words, c["actions"]))
    if "choice" in c["a"]:
        values = [c[k]["choice"][1] if c[k]["choice"][2] else "not " + c[k]["choice"][1] for k in "ab"]
        what += f": {values[0]} against {values[1]}"
    return what, " and ".join(map(words, c["when"])) or "always"


def printable(text):
    """Drop control characters, so a file cannot drive the terminal or the CI log."""
    return "".join(c for c in text if c.isprintable() or c == " ")


def escape(text, prop=False):
    """Escape for a GitHub workflow command."""
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return text.replace(":", "%3A").replace(",", "%2C") if prop else text


def show(path):
    cwd = pathlib.Path.cwd()
    return path.relative_to(cwd).as_posix() if path.is_relative_to(cwd) else path.as_posix()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="claude-md-clash", description="Find instructions that ask for opposite things.")
    ap.add_argument("paths", nargs="*", help="files or directories (default: the instruction files here)")
    ap.add_argument("--format", choices=["text", "github", "json"], default="text")
    ap.add_argument("--no-fail", action="store_true", help="exit 0 even when there are clashes")
    ap.add_argument("--user", action=argparse.BooleanOptionalAction, default=None,
                    help="also read your own ~/.claude instructions (default: yes outside CI when no path is given)")
    ap.add_argument("--model", metavar="DIR", help="tuned weights: also match do and don't lines worded differently")
    ap.add_argument("--threshold", type=float, default=meaning.THRESHOLD, help="similarity --model needs (default %(default)s)")
    args = ap.parse_args(argv)

    root, files = pathlib.Path.cwd(), []
    for p in map(pathlib.Path, args.paths or ["."]):
        if p.is_dir():
            if len(args.paths) == 1:
                root = p.resolve()
            files += discover(p.resolve())
        elif p.is_file():
            files.append(p.absolute())
        else:
            print(f"claude-md-clash: no such file: {printable(str(p))}", file=sys.stderr)
            return 2
    user = args.user if args.user is not None else not args.paths and not os.environ.get("CI")
    home = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude") if user else None
    loaded, skipped = load(files, root, home)

    demands, prose_lines = [], 0
    for f, text, scope in loaded:
        found, n = parse(text)
        prose_lines += n
        demands += [{"path": show(f), **d, "scope": scope} for d in found]
    clashes = find_clashes(demands)
    for d in demands:
        d.pop("scope")
    read = len({(d["path"], d["line"]) for d in demands})
    shown, table = [(show(f), t, s) for f, t, s in loaded], usual.load()
    parsed = [(p, n, line, c) for p, text, _ in shown for n, line, *c in claims(text)]
    unusual = [{"path": p, "line": n, "text": line, "x": f"{c[1]} {c[2]}", "negated": c[0], "do": k[0], "dont": k[1]}
               for p, n, line, c in parsed if (k := usual.against(c, table))]
    exact = [{(c[k]["path"], c[k]["line"]) for k in "ab"} for c in clashes]
    pairs = [c for c in opposed(shown, overlap) if {(c[k]["path"], c[k]["line"]) for k in "ab"} not in exact]
    similar = []
    if args.model:  # candidates to read, like the parser's pairs: they never change the exit status
        told = [{(c[k]["path"], c[k]["line"]) for k in "ab"} for c in clashes + pairs]
        similar = [c for c in meaning.candidates(shown, meaning.load(args.model), overlap, args.threshold)
                   if {(c[k]["path"], c[k]["line"]) for k in "ab"} not in told]
    summary = (f"{len(clashes)} clash(es). {len(loaded)} file(s), {read} of {prose_lines} lines understood; "
               "the rest were not checked.")
    if skipped:
        summary += f" {len(skipped)} import(s) from outside the project not read."
    code = 1 if clashes and not args.no_fail else 0

    if args.format == "json":
        print(json.dumps({"files": [show(f) for f, _, _ in loaded], "lines": prose_lines, "understood": read,
                          "skippedImports": [str(t) for t in skipped], "clashes": clashes,
                          "claims": len(parsed), "opposed": pairs, "similar": similar, "unusual": unusual}, indent=2))
        return code
    for c in clashes:
        a, b = c["a"], c["b"]
        what, when = describe(c)
        if args.format == "github":
            msg = f"Opposite demands on {what} (when: {when}). Other line: {b['path']}:{b['line']}"
            print(f"::warning file={escape(a['path'], True)},line={a['line']},title=Instruction clash::{escape(msg)}")
        else:
            print(f"clash: {what} (when: {when})")
            for d in (a, b):
                print(f"  {printable(d['path'])}:{d['line']}  {printable(d['text'])[:160]}")
    for c in pairs:  # read by the general parser: to be judged, so they never change the exit status
        a, b = c["a"], c["b"]
        what = c["x"] + "".join(f", {w}" for w in c["clauses"])
        if args.format == "github":
            msg = f"Both do and don't: {what}. Other line: {b['path']}:{b['line']}"
            if a["under"] != b["under"]:
                msg += f". Under different headings: \"{a['under']}\" and \"{b['under']}\""
            print(f"::warning file={escape(a['path'], True)},line={a['line']},title=Do against don't::{escape(msg)}")
        else:
            print(f"do against don't: {printable(what)}")
            for d in (a, b):
                under = f"  (under: {printable(d['under'])[:60]})" if d["under"] else ""
                print(f"  {printable(d['path'])}:{d['line']}  {printable(d['text'])[:160]}{under}")
    for c in similar:
        a, b = c["a"], c["b"]
        if args.format == "github":
            msg = f"Do against don't, in other words (similarity {c['similarity']}). Other line: {b['path']}:{b['line']}"
            print(f"::warning file={escape(a['path'], True)},line={a['line']},title=Possible clash::{escape(msg)}")
        else:
            print(f"possible clash (similarity {c['similarity']})")
            for d in (a, b):
                print(f"  {printable(d['path'])}:{d['line']}  {printable(d['text'])[:160]}")
    for h in unusual:
        side = "not to" if h["dont"] > h["do"] else "to"
        msg = (f"Unusual: {max(h['do'], h['dont'])} of {h['do'] + h['dont']} repository owners who write about "
               f"\"{h['x']}\" say {side}")
        if args.format == "github":
            print(f"::notice file={escape(h['path'], True)},line={h['line']},title=Against the usual advice::{escape(msg)}")
        else:
            print(printable(msg))
            print(f"  {printable(h['path'])}:{h['line']}  {printable(h['text'])[:160]}")
    summary += (f" {len(parsed)} do/don't claim(s) read, {len(pairs)} pair(s) to check, "
                f"{len(unusual)} against the usual advice.")
    if args.model:
        summary += f" {len(similar)} possible clash(es) by meaning."
    print(summary if loaded else "No instruction files found.")
    return code
