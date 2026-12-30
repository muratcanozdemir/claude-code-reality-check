"""Settings where a project picks one value: package manager, indentation, line length, and so on.

Linter only; these are not part of the Lean model or the mined data. A sentence counts only when
the whole of it is the choice, so "use 4 spaces for Python" is left alone."""
import re

from .rules import BOUNDARY, clean

LABEL = re.compile(r"^(?:package manager|indentation|indent|line length|formatting|style|quotes|semicolons)\s*:\s*")
ASK = r"(?:(?:always|please|you must|must) )?(?:use|prefer) "
NEVER = r"(?:never|do not|don't|avoid)(?: use| using)? "
PM = r"(npm|pnpm|yarn|bun)"
PY = r"(pip|uv|poetry)"


def _tool(names):
    return (rf"{ASK}{names}(?: (?:as (?:the |our )?package manager|for (?:package management|"
            rf"(?:all |managing |installing )?(?:packages|dependencies))))?(?:,? (?:not|never|instead of) {names}(?: (?:or|and) {names})*)?")


# (category, pattern, value or None to take group 1, wanted, is code style)
RULES = [
    ("package manager", _tool(PM), None, True, False),
    ("package manager", NEVER + PM, None, False, False),
    ("Python installer", _tool(PY), None, True, False),
    ("Python installer", NEVER + PY, None, False, False),
    ("indentation", rf"{ASK}(tabs|spaces)(?: for (?:indentation|indenting)| to indent)?(?:,? not (?:tabs|spaces))?", None, True, True),
    ("indentation", rf"(?:{ASK})?tab indentation", "tabs", True, True),
    ("indentation", rf"(?:{ASK})?\d[- ]spaces? (?:for )?indent(?:ation|s|ing)?", "spaces", True, True),
    ("indentation", rf"{ASK}\d[- ]spaces?", "spaces", True, True),
    ("indent width", rf"(?:{ASK})?(\d)[- ]spaces? (?:for )?indent(?:ation|s|ing)?", None, True, True),
    ("indent width", rf"{ASK}(\d)[- ]spaces?", None, True, True),
    ("line length", r"(?:max(?:imum)? )?line[- ](?:length|width)(?: limit)?(?: is| of)? (\d{2,3})(?: (?:characters|chars|columns))?", None, True, True),
    ("line length", r"(\d{2,3})(?:[- ](?:characters?|chars?|columns?))?(?: max(?:imum)?)? line[- ](?:length|limit|width)", None, True, True),
    ("line length", r"(?:keep |limit )?lines? (?:to |under |at most |shorter than |no longer than )(\d{2,3}) (?:characters|chars|columns)", None, True, True),
    ("quotes", rf"{ASK}(single|double)[- ]quotes(?: for (?:all )?strings)?", None, True, True),
    ("semicolons", rf"{ASK}semicolons", "yes", True, True),
    ("semicolons", r"(?:no|omit|omit all|never use|don't use|do not use) semicolons", "no", True, True),
]
# A heading that names a language or area narrows the style lines under it.
AREA = re.compile(r"\b(python|typescript|javascript|ts|js|go|golang|rust|java|kotlin|swift|ruby|php|c\+\+|c#|yaml|json|"
                  r"markdown|html|css|sql|shell|bash|make(?:file)?s?|frontend|backend)\b|/", re.I)
BARE_LENGTH = re.compile(r"^(?:max(?:imum)? )?line[- ]length\s*:\s*(\d{2,3})\b")


def read(line, headings=()):
    """[(category, value, wanted)] for one line."""
    text = re.sub(r"[*_`]", "", clean(line)).strip().lower()
    narrowed = any(AREA.search(h) for h in headings)
    bare = BARE_LENGTH.match(text)
    out = []
    for sentence in re.split(r"(?<=[.!;])\s+", text):
        rest = LABEL.sub("", sentence)
        head = BOUNDARY.split(rest)[0].strip(" .!;,")
        if rest != sentence and not re.match(f"{ASK}|{NEVER}|no |omit ", head):
            head = "use " + head  # "package manager: pnpm" asks for it
        if bare and not out:
            head = f"line length {bare.group(1)}"
        for category, pattern, value, wanted, style in RULES:
            m = re.fullmatch(pattern, head)
            if m and not (style and narrowed):
                out.append((category, value or m.group(1), wanted))
    return list(dict.fromkeys(out))


def clash(a, b):
    """The category a and b disagree on, or None."""
    (ca, va, wa), (cb, vb, wb) = a, b
    if ca != cb:
        return None
    return ca if (wa and wb and va != vb) or (wa != wb and va == vb) else None
