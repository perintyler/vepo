import GroupBits
namespace Envelope
namespace HistoryGroupPanel
open HistoryStarPanel Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m x y : Nat}

def design (n m : Nat) (r : Nat → Nat) : Menu n m :=
  fun q j => (r (j.val+1)).testBit q.val != (r 0).testBit q.val

theorem normalized (r : Nat → Nat) (hx : x≤n) (q : Fin m) :
    column (design n m r) x q = ((r x).testBit q.val != (r 0).testBit q.val) := by
  cases x with
  | zero => simp [column]
  | succ i => simp [column,design,show i<n from hx]

theorem realizes (r : Nat → Nat) (hx : x≤n) (hy : y≤n)
    (px : r x<2^m) (py : r y<2^m) :
    (∀ q, observe (design n m r) x q=observe (design n m r) y q) ↔ r x=r y := by
  rw [same,← within px py,funext_iff]
  apply forall_congr'
  intro q
  rw [normalized _ hx,normalized _ hy]
  cases (r 0).testBit q.val <;> simp

def label (g : Menu n m) (x : Nat) := pack (column g x)

theorem compare (g : Menu n m) :
    (∀ q, observe g x q=observe g y q) ↔ label g x=label g y := by
  rw [same,label,label,packed]

#print axioms normalized
#print axioms realizes
#print axioms compare
end HistoryGroupPanel
end Envelope
