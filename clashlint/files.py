"""Which files hold instructions, what each applies to, and what they import.

Follows https://code.claude.com/docs/en/memory: nested files apply to their directory, rules may
be limited by `paths:`, and `@path` imports are expanded to a depth of four.
"""
import os, pathlib, re

SKIP_DIRS = {"node_modules", "vendor", "dist", "build", "target", "venv", "worktrees", "__pycache__",
             "fixtures", "__fixtures__", "testdata"}  # test data: its contradictions are planted
NAMES = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md")
# Subagents, skills, commands and output styles speak to one worker or one task.
PRIVATE = re.compile(r"(^|/)\.claude/(agents|skills|commands|output-styles)/")
IMPORT = re.compile(r"(?<![\w`@.])@((?:\\ |[^\s`\"'<>()\[\]])+)")
MAX_DEPTH = 4


def inside(path, root):
    return path.resolve().is_relative_to(root.resolve())


def _walk(root):
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and (d == ".claude" or not d.startswith(".")))
        for n in sorted(names):
            yield pathlib.Path(base) / n


def discover(root):
    """Instruction files under root. Links that leave it are left out."""
    out = []
    for f in _walk(root):
        rel = f.relative_to(root).as_posix()
        if not (f.name in NAMES or (f.suffix == ".md" and re.search(r"(^|/)\.claude/(rules|agents|commands|output-styles)/", rel))
                or (f.name == "SKILL.md" and PRIVATE.search(rel))):
            continue
        if f.is_file() and inside(f, root):
            out.append(f)
    return out


def user_files(home):
    """Personal instructions, from the Claude configuration directory."""
    out = [home / "CLAUDE.md"] + sorted((home / "rules").glob("**/*.md"))
    return [f for f in out if f.is_file()]


def rule_paths(text):
    """The `paths:` globs of a rule's frontmatter, or []."""
    m = re.match(r"---\n(.*?)\n---(\n|$)", text, re.S)
    if not m:
        return []
    lines, found = m.group(1).split("\n"), []
    for i, line in enumerate(lines):
        k = re.match(r"paths\s*:\s*(.*)$", line)
        if not k:
            continue
        if k.group(1):
            found = re.split(r",\s*(?![^{]*\})", k.group(1).strip("[] "))
        else:
            for item in lines[i + 1:]:
                v = re.match(r"\s*-\s+(.*)$", item)
                if not v:
                    break
                found.append(v.group(1))
    return [g for g in (x.strip().strip("\"'") for x in found) if g]


def scope_of(path, root, text):
    """{"private": file or None, "dir": directory, "globs": [...]}; "" is the whole project."""
    scope = {"private": None, "dir": "", "globs": []}
    if not inside(path, root):
        return scope
    rel = path.resolve().relative_to(root.resolve()).as_posix()
    if PRIVATE.search(rel):
        scope["private"] = rel
        return scope
    at = re.search(r"(^|/)\.claude(/|$)", rel)
    scope["dir"] = rel[:at.start()] if at else rel.rpartition("/")[0]
    if re.search(r"(^|/)\.claude/rules/", rel):
        scope["globs"] = rule_paths(text)
    return scope


def _expand(glob):
    m = re.search(r"\{([^{}]*)\}", glob)
    if not m:
        return [glob]
    return [x for alt in m.group(1).split(",") for x in _expand(glob[:m.start()] + alt + glob[m.end():])]


def _nested(a, b):
    return not a or not b or a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _prefix(glob):
    """The directories a glob is certainly under."""
    parts = []
    for p in glob.lstrip("./").split("/")[:-1]:
        if re.search(r"[*?\[]", p):
            break
        parts.append(p)
    return "/".join(parts)


def _globs_meet(a, b):
    ext = lambda g: (m := re.search(r"\.(\w+)$", g)) and m.group(1)
    return _nested(_prefix(a), _prefix(b)) and not (ext(a) and ext(b) and ext(a) != ext(b))


def overlap(a, b):
    """Could both scopes apply to the same work? Errs towards yes for globs."""
    if a["private"] or b["private"]:
        return a["private"] == b["private"]
    if not _nested(a["dir"], b["dir"]):
        return False
    ga = [x for g in a["globs"] for x in _expand(g)]
    gb = [x for g in b["globs"] for x in _expand(g)]
    if ga and gb:
        return any(_globs_meet(x, y) for x in ga for y in gb)
    other = b["dir"] if ga else a["dir"]
    return not (ga or gb) or any(_nested(_prefix(g), other) for g in ga or gb)


def imports(path, text):
    """Paths named by `@` outside code, resolved against the file's directory."""
    fence = None
    for line in text.split("\n"):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark:
            fence = None if fence and mark.group(1).startswith(fence) else fence or mark.group(1)
            continue
        if fence:
            continue
        for m in IMPORT.finditer(re.sub(r"(`+).*?\1", " ", line)):
            name = m.group(1).replace("\\ ", " ").rstrip(".,;:!?")
            target = pathlib.Path(os.path.expanduser(name))
            target = target if target.is_absolute() else path.parent / target
            try:
                if target.is_file():
                    yield target
            except OSError:
                pass


def load(files, root, home=None):
    """[(path, text, scope)] for the files and what they import, and the imports left unread.

    An imported file applies where its importer does. A project file may import from outside the
    project only out of the user's own configuration directory, and only when that is being read."""
    out, skipped, seen = [], [], set()
    read = lambda f: f.read_text(encoding="utf-8-sig", errors="replace")

    def add(f, scope, depth, trusted):
        key = (f.resolve(), str(scope))
        if key in seen:
            return
        seen.add(key)
        text = read(f)
        scope = scope or scope_of(f, root, text)
        out.append((f, text, scope))
        if depth == MAX_DEPTH or not (f.name in NAMES or depth):
            return
        for t in imports(f, text):
            if trusted or inside(t, root) or (home and inside(t, home)):
                add(t, scope, depth + 1, trusted or bool(home and inside(t, home)))
            else:
                skipped.append(t)

    for f in user_files(home) if home else []:
        add(f, {"private": None, "dir": "", "globs": rule_paths(read(f))}, 0, True)
        if f.name == "CLAUDE.md":  # user files may import from anywhere
            for t in imports(f, read(f)):
                add(t, {"private": None, "dir": "", "globs": []}, 1, True)
    named = {f.resolve() for f in files}
    imported = set()
    for f in files:  # what an importer brings in takes the importer's scope, not its own
        if f.name in NAMES:
            imported |= {t.resolve() for t in imports(f, read(f))} & named
    for f in sorted(files, key=lambda f: f.resolve() in imported):
        if f.resolve() not in {p.resolve() for p, _, _ in out}:
            add(f, None, 0, False)
    return out, skipped
