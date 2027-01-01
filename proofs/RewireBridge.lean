import RewireCompress
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}

theorem sameLaw (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B) :
    Edits.Same ids (List.range B) (table B f) (table B g) ↔
    Pure (visible ids) (walks ids f) (walks ids g) := by
  have a := Duel.Data.bounded (ids:=ids) (targets:=List.range B)
    (left:=List.range B) (right:=List.range B) (T:=table B f) (.inl rfl)
  have b := Duel.Data.bounded (ids:=ids) (targets:=List.range B)
    (left:=List.range B) (right:=List.range B) (T:=table B g) (.inr rfl)
  unfold Edits.Same
  rw [full a b (unit h) (unit k)]
  constructor
  · intro s w o l c n
    exact ((compress h) w o l c n).trans
      ((s w o l c n).trans ((compress k) w o l c n).symm)
  intro s w o l c n
  exact ((compress h) w o l c n).symm.trans ((s w o l c n).trans ((compress k) w o l c n))

theorem useLaw (h : Box (visible ids) (arcs f) B) :
    Cells.Active (visible ids) (walks ids f) i j ↔
    Edits.Mark ids (List.range B) (table B f) (i,j) :=
  Cells.usedActive.symm.trans (Cells.invariant (compress h))

theorem markLaw (h : Box (visible ids) (arcs f) B) :
    Marks (visible ids) (arcs f) i j d ↔
    Edits.Mark ids (List.range B) (table B f) (i,j) ∧ table B f i j=some d := by
  unfold Marks
  rw [useLaw h]
  apply and_congr_right
  intro m
  exact (tableLaw h (h.1 _ (Cells.visible m))).symm

theorem bridge (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B) :
    (∃ es, Edits.Walk ids (List.range B) (table B f) (table B g) es) ↔
    Marks (visible ids) (arcs f)=Marks (visible ids) (arcs g) := by
  rw [Edits.characterization]
  constructor
  · rintro ⟨p,t⟩
    funext i j d
    apply propext
    rw [markLaw h,markLaw k,← Edits.marked p]
    exact and_congr_right fun m => by
      rw [show table B f i j=table B g i j from t _ m]
  intro z
  have q := (sameLaw h k).mpr (chainPure ((connected h k).mpr z))
  refine ⟨q,?_⟩
  rintro ⟨i,j⟩ m
  have a := (Edits.value m).2
  have p := (markLaw h).mpr ⟨m,a⟩
  rw [z] at p
  exact a.trans ((markLaw k).mp p).2.symm

#print axioms bridge
end Planner
end Rewire
end Envelope
