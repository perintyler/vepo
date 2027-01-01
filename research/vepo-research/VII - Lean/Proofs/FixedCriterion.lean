import FixedRule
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

theorem path (h : Rule ids B T E) (v : i∈ids) (z : j<B) (e : T i j=some d) :
    Route E i j d := by
  induction d generalizing j with
  | zero =>
    obtain rfl := h.zero i v j z e
    exact .self _
  | succ d ih =>
    obtain ⟨x,p,q⟩ := h.tight _ v _ z d e
    exact append (ih (h.legal _ _ q).1 p) (.step q (.self _))

theorem lowerPath (h : Rule ids B T E) (v : i∈ids) (p : Route E x j n)
    (t : T i x=some d) : ∃ k, T i j=some k ∧ k≤d+n := by
  induction p generalizing d with
  | self => exact ⟨_,t,by omega⟩
  | step e _ ih =>
    obtain ⟨_,q,r⟩ := (h.legal _ _ e).2.2 i v d t
    obtain ⟨_,s,u⟩ := ih q
    exact ⟨_,s,by omega⟩

theorem sufficientRule (h : Rule ids B T E) : Real ids B T E := by
  refine ⟨⟨h.inside,fun _ _ e => ⟨(h.legal _ _ e).1,(h.legal _ _ e).2.1⟩⟩,?_⟩
  intro i v j z n
  constructor
  · intro e
    refine ⟨path h v z e,?_⟩
    intro k t
    obtain ⟨_,p,q⟩ := lowerPath h v t (h.self i v)
    have := Option.some.inj (p.symm.trans e)
    omega
  intro t
  obtain ⟨k,p,q⟩ := lowerPath h v t.1 (h.self i v)
  have := t.2 _ (path h v z p)
  exact (show k=n by omega) ▸ p

theorem criterion : Real ids B T E ↔ Rule ids B T E :=
  ⟨necessaryRule,sufficientRule⟩

theorem maximal (h : Real ids B T E) :
    Sub E (Allowed ids B T) ∧ Real ids B T (Allowed ids B T) := by
  have v := necessaryRule h
  refine ⟨v.legal,sufficientRule ⟨v.inside,v.self,v.zero,fun _ _ e => e,?_⟩⟩
  intro i p j z d r
  obtain ⟨x,a,t⟩ := v.tight _ p _ z d r
  exact ⟨x,a,v.legal _ _ t⟩

#print axioms criterion
#print axioms maximal
end Fixed
end Geometry
end Rewire
end Envelope
