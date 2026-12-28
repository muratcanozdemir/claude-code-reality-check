import ClaudeCode.Mined
/- The mined claims, compared as positions against the README tips and against each other. -/
namespace ClaudeCode.All

def minedOpposes (a b : Tip) : Bool := check a b

/-- Clashing pairs involving a mined position (numbered 100000+N). -/
def minedClashes : List (Nat × Nat) :=
  positions.flatMap fun m =>
    ((tips ++ positions).filter fun b =>
      (decide (b.line < 100000) || decide (m.line ≤ b.line)) && check m b).map fun b =>
        (min m.line b.line, max m.line b.line)

/-- How many mined claims hold a position. -/
def support (line : Nat) : Nat := claimPositions.count (line - 100000)

/-- Each clash with the number of claims behind each mined side (0 for a README tip). -/
def weighted : List (Nat × Nat × Nat × Nat) :=
  minedClashes.map fun p =>
    (p.1, p.2, (if p.1 < 100000 then 0 else support p.1), support p.2)

/-- The complete list. `native_decide`, so it also trusts the Lean compiler. -/
theorem minedClashes_eq : minedClashes =
    [(241, 100004), (272, 100004), (274, 100004), (288, 100004), (100004, 100021), (100004, 100042), (100004, 100052), (250, 100010), (265, 100020), (280, 100021), (100021, 100057), (231, 100034), (250, 100038), (100039, 100054), (265, 100041), (280, 100042), (100042, 100057), (280, 100052), (100052, 100057), (273, 100054), (100054, 100055), (241, 100057), (272, 100057), (274, 100057), (288, 100057), (250, 100059), (250, 100060)] := by native_decide

theorem minedClaimCount : claimPositions.length = 3326 := by
  native_decide

end ClaudeCode.All
