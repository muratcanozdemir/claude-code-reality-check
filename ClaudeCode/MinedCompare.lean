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
    [(241, 100004), (272, 100004), (274, 100004), (288, 100004), (100004, 100022), (100004, 100044), (100004, 100054), (100004, 100059), (100004, 100064), (100006, 100025), (226, 100007), (230, 100007), (100007, 100036), (250, 100011), (265, 100021), (280, 100022), (100022, 100058), (325, 100025), (328, 100025), (231, 100036), (250, 100040), (100041, 100055), (265, 100043), (280, 100044), (100044, 100058), (280, 100054), (100054, 100058), (273, 100055), (100055, 100056), (241, 100058), (272, 100058), (274, 100058), (288, 100058), (100058, 100059), (100058, 100064), (280, 100059), (250, 100061), (250, 100062), (280, 100064)] := by native_decide

theorem minedClaimCount : claimPositions.length = 3636 := by
  native_decide

end ClaudeCode.All
