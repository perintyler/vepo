import MetricProduct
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
open Atomic
variable {ts : Word}

theorem clipped (h : Metric ids B T) (r : Nat) :
    Metric ids B (Capping.cap (r+1) T) := by
  refine ⟨h.inside,?_,?_,?_⟩
  · intro i a;simp [Capping.cap,Capping.clip,h.self i a]
  · intro i a j b e
    cases u : T i j <;> simp [Capping.cap,Capping.clip,u] at e
    apply h.zero _ a _ b
    rw [u];congr
  intro i a j b k z d n s t
  cases u : T i j <;> simp [Capping.cap,Capping.clip,u] at s
  cases v : T j k <;> simp [Capping.cap,Capping.clip,v] at t
  obtain ⟨_,e,g⟩ := h.tri i a j b k z _ _ u v
  simp [Capping.cap,Capping.clip,e];omega

theorem capPath (w : Road ids B m T U)
    (b : Capping.Small ids (List.range B) r A) (p : Edits.Same ids (List.range B) A T) :
    Road ids B m (Capping.cap (r+1) T) (Capping.cap (r+1) U) := by
  induction w with
  | move h g a l =>
    exact .move (clipped h _) (clipped g _)
      (Edits.trans (Edits.symm (Capping.uniform p b)) (Capping.uniform (Edits.trans p a) b))
      (Nat.le_trans (Capping.narrow ..) l)
  | join v _ x y => exact .join (x p) (y (Edits.trans p (ends v).2.2))

#print axioms clipped
#print axioms capPath
end Width
end Geometry
end Rewire
end Envelope
