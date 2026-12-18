import ClaudeCode.Recommendations
/-! Domain requirements proposed in chat.md, stated independently of the tips,
plus what it means for tips to clash. -/
namespace ClaudeCode

/-- Two tips clash when one demands an action and the other forbids it. -/
def Clash (r q : Rec) (s : Situation) : Prop :=
  ∃ d ∈ r s, (d.1, !d.2) ∈ q s

instance (r q : Rec) (s : Situation) : Decidable (Clash r q s) := by
  unfold Clash; infer_instance

/-- A set of tips guarantees an action when one of them demands it. -/
def Guarantees (rs : List Rec) (s : Situation) (a : Action) : Prop :=
  ∃ r ∈ rs, (a, true) ∈ r s

instance (rs : List Rec) (s : Situation) (a : Action) : Decidable (Guarantees rs s a) := by
  unfold Guarantees; infer_instance

/-- High-risk tasks require explicit verification. -/
def VerifiesRisk (rs : List Rec) : Prop :=
  ∀ s, s.highRisk = true → Guarantees rs s .tests

/-- Repetitive workflows have a reusable execution mechanism. -/
def ReusesWorkflows (rs : List Rec) : Prop :=
  ∀ s, s.workflow = true → Guarantees rs s .useCommand

/-- Parallel execution is only demanded for independent work. -/
def ParallelOnlyIfIndependent (rs : List Rec) : Prop :=
  ∀ s, Guarantees rs s .parallelAgents → s.independent = true

end ClaudeCode
