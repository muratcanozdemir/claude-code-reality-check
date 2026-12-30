#!/usr/bin/env python3
"""Rank the practices that mined claims take both sides of.

Writes evidence/contested.json. A practice is contested as far as
its smaller side has support, so the score is the number of repositories on that side.
evidence/contested_review.json labels claims read one by one:
  general  advice about how to work (it may carry a condition)
  scoped   binds one task, role, resource or project
  misread  the line does not ask for what the rule said
"""
import collections, json, pathlib
from describe import words

root = pathlib.Path(__file__).parent.parent
claims = [json.loads(l) for l in (root / "evidence/mined.jsonl").read_text().splitlines()]
review = {(r["action"], r["do"], r["url"]): r["label"]
          for r in json.loads((root / "evidence/contested_review.json").read_text())}

sides = collections.defaultdict(list)
for c in claims:
    for d in c["demands"]:
        sides[d.lstrip("!"), not d.startswith("!")].append(c)
assert set(review) <= {(a, v, c["url"]) for (a, v), cs in sides.items() for c in cs}, "review names an unknown claim"

def side(action, do):
    cs = sides[action, do]
    labels = [review.get((action, do, c["url"])) for c in cs]
    reviewed = all(labels)
    assert reviewed or not any(labels), f"{action}: side only partly reviewed"
    out = {"claims": len(cs), "repos": len({c["repo"] for c in cs}), "reviewed": reviewed,
           "advice": len({c["repo"] for c in cs if c["kind"] == "advice"}),
           "instruction": len({c["repo"] for c in cs if c["kind"] == "instruction"})}
    if reviewed:
        for l in ("general", "scoped", "misread"):
            out[l] = sum(x == l for x in labels)
        general = sorted((c for c, l in zip(cs, labels) if l == "general"), key=lambda c: c["url"])
        out["generalRepos"] = len({c["repo"] for c in general})
        out["examples"] = [c["url"] for c in general[:3]]
    return out

rows = []
for action in sorted({a for a, v in sides if (a, not v) in sides}):
    do, dont = side(action, True), side(action, False)
    both = len({c["repo"] for c in sides[action, True]} & {c["repo"] for c in sides[action, False]})
    raw = min(do["repos"], dont["repos"])
    minor = min((do, dont), key=lambda s: s["repos"])
    assert minor["reviewed"], f"{action}: review the smaller side"
    # An unreviewed larger side cannot lower the score: it is larger than the reviewed one.
    score = min(s["generalRepos"] if s["reviewed"] else s["repos"] for s in (do, dont))
    rows.append({"action": action, "do": do, "dont": dont, "bothSides": both, "raw": raw, "score": score})
rows.sort(key=lambda r: (-r["score"], -r["raw"], r["action"]))

(root / "evidence/contested.json").write_text(json.dumps(rows, indent=1) + "\n")

def cell(s):
    return f"{s['repos']} → {s['generalRepos']}" if s["reviewed"] else f"{s['repos']} (not reviewed)"

for r in rows:
    print(r["action"], cell(r["do"]), "|", cell(r["dont"]), "| score", r["score"])
