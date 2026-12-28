#!/usr/bin/env python3
"""Score the matching rules on evidence/labels.jsonl.

Usage: evaluate.py CLONES_DIR   (as for mine.py)
Each label says whether the claim recorded for a line is what the line asks. One AI reader.
"""
import collections, hashlib, json, pathlib, sys

root = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(root))
from clashlint.rules import encode, prose, sentences

labels = [json.loads(l) for l in (root / "evidence/labels.jsonl").read_text().splitlines()]
base, files = pathlib.Path(sys.argv[1]), {}
tally = collections.Counter()
for r in labels:
    parts, n = r["url"].split("/"), int(r["url"].rsplit("#L", 1)[1])
    path = base / f"{parts[3]}__{parts[4]}" / "/".join(parts[7:]).split("?")[0]
    text = files.setdefault(path, path.read_text(errors="replace"))
    assert hashlib.sha256(text.split("\n")[n - 1].encode()).hexdigest() == r["line_sha256"], r["url"]
    read = any(e and e[2] == r["rule"] for m, line, inverted, _ in prose(text) if m == n and not inverted
               for e in map(encode, sentences(line)))
    tally[r["set"], r["correct"], read] += 1
for s in sorted({r["set"] for r in labels}):
    ok, lost = tally[s, True, True], tally[s, True, False]
    wrong, gone = tally[s, False, True], tally[s, False, False]
    print(f"{s}: correct claims kept {ok} of {ok + lost}; wrong claims still read {wrong} of {wrong + gone}; "
          f"precision {ok}/{ok + wrong}")
