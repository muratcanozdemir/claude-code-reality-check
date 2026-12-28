"""Read an instruction as do or don't, a verb, an object and its clauses. No model, no list of practices.

"When on main, never push directly to the remote" is (don't, push, remote; when on main).
"Use pnpm instead of npm" is (do, use, pnpm) and (don't, use, npm).
X is the verb and the object together, so any two lines about the same X can be compared.
"""
import re

from .rules import SITUATIONS, lead_in, prose

# one verb for words that ask the same thing; a verb not listed here is not read
SYNONYMS = """
use: use utilize utilise prefer employ leverage adopt choose
run: run execute rerun invoke launch
write: write author
add: add include insert append attach
create: create make generate build scaffold
delete: delete remove drop strip eliminate discard
change: change modify edit alter update rewrite touch patch adjust overwrite
read: read open inspect examine review study scan
check: check verify validate confirm ensure test
commit: commit
push: push
force-push: force-push
merge: merge
squash: squash
rebase: rebase
amend: amend
ask: ask clarify
report: report summarize summarise explain describe document state show print display mention list
log: log
store: store save keep persist cache
expose: expose leak share paste send reveal
hardcode: hardcode hard-code embed
skip: skip ignore omit bypass disable suppress
assume: assume guess invent fabricate infer speculate
follow: follow match respect obey honor honour preserve maintain
install: install
import: import
deploy: deploy release publish ship
spawn: spawn delegate dispatch
start: start begin open-a
stop: stop halt abort
return: return respond answer reply output
call: call fetch query request load
mock: mock stub
refactor: refactor restructure reorganize reorganise
rename: rename
move: move
copy: copy
handle: handle catch
name: name
format: format lint
set: set configure enable
plan: plan
wait: wait pause
repeat: repeat retry duplicate
mix: mix combine
split: split separate
rely: rely depend
introduce: introduce
declare: declare define specify
allow: allow permit
block: block prevent forbid reject
"""
VERB = {w: line.split(":")[0] for line in SYNONYMS.strip().split("\n") for w in line.split(":", 1)[1].split()}

LEAD = re.compile(r"^(?:(?:please|also|then|and|so|first|next|finally|claude|you|we|i|agents?|the (?:agent|assistant|model)|"
                  r"always|must|should|shall|will|need to|needs to|have to|has to|make sure (?:to|you)|be sure to|"
                  r"remember to|try to|important:?|critical:?|note:?|rule:?)\b[\s,:]*)+", re.I)
NOT = re.compile(r"^(?:never|do not|don['’]?t|must not|mustn['’]t|should not|shouldn['’]t|avoid|refrain from|"
                 r"under no circumstances|not)\b[\s,:]*(?:ever\b\s*)?", re.I)
NO = re.compile(r"^no\s+", re.I)
# words that open a clause: a condition, a purpose or a place. Two lines clash only if their clauses match.
CLAUSE = (r"when|whenever|if|unless|except|before|after|without|until|while|once|during|only|where|for|to|in|on|as|"
          r"with|from|at|by|via|into|during|inside|outside|across|under|like|through")
FRONT = re.compile(r"^(?:(?:when|whenever|if|unless|before|after|while|once|during|for|in|on)\b[^,]{2,80},\s*)+", re.I)
CUT = re.compile(rf"(?:[,;]|\s\(|\s[-–—]+\s|→|->|(?<=\s)(?=(?:{CLAUSE}|because|since|so|unless|otherwise)\s))", re.I)
FIX = re.compile(r"^(?:✅|(?:fix|solution|instead|do|good|correct|better)\s*:)\s*", re.I)  # the remedy in a list of mistakes
ORDERS = re.compile(r"\b(?:must|never|always|do not|don['’]t)\b", re.I)
PROBLEM = re.compile(r"^(?:issue|problem|symptom|risk|why|result|example)\s*:", re.I)  # describes, asks nothing
INSTEAD = re.compile(r"\b(?:instead of|rather than|over|not)\b", re.I)
DROP = set("a an the your our my its their his her this that these those all any every each some "
           "always ever just simply also too very properly correctly appropriately necessary "
           "it them anything something everything".split())
HOLLOW = set("how what why whether which who one both need exception way matter more other such longer thing "
             "if when that this".split())  # an object that names nothing by itself
ADVERB = re.compile(r"^(?:\w+ly|always|ever|never|just|also|first)$")

# A heading or lead-in that says when the lines under it apply: "When deploying", "`--dry-run`", "Exceptions"
CONDITIONAL = re.compile(r"^(?:when|whenever|if|unless|during|before|after|while|once|only|for|in)\b|`?--[a-z]|"
                         r"\bmode\b|\bexceptions?\b", re.I)
