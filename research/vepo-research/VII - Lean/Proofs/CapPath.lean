import CapTable
namespace Envelope
namespace Capping
open Copies Cells
variable {H G A : Row} {I : Nat → Prop} {w u : Word} {n j d : Nat}
open Winners Edits Duel.Data Atomic
variable {ids ts : Word} {T U V : Table} {B k x : Nat} {C : Nat → Nat → Nat}

inductive Inside (ids ts : Word) (k B : Nat) : Table → Table → Prop where
  | edge {T U : Table} : Small ids ts B T → Small ids ts B U →
    Edits.Same ids ts T U → hamming ids ts T U ≤ k → Inside ids ts k B T U
  | join {T U V : Table} : Inside ids ts k B T U → Inside ids ts k B U V → Inside ids ts k B T V

theorem forget (w : Inside ids ts k B T U) : Linked ids ts k T U := by
  induction w with
  | edge _ _ a l => exact .step a l (fun _ _ => trivial)
  | join _ _ a b => exact .join a b

theorem smallAgree (a : Small ids ts B T) (b : Small ids ts B U)
    (e : Agree ids ts T U) : Inside ids ts k B T U := by
  refine .edge a b (sameAgree e) ?_
  have f : diffs ids ts T U = [] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro c h
    exact (diffLaw.mp h).2 (e _ (diffLaw.mp h).1)
  simp [hamming,f]

theorem project {R : Table} (b : Small ids ts B R) (a : Edits.Same ids ts R T)
    (w : Linked ids ts k T U) :
    Inside ids ts k (B+1) (cap (B+1) T) (cap (B+1) U) := by
  induction w with
  | base h =>
    apply smallAgree (bounded _ _ _ _) (bounded _ _ _ _)
    intro c m
    have z := h c m
    unfold Edits.get at *
    simp [cap,clip,z]
  | step t l _ =>
    exact .edge (bounded _ _ _ _) (bounded _ _ _ _)
      (Edits.trans (Edits.symm (uniform a b)) (uniform (Edits.trans a t) b))
      (Nat.le_trans (narrow ..) l)
  | join h _ f g => exact .join (f a) (g (Edits.trans a (endpoints h)))

theorem increase (h : Small ids ts B T) : Small ids ts (B+1) T :=
  fun i j n y => Nat.le_succ_of_le (h i j n y)

theorem cutoff (a : Small ids ts B T) (b : Small ids ts B U) :
    Linked ids ts k T U ↔ Inside ids ts k (B+1) T U := by
  refine ⟨fun w => ?_,forget⟩
  exact .join (smallAgree (increase a) (bounded _ _ _ _) (fixed (increase a)))
    (.join (project a (Edits.refl _ _ _) w)
      (smallAgree (bounded _ _ _ _) (increase b) (fun _ m => (fixed (increase b) _ m).symm)))

#print axioms cutoff
end Capping
end Envelope
