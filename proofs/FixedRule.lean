import MetricRealization
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}

def Real (ids : Word) (B : Nat) (T : Winners.Table) (E : Graph) :=
  Box (visible ids) E B ∧ Planner.Realizes ids B E T

def Allowed (ids : Word) (B : Nat) (T : Winners.Table) (x y : Nat) :=
  x<B ∧ y<B ∧ ∀ i∈ids, ∀ d, T i x=some d → ∃ k, T i y=some k ∧ k≤d+1

def Supply (ids : Word) (B : Nat) (T : Winners.Table) (E : Graph) :=
  ∀ i∈ids, ∀ j<B, ∀ d, T i j=some (d+1) → ∃ x, T i x=some d ∧ E x j

structure Rule (ids : Word) (B : Nat) (T : Winners.Table) (E : Graph) : Prop where
  inside : ∀ i∈ids, i<B
  self : ∀ i∈ids, T i i=some 0
  zero : ∀ i∈ids, ∀ j<B, T i j=some 0 → i=j
  legal : Sub E (Allowed ids B T)
  tight : Supply ids B T E

theorem lastEdge (p : Route E i j (d+1)) : ∃ x, Route E i x d ∧ E x j := by
  induction d generalizing i with
  | zero =>
    cases p with
    | step e r => cases r;exact ⟨_,.self _,e⟩
  | succ d ih =>
    cases p with
    | step e r =>
      obtain ⟨_,u,v⟩ := ih r
      exact ⟨_,.step e u,v⟩

theorem necessaryRule (h : Real ids B T E) : Rule ids B T E := by
  have a := necessary h.1.1 h.2
  refine ⟨a.inside,a.self,a.zero,?_,?_⟩
  · intro x y e
    obtain ⟨p,q⟩ := h.1.2 _ _ e
    refine ⟨p,q,?_⟩
    intro i v d t
    have g := ((h.2 i v x p d).mp t).1
    have s := append g (.step e (.self _))
    obtain ⟨k,u⟩ := nearest s
    exact ⟨k,(h.2 i v y q k).mpr u,u.2 _ s⟩
  intro i v j z d t
  have g := (h.2 i v j z _).mp t
  obtain ⟨x,p,q⟩ := lastEdge g.1
  refine ⟨x,(h.2 i v x (h.1.2 _ _ q).1 d).mpr ⟨p,?_⟩,q⟩
  intro k r
  exact Nat.le_of_succ_le_succ (g.2 _ (append r (.step q (.self _))))

#print axioms necessaryRule
end Fixed
end Geometry
end Rewire
end Envelope
