import ClaudeCode.Domain
/-! Normalised tips. Line numbers refer to the README pinned in `evidence/claims.yaml`.
A `Rec` says what it demands in a given situation. None of this is an axiom. -/
namespace ClaudeCode

abbrev Rec := Situation → List Demand

/-- README L225: plan mode first. -/
def planFirst : Rec := fun _ => [(.planMode, true)]

/-- README L226 as written: a short opening, an interview, then a new session runs the spec. -/
def minimalThenInterview : Rec := fun _ =>
  [(.openMinimal, true), (.writtenSpec, true), (.detailedHandoff, true)]

/-- L226 as shortened in the claim we were given: the short opening is the whole spec. -/
def minimalOnly : Rec := fun _ => [(.openMinimal, true), (.detailedHandoff, false)]

/-- README L227: phase-gated plan with tests. -/
def gatedPlan : Rec := fun _ => [(.tests, true)]

/-- README L230: detailed spec at handoff. -/
def detailedSpec : Rec := fun s =>
  if s.handoff then [(.writtenSpec, true), (.detailedHandoff, true)] else []

/-- README L231: prototype in place of a spec, read with no condition. -/
def prototypeAlways : Rec := fun _ => [(.prototype, true), (.writtenSpec, false)]

/-- L231, charitable reading: only when exploring. The condition is ours, not the README's. -/
def prototypeExploring : Rec := fun s =>
  if s.exploratory then [(.prototype, true), (.writtenSpec, false)] else []

/-- L230, charitable reading: not while exploring. The exception is ours. -/
def detailedSpecSettled : Rec := fun s => if s.exploratory then [] else detailedSpec s

/-- README L271: agents specific to a feature. -/
def featureSubagents : Rec := fun _ => [(.featureAgents, true)]

/-- README L272: subagents for extra compute. -/
def subagentsForCompute : Rec := fun s =>
  if s.moreCompute then [(.runInSubagent, true)] else []

/-- README L280: commands for workflows, read as: never execute in a subagent. -/
def commandsNotSubagents : Rec := fun s =>
  if s.workflow then [(.useCommand, true), (.runInSubagent, false)] else []

/-- L280, narrow reading: it is about the entry point. A command may still spawn subagents. -/
def commandsAsEntryPoint : Rec := fun s =>
  if s.workflow then [(.useCommand, true)] else []

/-- README L281: commands for repeated loops. -/
def commandsForLoops : Rec := commandsAsEntryPoint

/-- README L273: parallel agent teams. -/
def parallelTeams : Rec := fun s =>
  if s.parallel then [(.parallelAgents, true)] else []

end ClaudeCode
