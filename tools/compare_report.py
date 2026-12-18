#!/usr/bin/env python3
"""Write evidence/comparison.md from the pairs pinned in ClaudeCode/Compare.lean."""
import json, pathlib, re
from describe import describe
from lean_read import lean_tips
root = pathlib.Path(__file__).parent.parent
src = (root / "ClaudeCode/Compare.lean").read_text()
def pairs(name):
    body = re.search(rf"theorem {name} : \w+ =\s*(\[.*?\]) :=", src, re.S).group(1)
    return [(int(a), int(b)) for a, b in re.findall(r"\((\d+), (\d+)\)", body)]
quotes = [json.loads(l) for l in (root / "evidence/corpus.jsonl").read_text().splitlines()]
claims = json.loads((root / "evidence/claims.yaml").read_text())
encodings = {**lean_tips("ClaudeCode/AllTips.lean", "t"), **lean_tips("ClaudeCode/Corpus.lean", "q")}

def cite(n):
    if n >= 1000:
        q = quotes[n - 1000]
        return f"{describe(encodings[n])} ([{q['repo']} L{q['line']}]({q['url']}))"
    url = f"{claims['repo']}/blob/{claims['commit']}/README.md?plain=1#L{n}"
    return f"{describe(encodings[n])} ([README L{n}]({url}))"

all_pairs, always = pairs("corpusClashes_eq"), pairs("unconditionalClashes_eq")
groups = {}
for a, b in all_pairs:
    groups.setdefault(a, []).append(b)
out = ["# Comparison results", "",
       f"{len(all_pairs)} clashing pairs involve a collected quote. A clash means some situation "
       "makes one side demand what the other forbids, under our hand encoding.",
       "", "## Clash in every situation", ""]
for a, b in always:
    out += [f"- {cite(a)}", f"  - against: {cite(b)}"]
out += ["", "## All pairs, grouped by one side", ""]
for a, bs in groups.items():
    out += [f"### {cite(a)}", ""] + [f"- {cite(b)}" for b in bs] + [""]
(root / "evidence/comparison.md").write_text("\n".join(out) + "\n")
print(len(all_pairs), len(always), len(groups))
print(sum(a < 1000 for a, b in all_pairs), "README-vs-quote;", sum(a >= 1000 for a, b in all_pairs), "quote-vs-quote")
