/-! The vocabulary. It is our own modelling choice, not something the README defines. -/
namespace ClaudeCode

/-- Independent properties: a task can be exploratory and high-risk at once. -/
structure Situation where
  exploratory : Bool
  highRisk    : Bool
  handoff     : Bool  -- work is handed to a fresh session or agent
  workflow    : Bool  -- a repeated, inner-loop procedure
  moreCompute : Bool  -- the problem warrants extra compute
  parallel    : Bool  -- parallel development is wanted
  independent : Bool  -- the parallel pieces do not depend on each other
  deriving DecidableEq, Repr

inductive Action
  | planMode
  | writtenSpec        -- a specification document is written
  | detailedHandoff    -- what gets handed off is detailed
  | openMinimal        -- the first prompt is minimal
  | openDetailed       -- the first prompt is already detailed
  | prototype
  | runInSubagent      -- the work is executed by a subagent
  | featureAgents      -- agents that exist are feature-specific
  | useCommand
  | tests
  | parallelAgents
  deriving DecidableEq, Repr

/-- `(a, true)` means "do a", `(a, false)` means "do not do a". -/
abbrev Demand := Action × Bool

end ClaudeCode
