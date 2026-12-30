"""Entry point for action.yml. Run with python -I, so nothing is imported from the checked repository."""
import os, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from clashlint.lint import main

paths = [p.strip() for p in os.environ.get("CLASH_PATHS", "").splitlines() if p.strip()]
flags = [] if os.environ.get("CLASH_FAIL", "true").lower() == "true" else ["--no-fail"]
sys.exit(main(["--format", "github", "--no-user", *flags, "--", *paths]))
