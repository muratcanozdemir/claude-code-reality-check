import ClaudeCode.AllTips
/-! A computable clash test over all tips, proved equivalent to the definition. -/
namespace ClaudeCode.All

abbrev Situation := Flag → Bool

def holds (s : Situation) (c : List (Flag × Bool)) : Bool :=
  c.all fun p => s p.1 == p.2

def Tip.demands (t : Tip) (s : Situation) : List (Action × Bool) :=
  (t.clauses.filter fun c => holds s c.cond).flatMap (·.demands)

/-- In situation `s`, one tip demands what the other forbids. -/
def Clash (a b : Tip) (s : Situation) : Prop :=
  ∃ d ∈ a.demands s, (d.1, !d.2) ∈ b.demands s

def consistent (c : List (Flag × Bool)) : Bool :=
  c.all fun p => !c.contains (p.1, !p.2)

def opposed (d e : List (Action × Bool)) : Bool :=
  d.any fun p => e.contains (p.1, !p.2)

def check (a b : Tip) : Bool :=
  a.clauses.any fun x => b.clauses.any fun y =>
    consistent (x.cond ++ y.cond) && opposed x.demands y.demands

theorem consistent_iff (c : List (Flag × Bool)) :
    consistent c = true ↔ ∃ s, holds s c = true := by
  simp only [consistent, holds, List.all_eq_true, Bool.not_eq_true', beq_iff_eq]
  constructor
  · intro h
    refine ⟨fun f => c.contains (f, true), ?_⟩
    rintro ⟨f, b⟩ hp
    cases b
    · exact h _ hp
    · simpa using hp
  · rintro ⟨s, hs⟩ ⟨f, b⟩ hp
    cases hq : c.contains (f, !b)
    · rfl
    · have h1 := hs _ hp
      have h2 := hs (f, !b) (by simpa using hq)
      cases b <;> simp_all

theorem holds_append (s : Situation) (c d : List (Flag × Bool)) :
    holds s (c ++ d) = true ↔ holds s c = true ∧ holds s d = true := by
  simp [holds, List.all_append]

theorem check_iff (a b : Tip) : check a b = true ↔ ∃ s, Clash a b s := by
  simp only [check, opposed, Clash, Tip.demands, List.any_eq_true, Bool.and_eq_true,
    consistent_iff, holds_append, List.mem_flatMap, List.mem_filter,
    List.contains_iff_mem]
  constructor
  · rintro ⟨x, hx, y, hy, ⟨s, h1, h2⟩, d, hd, he⟩
    exact ⟨s, d, ⟨x, ⟨hx, h1⟩, hd⟩, ⟨y, ⟨hy, h2⟩, he⟩⟩
  · rintro ⟨s, d, ⟨x, ⟨hx, h1⟩, hd⟩, ⟨y, ⟨hy, h2⟩, he⟩⟩
    exact ⟨x, hx, y, hy, ⟨s, h1, h2⟩, d, hd, he⟩

/-- Every clashing pair, by README line. `(n, n)` is a tip that clashes with itself. -/
def clashingPairs : List (Nat × Nat) :=
  tips.flatMap fun a =>
    (tips.filter fun b => decide (a.line ≤ b.line) && check a b).map fun b => (a.line, b.line)

/-- Tips that demand verification in every situation. -/
def alwaysVerify : List Nat :=
  (tips.filter fun t => t.clauses.any fun c =>
    c.cond.isEmpty && c.demands.contains (.verify, true)).map (·.line)

set_option maxRecDepth 100000 in
theorem clashingPairs_eq : clashingPairs =
    [(218, 239), (226, 231), (230, 231), (241, 280), (250, 250), (272, 280),
     (274, 280), (280, 288), (313, 315)] := by decide

theorem alwaysVerify_eq : alwaysVerify = [217, 227, 306, 327, 330] := by decide

end ClaudeCode.All
