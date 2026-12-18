#!/usr/bin/env python3
"""Encode every README tip. Writes ClaudeCode/AllTips.lean and evidence/claims.yaml.

Usage: gen.py path/to/README.md

One row per tip: line | condition -> demands [; condition -> demands]
A flag or action prefixed with ! is negated (condition false / action forbidden).
Literal rule: forbid an action only where the text says instead/don't/never/beats
(exceptions are listed in JUDGEMENT).
"""
import hashlib, json, pathlib, re, sys

CORPUS_SHA = "0897ddaa534ea8e65c6c14089ff2c645c352ef8f776027c00a30c1959af2f566"

TABLE = """
217 | -> verify
218 | mediocreFix -> redoSolution keepFailedInContext
219 | bugfix -> delegateFix !prescribeSteps
225 | -> planMode
226 | -> openMinimal writtenSpec detailedHandoff freshSession
227 | -> gatedPlan verify
228 | prd -> verticalSlices !horizontalPhases
229 | planning -> secondReview
230 | handoff -> writtenSpec detailedHandoff
231 | -> prototype !writtenSpec
237 | intelligenceSensitive -> capContext
238 | -> capContext ; switchingTask -> resetContext
239 | failedAttempt -> rewind !keepFailedInContext
240 | compaction -> compactHint !autoCompact
241 | onlyConclusionNeeded -> runInSubagent
247 | -> chooseNextStep
248 | switchingTask !relatedTask -> freshSession
249 | beforeRewind -> handoffSummary
250 | midTask -> compact !clear ; highStakesNext -> clear !compact
251 | longRunning -> recaps
252 | importantSession -> nameSession
258 | -> shortClaudeMd
259 | domainRules -> pathScopedRules
260 | domainRules growingClaudeMd -> importantTags
261 | monorepo -> multipleClaudeMd
262 | largeInstructions -> splitRules
263 | -> setupCommandsInClaudeMd
264 | -> finishMigrations
265 | harnessEnforceable -> useSettings !ruleInClaudeMd
271 | -> featureAgents !generalRoleAgents
272 | moreCompute -> runInSubagent
273 | parallel -> parallelAgents worktrees
274 | moreCompute -> runInSubagent
280 | workflow -> useCommand !runInSubagent
281 | workflow -> useCommand
282 | workflow -> packageWorkflow
288 | authoringSkill isolationWanted -> runInSubagent
289 | monorepo -> skillSubfolders
290 | authoringSkill -> skillFolders
291 | authoringSkill -> gotchas
292 | authoringSkill -> triggerDescription
293 | authoringSkill -> !stateObvious
294 | authoringSkill -> !prescribeSteps
295 | authoringSkill -> bundleScripts
296 | authoringSkill dynamicContext -> injectShell
302 | riskyOperation -> onDemandHooks
303 | maintainingSkills -> measureSkills
304 | -> formatHook
305 | permissionPrompts -> permissionHook
306 | -> stopHook verify
312 | -> usageCommands modelPerPhase
313 | -> showIntermediate thinkingOn verboseOutput
314 | hardProblem -> ultrathink
315 | -> !showIntermediate
316 | -> tuneEffort
322 | -> asciiDiagrams
323 | recurring !cloudNeeded -> localLoop ; recurring cloudNeeded -> cloudSchedule
324 | longRunning -> ralphLoop
325 | permissionPrompts -> allowlist !skipPermissions
326 | permissionPrompts -> sandbox
327 | -> verificationSkills verify
328 | permissionPrompts -> autoMode !skipPermissions
329 | permissionPrompts -> allowlist
330 | -> goSkill verify
336 | -> smallPR
337 | -> squashMerge
338 | -> commitOften
339 | recurringFeedback -> lintRules
340 | -> multiAgentReview
346 | stuck -> screenshots
347 | frontend -> browserMcp
348 | needLogs -> backgroundTask
349 | installProblem -> doctor
350 | qa -> secondReview
351 | -> agenticSearch !rag
357 | -> terminal !ide
358 | -> voice
359 | -> feedbackHooks
360 | -> statusLine
361 | -> exploreSettings
367 | -> updateDaily
368 | -> readChangelog
374 | hitLimit -> checkFreeReset
375 | maxPlan -> claimCredits
"""

# Encodings that rest on a judgement call about wording that forbids nothing outright.
JUDGEMENT = {
    218: "redoing the fix is read as keeping the failed attempt in context",
    315: "focus mode is read as not watching intermediate work",
    313: "wanting to see reasoning is read as watching intermediate work",
    250: "choosing one of compact or clear is read as not choosing the other",
}

