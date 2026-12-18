import ClaudeCode.Constraints
/-! Do the encoded tips deliver the independent requirements?
Results cover only the tips listed here, not all 84. -/
namespace ClaudeCode

def encoded : List Rec :=
  [planFirst, minimalThenInterview, gatedPlan, detailedSpec, featureSubagents,
   subagentsForCompute, commandsForLoops, parallelTeams]

theorem encoded_verifies_risk : VerifiesRisk encoded :=
  fun _ _ => ⟨gatedPlan, by simp [encoded], by simp [gatedPlan]⟩

/-- That rests on one tip (L227): without it the requirement fails. -/
theorem without_gatedPlan_risk_unverified :
    ¬ VerifiesRisk [planFirst, minimalThenInterview, detailedSpec, featureSubagents,
      subagentsForCompute, commandsForLoops, parallelTeams] := by
  intro h
  exact absurd (h ⟨false, true, false, false, false, false, false⟩ rfl) (by decide)

theorem encoded_reuses_workflows : ReusesWorkflows encoded :=
  fun s hs => ⟨commandsForLoops, by simp [encoded],
    by simp [commandsForLoops, commandsAsEntryPoint, hs]⟩

/-- Counterexample: L273 asks for parallel agents without requiring independent work. -/
theorem parallel_needs_extra_assumption : ¬ ParallelOnlyIfIndependent encoded := by
  intro h
  exact absurd (h ⟨false, false, false, false, false, true, false⟩ (by decide)) (by decide)

end ClaudeCode
