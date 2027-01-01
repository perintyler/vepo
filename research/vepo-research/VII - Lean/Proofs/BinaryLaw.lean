import BinaryLift
namespace Envelope
namespace Binary
open Copies Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word} {i j x n p q d B : Nat}

structure Flat (I : Nat → Prop) (H : Row) : Prop where
  diag : UnitRows I H
  separate : ∀ x y, I x → I y → Reach H x y → x=y
  cap : ∀ x y, I x → Reach H x y → dist H x y ≤ 2

theorem positive (a : UnitRows I H) (m : Reach H x i) (e : x ≠ i) :
    1 ≤ dist H x i := by
  have t := (shortest m).1
  exact Nat.pos_of_ne_zero (fun z => e (a.zero x i (z ▸ t)))

theorem interval (h : Flat I H) (o : Over I w) (l : Mixed w) (i : Nat)
    (a : Common H w i) (x : Nat) (m : x ∈ w) : 1 ≤ dist H x i ∧ dist H x i ≤ 2 := by
  refine ⟨positive h.diag (a x m) ?_,h.cap _ _ (o x m) (a x m)⟩
  rintro rfl
  obtain ⟨y,u,z,v,e⟩ := l
  exact e ((h.separate _ _ (o y u) (o x m) (a y u)).trans
    (h.separate _ _ (o z v) (o x m) (a z v)).symm)

theorem swap (t : ExactTo I H G n) : ExactTo I G H n :=
  fun _ o a b i k => (t _ o a b i k).symm

theorem complete (h : Flat I H) (g : Flat I G) (cover : ∀ x, I x → x ∈ s) :
    Pure I H G ↔ ExactTo I H G (limit s.length) := by
  refine ⟨fun t w a l _ => t w a l,fun t w o a i n => ?_⟩
  by_cases l : Mixed w
  · have u := mixedImprove o l (support o cover) (interval h o l) (interval g o l) t
    have v := mixedImprove o l (support o cover) (interval g o l) (interval h o l) (swap t)
    exact ⟨transfer u v,transfer v u⟩
  have u := monoImprove h.diag g.diag o a l
  have v := monoImprove g.diag h.diag o a l
  exact ⟨transfer u v,transfer v u⟩

theorem quadratic (a : Bound I H B) (b : Bound I G B) (h : Flat I H) (g : Flat I G)
    (cover : ∀ x, I x → x ∈ s) :
    Substitutable I H G ↔ ExactTo I H G (limit s.length) :=
  (full a b h.diag g.diag).trans (complete h g cover)

#print axioms quadratic

end Binary
end Envelope
