import QueryStarLaw
namespace Envelope
namespace HistoryStarPanel
open Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n a x y i : Nat}

def vis (n x : Nat) := x≤n

def edge (n a x y : Nat) := x=a ∧ 0<x ∧ x≤n ∧ y=0

theorem acyclic (s : Route (edge n a) x y i) : x=y ∧ i=0 ∨ edge n a x y ∧ i=1 := by
  induction s with
  | self => exact .inl ⟨rfl,rfl⟩
  | step v _ ih =>
    rcases ih with ⟨rfl,rfl⟩|⟨u,_⟩
    · exact .inr ⟨v,rfl⟩
    have := v.2.2.2
    have := u.2.1
    omega

def hist (n a : Nat) : Joint.History (vis n) (n+1) where
  row := Rewire.row (vis n) (edge n a)
  bound := Rewire.cut ⟨fun _ v => Nat.lt_succ_of_le v,fun _ _ e =>
    ⟨Nat.lt_succ_of_le e.2.2.1,by rw [e.2.2.2];omega⟩⟩
  diagonal := Rewire.units _ _

theorem earlier (n a : Nat) : Earlier (hist n 0) (hist n a) := by
  intro x c i h
  obtain ⟨p,z⟩ := h
  rcases acyclic z with ⟨rfl,rfl⟩|⟨e,_⟩
  · exact ⟨0,⟨p,.self _⟩,Nat.le_refl _⟩
  exact False.elim ((Nat.ne_of_gt e.2.1) e.1)

theorem picks (q : Fin n) :
    (∃ c, Picks (hist n a).row [q.val+1,0] c) ↔ a=q.val+1 := by
  constructor
  · rintro ⟨c,_,k,h⟩
    obtain ⟨_,r,_⟩ := Cells.site h.1 (by simp : 0∈[q.val+1,0])
    obtain ⟨_,v,_⟩ := Cells.site h.1 (by simp : q.val+1∈[q.val+1,0])
    have e : c=0 := by
      rcases acyclic r.2 with m|m
      · exact m.1.symm
      exact m.1.2.2.2
    rcases acyclic v.2 with m|m
    · omega
    exact m.1.1.symm
  intro e
  have path : Envelope.Sum (hist n a).row [q.val+1,0] 0 1 :=
    ⟨1,0,⟨q.isLt,.step ⟨e.symm,by omega,q.isLt,rfl⟩ (.self _)⟩,
      ⟨0,0,⟨Nat.zero_le _,.self _⟩,rfl,rfl⟩,rfl⟩
  obtain ⟨c,k,b⟩ := attain path
  exact ⟨c,by simp,k,b⟩

#print axioms acyclic
#print axioms earlier
#print axioms picks
end HistoryStarPanel
end Envelope
