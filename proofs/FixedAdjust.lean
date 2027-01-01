import FixedOrder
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
variable {z : Nat}

def add (E : Graph) (x y : Nat) : Graph := fun i j => E i j ∨ (i=x ∧ j=y)
def remove (E : Graph) (x y : Nat) : Graph := fun i j => E i j ∧ ¬(i=x ∧ j=y)

theorem uses (p : Route (add E x y) i j n) :
    Route E i j n ∨ Reaches (add E x y) i x ∧ Reaches (add E x y) y j := by
  induction p with
  | self => exact .inl (.self _)
  | step e r ih =>
    rcases ih with t|⟨⟨_,u⟩,v⟩
    · rcases e with e|⟨rfl,rfl⟩
      · exact .inl (.step e t)
      exact .inr ⟨⟨_,.self _⟩,_,r⟩
    exact .inr ⟨⟨_,.step e u⟩,v⟩

theorem safeAdd (a : Box I F B) (v : DAG E) (g : DAG F) (s : Aligned B E F y) (e : F x y) :
    DAG (add E x y) := by
  have r := earlier a g e
  have f : Aligned B (add E x y) F y := by
    intro i j l
    have z : j≠y := by intro h;subst j;omega
    simp [add,z,s i j l]
  intro i n p
  rcases uses p with t|⟨u,w⟩
  · exact v _ _ t
  obtain ⟨_,q⟩ := forward w u
  have := nondecreasing a g (liftEarlier a g f r q)
  omega

theorem install (h : Real ids B T E) (g : Real ids B T F) (p : F x y) :
    Real ids B T (add E x y) := by
  have v := necessaryRule h
  refine sufficientRule ⟨v.inside,v.self,v.zero,?_,?_⟩
  · rintro i j (u|⟨rfl,rfl⟩)
    · exact v.legal _ _ u
    exact (necessaryRule g).legal _ _ p
  intro i w j z d t
  obtain ⟨_,q,e⟩ := v.tight _ w _ z _ t
  exact ⟨_,q,.inl e⟩

theorem discard (h : Real ids B T E) (g : Real ids B T F)
    (p : ¬F x y) (u : ∀ i, F i y → E i y) : Real ids B T (remove E x y) := by
  have v := necessaryRule h
  refine sufficientRule ⟨v.inside,v.self,v.zero,fun _ _ t => v.legal _ _ t.1,?_⟩
  intro i w j z d t
  by_cases eq : j=y
  · subst j
    obtain ⟨a,q,e⟩ := (necessaryRule g).tight _ w _ z _ t
    exact ⟨a,q,u _ e,fun r => p (r.1 ▸ e)⟩
  obtain ⟨a,q,e⟩ := v.tight _ w _ z _ t
  exact ⟨a,q,e,fun r => eq r.2⟩

#print axioms safeAdd
#print axioms discard
end Fixed
end Geometry
end Rewire
end Envelope
