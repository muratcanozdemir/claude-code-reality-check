#!/usr/bin/env python3
"""Pin the mined clashes as theorems."""
import pathlib, re, subprocess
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

print(len(pairs), "clashing pairs")
