import ClaudeCode.Constraints
/-! Each pair gets an exact characterisation: in which situations does it clash? -/
namespace ClaudeCode

/-! ### Detailed specs (L230) against prototyping (L231) -/

/-- Read literally, they clash exactly when work is handed off. -/
theorem spec_vs_prototype_literal (s : Situation) :
    Clash detailedSpec prototypeAlways s ↔ s.handoff = true := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases h <;> simp [Clash, detailedSpec, prototypeAlways]

/-- Limiting only the prototype tip to exploration is not enough. -/
theorem spec_vs_prototype_half_scoped (s : Situation) :
    Clash detailedSpec prototypeExploring s ↔ s.handoff = true ∧ s.exploratory = true := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases e <;> cases h <;> simp [Clash, detailedSpec, prototypeExploring]

/-- The clash disappears once both tips are given a condition. -/
theorem spec_vs_prototype_scoped (s : Situation) :
    ¬ Clash detailedSpecSettled prototypeExploring s := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases e <;> cases h <;> simp [Clash, detailedSpecSettled, detailedSpec, prototypeExploring]

/-! ### Minimal opening (L226) against detailed specs (L230) -/

/-- The README's own wording is compatible: the two apply at different stages. -/
theorem interview_compatible (s : Situation) :
    ¬ Clash minimalThenInterview detailedSpec s ∧ ¬ Clash detailedSpec minimalThenInterview s := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases h <;> simp [Clash, minimalThenInterview, detailedSpec]

/-- The shortened wording in chat.md is what creates the clash. -/
theorem shortened_quote_clashes (s : Situation) :
    Clash minimalOnly detailedSpec s ↔ s.handoff = true := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases h <;> simp [Clash, minimalOnly, detailedSpec]

/-! ### Plan mode (L225) against prototyping (L231) -/

/-- No clash: plan mode is not itself a written spec in this vocabulary.
If you think it is, add `writtenSpec` to `planFirst` and this proof fails. -/
theorem plan_vs_prototype (s : Situation) : ¬ Clash planFirst prototypeAlways s := by
  simp [Clash, planFirst, prototypeAlways]

/-! ### Commands (L280) against subagents (L271, L272) -/

theorem feature_agents_vs_commands (s : Situation) :
    ¬ Clash featureSubagents commandsNotSubagents s := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases w <;> simp [Clash, featureSubagents, commandsNotSubagents]

theorem compute_vs_commands_literal (s : Situation) :
    Clash subagentsForCompute commandsNotSubagents s ↔
      s.moreCompute = true ∧ s.workflow = true := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases w <;> cases c <;> simp [Clash, subagentsForCompute, commandsNotSubagents]

theorem compute_vs_commands_narrow (s : Situation) :
    ¬ Clash subagentsForCompute commandsAsEntryPoint s := by
  obtain ⟨e, r, h, w, c, p, i⟩ := s
  cases w <;> cases c <;> simp [Clash, subagentsForCompute, commandsAsEntryPoint]

/-! ### Context thresholds (L237, L238)
Both are upper limits, so staying low satisfies both. Numbers in thousands of tokens. -/

/-- On a 1M window, Dex's 30-40% is the same range as Thariq's 300-400k. -/
theorem context_limits_coincide : 1000 * 30 / 100 = 300 ∧ 1000 * 40 / 100 = 400 := by decide

theorem context_limits_satisfiable (a b : Nat) : ∃ used, used ≤ a ∧ used ≤ b :=
  ⟨0, Nat.zero_le _, Nat.zero_le _⟩

end ClaudeCode