def main():
    readme = pathlib.Path(sys.argv[1]).read_text().split("\n")
    start = next(i for i, l in enumerate(readme) if "TIPS AND TRICKS (" in l)
    end = next(i for i, l in enumerate(readme) if "Boris Cherny + Team](" in l)
    found = {i + 1: readme[i] for i in range(start, end)
             if readme[i].startswith("| ") and not readme[i].startswith("| Tip |")}
    rows = {}
    for row in TABLE.strip().split("\n"):
        line, rest = row.split("|", 1)
        rows[int(line)] = [c.split("->") for c in rest.split(";")]
    assert set(rows) == set(found), sorted(set(rows) ^ set(found))

    flags, actions = [], []
    def lit(tok, pool):
        name = tok.lstrip("!")
        if name not in pool:
            pool.append(name)
        return f"(.{name}, {'false' if tok[0] == '!' else 'true'})"

    tips, claims = [], []
    for line, clauses in rows.items():
        cs = ",\n    ".join(
            "⟨[%s], [%s]⟩" % (", ".join(lit(t, flags) for t in c.split()),
                              ", ".join(lit(t, actions) for t in d.split()))
            for c, d in clauses)
        tips.append(f"def t{line} : Tip := ⟨{line}, [\n    {cs}]⟩")
        claim = {"lean": f"ClaudeCode.All.t{line}", "line": line,
                 "line_sha256": hashlib.sha256(found[line].encode()).hexdigest(),
                 "evidence": "not assessed"}
        if line in JUDGEMENT:
            claim["judgement"] = JUDGEMENT[line]
        claims.append(claim)

    root = pathlib.Path(__file__).parent.parent
    raw = (root / "evidence/corpus.jsonl").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CORPUS_SHA, "corpus changed: ids no longer match"
    corpus = [json.loads(l) for l in raw.decode().splitlines()]
    enc = {}
    for row in (root / "tools/corpus_encoding.txt").read_text().splitlines():
        if row and not row.startswith("#"):
            i, rest = row.split("|", 1)
            assert int(i) not in enc, i
            enc[int(i)] = [c.split("->") for c in rest.split(";")]
    assert max(enc) < len(corpus)
    qdefs = []
    for i in range(len(corpus)):
        cs = ", ".join("⟨[%s], [%s]⟩" % (", ".join(lit(t, flags) for t in c.split()),
                                         ", ".join(lit(t, actions) for t in d.split()))
                       for c, d in enc.get(i, []))
        qdefs.append(f"def q{i} : Tip := ⟨{1000 + i}, [{cs}]⟩")
    chunks = ["def quotes%d : List Tip :=\n  [%s]" % (k // 100, ", ".join(f"q{i}" for i in range(k, min(k + 100, len(corpus)))))
              for k in range(0, len(corpus), 100)]
    encoded = ", ".join(f"q{i}" for i in sorted(enc))
    corpus_lean = ("/- Generated by `tools/gen.py`. `qN` is quote N of `evidence/corpus.jsonl`, "
                   "numbered 1000+N. -/\nimport ClaudeCode.AllTips\nnamespace ClaudeCode.All\n\n"
                   + "\n".join(qdefs) + "\n\n" + "\n".join(chunks)
                   + "\n\ndef quotes : List Tip := " + " ++ ".join(f"quotes{k}" for k in range(len(chunks)))
                   + f"\n\n/-- Quotes with at least one encoded demand. -/\ndef encodedQuotes : List Tip :=\n  [{encoded}]\n\nend ClaudeCode.All\n")
    (root / "ClaudeCode/Corpus.lean").write_text(corpus_lean)
    print(len(corpus), "quotes,", len(enc), "encoded")

    def inductive(name, ctors):
        return f"inductive {name}\n" + "".join(f"  | {c}\n" for c in ctors) + "  deriving DecidableEq, Repr\n"

    lean = ("/-! Generated by `tools/gen.py`; edit the table there. -/\n"
            "namespace ClaudeCode.All\n\n" + inductive("Flag", flags) + "\n"
            + inductive("Action", actions) + """
structure Clause where
  cond : List (Flag × Bool)
  demands : List (Action × Bool)

structure Tip where
  line : Nat
  clauses : List Clause

""" + "\n".join(tips) + "\n\ndef tips : List Tip :=\n  ["
            + ", ".join(f"t{l}" for l in rows) + "]\n\nend ClaudeCode.All\n")
    pathlib.Path("ClaudeCode/AllTips.lean").write_text(lean)

    ev = pathlib.Path("evidence/claims.yaml")
    meta = json.loads(ev.read_text())
    meta["claims"] = claims
    ev.write_text(json.dumps(meta, indent=1) + "\n")
    print(len(rows), "tips,", len(flags), "conditions,", len(actions), "actions")

main()
