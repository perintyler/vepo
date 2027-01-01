import RewireFrame
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}
variable {t : Nat}

def trace (ids : Word) (B : Nat) (f g : Nat → Word) (t : Nat) :=
  if t<B*B then frame ids B f t else frame ids B g (2*(B*B)-t)

abbrev state (ids : Word) (B : Nat) (f g : Nat → Word) (t : Nat) :=
  arcs (trace ids B f g t)

theorem stageBox (h : Box (visible ids) (arcs f) B) :
    Box (visible ids) (stage ids B f t) (B*B) := by
  have p := spineBox (boundedBook h h rfl).1
  rw [square] at p
  refine ⟨p.1,?_⟩
  intro x y r
  rcases above h x y r with v|v
  · have := h.2 x y v
    rw [← endTime]
    omega
  exact p.2 x y v

theorem stagePure (h : Box (visible ids) (arcs f) B) :
    Pure (visible ids) (walks ids f) (row (visible ids) (stage ids B f t)) :=
  invariant (boundedBook h h rfl).1 (below h) (above h)

theorem stageDAG (h : Box (visible ids) (arcs f) B) :
    DAG (arcs f) → DAG (stage ids B f t) := safe (boundedBook h h rfl).1 (above h)

abbrev Equal (ids : Word) (f g : Nat → Word) :=
  Marks (visible ids) (arcs f)=Marks (visible ids) (arcs g)

theorem firstHalf (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B)
    (p : Equal ids f g) (a : t≤B*B) : state ids B f g t=stage ids B f t := by
  rcases Nat.lt_or_eq_of_le a with e|rfl
  · simp [state,trace,e,stage]
  unfold state trace
  rw [ite_eq_right (by omega),show 2*(B*B)-B*B=B*B by omega]
  change stage _ _ _ _=_
  rw [last h,last k]
  unfold canon
  rw [p]

theorem secondHalf (a : B*B≤t) : state ids B f g t=stage ids B g (2*(B*B)-t) := by
  unfold state trace
  rw [ite_eq_right (by omega)]

theorem rowChange (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B)
    (p : Equal ids f g) (a : t<2*(B*B)) :
    ∃ x, One (state ids B f g t) (state ids B f g (t+1)) x := by
  by_cases r : t<B*B
  · rw [firstHalf h k p (by omega : t≤B*B),firstHalf h k p r]
    exact ⟨_,changes h t⟩
  have z : B*B≤t := by omega
  rw [secondHalf z,secondHalf (by omega : B*B≤t+1)]
  have v := changes k (2*(B*B)-(t+1))
  rw [show 2*(B*B)-(t+1)+1=2*(B*B)-t by omega] at v
  exact ⟨_,fun _ b _ => (v _ b _).symm⟩

#print axioms rowChange
end Planner
end Rewire
end Envelope
