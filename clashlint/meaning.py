"""Pairs the parser reads as one "do" and one "don't", about the same thing in other words.

The parser says which way each line points. A small model, tuned on the parser's own "same verb and
object" labels, says whether two lines are about the same thing. Needs torch and transformers, and the
tuned weights; nothing is downloaded and nothing leaves the machine.
"""
import re

from .claims import claims

THRESHOLD = 0.9
MARKUP = re.compile(r"^(?:>\s*)*(?:(?:[-*+]|\d+[.)])\s+)?(?:\[[ xX]\]\s+)?")


def load(path):
    try:
        import torch
        from transformers import AutoModel, AutoTokenizer
    except ImportError:
        raise SystemExit("claude-md-clash: --model needs torch and transformers")
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model = AutoModel.from_pretrained(path, local_files_only=True).eval()

    def encode(texts):
        out = []
        for i in range(0, len(texts), 32):
            batch = tok(texts[i:i + 32], padding=True, truncation=True, max_length=48, return_tensors="pt")
            with torch.no_grad():
                out += torch.nn.functional.normalize(model(**batch).last_hidden_state[:, 0], dim=1).tolist()
        return out

    return encode


def candidates(files, encode, overlap, threshold=THRESHOLD):
    """files: [(path, text, scope)]. Do and don't lines that mean the same thing, closest first."""
    sides = ([], [])
    for path, text, scope in files:
        lines = {}
        for n, line, negated, verb, obj, clauses in claims(text):
            negated = negated != (verb == "skip")  # "never skip the tests" asks for them, like "run the tests"
            said = MARKUP.sub("", line).replace("**", "").replace("`", "")  # as the model was trained
            under = frozenset(c for c in clauses if c.startswith("under "))  # the line's text does not say this
            item = lines.setdefault((n, negated), {"path": path, "line": n, "text": line, "said": said, "under": under,
                                                   "negated": negated, "x": f"{verb} {obj}", "scope": scope})
        for (n, negated), item in lines.items():
            if (n, not negated) not in lines:  # "do A, not B" points both ways; the model cannot tell which part met
                sides[negated].append(item)
    if not sides[0] or not sides[1]:
        return []
    texts = list(dict.fromkeys(i["said"] for side in sides for i in side))
    vectors = dict(zip(texts, encode(texts)))
    try:  # numpy comes with the model and is far faster on large projects
        import numpy
        matrix = [numpy.array([vectors[i["said"]] for i in side]) for side in sides]
        close = zip(*numpy.nonzero(matrix[0] @ matrix[1].T >= threshold))
        close = [(sides[0][i], sides[1][j]) for i, j in close]
    except ImportError:
        close = [(a, b) for a in sides[0] for b in sides[1]]
    hits = []
    for a, b in close:
        if ((a["path"], a["line"]) == (b["path"], b["line"]) or a["said"] == b["said"] or a["under"] != b["under"]
                or not overlap(a["scope"], b["scope"])):
            continue
        score = sum(x * y for x, y in zip(vectors[a["said"]], vectors[b["said"]]))
        if score >= threshold:
            hits.append((score, a, b))
    out, seen = [], set()
    for score, a, b in sorted(hits, key=lambda h: -h[0]):
        if (a["said"], b["said"]) not in seen:  # the same two lines copied into two files count once
            seen.add((a["said"], b["said"]))
            keep = ("path", "line", "text", "x")
            out.append({"similarity": round(score, 3), "a": {k: a[k] for k in keep}, "b": {k: b[k] for k in keep}})
    return out
