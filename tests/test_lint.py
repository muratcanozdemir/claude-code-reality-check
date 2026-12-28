import ast, contextlib, io, json, os, pathlib, re, sys, tempfile, unittest, unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from clashlint import choices
from clashlint.files import discover, overlap
from clashlint.lint import clash, main, parse
from clashlint.rules import encode, sentences
from lean_read import lean_tips


def run(text, *args):
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "CLAUDE.md").write_text(text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([*args, "--no-user", d])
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

    def test_restriction_is_not_dropped(self):
        for line in ("Don't parallelize tests (avoid conflicts).", "Never parallelize writes to the same file.",
                     "Don't write PRD or backlog status into this file.", "Do not write specs around vagueness.",
                     "Do not spawn a subagent for this step.", "Use subagents for expensive operations."):
            self.assertEqual([encode(s) for s in sentences(line)], [None], line)

    def test_understood_tails(self):
        for line in ("Never run agents in parallel - it crashes.", "Use subagents to keep context clean.",
                     "Use plan mode by default.", "Write specs before coding.", "Write a spec first, then build.",
                     "Do not use subagents.", "Run tests with pytest."):
            self.assertTrue(any(encode(s) for s in sentences(line)), line)

    def test_cross_mark_inverts(self):
        self.assertEqual(parse("❌ Use plan mode\n")[0], [])

    def test_choices(self):
        code, out = run("Use pnpm, not npm.\nAlways use npm.\n")
        self.assertIn("package manager: pnpm against npm", out)
        self.assertEqual(code, 1)
        self.assertEqual(run("Line length: 100\nKeep lines under 80 characters.\n")[0], 1)
        self.assertEqual(run("Use pnpm.\nNever use npm.\nUse 4 spaces for Python.\nUse 2 spaces.\n")[0], 0)
        self.assertEqual(run("## Python\nUse 4 spaces.\n## Go\nUse tabs.\n")[0], 0)
        self.assertEqual(run("1. npm - bundled with Node.js\n2. pnpm - fast\n")[0], 0)
        self.assertEqual(choices.read("Package manager: pnpm"), [("package manager", "pnpm", True)])
        self.assertEqual(choices.read("Use 2-space indentation"), [("indentation", "spaces", True), ("indent width", "2", True)])

    def project(self, files, *args, env=None):
        with tempfile.TemporaryDirectory() as d:
            for name, text in files.items():
                f = pathlib.Path(d) / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text)
            out = io.StringIO()
            with unittest.mock.patch.dict(os.environ, {k: v.replace("@", d) for k, v in (env or {}).items()}), \
                    contextlib.redirect_stdout(out):
                main([*args, "--format", "json", str(pathlib.Path(d) / "p")])
            return json.loads(out.getvalue())

    def test_scopes(self):
        yes, no = "Use plan mode.\n", "Skip plan mode.\n"
        rule = lambda glob, text: f"---\npaths:\n  - \"{glob}\"\n---\n{text}"
        count = lambda files: len(self.project({"p/" + k: v for k, v in files.items()}, "--no-user")["clashes"])
        self.assertEqual(count({"CLAUDE.md": yes, "api/CLAUDE.md": no}), 1)
        self.assertEqual(count({"web/CLAUDE.md": yes, "api/CLAUDE.md": no}), 0)
        self.assertEqual(count({"CLAUDE.md": yes, ".claude/agents/a.md": no}), 0)
        self.assertEqual(count({".claude/agents/a.md": yes + no}), 1)
        self.assertEqual(count({".claude/rules/a.md": rule("src/**/*.ts", yes), ".claude/rules/b.md": rule("src/**/*.py", no)}), 0)
        self.assertEqual(count({".claude/rules/a.md": rule("src/**/*.{ts,tsx}", yes), ".claude/rules/b.md": rule("src/api/*.ts", no)}), 1)
        self.assertEqual(count({"web/CLAUDE.md": yes, ".claude/rules/b.md": rule("api/**", no)}), 0)

    def test_imports(self):
        files = {"p/CLAUDE.md": "Use plan mode.\nSee @docs/a.md. Not `@docs/c.md`.\n", "p/docs/a.md": "@b.md\n",
                 "p/docs/b.md": "Skip plan mode.\n", "p/docs/c.md": "Skip plan mode.\n", "outside.md": "Skip plan mode.\n"}
        got = self.project(files, "--no-user")
        self.assertEqual([c["b"]["path"].rsplit("/", 1)[1] for c in got["clashes"]], ["b.md"])
        files["p/CLAUDE.md"] = "Use plan mode.\n@../outside.md\n"
        got = self.project(files, "--no-user")
        self.assertEqual((len(got["clashes"]), len(got["skippedImports"])), (0, 1))

    def test_user_instructions(self):
        files = {"p/CLAUDE.md": "Use plan mode.\n", "home/CLAUDE.md": "@extra.md\n", "home/extra.md": "Skip plan mode.\n"}
        env = {"CLAUDE_CONFIG_DIR": "@/home"}
        self.assertEqual(len(self.project(files, "--user", env=env)["clashes"]), 1)
        self.assertEqual(len(self.project(files, "--no-user", env=env)["clashes"]), 0)

    def test_wrapped_lines_are_read_whole(self):
        from clashlint.claims import paragraphs
        text = "- Commit the lock file so another machine installs the same revisions; do not\n  edit it by hand.\n- No API key needed\n"
        self.assertEqual([(n, line.endswith("edit it by hand.")) for n, line, _, _ in paragraphs(text)], [(1, True), (3, False)])

    def test_fixtures_are_not_discovered(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("CLAUDE.md", "tests/fixtures/CLAUDE.md", "testdata/AGENTS.md"):
                f = pathlib.Path(d) / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("Use plan mode.\n")
            self.assertEqual(discover(pathlib.Path(d)), [pathlib.Path(d) / "CLAUDE.md"])

    def test_claims(self):
        from clashlint.claims import claims
        read = lambda text: [tuple(c[2:]) for c in claims(text)]
        self.assertEqual(read("Use pnpm instead of npm.\n"), [(False, "use", "pnpm", ()), (True, "use", "npm", ())])
        self.assertEqual(read("When releasing, never push to main.\n"), [(True, "push", "to main", ("when releasing",))])
        self.assertEqual(read("## Mistakes\n- Write code first\n- Not calling close()\n"), [])
        text = "- ✅ **MUST use default export**: `export default () => 1`\n- ❌ **NEVER use default export**: `export default () => 1`\n"
        self.assertEqual([c[:3] for c in read(text)], [(False, "use", "default export"), (True, "use", "default export")])

    def test_lead_ins_and_conditions(self):
        from clashlint.claims import claims
        read = lambda text: [tuple(c[2:]) for c in claims(text)]
        self.assertEqual(read("**NEVER** (without asking):\n- Delete branches\n\nDelete branches.\n"),
                         [(True, "delete", "branch", ("without asking",)), (False, "delete", "branch", ())])
        self.assertEqual(read("Never use:\n- eval\n"), [(True, "use", "eval", ())])
        self.assertEqual(read("## Don'ts\n- Commit secrets\n"), [(True, "commit", "secret", ())])
        self.assertEqual(read("Do not use this skill for:\n- Run deploys\n"), [])
        self.assertEqual(read("### With `--dry-run`\n- Never write files\n"), [(True, "write", "file", ("under with `--dry-run`",))])
        self.assertEqual(read("Never force-push to main.\n")[0][1], "force-push")

    def test_opposed_and_unusual(self):
        from clashlint import usual
        code, out = run("- Deploy the zebra.\n- Never deploy the zebra.\n- Deploy the yak.\n- Never deploy the yak on Fridays.\n")
        self.assertEqual(code, 0)
        self.assertIn("1 pair(s) to check", out)
        table = {"commit secret": [1, 40]}
        self.assertEqual(usual.against((False, "commit", "secret", ()), table), (1, 40))
        self.assertIsNone(usual.against((True, "commit", "secret", ()), table))
        self.assertIsNone(usual.against((False, "commit", "secret", ("to vault",)), table))

    def test_opposed_across_wordings(self):
        from clashlint.claims import opposed
        found = lambda a, b: len(opposed([("a", a, None), ("b", b, None)], lambda x, y: True))
        self.assertEqual(found("Save scratch files in the root folder.\n", "Never save scratch files to the root folder.\n"), 1)
        self.assertEqual(found("Use emojis.\n", "Never use emoji.\n"), 1)
        self.assertEqual(found("Push to the fork.\n", "Never push to the upstream.\n"), 0)

    def test_meaning_pairs_do_with_dont(self):
        from clashlint import meaning
        encode = lambda texts: [[1.0, 0.0] if "generated" in t else [0.0, 1.0] for t in texts]
        text = "- Edit generated files.\n- Never modify autogenerated generated code.\n- Never push secrets.\n- Edit generated docs.\n"
        got = meaning.candidates([("a", text, None)], encode, lambda x, y: True)
        self.assertEqual(sorted((c["a"]["line"], c["b"]["line"]) for c in got), [(1, 2), (4, 2)])

    def test_meaning_reads_never_skip_as_do(self):
        from clashlint import meaning
        text = "- Run the quality check.\n- Never skip the quality check.\n"
        self.assertEqual(meaning.candidates([("a", text, None)], lambda ts: [[1.0, 0.0] for _ in ts], lambda x, y: True), [])

    def test_meaning_skips_two_way_lines(self):
        from clashlint import meaning
        text = "- Use pnpm, not npm.\n- Use yarn, not npm.\n"
        self.assertEqual(meaning.candidates([("a", text, None)], lambda t: [[1.0]] * len(t), lambda x, y: True), [])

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
