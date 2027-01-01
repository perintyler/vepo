import AttachExact
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

def fringe (E : Extension) (x : Nat) :=
  E.fresh x ∧ ∀ y, E.fresh y → x∉E.parents y

structure Allowed (I : Nat → Prop) (B : Nat) (E : Extension) (w : Word) : Prop where
  legal : Legal I E
  late : Late B E
  narrow : Narrow E 2
  live : Live E
  tips : Over (fringe E) w
  once : w.Nodup
  many : 2≤w.length

theorem leaves {K : Nat} (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w) :
    Over (fringe (grow E K w)) (tips K w) := by
  intro x m
  obtain ⟨i,t,rfl⟩ := index.mp m
  refine ⟨Or.inr (by omega),?_⟩
  intro y f p
  rcases f with z|⟨l,u⟩
  · have e : K+i∈E.parents y := by simpa [grow,r.space y z] using p
    obtain ⟨rank,d⟩ := r.legal.2
    rcases d y z _ e with b|⟨b,_⟩
    · have := h.visible _ b;have := r.below;omega
    have := r.space _ b;omega
  have e : K+i=(w[y-K]?).getD 0 := by simpa [grow,Nat.not_lt_of_ge l] using p
  rw [List.getElem?_eq_getElem (by omega)] at e
  have v := o _ (List.getElem_mem (l:=w) (n:=y-K) (by omega))
  rcases v with b|b
  · have := h.visible _ b;have := r.below;simp at e;omega
  have := r.space _ b;simp at e;omega

theorem allowed {K : Nat} (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w)
    (a : Live E) (b : Narrow E 2) (l : 2≤w.length) :
    Allowed I B (grow E K w) (tips K w) := by
  refine ⟨legalGrow r o,lateGrow r,narrowGrow r b (by decide),?_,leaves r h o,
    List.nodup_range' 1,by simpa [tips]⟩
  intro y t
  rcases t with t|t
  · simpa [grow,r.space y t] using a y t
  simp [grow,Nat.not_lt_of_ge t.1]

#print axioms allowed
end Attached
end Envelope
