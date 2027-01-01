import BranchTradeTree
namespace Envelope
namespace HistoryBranchTrade
open HistoryBranchSymbols HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {m b : Nat}

theorem sides (s : Pattern n) :
    (side s true).length+(side s false).length=n := by
  have h (l : List (Fin n)) :
      (l.filter (fun i => s i==true)).length+(l.filter (fun i => s i==false)).length=l.length := by
    induction l with
    | nil => rfl
    | cons i l ih => cases e : s i <;> simp [e] at * <;> omega
  simpa [side] using h (List.finRange n)

theorem number (s : Pattern n) : (codes s).length=(side s true).length+steps s false := by
  simp [cardinal,steps,side,positive]

theorem lengths (s : Pattern n) (d : Bool) :
    (queries s d).flatten.length=(side s d).length+
      if d then (side s d).length else steps s false := by
  cases d <;> simp only [queries,depth,steps] <;> split <;> simp_all [scan]

theorem rawBill (s : Pattern n) : (plan s).flatten.length=bill s := by
  rw [plan,List.flatten_append,List.length_append,lengths,lengths,bill,number]
  have := sides s
  simp
  omega

theorem rawUpper (p : budget s ≤ m) (q : bill s ≤ b) :
    Fixed HistoryBranchRaw.raw s m b := by
  refine ⟨plan s,?_,?_,by rw [amount];exact p,by rw [rawBill];exact q⟩
  · intro w h
    rcases List.mem_append.mp h with y|y
    · exact safe s true w y
    exact safe s false w y
  intro t e
  have a := (group s t true).mp fun w u => e w (List.mem_append_left _ u)
  have h := (group s t false).mp fun w u => e w (List.mem_append_right _ u)
  funext i
  cases z : s i
  · exact h i z
  exact a i z

#print axioms sides
#print axioms number
#print axioms lengths
#print axioms rawBill
#print axioms rawUpper
end HistoryBranchTrade
end Envelope
