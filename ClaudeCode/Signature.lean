import ClaudeCode.Contradictions
import ClaudeCode.Invariants
import ClaudeCode.Compare
/-! The signature: every formal finding, stated in one type and proved once.
If an encoding changes so that a finding no longer holds, this file stops building.

`All.*` uses the 84-tip and 800-quote encodings; the other fields use the earlier, smaller one.
Findings that are not formal statements are listed at the end and are not proved. -/
namespace ClaudeCode

/-- Tokens (input + output) in the plan-mode table of MuhammadUsmanGM's `guides/benchmarks.md`,
copied by hand, as `(plan mode off, plan mode on)` for tasks T2, T3, T6. -/
def planModeTokens : List (Nat × Nat) := [(26300, 29900), (63100, 45400), (50700, 41500)]

structure Findings : Prop where
  -- Claimed contradictions, pair by pair
  specPrototypeLiteral : ∀ s, Clash detailedSpec prototypeAlways s ↔ s.handoff = true
  specPrototypeHalfScoped : ∀ s,
    Clash detailedSpec prototypeExploring s ↔ s.handoff = true ∧ s.exploratory = true
  specPrototypeScoped : ∀ s, ¬ Clash detailedSpecSettled prototypeExploring s
  interviewCompatible : ∀ s,
    ¬ Clash minimalThenInterview detailedSpec s ∧ ¬ Clash detailedSpec minimalThenInterview s
  shortenedQuoteClashes : ∀ s, Clash minimalOnly detailedSpec s ↔ s.handoff = true
  planPrototype : ∀ s, ¬ Clash planFirst prototypeAlways s
  featureAgentsCommands : ∀ s, ¬ Clash featureSubagents commandsNotSubagents s
  computeCommandsLiteral : ∀ s,
    Clash subagentsForCompute commandsNotSubagents s ↔ s.moreCompute = true ∧ s.workflow = true
  computeCommandsNarrow : ∀ s, ¬ Clash subagentsForCompute commandsAsEntryPoint s
  -- Requirements, against the first eight tips encoded
  riskVerified : VerifiesRisk encoded
  riskNeedsGatedPlan : ¬ VerifiesRisk [planFirst, minimalThenInterview, detailedSpec,
    featureSubagents, subagentsForCompute, commandsForLoops, parallelTeams]
  workflowsReused : ReusesWorkflows encoded
  parallelIndependenceMissing : ¬ ParallelOnlyIfIndependent encoded
  -- All 84 tips
  tipCount : All.tips.length = 84
  clashTestExact : ∀ a b, All.check a b = true ↔ ∃ s, All.Clash a b s
  tipClashes : All.clashingPairs =
    [(218, 239), (226, 231), (230, 231), (241, 280), (250, 250), (272, 280), (274, 280),
     (280, 288), (313, 315)]
  tipsAlwaysVerifying : All.alwaysVerify = [217, 227, 306, 327, 330]
  -- The 800 quotes
  quoteCount : All.quotes.length = 800
  unencodedAreEmpty : All.unencodedAreEmpty = true
  quoteClashes : All.corpusClashes =
      [(250, 1042), (250, 1072), (250, 1085), (250, 1086), (250, 1106), (250, 1112), (250,
      1114), (250, 1115), (250, 1116), (250, 1118), (250, 1123), (265, 1000), (265, 1030), (265,
      1031), (265, 1038), (265, 1059), (265, 1060), (265, 1062), (265, 1487), (280, 1126), (280,
      1164), (280, 1463), (280, 1680), (325, 1155), (325, 1388), (328, 1155), (328, 1388), (351,
      1297), (313, 1256), (1256, 1605), (1115, 1304), (1304, 1317), (1304, 1723), (1155, 1354),
      (1354, 1388), (1396, 1452), (273, 1638), (1139, 1638), (1638, 1640), (1638, 1661), (273,
      1649), (1139, 1649), (273, 1661), (1139, 1661), (1661, 1662), (273, 1662), (1139, 1662),
      (1640, 1662), (241, 1680), (272, 1680), (274, 1680), (288, 1680), (1126, 1680), (1164,
      1680), (1463, 1680), (1680, 1680)]
  quoteClashesAlways : All.unconditionalClashes = [(313, 1256), (1396, 1452)]
  -- Numbers
  contextRangesCoincide : 1000 * 30 / 100 = 300 ∧ 1000 * 40 / 100 = 400
  /-- README L238 says under 40%; Florian's cheat sheet calls 0-50% "work freely". -/
  contextThresholdsDiffer : ∃ percent, percent ≤ 50 ∧ ¬ percent < 40
  /-- CLAUDE.md limits of 200 and 100 lines disagree about some file sizes. -/
  claudeMdLimitsDiffer : ∃ lines, lines < 200 ∧ ¬ lines < 100
  /-- No task in the table reaches the advertised 30% to 50% saving. -/
  noThirtyPercentSaving : ∀ t ∈ planModeTokens, ¬ (10 * t.2 ≤ 7 * t.1)

theorem findings : Findings where
  specPrototypeLiteral := spec_vs_prototype_literal
  specPrototypeHalfScoped := spec_vs_prototype_half_scoped
  specPrototypeScoped := spec_vs_prototype_scoped
  interviewCompatible := interview_compatible
  shortenedQuoteClashes := shortened_quote_clashes
  planPrototype := plan_vs_prototype
  featureAgentsCommands := feature_agents_vs_commands
  computeCommandsLiteral := compute_vs_commands_literal
  computeCommandsNarrow := compute_vs_commands_narrow
  riskVerified := encoded_verifies_risk
  riskNeedsGatedPlan := without_gatedPlan_risk_unverified
  workflowsReused := encoded_reuses_workflows
  parallelIndependenceMissing := parallel_needs_extra_assumption
  tipCount := by decide
  clashTestExact := All.check_iff
  tipClashes := All.clashingPairs_eq
  tipsAlwaysVerifying := All.alwaysVerify_eq
  quoteCount := by native_decide
  unencodedAreEmpty := All.unencoded_are_empty
  quoteClashes := All.corpusClashes_eq
  quoteClashesAlways := All.unconditionalClashes_eq
  contextRangesCoincide := context_limits_coincide
  contextThresholdsDiffer := ⟨45, by decide, by decide⟩
  claudeMdLimitsDiffer := ⟨150, by decide, by decide⟩
  noThirtyPercentSaving := by decide

/-- Findings from reading sources. A proof cannot establish these, so they are only recorded. -/
def notProved : List String :=
  ["The claimed advice favouring large context windows was not found among the README tips.",
   "The claimed advice favouring simple workflows was not found among the README tips.",
   "No source was found for the 39% accuracy figure in Florian's guide.",
   "Whether any tip works: no linked source was opened and no benchmark was run."]

end ClaudeCode
