#!/usr/bin/env python3
"""Rank the practices that mined claims take both sides of.

Writes evidence/contested.md and evidence/contested.json. A practice is contested as far as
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

md = ["# Contested practices", "",
      f"Of the things the {len(claims)} mined claims ask for, {len(rows)} are asked both ways. "
      "Ranked by the repositories giving general advice on the smaller side.", "",
      "Each cell is repositories matched by rule → repositories left after reading the lines. "
      "The labels are in [`contested_review.json`](contested_review.json): one reader (an AI model), not checked by a second.", "",
      "| Rank | Practice | Do | Don't | Smaller side, before → after |", "|---|---|---|---|---|"]
md += [f"| {i} | {words(r['action'])} | {cell(r['do'])} | {cell(r['dont'])} | {r['raw']} → {r['score']} |"
       for i, r in enumerate(rows, 1)]
md += ["", "## What the claims on each side turned out to be", "",
       "| Practice | Side | Claims | General | Scoped | Misread | Examples of general |", "|---|---|---|---|---|---|---|"]
for r in rows:
    for name, s in (("do", r["do"]), ("don't", r["dont"])):
        if s["reviewed"]:
            links = ", ".join(f"[{u.split('/')[3]}]({u})" for u in s["examples"]) or "none"
            md.append(f"| {words(r['action'])} | {name} | {s['claims']} | {s['general']} | {s['scoped']} | {s['misread']} | {links} |")
md += ["", "## Reading", "",
       "- **run in subagent**: the general \"don't\" lines limit delegation to work that is worth it. "
       "None says never to use subagents, so the disagreement is about where the line is.",
       "- **skip permissions**: the one practice where general advice says both \"do\" and \"don't\", mostly under different conditions "
       "(automation and headless runs against shared environments).",
       "- **parallel agents**: every \"don't\" line is about particular work, such as dependent tasks or rate-limited calls. No general dispute.",
       "- **written spec**: both \"don't\" lines are misreadings. No dispute.",
       "", "Counts come from a narrow rule-based miner, so they show what it matched, not how common a view is.", ""]
(root / "evidence/contested.md").write_text("\n".join(md))
for r in rows:
    print(r["action"], cell(r["do"]), "|", cell(r["dont"]), "| score", r["score"])