BLOCK = re.compile(r"^\s*(?:$|[-*+]\s|\d+[.)]\s|#|\||>|```|~~~)")  # starts something new
DESCRIBES = re.compile(r"^no\b.*\b(?:needed|required|necessary)\b", re.I)  # "no API key needed" forbids nothing


def singular(w):
    if len(w) > 3 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith(("ches", "shes", "xes", "sses", "zzes")):  # branches, pushes, boxes
        return w[:-2]
    if w in ("emojis", "apis"):  # plurals that look like the "-is" words below
        return w[:-1]
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is", "js", "os")):
        return w[:-1]
    return w


def phrase(text):
    """The object: up to six content words, lower case, singular. Empty if there is none."""
    words = [w.strip(".,!?\"'“”‘’[]{}<>") for w in text.lower().split()]
    words = [singular(w) for w in words if w and w not in DROP and not re.fullmatch(r"\w+ly", w)]
    if not 0 < len(words) <= 6 or words[0] in HOLLOW:
        return ""
    return " ".join(words)


def verb_of(word):
    w = word.lower().strip(".,:;")
    for stem in (w, w[:-3], w[:-3] + "e", w[:-4]):  # "avoid committing", "avoid using"
        if stem in VERB and (stem == w or w.endswith("ing")):
            return VERB[stem]
    return None


def split_clauses(text):
    """(main part, the clause that follows it, if any)."""
    cut = CUT.search(text)
    if not cut:
        return text, ()
    tail = text[cut.start():].strip(" ,;:()-–—.!")
    tail = re.split(r"[;(]|:\s|\s[-–—]+\s|→|->", tail)[0]
    if not re.match(rf"(?:{CLAUSE})\b", tail, re.I):
        return text[:cut.start()], ()
    words = [singular(w.strip(".,!?\"'“”‘’")) for w in tail.lower().split()]
    return text[:cut.start()], (" ".join(w for w in words if w and w not in DROP),)


def paragraphs(text):
    """(number, text, under_dont, headings) with hand-wrapped lines joined, so a sentence is read whole."""
    held, previous = None, (0, "")
    for n, line, inverted, heads in prose(text):
        s = line.rstrip()
        wrapped = (n == previous[0] + 1 and len(previous[1]) >= 55 and not previous[1].endswith((".", "!", "?", ":", ";", "|"))
                   and not previous[1].lstrip().startswith(("#", "|")) and not BLOCK.match(s))
        if held and wrapped:
            held[1] += " " + s.strip()
        else:
            if held:
                yield tuple(held)
            held = [n, s, inverted, heads]
        previous = (n, s)
    if held:
        yield tuple(held)


def read(sentence, inverted=False):
    """Claims in one sentence: (negated, verb, object, clauses)."""
    crossed = sentence.lstrip("* ").startswith(("❌", "🚫"))
    s = re.sub(r"[`*✅❌⚠️🚫]", "", sentence).strip(" .!;")
    if not s or "?" in s or s.endswith(":") or DESCRIBES.match(s):
        return []
    front = FRONT.match(s)
    before = (front.group(0).strip(" ,").lower(),) if front else ()
    s = LEAD.sub("", s[front.end():] if front else s)
    negated = bool(NOT.match(s))
    s = LEAD.sub("", NOT.sub("", s))
    if negated and re.match(r"(?:just|only|simply|merely)\b", s, re.I):  # "don't just report" still reports
        return []
    only = re.match(r"only\s+", s, re.I)  # "only commit when asked": a condition, not a yes
    if only:
        s, before = s[only.end():], before + ("only",)
    if inverted == "skip":
        return []  # "Do not use this skill when:" lists situations
    if isinstance(inverted, tuple) and not negated and not crossed:  # under "Never:" each item is banned
        negated, before = True, before + inverted[2]
        if inverted[1] and not verb_of(s.split()[0] if s.split() else ""):
            s = f"{inverted[1]} {s}"  # "Never use:" then "- eval" bans using eval
        if re.match(r"\w+ing\b", s) and not verb_of(s.split()[0]):
            return []
    elif inverted and not negated and not crossed:
        return []  # under "Mistakes" a plain verb may be the mistake or its remedy
    negated = negated or crossed
    if not s:
        return []
    words = s.split()
    while len(words) > 1 and ADVERB.match(words[0].lower()):
        if words[0].lower().endswith("ly"):  # "silently merge" is not "merge"
            before += (words[0].lower(),)
        words = words[1:]
    if words[0].lower().endswith("ing") and not negated:  # "Using H2 for..." describes; it asks nothing
        return []
    verb = verb_of(words[0])
    rest = " ".join(words[1:])
    if not verb:
        if NO.match(s):  # "no magic numbers": don't have them
            verb, rest, negated = "have", NO.sub("", s), True
        else:
            return []
    if words[0].endswith(",") and len(words) > 1 and verb_of(words[1]):  # "do not read, edit, or create it"
        return []
    if re.match(r"(?:this|that|these|those)\b", rest, re.I):  # points at something named elsewhere
        return []
    if re.search(r"\bout of\b", rest) and words[0].lower() == "keep":  # "keep secrets out of logs" forbids
        negated, rest = not negated, rest
    other = None
    swap = INSTEAD.search(rest)
    if swap and not negated:  # "use A instead of B", "use A, not B"
        rest, other = rest[:swap.start()].rstrip(" ,"), rest[swap.end():]
    main, clauses = split_clauses(rest)
    how = tuple(w for w in re.findall(r"\b\w+ly\b", main.lower()) if w not in ("only", "apply", "reply", "supply", "family"))
    clauses = tuple(sorted(before + clauses + how))  # "run tests directly" is not "run tests"
    out = []
    obj = phrase(main)
    if obj:
        out.append((negated, verb, obj, clauses))
    if other:
        obj = phrase(split_clauses(other.strip())[0])
        if obj:
            out.append((True, verb, obj, clauses))
    return out


