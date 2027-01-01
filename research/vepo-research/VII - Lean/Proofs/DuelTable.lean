import DuelLaw
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

def mix (T U : Table) : Table := fun x c => if c%2=1 then T x (c/2) else U x (c/2)

def tags (left right : Word) := (left.map (fun i => 2*i+1)) ++ right.map (fun j => 2*j)

theorem odd : Reach (joint H G) x (2*i+1) ↔ Reach H x i := by
  simp only [Reach,oddRow]

theorem even : Reach (joint H G) x (2*i) ↔ Reach G x i := by
  simp only [Reach,evenRow]

theorem usable (h : Valid H I T) (g : Valid G I U) : Valid (joint H G) I (mix T U) := by
  have l (x i) : mix T U x (2*i+1) = T x i := by
    simp [mix,show (2*i+1)%2=1 by omega,show (2*i+1)/2=i by omega]
  have r (x i) : mix T U x (2*i) = U x i := by
    simp [mix,show (2*i)%2=0 by omega,show (2*i)/2=i by omega]
  constructor
  · intro x m c
    rcases sides c with ⟨i,rfl⟩|⟨i,rfl⟩
    · rw [l,odd,h.reached x m]
    rw [r,even,g.reached x m]
  intro x m c a
  rcases sides c with ⟨i,rfl⟩|⟨i,rfl⟩
  · rw [l,h.costed x m i (odd.mp a)]
    have s := shortest (odd.mp a)
    exact Nat.le_antisymm (s.2 _ (oddRow.mp (shortest a).1))
      ((shortest a).2 _ (oddRow.mpr s.1))
  rw [r,g.costed x m i (even.mp a)]
  have s := shortest (even.mp a)
  exact Nat.le_antisymm (s.2 _ (evenRow.mp (shortest a).1))
    ((shortest a).2 _ (evenRow.mpr s.1))

theorem paired (a : Listed I H ids left) (b : Listed I G ids right) :
    Listed I (joint H G) ids (tags left right) := by
  refine ⟨a.sources,fun w o l c t => ?_⟩
  rcases sides c with ⟨i,rfl⟩|⟨i,rfl⟩
  · have m := a.covers w o l i (fun x y => odd.mp (t x y))
    exact List.mem_append_left _ (List.mem_map.mpr ⟨i,m,rfl⟩)
  have m := b.covers w o l i (fun x y => even.mp (t x y))
  exact List.mem_append_right _ (List.mem_map.mpr ⟨i,m,rfl⟩)

#print axioms usable
#print axioms paired
end Duel
end Envelope
