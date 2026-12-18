"""Plain description of an encoding. Source text is never republished; follow the link."""
import re

def words(name):
    return re.sub(r"([a-z])([A-Z])", r"\1 \2", name).lower()

def describe(clauses):
    """clauses: [(conditions, demands)] with (name, bool) literals."""
    parts = []
    for cond, demands in clauses:
        asks = ", ".join(("" if v else "not ") + words(a) for a, v in demands)
        when = " and ".join(("" if v else "not ") + words(f) for f, v in cond)
        parts.append(f"asks for: {asks}" + (f" (when {when})" if when else ""))
    return "; ".join(parts) or "no encoded demand"
