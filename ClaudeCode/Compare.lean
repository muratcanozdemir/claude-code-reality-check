import ClaudeCode.Corpus
import ClaudeCode.AllClashes
/- Comparisons between the collected quotes and the README tips. Ids below 1000 are README
lines; `1000 + n` is quote `n`. -/
namespace ClaudeCode.All

def everything : List Tip := tips ++ encodedQuotes

def forbidsSomething (t : Tip) : Bool :=
  t.clauses.any fun c => c.demands.any fun d => !d.2

/-- Clashing pairs that involve at least one quote. A clash needs one side to forbid
something, so only those are tried against everything else. -/
def corpusClashes : List (Nat × Nat) :=
  ((everything.filter forbidsSomething).flatMap fun a =>
    (everything.filter fun b =>
      (decide (1000 ≤ a.line) || decide (1000 ≤ b.line)) && check a b).map fun b =>
        (min a.line b.line, max a.line b.line)).eraseDups

/-- Every quote not listed as encoded demands nothing, so it cannot clash. -/
def unencodedAreEmpty : Bool :=
  quotes.all fun q => q.clauses.isEmpty || encodedQuotes.any (·.line == q.line)

/-- Pairs that clash with no condition at all: both demands apply in every situation. -/
def unconditional (a b : Tip) : Bool :=
  a.clauses.any fun x => b.clauses.any fun y =>
    x.cond.isEmpty && y.cond.isEmpty && opposed x.demands y.demands

def unconditionalClashes : List (Nat × Nat) :=
  corpusClashes.filter fun p =>
    everything.any fun a => everything.any fun b =>
      a.line == p.1 && b.line == p.2 && unconditional a b

/-! The three theorems below use `native_decide`, so they also trust the Lean compiler.
`listed_pairs_clash` checks each listed pair in the kernel. -/

theorem corpusClashes_eq : corpusClashes =
    [(250, 1042), (250, 1072), (250, 1085), (250, 1086), (250, 1106), (250, 1112), (250, 1114), (250, 1115), (250, 1116), (250, 1118), (250, 1123), (265, 1000), (265, 1030), (265, 1031), (265, 1038), (265, 1059), (265, 1060), (265, 1062), (265, 1487), (280, 1126), (280, 1164), (280, 1463), (280, 1680), (325, 1155), (325, 1388), (328, 1155), (328, 1388), (351, 1297), (313, 1256), (1256, 1605), (1115, 1304), (1304, 1317), (1304, 1723), (1155, 1354), (1354, 1388), (1396, 1452), (273, 1638), (1139, 1638), (1638, 1640), (1638, 1661), (273, 1649), (1139, 1649), (273, 1661), (1139, 1661), (1661, 1662), (273, 1662), (1139, 1662), (1640, 1662), (241, 1680), (272, 1680), (274, 1680), (288, 1680), (1126, 1680), (1164, 1680), (1463, 1680), (1680, 1680)] := by native_decide

theorem unconditionalClashes_eq : unconditionalClashes = [(313, 1256), (1396, 1452)] := by native_decide

theorem unencoded_are_empty : unencodedAreEmpty = true := by native_decide

def listedPairClashes (p : Nat × Nat) : Bool :=
  everything.any fun a => a.line == p.1 && everything.any fun b => b.line == p.2 && check a b

set_option maxRecDepth 100000 in
theorem listed_pairs_clash :
    ([(250, 1042), (250, 1072), (250, 1085), (250, 1086), (250, 1106), (250, 1112), (250, 1114), (250, 1115), (250, 1116), (250, 1118), (250, 1123), (265, 1000), (265, 1030), (265, 1031), (265, 1038), (265, 1059), (265, 1060), (265, 1062), (265, 1487), (280, 1126), (280, 1164), (280, 1463), (280, 1680), (325, 1155), (325, 1388), (328, 1155), (328, 1388), (351, 1297), (313, 1256), (1256, 1605), (1115, 1304), (1304, 1317), (1304, 1723), (1155, 1354), (1354, 1388), (1396, 1452), (273, 1638), (1139, 1638), (1638, 1640), (1638, 1661), (273, 1649), (1139, 1649), (273, 1661), (1139, 1661), (1661, 1662), (273, 1662), (1139, 1662), (1640, 1662), (241, 1680), (272, 1680), (274, 1680), (288, 1680), (1126, 1680), (1164, 1680), (1463, 1680), (1680, 1680)] : List (Nat × Nat)).all listedPairClashes = true := by decide

end ClaudeCode.All