def claims(text):
    """(line number, line, negated, verb, object, clauses) for every instruction in a file."""
    for n, line, inverted, heads in paragraphs(text):
        under = tuple(sorted({"under " + h.lower() for h in heads if CONDITIONAL.search(h)}))
        s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line.strip())
        s = re.sub(r"^(?:>\s*)*(?:(?:[-*+]|\d+[.)])\s+)?(?:\[[ xX]\]\s+)?", "", s)
        if s.startswith("|") or "clashlint-ignore" in s:
            continue
        bare = s.replace("**", "")
        if PROBLEM.match(bare) or re.match(r"(?:❌\s*)?\**not \w+ing\b", bare, re.I):  # "Not calling x" names a mistake
            continue
        if FIX.match(bare):
            inverted, bare = False, FIX.sub("", bare)
        label = re.match(r"([^.:*`]{1,30})\**:\**\s+", bare)  # a short label such as "Testing:"
        s = bare[label.end():] if label else bare
        ban = label and lead_in(label.group(1).strip())
        if ban == "skip" and SITUATIONS.search(label.group(1).strip(" )")):
            continue  # "Don't use when: ..." names a situation
        if ban and len(ban[1].split()) <= 1:  # "NOT: modify files", "Never use: eval"; not "NEVER use X: ..."
            inverted, label = ban, None
        if label and ORDERS.search(label.group(1)):  # "MUST use default export: ..." is itself the instruction
            s = f"{label.group(1)}. {s}"
        for sentence in re.split(r"(?<=[.!;])\s+", s):
            for negated, verb, obj, clauses in read(sentence, inverted):
                yield (n, line.strip(), negated, verb, obj, tuple(sorted(clauses + under)))


def heading(lines, n):
    """The nearest heading or bold title above line n: often the condition a line is under."""
    for line in reversed(lines[:n - 1]):
        m = re.match(r"\s*(?:#{1,6}\s+(.+)|\*\*(.+?)\*\*[^*]{0,60}:\s*$)", line)
        if m:
            return (m.group(1) or m.group(2)).strip()
    return ""


PLACE = re.compile(r"^(?:to|in|into|on|at)\s+")  # "save to the root" and "save in the root" are one place


def opposed(files, overlap):
    """files: [(path, text, scope)]. Pairs about the same X with the same clauses, one do and one don't."""
    by = {}
    for path, text, scope in files:
        lines = text.split("\n")
        for n, line, negated, verb, obj, clauses in claims(text):
            item = {"path": path, "line": n, "text": line, "under": heading(lines, n), "negated": negated, "scope": scope}
            place = tuple(sorted(PLACE.sub("", c) for c in clauses))
            by.setdefault((verb, obj, place), ([], []))[negated].append({**item, "clauses": clauses})
    out = []
    for (verb, obj, _), (yes, no) in by.items():
        pair = next(((a, b) for a in yes for b in no
                     if (a["path"], a["line"]) != (b["path"], b["line"]) and overlap(a["scope"], b["scope"])), None)
        if pair:
            a, b = ({k: v for k, v in i.items() if k not in ("scope", "clauses")} for i in pair)
            out.append({"x": f"{verb} {obj}", "clauses": list(pair[0]["clauses"]), "a": a, "b": b})
    return out
