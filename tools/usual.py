#!/usr/bin/env python3
"""Count do and don't for every X in a corpus of repositories, and write clashlint/usual.json.

Usage: usual.py CLONES_DIR
An X is a verb and an object read by clashlint.claims. Only unconditional claims in instruction files are
counted, each repository owner once per side. The file holds X and two counts, no sentences.
"""
import collections, json, multiprocessing, pathlib, sys

root = pathlib.Path(__file__).parent.parent
sys.path[:0] = [str(root), str(root / "tools")]
import mine
from clashlint.claims import claims

OWNERS = 10  # an X is listed when this many owners write about it


def scan(d):
    found = set()
    for f in sorted(d.rglob("*.md")):
        rel = f.relative_to(d).as_posix()
        if f.is_symlink() or not f.is_file() or mine.SKIP_PATH.search(rel) or f.stat().st_size > 300_000:
            continue
        text = f.read_text(errors="replace")
        if mine.INSTRUCTION.search(rel) or mine.ADDRESSES_AGENT.search(text[:3000]):
            found |= {(f"{verb} {obj}", neg, d.name.split("__")[0]) for _, _, neg, verb, obj, clauses in claims(text) if not clauses}
    return found


if __name__ == "__main__":
    repos = [d for d in sorted(pathlib.Path(sys.argv[1]).iterdir()) if d.name.lower() != "shanraisshan__claude-code-best-practice"]
    with multiprocessing.Pool(8) as pool:
        said = set().union(*pool.map(scan, repos, chunksize=4))
    count = collections.defaultdict(lambda: [set(), set()])
    for x, neg, owner in said:
        count[x][neg].add(owner)
    out = {x: [len(a), len(b)] for x, (a, b) in sorted(count.items()) if len(a | b) >= OWNERS}
    (root / "clashlint/usual.json").write_text(json.dumps(out, separators=(",\n", ":")) + "\n")
    print(len(out), "X written")
