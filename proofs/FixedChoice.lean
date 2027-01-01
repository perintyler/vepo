import FixedSchedule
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

def Keep (K : Prop) (F G : Graph) := K → DAG F → DAG G

theorem choose {K : Prop} (a : Eligible ids B T (Keep K F) E) (b : Real ids B T F) (ne : E≠F) :
    ∃ c G, Flip E G c ∧ (G c.1 c.2 ↔ F c.1 c.2) ∧ Eligible ids B T (Keep K F) G := by
  have ex : ∃ d x y, ¬(E x y ↔ F x y) ∧ height B F y=d := by
    apply Classical.byContradiction
    intro v
    apply ne
    funext x y
    exact propext (Classical.byContradiction fun u => v ⟨_,x,y,u,rfl⟩)
  obtain ⟨_,⟨x,y,t,rfl⟩,l⟩ := least ex
  have aligned : Aligned B E F y := by
    intro i j w
    exact Classical.byContradiction fun e => Nat.not_le_of_lt w (l _ ⟨i,j,e,rfl⟩)
  by_cases p : ∃ i, F i y ∧ ¬E i y
  · obtain ⟨i,r,s⟩ := p
    refine ⟨(i,y),add E i y,⟨?_,?_⟩,?_,install a.1 b r,
      fun w z => safeAdd b.1 (a.2 w z) z aligned r⟩
    · simp [Diff,add,s]
    · rintro ⟨i',j⟩ w
      simp [add];grind
    simp [add,r]
  have v : ∀ i, F i y → E i y :=
    fun i z => Classical.byContradiction (fun u => p ⟨i,z,u⟩)
  have u : ¬F x y := fun z => t (iff_of_true (v x z) z)
  have e : E x y := Classical.byContradiction (fun r => t (iff_of_false r u))
  refine ⟨(x,y),remove E x y,⟨?_,?_⟩,?_,discard a.1 b u v,?_⟩
  · simp [Diff,remove,e]
  · rintro ⟨i,j⟩ w
    simp [remove];grind
  · simp [remove,u]
  exact fun w z _ _ r => a.2 w z _ _ (subset r (fun _ _ g => g.1))

#print axioms choose
end Fixed
end Geometry
end Rewire
end Envelope
