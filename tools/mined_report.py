#!/usr/bin/env python3
"""Pin the mined clashes as theorems and write evidence/mined.md."""
import collections, json, pathlib, re, subprocess
from describe import describe
from lean_read import lean_tips
root = pathlib.Path(__file__).parent.parent
out = subprocess.run(["lake", "env", "lean", "--stdin"], cwd=root, check=True, capture_output=True, text=True,
                     input="import ClaudeCode.MinedCompare\nopen ClaudeCode.All\n"
                           '#eval IO.println s!"{minedClashes}"\n').stdout.strip()
pairs = [(int(a), int(b)) for a, b in re.findall(r"\((\d+), (\d+)\)", out)]

f = root / "ClaudeCode/MinedCompare.lean"
s = f.read_text().split("\n/-- The complete list.")[0].replace("\nend ClaudeCode.All\n", "").rstrip()
s += f"""

/-- The complete list. `native_decide`, so it also trusts the Lean compiler. -/
theorem minedClashes_eq : minedClashes =
    {out} := by native_decide

theorem minedClaimCount : claimPositions.length = {len((root / 'evidence/mined.jsonl').read_text().splitlines())} := by
  native_decide

end ClaudeCode.All
"""
f.write_text(s)

claims = [json.loads(l) for l in (root / "evidence/mined.jsonl").read_text().splitlines()]
tips = lean_tips("ClaudeCode/AllTips.lean", "t")
by = collections.defaultdict(list)
for c in claims:
    by[100000 + c["position"]].append(c)

def show(n):
    if n < 100000:
        return f"README L{n}: {describe(tips[n])}"
    c = by[n][0]
    cond = " and ".join(c["cond"]) or "always"
    demands = ", ".join(("do not " if d[0] == "!" else "") + d.lstrip("!") for d in c["demands"])
    example = next((x for x in by[n] if x["kind"] == "advice"), c)
    return (f"**{demands}** ({cond}; {len(by[n])} claims from {len({x['repo'] for x in by[n]})} repos), "
            f"e.g. [{example['repo']} L{example['line']}]({example['url']})")

weight = lambda p: min(len(by[n]) for n in p if n >= 100000)
kinds = collections.Counter(c["kind"] for c in claims)
md = ["# Mined claims", "",
      f"{len(claims)} claims from {len({c['repo'] for c in claims})} repositories ({kinds['advice']} from advice "
      f"written for readers, {kinds['instruction']} from agent instruction files), holding {len(by)} distinct "
      f"positions. They were encoded **by rule, not by hand**, and are less reliable than the other encodings.",
      "", f"## {len(pairs)} clashing pairs", "",
      "Sorted by the number of claims behind the weaker side. A clash with one or two claims behind it "
      "may well be a misreading.", ""]
for a, b in sorted(pairs, key=weight, reverse=True):
    md += [f"- {show(a)}", f"  - against {show(b)}"]
(root / "evidence/mined.md").write_text("\n".join(md) + "\n")
print(len(claims), "claims;", len(pairs), "clashing pairs;", sum(weight(p) >= 5 for p in pairs), "with 5+ claims on each mined side")
print("\n".join(md[8:28]))
