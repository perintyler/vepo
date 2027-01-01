import RewireTrace
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}
variable {t : Nat}

abbrev Program := Nat → Nat → Word

structure Spec (ids : Word) (B : Nat) (f g : Nat → Word) (r : Program) : Prop where
  start : arcs (r 0)=arcs f
  stop : arcs (r (2*(B*B)))=arcs g
  bound : ∀ t≤2*(B*B), Box (visible ids) (arcs (r t)) (B*B)
  safe : DAG (arcs f) → DAG (arcs g) → ∀ t≤2*(B*B), DAG (arcs (r t))
  step : ∀ t<2*(B*B), (∃ x, One (arcs (r t)) (arcs (r (t+1))) x) ∧
    Substitutable (visible ids) (walks ids (r t)) (walks ids (r (t+1)))

theorem certify (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B)
    (p : Equal ids f g) : Spec ids B f g (trace ids B f g) := by
  have box (t) : Box (visible ids) (state ids B f g t) (B*B) := by
    rcases Nat.le_total t (B*B) with u|u
    · rw [firstHalf h k p u];exact stageBox h
    rw [secondHalf u];exact stageBox k
  have pure (t) : Pure (visible ids) (walks ids f) (row (visible ids) (state ids B f g t)) := by
    rcases Nat.le_total t (B*B) with u|u
    · rw [firstHalf h k p u];exact stagePure h
    rw [secondHalf u]
    have eq := chainPure ((connected h k).mpr p)
    exact fun w o l j n => (eq _ o l j n).trans (stagePure k _ o l j n)
  refine ⟨(firstHalf h k p (Nat.zero_le _)).trans (first ..),?_,fun t _ => box t,?_,?_⟩
  · change state _ _ _ _ _=_
    rw [secondHalf (by omega : B*B≤2*(B*B)),Nat.sub_self,first]
  · intro a b t _
    change DAG (state _ _ _ _ _)
    rcases Nat.le_total t (B*B) with u|u
    · rw [firstHalf h k p u];exact stageDAG h a
    rw [secondHalf u];exact stageDAG k b
  intro t a
  refine ⟨rowChange h k p a,(full (cut (box t)) (cut (box (t+1))) (units _ _) (units _ _)).mpr ?_⟩
  exact fun w o l j n => (pure t _ o l j n).symm.trans (pure (t+1) _ o l j n)

theorem required {r : Program} (s : Spec ids B f g r) : Equal ids f g := by
  have seq (t) (u : t≤2*(B*B)) : Chain (visible ids) (arcs (r 0)) (arcs (r t)) := by
    induction t with
    | zero => exact .refl _
    | succ t ih =>
      obtain ⟨⟨_,o⟩,z⟩ := s.step t u
      exact .join (ih (by omega)) (future o (cut (s.bound _ (by omega))) (cut (s.bound _ u)) z)
  have a := seq _ (Nat.le_refl _)
  rw [s.start,s.stop] at a
  exact sameMarks a

def produce (ids : Word) (B : Nat) (f g : Nat → Word) : Option Program :=
  if check ids B f g then some (trace ids B f g) else none

theorem success (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B)
    {r : Program} (e : produce ids B f g=some r) : Spec ids B f g r := by
  unfold produce at e
  split at e
  · rename_i a
    obtain rfl := Option.some.inj e
    exact certify h k ((edgeLaw h k).mp ((verified h k).mp a))
  contradiction

theorem failure (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B) :
    produce ids B f g=none ↔ ¬∃ r, Spec ids B f g r := by
  unfold produce
  split
  · rename_i a
    have v := certify h k ((edgeLaw h k).mp ((verified h k).mp a))
    exact iff_of_false (by simp) (fun u => u ⟨_,v⟩)
  rename_i a
  refine iff_of_true rfl ?_
  rintro ⟨r,s⟩
  exact a ((verified h k).mpr ((edgeLaw h k).mpr (required s)))

#print axioms success
#print axioms failure
end Planner
end Rewire
end Envelope
