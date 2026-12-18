#!/usr/bin/env python3
"""Check that each cited line of the pinned README is unchanged, by its SHA-256.

Usage: check_sources.py [path/to/README.md]   (downloads the pinned one if omitted)
"""
import hashlib, json, pathlib, sys, urllib.request

data = json.loads((pathlib.Path(__file__).parent / "claims.yaml").read_text())
if len(sys.argv) > 1:
    text = pathlib.Path(sys.argv[1]).read_text()
else:
    slug = data["repo"].removeprefix("https://github.com/")
    url = f"https://raw.githubusercontent.com/{slug}/{data['commit']}/README.md"
    text = urllib.request.urlopen(url).read().decode()
lines = text.split("\n")
bad = [c for c in data["claims"]
       if hashlib.sha256(lines[c["line"] - 1].encode()).hexdigest() != c["line_sha256"]]
for c in bad:
    print(f"MISMATCH line {c['line']}")
print(f"{len(data['claims']) - len(bad)}/{len(data['claims'])} cited lines match")
sys.exit(bool(bad))
