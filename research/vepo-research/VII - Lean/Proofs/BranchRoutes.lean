import GroupTransfer
namespace Envelope
namespace HistoryBranches
open HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

def visible (n x : Nat) := x≤n+1

def arc (s : Fin n → Bool) (x y : Nat) :=
  visible n x ∧ ((x=0 ∧ y=1) ∨ (2≤x ∧
    (y=0 ∨ (y=1 ∧ ∃ q, x=q.val+2 ∧ s q=true))))

theorem paths (r : Route (arc s) x y k) :
    (x=y ∧ k=0) ∨ (arc s x y ∧ k=1) ∨ (2≤x ∧ y=1 ∧ k=2) := by
  induction r with
  | self => exact .inl ⟨rfl,rfl⟩
  | step e _ ih =>
    rcases ih with ⟨rfl,rfl⟩|⟨h,rfl⟩|h
    · exact .inr (.inl ⟨e,rfl⟩)
    · right;right
      unfold arc at *
      omega
    unfold arc at e
    omega

theorem two (e : arc s x y) : y=0 ∨ y=1 := by
  unfold arc at e
  omega

theorem dag (r : Route (arc s) x x k) : k=0 := by
  rcases paths r with h|⟨e,_⟩|h
  · exact h.2
  · unfold arc at e
    omega
  omega

def graph (s : Fin n → Bool) : Joint.History (visible n) (n+2) where
  row := Rewire.row (visible n) (arc s)
  bound := Rewire.cut ⟨fun _ h => Nat.lt_succ_of_le h,fun _ _ e =>
    ⟨Nat.lt_succ_of_le e.1,by have := two e;omega⟩⟩
  diagonal := Rewire.units _ _

theorem connected (s : Fin n → Bool) (h : visible n x) :
    ∃ k, (graph s).row x 1 k := by
  have u : Route (arc s) 0 1 1 :=
    .step ⟨Nat.zero_le _,.inl ⟨rfl,rfl⟩⟩ (.self _)
  by_cases hx : x=0
  · exact ⟨1,h,hx ▸ u⟩
  by_cases e : x=1
  · exact ⟨0,h,by rw [e];exact .self _⟩
  exact ⟨2,h,.step ⟨h,.inr ⟨by omega,.inl rfl⟩⟩ u⟩

#print axioms paths
#print axioms two
#print axioms dag
#print axioms connected
end HistoryBranches
end Envelope
