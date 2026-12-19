import ast, contextlib, io, json, pathlib, re, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from clashlint.lint import clash, discover, main, parse
from lean_read import lean_tips


def run(text, *args):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "CLAUDE.md").write_text(text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([*args, d])
        return code, out.getvalue()


class Lint(unittest.TestCase):
    def test_clash(self):
        code, out = run("- Use subagents for research.\n- Do not use subagents.\n")
        self.assertEqual(code, 1)
        self.assertIn("1 clash(es)", out)
        self.assertIn("2 of 2 lines", out)

    def test_clean_and_no_fail(self):
        self.assertEqual(run("Always use plan mode.\nRun the tests.\n")[0], 0)
        self.assertEqual(run("Use plan mode.\nSkip plan mode.\n", "--no-fail")[0], 0)

    def test_exclusive_conditions(self):
        self.assertEqual(run("Use subagents for complex tasks.\nDo not use subagents for simple tasks.\n")[0], 0)

    def test_dont_heading(self):
        text = "## Don't\n- Use --dangerously-skip-permissions\n- Never commit secrets\n## Do\n- Use plan mode\n"
        self.assertEqual([d["demands"] for d in parse(text)[0]], [["!secretsInRepo"], ["planMode"]])

    def test_skipped_text(self):
        text = "````\n```\nUse plan mode\n````\n<!--\nUse plan mode\n-->\nUse plan mode <!-- clashlint-ignore -->\n"
        self.assertEqual(parse(text)[0], [])

    def test_github_escaping(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "a,b.md"
            f.write_text("Use plan mode.\nSkip plan mode.\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                main(["--format", "github", str(f)])
        self.assertIn("a%2Cb.md,line=1,", out.getvalue())

    def test_json_and_missing(self):
        self.assertEqual(json.loads(run("Use plan mode.\n", "--format", "json")[1])["understood"], 1)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["/no/such/file"]), 2)

    def test_link_out_of_root_is_skipped(self):
        with tempfile.TemporaryDirectory() as d, tempfile.NamedTemporaryFile() as outside:
            (pathlib.Path(d) / "CLAUDE.md").symlink_to(outside.name)
            self.assertEqual(discover(pathlib.Path(d)), [])

    def test_agrees_with_lean(self):
        """Without the added exclusivity, the Python check gives the clashes Lean proves."""
        tips = lean_tips("ClaudeCode/Mined.lean", "m")
        body = re.search(r"theorem minedClashes_eq : minedClashes =\s*(\[.*?\]) :=",
                         (ROOT / "ClaudeCode/MinedCompare.lean").read_text(), re.S).group(1)
        pinned = {p for p in ast.literal_eval(body) if p[0] >= 100000}
        lit = lambda xs: ["" + a if v else "!" + a for a, v in xs]
        items = {n: [{"cond": lit(c), "demands": lit(d)} for c, d in cl] for n, cl in tips.items()}
        import clashlint.lint as lint
        saved, lint.EXCLUSIVE = lint.EXCLUSIVE, []
        try:
            got = {(a, b) for a in items for b in items if a <= b
                   and any(clash(x, y) for x in items[a] for y in items[b])}
        finally:
            lint.EXCLUSIVE = saved
        self.assertEqual(got, pinned)


if __name__ == "__main__":
    unittest.main()
