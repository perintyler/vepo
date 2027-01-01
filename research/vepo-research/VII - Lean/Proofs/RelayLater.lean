import RelayThreshold
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

def Retains (E F : Extension) := ∀ i, E.fresh i → F.fresh i ∧ F.parents i=E.parents i

variable {F : Extension}

theorem back (r : Room I E B K) (h : Bound I H B) (t : Retains E F)
    (l : Late B F) (v : Vis I E x) (p : Path F H x c n) : Path E H x c n := by
  induction p with
  | old u => exact .old u
  | self f => exact .self (v.resolve_left (fun i => (sep h l).1 _ i f))
  | @step i y c n f m p ih =>
    have e := v.resolve_left (fun j => (sep h l).1 _ j f)
    rw [(t _ e).2] at m
    exact .step e m (ih (oldParent r e m))

theorem persists (r : Room I E B K) (h : Bound I H B) (t : Retains E F)
    (l : Late B F) (p : Clean E H) (f : E.fresh x) :
    (F.parents x).Nodup ∧ ∀ y ∈ F.parents x, ∀ z ∈ F.parents x,
      y≠z → ¬Reach (Path F H) y z := by
  rw [(t _ f).2]
  refine ⟨(p _ f).1,?_⟩
  rintro y a z b ne ⟨n,v⟩
  exact (p _ f).2 y a z b ne ⟨n,back r h t l (oldParent r f a) v⟩

theorem cleanGrow (r : Room I E B K) (h : Bound I H B) (p : Clean E H) :
    Clean (grow E K w) H := by
  rintro i (f|a)
  · have u : Retains E (grow E K w) :=
      fun x t => ⟨.inl t,by simp [grow,r.space _ t]⟩
    exact persists r h u (lateGrow r) p f
  simp [grow,Nat.not_lt_of_ge a.1]

def Safe (q : Ask I B) := ∀ J, Bound I J B → Clean q.extension J

theorem routeRoom (r : Room I E B K) (h : Bound I H B) :
    Room I (route E B K) B (K+K) := by
  refine ⟨legalRoute r h,lateRoute r,Nat.le_trans r.below (Nat.le_add_right _ _),?_⟩
  rintro x (f|⟨z,e,rfl⟩)
  · have := r.space _ f;omega
  have := r.space _ e.1;omega

#print axioms persists
end Routed
end Envelope
