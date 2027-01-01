import AttachFork
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

variable {R : FilterWord} {A F : Ask I B → Prop}

def Eventual (A : Ask I B → Prop) :=
  ∃ T, ∀ q, Late T q.extension → A q

theorem cover (h : Bound I H B) (d : Eventual A) : Covers A H := by
  obtain ⟨T,t⟩ := d
  intro a w c n ia o ne z
  obtain ⟨_,_,p,_,_⟩ := z.1
  obtain ⟨q,l,b⟩ := query h ia o ne (h.row _ _ _ p).2 n (T+B) (by omega)
  exact ⟨q,t q (fun i f => Nat.le_trans (Nat.le_add_right T B) (l i f)),b⟩

theorem intersect (d : Eventual A) (e : Eventual F) : Eventual (fun q => A q ∧ F q) := by
  obtain ⟨T,t⟩ := d
  obtain ⟨U,v⟩ := e
  exact ⟨T+U,fun q l => ⟨t q (fun i f => Nat.le_trans (by omega) (l i f)),
    v q (fun i f => Nat.le_trans (by omega) (l i f))⟩⟩

theorem finiteQueries (qs : List (Ask I B)) : Eventual (fun q => q∉qs) := by
  induction qs with
  | nil => exact ⟨0,by simp⟩
  | cons q qs ih =>
    have y := q.good.many
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil q.word (by intro e;simp [e] at y)
    have r : Eventual (fun t => t≠q) := by
      refine ⟨x+1,?_⟩
      intro z l e;subst z
      have := l x (q.good.tips x m).1
      omega
    simpa only [List.mem_cons,not_or] using intersect r ih

theorem finiteLabels (xs : List Nat) :
    Eventual (fun q : Ask I B => ∀ x ∈ xs, ¬q.extension.fresh x) := by
  induction xs with
  | nil => exact ⟨0,by simp⟩
  | cons x xs ih =>
    have r : Eventual (fun q : Ask I B => ¬q.extension.fresh x) :=
      ⟨x+1,fun q l f => by have := l x f;omega⟩
    simpa only [List.forall_mem_cons] using intersect r ih

theorem survive (h : Bound I H B) (g : Bound I G B) (u : Keeps R) (d : Eventual A) :
    TestsOn R A H G ↔ Pure I H G :=
  partialLaw h g u (cover h d) (cover g d)

#print axioms survive
end Attached
end Envelope
