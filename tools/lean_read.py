"""Read the tip encodings back out of the generated Lean files."""
import pathlib, re

root = pathlib.Path(__file__).parent.parent

def lean_tips(path, prefix):
    lit = lambda s: [(a, b == "true") for a, b in re.findall(r"\(\.(\w+), (true|false)\)", s)]
    out = {}
    for name, line, body in re.findall(rf"def {prefix}(\d+) : Tip := ⟨(\d+), \[(.*?)\]⟩\n",
                                       (root / path).read_text(), re.S):
        out[int(line)] = [(lit(c), lit(d)) for c, d in re.findall(r"⟨\[(.*?)\], \[(.*?)\]⟩", body)]
    return out
