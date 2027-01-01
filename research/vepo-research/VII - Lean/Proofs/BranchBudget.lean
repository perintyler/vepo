import BranchUnary
namespace Envelope
namespace HistoryBranchLimit
open HistoryBranchOne HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def Tests (s t : Fin n → Bool) (d k : Nat) :=
  ∀ U, Legal (visible n) U → Separate (visible n) (graph s).row U →
    Separate (visible n) (graph t).row U → Arms.Size U d → Prune.Narrow U k →
    ∀ w, Over (fun x => visible n x ∨ U.fresh x) w →
      Same (Path U (graph s).row) (Path U (graph t).row) w

theorem limited (e : d=0 ∨ k≤1) : Tests s t d k := by
  intro U _ h g a b _ o
  apply family h g _ o
  intro x p
  rcases e with rfl|e
  · obtain ⟨l,q,r⟩ := a
    have m := r x p
    have y := List.length_pos_of_mem m
    omega
  exact Nat.le_trans (b x p) e

theorem one (n : Nat) (d1 : 1≤d) : Arms.Size (add n) d :=
  ⟨[n+2],d1,fun _ h => List.mem_singleton.mpr h⟩

theorem two (n : Nat) (k2 : 2≤k) : Prune.Narrow (add n) k := fun _ _ => k2

theorem readAll (u : Tests s t d k) (d1 : 1≤d) (k2 : 2≤k) : s=t := by
  apply (HistoryBranches.law s t).mp
  apply (HistoryBranchOne.law s t).mp
  intro q
  have n1 := Nat.zero_lt_of_lt q.isLt
  have a := safe n1 s
  exact (u _ a.1 a.2 (safe n1 t).2 (one n d1) (two n k2) _ (visibleWord q)).2.1 1

theorem law (s t : Fin n → Bool) (d k : Nat) :
    Tests s t d k ↔ d=0 ∨ k≤1 ∨ s=t := by
  constructor
  · intro u
    by_cases e : d=0 ∨ k≤1
    · exact e.imp id Or.inl
    exact .inr (.inr (readAll u (by omega) (by omega)))
  rintro (z|z|z)
  · exact limited (.inl z)
  · exact limited (.inr z)
  exact fun _ a b c _ _ => (HistoryBranches.law s t).mpr z _ a b c

#print axioms limited
#print axioms one
#print axioms two
#print axioms readAll
#print axioms law
end HistoryBranchLimit
end Envelope
