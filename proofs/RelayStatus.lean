import RelayLaw
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

variable {R : FilterWord} {D : Type}
def Tolerable (F : Ask I B → Prop) :=
  ∃ T, ∀ q, Safe q → Late T q.extension → ¬ F q

theorem available {A : Ask I B → Prop} (h : Bound I H B)
    (d : ∃ T, ∀ q, Safe q → Late T q.extension → A q) : Covers A H := by
  obtain ⟨T,t⟩ := d
  intro a w c n ia o ne z
  obtain ⟨_,_,p,_,_⟩ := z.1
  obtain ⟨q,y,l,b⟩ := query h ia o ne (h.row _ _ _ p).2 n (T+B) (by omega)
  exact ⟨q,t q y (fun i f => Nat.le_trans (Nat.le_add_right T B) (l i f)),b⟩

theorem correction (u : Keeps R) : Corrects I B R Tolerable := by
  rintro H G h g F L ⟨t,v⟩ ⟨s,z⟩ report x y
  have p : ∃ T, ∀ q : Ask I B, Safe q → Late T q.extension → ¬F q ∧ ¬L q :=
    ⟨t+s,fun q a l => ⟨v q a (fun i f => Nat.le_trans (by omega) (l i f)),
      z q a (fun i f => Nat.le_trans (by omega) (l i f))⟩⟩
  exact (partialLaw h g u (available h p) (available g p)).mp (possible.mp ⟨report,x,y⟩)

open Joint
theorem tagged (u : Keeps R) (tag : History I B → Ask I B → Shared.Status D)
    (a b : History I B)
    (d : ∀ z, ∃ T, ∀ q, Safe q → Late T q.extension → tag z q=.ready) :
    code (contract R u tag) a = code (contract R u tag) b ↔
      tag a=tag b ∧ signature a=signature b :=
  signatureLaw u tag a b (available a.bound (d a)) (available b.bound (d b))

theorem unaryGap (u : Keeps R) :
    TestsOn R (fun q : Ask Fork.V 3 => Safe q ∧ Narrow q.extension 1)
      Fork.short (twice Fork.short) ∧
    ¬ TestsOn (I:=Fork.V) (B:=3) R Safe Fork.short (twice Fork.short) := by
  refine ⟨fun q t => (Fork.sharp u).1 q t.2,fun e => Fork.gap ?_⟩
  exact (full Fork.hb Fork.gb Fork.hu Fork.gu).mp
    ((history Fork.hb Fork.gb u Fork.hu Fork.gu).mpr e)

#print axioms correction
#print axioms tagged
#print axioms unaryGap
end Routed
end Envelope
