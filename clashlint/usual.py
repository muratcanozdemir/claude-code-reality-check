"""usual.json: for each X, how many repository owners say to do it and how many say not to."""
import json, pathlib

ONE_SIDED = 0.8  # this share of owners on one side makes it the usual advice


def load(path=pathlib.Path(__file__).with_name("usual.json")):
    return json.loads(path.read_text())


def against(claim, table):
    """(do, dont) when this unconditional claim takes the side few take, else None."""
    negated, verb, obj, clauses = claim
    counts = table.get(f"{verb} {obj}")
    if clauses or not counts or counts[negated] / sum(counts) > 1 - ONE_SIDED:
        return None
    return tuple(counts)
