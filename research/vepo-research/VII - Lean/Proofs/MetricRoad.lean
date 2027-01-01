import MetricBlock
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}

inductive Road (ids : Word) (B m : Nat) : Winners.Table → Winners.Table → Prop
  | move {T U : Winners.Table} : Metric ids B T → Metric ids B U →
      Edits.Same ids (List.range B) T U → hamming ids (List.range B) T U≤m → Road ids B m T U
  | join {T U V : Winners.Table} : Road ids B m T U → Road ids B m U V → Road ids B m T V

theorem ends (p : Road ids B m T U) :
    Metric ids B T ∧ Metric ids B U ∧ Edits.Same ids (List.range B) T U := by
  induction p with
  | move a b s => exact ⟨a,b,s⟩
  | join _ _ a b => exact ⟨a.1,b.2.1,Edits.trans a.2.2 b.2.2⟩

theorem back (p : Road ids B m T U) : Road ids B m U T := by
  induction p with
  | @move T U a b s e =>
    apply Road.move b a (Edits.symm s)
    apply Nat.le_trans _ e
    apply (distinct _).length_le_of_subset
    intro c t
    exact diffLaw.mpr ⟨(diffLaw.mp t).1,Ne.symm (diffLaw.mp t).2⟩
  | join _ _ u v => exact .join v u

theorem needed (p : Road ids B m T U) : Enough ids B m T U := by
  induction p with
  | move a b s e =>
    exact fun _ v _ z t => Nat.le_trans (charge a b s v z t) e
  | @join A C V u _ l r =>
    intro i a k z t
    by_cases w : (A i k).isSome=(C i k).isSome
    · rw [blockEq (ends u).1.inside (ends u).2.2 a k]
      exact r _ a _ z (by rwa [← w])
    exact l _ a _ z w

theorem zero (h : Metric ids B T) (g : Metric ids B U) :
    Road ids B 0 T U ↔ Agree ids (List.range B) T U := by
  constructor
  · intro p
    clear h g
    induction p with
    | move _ _ _ e =>
      intro c v
      apply Classical.byContradiction
      intro t
      have z := List.length_pos_of_mem (diffLaw.mpr ⟨v,t⟩)
      unfold hamming at e;omega
    | join _ _ a b => exact fun _ v => (a _ v).trans (b _ v)
  intro e
  refine .move h g (sameAgree e) ?_
  apply (distinct _).length_le_of_subset (l₂:=[])
  intro c t
  exact False.elim ((diffLaw.mp t).2 (e c (diffLaw.mp t).1))

theorem singleton (a : 0<m) (p : Series ids B (Metric ids B) T U) :
    Road ids B m T U := by
  induction p with
  | rest h g e =>
    refine .move h g (sameAgree e) (Nat.le_trans ?_ (Nat.zero_le _))
    apply (distinct _).length_le_of_subset (l₂:=[])
    intro c t
    exact False.elim ((diffLaw.mp t).2 (e c (diffLaw.mp t).1))
  | @edit _ _ c h g e =>
    refine .move h g e.1 (Nat.le_trans ?_ a)
    apply (distinct _).length_le_of_subset (l₂:=[c])
    intro d t
    exact List.mem_singleton.mpr (Classical.byContradiction fun z =>
      (diffLaw.mp t).2 (e.2.2.2 _ (diffLaw.mp t).1 z))
  | join _ _ u v => exact .join u v

#print axioms needed
#print axioms zero
end Width
end Geometry
end Rewire
end Envelope
