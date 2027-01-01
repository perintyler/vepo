import PivotLaw
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

theorem improve (a : Two I H) (b : Two I G) (l : 2 ≤ d) (o : Over I w)
    (r : 2 ≤ w.length) (D : w.eraseDups.length ≤ d) (t : ExactTo I H G (bound d)) :
    Improves H G w := by
  have e : 4 ≤ bound d := by unfold bound;omega
  have h : 2*d ≤ bound d := Nat.le_max_left ..
  by_cases u : ∃ x ∈ w, Common H w x
  · obtain ⟨x,m,c⟩ := u
    have g : Common G w x := fun y q => (visible a b e t (o y q) (o x m) (c y q)).1
    exact anchored a b o m c g D h e t
  have k (j) (g : Common G w j) : j ∉ w := fun m =>
    u ⟨j,m,fun y q => (visible b a e (Binary.swap t) (o y q) (o j m) (g y q)).1⟩
  by_cases m : Mixed w
  · exact mixedImprove o m D
      (fun i f => regular a o f (fun y => u ⟨i,y,f⟩))
      (fun j g => regular b o g (k j g))
      (fun _ o l n => t _ o l (Nat.le_trans n (Nat.le_max_right ..)))
  exact monoImprove a.unit b.unit o r m

theorem sufficient (a : Two I H) (b : Two I G) (cover : ∀ x, I x → x ∈ s)
    (l : 2 ≤ s.length) : Pure I H G ↔ ExactTo I H G (bound s.length) := by
  refine ⟨fun h _ o r _ => h _ o r,fun t w o r i k => ?_⟩
  have hg := improve a b l o r (support o cover) t
  have gh := improve b a l o r (support o cover) (Binary.swap t)
  exact ⟨transfer hg gh,transfer gh hg⟩

theorem complete (a : Two I H) (b : Two I G) (cover : ∀ x, I x → x ∈ s)
    (l : 2 ≤ s.length) (h : Bound I H B) (g : Bound I G B) :
    Substitutable I H G ↔ ExactTo I H G (bound s.length) :=
  (full h g a.unit b.unit).trans (sufficient a b cover l)

theorem history (a : Two I H) (b : Two I G) (cover : ∀ x, I x → x ∈ s)
    (l : 2 ≤ s.length) (h : Bound I H B) (g : Bound I G B) :
    Substitutable I H G ↔ SameTo I H G (bound s.length) := by
  refine ⟨fun t E y f e v o _ => t E y f e v o,fun t => ?_⟩
  have u : 2 ≤ bound s.length := by unfold bound;omega
  exact (complete a b cover l h g).mpr ((boundedLaw h g u).mp t).2

#print axioms complete
#print axioms history

end Shallow
end Envelope
